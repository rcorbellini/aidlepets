"""A Semana do Natal (`petnatal`): quando ela é, o registro de cada dia na agenda, o presente de graça e a página."""
import re
from collections import Counter
import json
import time
from datetime import datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from cardline import auth, db, pet, petagenda, petarms, petchest, petdefense, petgear, petlive, petlook, petnatal, petsessions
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
    u = auth.upsert_user(con, "ana@teste.dev", "Ana")
    pet.hatch(con, u.id, None, "Musgo", now=time.time())  # a rota usa o relógio de verdade: nascido no Natal, dias depois ele já se foi
    monkeypatch.setattr(petnatal, "at", lambda t: petnatal.week(2026))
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
    assert [o["key"] for o in arm["options"]] == list(petarms.OF_BOSS.values())
    assert len(arm["options"]) == 12
    with pytest.raises(ValueError, match="doze armas"):
        pet.act(con, u.id, "presente_natal", "sinete", now=day)  # o Sinete veio depois do primeiro Natal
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
    pet.hatch(con, u.id, None, "Musgo", now=time.time())  # a rota usa o relógio de verdade: nascido no Natal, dias depois ele já se foi
    monkeypatch.setattr(petnatal, "arm_window", lambda: (0.0, 1e11))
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


# --- o Ladrão de Presentes (25/12/2026, a sugestão #85) ---------------------------------------------------------

def fighter_of(con, uid: int, place: str, now: float) -> dict:
    row, state = pet._living(con, uid, now)
    return petdefense.fighter(row, state, None, now, True, place) | {"awake": True}


def defender(con, now: float, place: str = "praca", name: str = "Ana"):
    """Uma conta com um bichinho acordado e bem cuidado na defesa do lugar."""
    u = auth.upsert_user(con, f"{name.lower()}@teste.dev", name)
    pid = pet.hatch(con, u.id, None, f"Bicho de {name}", now=now)
    state = json.loads(con.execute("SELECT state FROM pets WHERE id = ?", (pid,)).fetchone()[0])
    state |= dict(food=90.0, energy=100.0, joy=90.0, spoil=80.0, respect=80.0, place=place)
    with con:
        con.execute("UPDATE pets SET state = ?, place = ? WHERE id = ?", (json.dumps(state), place, pid))
        petdefense.arrive(con, u.id, place, now)
    return u, pid


