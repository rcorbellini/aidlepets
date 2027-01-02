"""Os primeiros passos (`petpassos`): as sete etapas, a leitura, a prática e o prêmio uma vez por conta, pela página e pelo token."""
import time

import pytest
from fastapi.testclient import TestClient

from cardline import auth, db, pet, petgear, petgoals, petlook, petpassos, petsessions
from cardline.config import Settings
from cardline.server import create_app

pytestmark = pytest.mark.contas


@pytest.fixture
def world(tmp_path):
    settings = Settings(root=tmp_path, admin_email="dono@teste.dev")
    con = db.connect(settings.db_path)
    petsessions.clear()
    yield settings, con
    petsessions.clear()


def _view(con, u, now):
    return pet.view(con, u.id, u, now=now)["pet"]["first_steps"]


def test_the_first_steps_have_the_seven_stages_in_the_owner_order_with_a_prize_each():
    steps = petpassos.steps()
    assert [s["key"] for s in steps] == ["lore", "defesa", "covil", "expedicao", "eventos", "feira", "itens"]
    assert set(petpassos.PRIZES) == {s["key"] for s in steps}
    for s in steps:
        assert s["pages"] and all(t and x for t, x in s["pages"]), s["key"]
        assert set(s["needs"]) <= set(petpassos.NEEDS), s["key"]
    # toda prática que não é a defesa conta por uma ação do jogo (o gancho dos objetivos)
    assert {n for s in steps for n in s["needs"]} - {"defesa"} <= set(petpassos.TICKS.values())
    lore = " ".join(x for _, x in steps[0]["pages"])
    assert "Rainha das Doze" in lore and "herói de bronze" in lore and "levas" in lore  # a lore que está no repo
    # nenhum prêmio mexe na luta: moedas, cápsulas, comida, pó e só aparência
    assert {k for p in petpassos.PRIZES.values() for k in p} <= {"coins", "capsules", "items", "po", "look"}


def test_the_lore_pays_the_trail_once_and_the_page_shows_it(world):
    _, con = world
    now = time.time()
    u = auth.upsert_user(con, "ana@teste.dev", "Ana")
    pet.hatch(con, u.id, None, "Musgo", now=now)
    seen = _view(con, u, now)
    assert seen["total"] == 7 and seen["paid"] == 0 and not seen["finished"]
    lore = seen["steps"][0]
    assert lore["ready"] and not lore["read"] and lore["prize"] == "o rastro de folhas"
    out = pet.act(con, u.id, "primeiros_passos", "lore", now=now)
    assert "rastro de folhas" in out["text"] and petpassos.TRAIL in petlook.owned(con, u.id)
    again = pet.act(con, u.id, "primeiros_passos", "lore", now=now + 1)
    assert "já saiu" in again["text"]  # uma vez por conta
    lore = _view(con, u, now + 1)["steps"][0]
    assert lore["read"] and lore["paid"] and not lore["ready"]
    with pytest.raises(ValueError, match="etapas"):
        pet.act(con, u.id, "primeiros_passos", "segredo", now=now)


def test_the_practice_counts_the_actions_and_the_defense_record(world):
    _, con = world
    now = time.time()
    u = auth.upsert_user(con, "bia@teste.dev", "Bia")
    pet.hatch(con, u.id, None, "Broto", now=now)
    coins = pet.view(con, u.id, u, now=now)["pet"]["coins"]
    out = pet.act(con, u.id, "primeiros_passos", "eventos", now=now)
    assert "falta" in out["text"] and "desafiar um bichinho" in out["text"]  # leu, mas a prática não foi feita
    step = _view(con, u, now)["steps"][4]
    assert step["read"] and not step["ready"] and [n["done"] for n in step["needs"]] == [False, False]
    row, state = pet._mine(con, u.id, now)
    with con:
        petgoals.tick(con, row, state, "luta", now)  # o desafio
        petgoals.tick(con, row, state, "chefao", now)  # o chefão que pagou o prêmio
        pet._save(con, row, state, now)
    assert _view(con, u, now)["steps"][4]["ready"]
    capsules = pet._mine(con, u.id, now)[1].get("capsules", 0)
    pet.act(con, u.id, "primeiros_passos", "eventos", now=now + 1)
    after = pet._mine(con, u.id, now + 1)[1]
    assert after.get("capsules", 0) == capsules + 1 and after["coins"] >= coins + 500
    # a defesa lê o recorde: quem já defendia fecha a etapa na hora
    assert not _view(con, u, now)["steps"][1]["ready"]
    con.execute("INSERT INTO pet_defense(user_id, place, level, best, updated_at) VALUES (?, 'praca', 6, 5, '')", (u.id,))
    assert _view(con, u, now)["steps"][1]["ready"]
    # o pó vai para a conta
    with con:
        row, state = pet._mine(con, u.id, now)
        petgoals.tick(con, row, state, "elevar", now)
        pet._save(con, row, state, now)
    po = petgear.mats(con, u.id).get("po", 0)
    pet.act(con, u.id, "primeiros_passos", "itens", now=now + 2)
    assert petgear.mats(con, u.id)["po"] == po + petpassos.PRIZES["itens"]["po"]
    assert _view(con, u, now + 2)["paid"] == 2


def test_the_first_steps_work_with_the_pet_token(world):
    settings, con = world
    u = auth.upsert_user(con, "ana@teste.dev", "Ana")
    pet.hatch(con, u.id, None, "Musgo", now=time.time())
    with TestClient(create_app(settings)) as client:
        client.cookies.set(auth.COOKIE, auth.new_session(con, u.id))
        token = client.post("/api/tokens", json={"name": "bot", "scope": "bichinho"}).json()["token"]
        client.cookies.clear()
        head = {"Authorization": f"Bearer {token}"}
        assert client.get("/api/pet", headers=head).json()["pet"]["first_steps"]["paid"] == 0
        r = client.post("/api/pet/act", json={"action": "primeiros_passos", "arg": "covil"}, headers=head)
        assert r.status_code == 200, r.text
        got = r.json()
        assert "bolo de festa" in got["result"]["text"] and got["pet"]["first_steps"]["steps"][2]["paid"]
