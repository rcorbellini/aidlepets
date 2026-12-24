"""A Semana do Natal (`petnatal`): quando ela é, o registro de cada dia na agenda, o presente de graça e a página."""
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from cardline import auth, db, pet, petagenda, petarms, petgear, petlook, petnatal, petsessions
from cardline.config import Settings
from cardline.server import create_app

pytestmark = pytest.mark.contas
WEB = Path(petnatal.__file__).parent / "web"


def ts(text: str) -> float:
    return datetime.fromisoformat(f"{text}-03:00").timestamp()


@pytest.fixture
def world(tmp_path):
    settings = Settings(root=tmp_path, admin_email="dono@teste.dev")
    con = db.connect(settings.db_path)
    petsessions.clear()
    yield settings, con
    petsessions.clear()


def test_the_christmas_week_comes_back_every_year_with_the_eve_inside():
    assert petnatal.week(2026) == (ts("2026-12-21T00:00"), ts("2026-12-28T00:00"))
    for year in range(2026, 2046):
        start, end = petnatal.week(year)
        assert start <= ts(f"{year}-12-24T00:00") and end >= ts(f"{year}-12-26T00:00")
    assert petnatal.week(2028)[0] == ts("2028-12-24T00:00")  # o 25 na segunda: abre na véspera
    assert petnatal.at(ts("2026-12-20T23:59")) is None and petnatal.at(ts("2026-12-28T00:00")) is None
    assert petnatal.at(ts("2028-12-31T23:59")) == petnatal.week(2028)  # a semana que acaba na virada do ano


def test_the_agenda_registers_every_day_of_the_christmas_week(world):
    _, con = world
    found = [x for x in petagenda.view(con, ts("2026-12-20T12:00"))["next"] if x["kind"] == "natal"]
    assert [x["starts_at"] for x in found] == [petlook._iso(ts(f"2026-12-{d}T00:00")) for d in range(21, 28)]
    live = petagenda.view(con, ts("2026-12-24T09:00"))
    assert [x["kind_label"] for x in live["now"] if x["kind"] == "natal"] == ["Semana do Natal"]
    assert len([x for x in live["next"] if x["kind"] == "natal"]) == 3 and live["natal"]["gift"]["owned"] is False
    after = petagenda.view(con, ts("2026-12-28T00:00"))
    assert after["natal"] is None and not [x for x in after["now"] + after["next"] if x["kind"] == "natal"]


def test_the_christmas_aura_is_free_once_and_only_in_the_week(world):
    _, con = world
    u, now = auth.upsert_user(con, "ana@teste.dev", "Ana"), ts("2026-12-24T09:00")
    pet.hatch(con, u.id, None, "Musgo", now=now)
    early = auth.upsert_user(con, "bia@teste.dev", "Bia")
    pet.hatch(con, early.id, None, "Broto", now=ts("2026-12-20T11:00"))
    arg = f"resgatar:{petnatal.GIFT}"
    with pytest.raises(ValueError, match="Semana do Natal"):
        pet.act(con, early.id, "estilo", arg, now=ts("2026-12-20T12:00"))
    with pytest.raises(ValueError, match="não é presente"):  # só o presente sai de graça
        pet.act(con, u.id, "estilo", "resgatar:asas_luz", now=now)
    before = pet.view(con, u.id, u, now=now)
    assert before["natal"]["gift"] == {"key": "flocos_natal", "label": "Flocos de Natal", "owned": False}
    pet.act(con, u.id, "estilo", arg, now=now)
    seen = pet.view(con, u.id, u, now=now)
    assert seen["natal"]["gift"]["owned"] and seen["pet"]["sprite"]["veil"] == petnatal.GIFT
    assert seen["pet"]["coins"] == before["pet"]["coins"]
    with pytest.raises(ValueError, match="já resgatou"):
        pet.act(con, u.id, "estilo", arg, now=now + 1)
    later = ts("2027-01-10T12:00")  # depois do evento a aura fica com a conta
    assert petnatal.GIFT in petlook.owned(con, u.id) and pet.view(con, u.id, u, now=later)["natal"] is None