def test_the_thief_comes_once_in_each_defense_window_of_the_christmas_week():
    L, start = petdefense.LEVEL_TIME, petnatal.week(2026)[0]
    first = (int(start // L) // petnatal.THIEF_EVERY + 1) * petnatal.THIEF_EVERY
    for place in ("praca", "forte"):
        for w in range(20):
            window = [petnatal.thief(place, (first + w * petnatal.THIEF_EVERY + i) * L) for i in range(petnatal.THIEF_EVERY)]
            assert sum(g is not None for g in window) == 1
    after = petnatal.week(2026)[1]
    assert not any(petnatal.thief("praca", after + i * L) for i in range(100))


@pytest.mark.parametrize("place", ["praca", "forte"])
@pytest.mark.parametrize("level", [1, 400])
def test_the_thief_is_untouchable_then_falls_in_a_few_hits_at_any_defense_level(world, place, level):
    _, con = world
    now = ts("2026-12-25T12:00")
    u, _ = defender(con, now, place)
    f = fighter_of(con, u.id, place, now)
    plain = petdefense.simulate(place, level, [f], True, seed="x", shared=True)
    res = petdefense.simulate(place, level, [f], True, seed="x", shared=True, thief={"t": 1.0, "lane": 3})
    assert "thief" not in plain and not [m for m in plain["tracks"] if m["kind"] == "ladrao"]
    who, = [m for m in res["tracks"] if m["kind"] == "ladrao"]
    hits = [s for s in res["shots"] if s[2] == who["id"]]
    assert res["thief"] == who["fate"] == "caiu" and len(hits) == petnatal.THIEF_HITS
    assert who["safe"] == 1.0 + petnatal.THIEF_SAFE and min(s[0] for s in hits) >= who["safe"]
    others = [m for m in res["tracks"] if m["kind"] != "ladrao"]
    assert min(m["keys"][0][0] for m in others) >= who["end"] - petdefense.DT  # a leva espera ele sair de cena
    assert res["monsters"] == plain["monsters"] and not [b for b in res["bites"] if b[1] == who["id"]]  # fora da conta, e não morde
    assert petdefense.simulate(place, level, [f], False, seed="x", shared=True, thief={"t": 1.0, "lane": 3})["thief"] == "caiu"


def test_the_thief_nobody_hits_runs_away_and_the_defense_does_not_count_it(world):
    _, con = world
    now = ts("2026-12-25T12:00")
    u, _ = defender(con, now)
    f = fighter_of(con, u.id, "praca", now) | {"dmg": 0.0}
    res = petdefense.simulate("praca", 1, [f], True, seed="x", shared=True, thief={"t": 1.0, "lane": 3})
    assert res["thief"] == "fugiu" and res["kills"] + res["leaks"] <= res["monsters"]


@pytest.mark.parametrize("walled", [False, True])
def test_the_thief_sack_goes_to_every_account_of_the_defense_room(world, monkeypatch, walled):
    """O fio inteiro: a rodada sorteada, a sala, o fechamento e o bolso; também na sala parada no muro."""
    _, con = world
    L = petdefense.LEVEL_TIME
    now = (int(ts("2026-12-25T12:00") // L) + 1) * L
    monkeypatch.setattr(petnatal, "thief", lambda place, t0: {"t": 1.0, "lane": 3} if t0 == now + L else None)
    people = [defender(con, now, name=n)[0] for n in ("Ana", "Bia")]
    petdefense.view(con, people[0], now + 1)
    if walled:  # todos no muro: a sala segura sem lutar
        key = ",".join(str(r[0]) for r in con.execute("SELECT id FROM pets ORDER BY id"))
        with con:
            for u in people:
                d = petdefense.load(con, u.id, "praca", now)
                d["level"], d["best"] = 300, 299
                d["state"]["fail"] = [300, key, int((now + L) // L)]
                petdefense.store(con, d, now)
        monkeypatch.setattr(petlive, "_close_waves", keep_wall(petlive._close_waves, key))
    seen = petdefense.view(con, people[0], now + L + 5)["defense"]["replay"]
    assert [m["kind"] for m in seen["tracks"]].count("ladrao") == 1 and seen["thief"] == "caiu" and bool(seen.get("held")) == walled
    for u in people:
        before = pet._living(con, u.id, now)[1]["items"]
        out = petdefense.view(con, u, now + 2 * L + 1)["defense"]
        after = pet._living(con, u.id, now + 2 * L + 1)[1]["items"]
        gift = petnatal.thief_gift(u.id, "praca", now + 2 * L)
        assert sum(n for k, n in gift.items() if k in pet.RARE_OF.values()) == petnatal.THIEF_RARE and len(set(gift) & {"acai", "remedio"}) == 1
        assert all(after.get(k, 0) >= before.get(k, 0) + n for k, n in gift.items())
        assert set(gift) <= {i["key"] for i in out["away"]["items"]}
        lines = [r[0] for r in con.execute("SELECT text FROM pet_events WHERE user_id = ? AND text LIKE '%Ladrão de Presentes%'", (u.id,))]
        assert len(lines) == 1 and "foi pego" in lines[0]
        petdefense.view(con, u, now + 2 * L + 2)  # olhar de novo não paga de novo
        assert petchest.pending(con, u.id)["praca"]["thief"] == {"n": 1} and petnatal.thief_caught(con, u.id, now + 2 * L) == 1
        sack = petchest.open_place(con, u.id, "praca", now + 2 * L + 3)[0]  # o baú dele vem primeiro, só com o saco
        assert sack["kind"] == "ladrao" and sack["n"] == 1 and {r["food"]: r["n"] for r in sack["row"]} == gift
        assert pet._living(con, u.id, now + 2 * L + 2)[1]["items"] == after


def keep_wall(real, key):
    """A primeira rodada do teste foi aberta antes do muro: o fechamento dela não o derruba."""
    def close(con, F, row, a, res):
        out = real(con, F, row, a, res)
        for r in con.execute("SELECT user_id FROM pet_defense WHERE place = 'praca'").fetchall():
            d = petdefense.load(con, r[0], "praca", row["t0"])
            d["level"], d["state"]["fail"] = 300, [300, key, petlive.index(F, row["t0"]) + 1]
            petdefense.store(con, d, row["t0"])
        return out
    return close


def test_the_thief_page_draws_him_out_of_the_wave_count():
    app, art = (WEB / "app.js").read_text(), (WEB / "petnatal.js").read_text()
    assert "if (m.kind === 'ladrao') { petThiefScene(" in app and "function petThiefScene(" in art


def test_a_defense_round_closed_with_the_old_thief_name_still_pays(world):
    """Quem estava fora na troca do nome (25/12/2026) recebe o saco da rodada fechada com o campo de antes."""
    _, con = world
    now = ts("2026-12-25T12:00")
    u, _ = defender(con, now)
    row, state = pet._living(con, u.id, now)
    before, d = dict(state["items"]), petdefense.load(con, u.id, "praca", now)
    result = {"users": {str(u.id): {"from": 1, "to": 1, "best": 0, "outcome": "segurou"}}, "level": None, "held": True, "grinch": "caiu"}
    petlive.credit_waves(con, row, state, d, petlive.waves("praca"), result, now)
    assert all(state["items"][k] == before.get(k, 0) + n for k, n in petnatal.thief_gift(u.id, "praca", now).items())


def test_the_thief_chest_piles_up_and_the_count_starts_from_the_diary(world):
    """O baú junta os sacos do lugar até abrir; a conta de quantos pegou começa do que o diário já dizia."""
    _, con = world
    now = ts("2026-12-25T21:00")
    u, _ = defender(con, now)
    row, state = pet._living(con, u.id, now)
    d = petdefense.load(con, u.id, "praca", now)
    with con:
        pet._event(con, row, "gear", "O Grinch apareceu na Praça e foi pego! O saco dele tinha mel-trovão e remédio.", now - 60)
    assert petnatal.view(con, u.id, now)["thief"]["caught"] == 1
    with con:
        petlive._thief(con, row, state, d, "praca", now, True)
        petlive._thief(con, row, state, d, "praca", now + 1800, True)
        petlive._thief(con, row, state, d, "praca", now + 3600, False)  # fugiu: não conta
    assert petnatal.view(con, u.id, now)["thief"]["caught"] == 3
    assert petnatal.thief_caught(con, u.id, ts("2027-12-24T12:00")) == 0  # o Natal seguinte começa do zero
    assert petchest.pending(con, u.id)["praca"]["thief"] == {"n": 2}
    got = petchest.open_place(con, u.id, "praca", now + 3700)
    assert [c["kind"] for c in got] == ["ladrao"] and sum(r["n"] for r in got[0]["row"]) == 2 * (petnatal.THIEF_RARE + 1)
    assert not petchest.pending(con, u.id)