def test_the_christmas_gift_works_with_the_pet_token(world, monkeypatch):
    settings, con = world
    now = ts("2026-12-24T09:00")
    u = auth.upsert_user(con, "ana@teste.dev", "Ana")
    pet.hatch(con, u.id, None, "Musgo", now=now)
    monkeypatch.setattr(petnatal, "at", lambda t: petnatal.week(2026))  # a rota usa o relógio de verdade
    with TestClient(create_app(settings)) as client:
        client.cookies.set(auth.COOKIE, auth.new_session(con, u.id))
        made = client.post("/api/tokens", json={"name": "bot", "scope": "bichinho"})
        assert made.status_code == 201, made.text
        client.cookies.clear()
        head = {"Authorization": f"Bearer {made.json()['token']}"}
        assert client.get("/api/pet/eventos", headers=head).json()["natal"]["gift"]["owned"] is False
        r = client.post("/api/pet/act", json={"action": "estilo", "arg": f"resgatar:{petnatal.GIFT}"}, headers=head)
        assert r.status_code == 200 and r.json()["natal"]["gift"]["owned"] is True


def test_the_first_christmas_gives_one_arm_of_choice_per_account(world, monkeypatch):
    _, con = world
    eve, day = ts("2026-12-24T23:59"), ts("2026-12-25T00:00")
    u = auth.upsert_user(con, "ana@teste.dev", "Ana")
    pet.hatch(con, u.id, None, "Musgo", now=eve - 3600)
    arm = pet.view(con, u.id, u, now=eve)["natal"]["arm"]
    assert not arm["open"] and not arm["taken"] and arm["opens_at"] == petlook._iso(day)
    assert [o["key"] for o in arm["options"]] == list(petarms.ARMS)
    assert not {"good", "bad", "arm", "notch"} & set(arm["options"][0])  # o clima só aparece depois
    with pytest.raises(ValueError, match="só abre no Natal"):
        pet.act(con, u.id, "presente_natal", "vulto", now=eve)
    with pytest.raises(ValueError, match="doze armas"):
        pet.act(con, u.id, "presente_natal", "espada", now=day)
    monkeypatch.setattr(petgear, "chest", lambda con, user_id: 0)  # o baú cheio não engole o presente
    out = pet.act(con, u.id, "presente_natal", "vulto", now=day)
    mine = [i for i in petgear.items(con, u.id) if i["kind"] == petgear.ARM]
    assert [i["effect"] for i in mine] == ["vulto"] and mine[0]["source"] == "natal:arma"
    assert out["gift"]["id"] == mine[0]["id"] and out["gift"]["arm"]["good"]["key"] in petarms.SWING
    con.execute("DELETE FROM pet_gear WHERE id = ?", (mine[0]["id"],))  # gastou a arma: o presente não volta
    with pytest.raises(ValueError, match="já abriu"):
        pet.act(con, u.id, "presente_natal", "gelo", now=day + 60)
    seen = pet.view(con, u.id, u, now=day + 60)["natal"]["arm"]
    assert seen["taken"] and seen["options"] == []


def test_the_arm_is_only_of_the_first_christmas(world):
    _, con = world
    u, late = auth.upsert_user(con, "bia@teste.dev", "Bia"), ts("2026-12-28T00:00")
    pet.hatch(con, u.id, None, "Broto", now=late - 3600)
    with pytest.raises(ValueError, match="foi embora"):
        pet.act(con, u.id, "presente_natal", "vulto", now=late)
    assert petnatal.view(con, u.id, ts("2027-12-25T12:00"))["arm"] is None


def test_the_arm_gift_works_with_the_pet_token(world, monkeypatch):
    settings, con = world
    u = auth.upsert_user(con, "ana@teste.dev", "Ana")
    pet.hatch(con, u.id, None, "Musgo", now=ts("2026-12-24T09:00"))
    monkeypatch.setattr(petnatal, "arm_window", lambda: (0.0, 1e11))  # a rota usa o relógio de verdade
    with TestClient(create_app(settings)) as client:
        client.cookies.set(auth.COOKIE, auth.new_session(con, u.id))
        token = client.post("/api/tokens", json={"name": "bot", "scope": "bichinho"}).json()["token"]
        client.cookies.clear()
        r = client.post("/api/pet/act", json={"action": "presente_natal", "arg": "gelo"}, headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 200, r.text
        assert r.json()["result"]["gift"]["arm"]["key"] == "gelo"


def test_no_page_script_redeclares_a_function_of_another():
    """Os arquivos da página dividem o mesmo escopo: um nome repetido troca a função do outro sem erro (a neve do Natal
    chamou a nevasca do Mamute, e a cena ficou branca)."""
    names = Counter(n for f in WEB.glob("*.js") if f.name != "sw.js"
                    for n in set(re.findall(r"^(?:async )?(?:function|const|let) (\w+)", f.read_text(), re.M)))
    assert not [n for n, k in names.items() if k > 1]
