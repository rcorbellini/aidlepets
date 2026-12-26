"""O covil pelo token (08/12/2026): o programa lê os graus com o degrau de 10 níveis e a parte do prêmio do grau novo,
como a página."""

import json
import time

import pytest
from fastapi.testclient import TestClient

from cardline import auth, db, pet, petdefense, petlair, petreunion, petrupture
from cardline.config import Settings
from cardline.server import create_app

pytestmark = pytest.mark.contas  # aqui o login é o de verdade


@pytest.fixture
def world(tmp_path, monkeypatch):
    # O teste roda com o relógio de verdade: sem isto, falha enquanto um chefão, a Reunião ou a Grande Ruptura ocupa o lugar
    monkeypatch.setattr(petdefense, "boss_at", lambda _: None)
    monkeypatch.setattr(petreunion, "at", lambda _: None)
    monkeypatch.setattr(petrupture, "reserved", lambda *_, **__: False)
    settings = Settings(root=tmp_path, admin_email="dono@teste.dev")
    con = db.connect(settings.db_path)
    user = auth.upsert_user(con, "amiga@teste.dev", "Amiga Souza")
    with TestClient(create_app(settings)) as client:
        yield client, con, user


def test_the_token_reads_the_lair_tiers_with_the_step_and_the_new_tier_part(world):
    client, con, user = world
    client.cookies.set(auth.COOKIE, auth.new_session(con, user.id))
    made = client.post("/api/tokens", json={"name": "Meu agente"})
    client.cookies.clear()
    assert made.status_code == 201, made.text
    headers = {"Authorization": f"Bearer {made.json()['token']}"}
    pet.hatch(con, user.id, None, "Musgo")
    with con:
        con.execute("INSERT INTO pet_lairs(user_id, boss, best, week, won, day, tries) VALUES (?, 'reigosma', 12, NULL, '[]', NULL, 0)",
                    (user.id,))
    r = client.get("/api/pet/lair", headers=headers)
    assert r.status_code == 200, r.text
    body = r.json()
    lair = body.get("lair", body)
    assert lair["step"] == petlair.STEP == 10
    mine = next(b for b in lair["bosses"] if b["key"] == "reigosma")
    tiers = {t["tier"]: t for t in mine["tiers"]}
    assert mine["open"] == 13 and tiers[13]["part"] == petlair.NEW_PART and tiers[12]["part"] == petlair.REPEAT_PART
    assert tiers[13]["po"] > tiers[12]["po"]  # o grau novo paga mais que repetir o já vencido (20/12/2026)
    # o salto: os de 5 e de 10 graus, com a comida somada, e o limite em `jump`
    assert lair["jump"] == petlair.JUMP and [j["tier"] for j in mine["jumps"]] == [17, 22]
    assert mine["jumps"][0]["cost"]["grades"] == 5
    assert client.post("/api/pet/act", json={"action": "ir", "arg": "praca"}, headers=headers).status_code == 200
    far = client.post("/api/pet/lair", json={"place": "praca", "tier": 12 + petlair.JUMP + 1}, headers=headers)
    assert far.status_code >= 400 and "salto" in far.text


def test_the_token_can_complete_the_missing_rare_food_with_cake_on_a_jump(world):
    client, con, user = world
    token, _ = auth.new_token(con, user.id, "Meu agente", "bichinho", 30)
    headers = {"Authorization": f"Bearer {token}"}
    pid = pet.hatch(con, user.id, None, "Musgo")
    assert client.post("/api/pet/act", json={"action": "ir", "arg": "praca"}, headers=headers).status_code == 200
    c = petlair.path_cost("praca", 0, 5)
    bag = {c["common"]: c["n"], pet.RARE_OF["mare"]: c["rare_n"] - 3, "bolo": 1}  # faltam 3 raras: um bolo cobre
    with con:
        con.execute("UPDATE pets SET state = json_set(state, '$.items', json(?)) WHERE id = ?", (json.dumps(bag), pid))
    assert client.get("/api/pet/lair", headers=headers).json()["cake"] == {"rares": 3}
    body = {"place": "praca", "tier": 5}
    assert client.post("/api/pet/lair", json=body, headers=headers).status_code == 429
    r = client.post("/api/pet/lair", json=body | {"use_cake": True}, headers=headers)
    assert r.status_code == 200, r.text
    assert r.json()["result"]["spent"] == bag
    assert r.json()["result"]["grades"] == 5
    after = json.loads(con.execute("SELECT state FROM pets WHERE id = ?", (pid,)).fetchone()[0])
    assert all(after["items"][item] == 0 for item in bag)


@pytest.mark.parametrize(("common", "rares", "cakes", "use_cake", "paid"), [
    (1, 4, 3, True, {"biscoito": 1, "amora_noite": 4}),  # com as raras, o bolo fica guardado
    (1, 3, 2, True, {"biscoito": 1, "amora_noite": 3, "bolo": 1}),  # falta 1 rara: 1 bolo, e as raras entram primeiro
    (1, 1, 2, True, {"biscoito": 1, "amora_noite": 1, "bolo": 1}),  # faltam 3: o mesmo bolo cobre as três
    (1, 0, 9, True, {"biscoito": 1, "bolo": 2}),  # faltam as 4: 2 bolos, sem teto
    (1, 0, 1, True, None),  # bolo a menos não completa: nada sai
    (0, 3, 2, True, None),  # o bolo não cobre a comum
    (1, 3, 2, False, None),  # sem marcar, o bolo não entra
])
def test_cake_only_covers_the_missing_rare_food(common, rares, cakes, use_cake, paid):
    bag = {"biscoito": common, "amora_noite": rares, "bolo": cakes, "mel_trovao": 10}
    state = {"items": bag.copy()}
    cost = {"common": "biscoito", "n": 1, "rare": "amora_noite", "rare_n": 4}
    assert petlair._pay(state, cost, use_cake) == paid
    assert state["items"] == {key: n - (paid or {}).get(key, 0) for key, n in bag.items()}


def test_only_new_refuses_a_repeat_tier_without_spending_food(world):
    # a sugestão #86: a rechamada pensada como grau novo não vira repetição cara se o grau cair no meio do caminho
    client, con, user = world
    token, _ = auth.new_token(con, user.id, "Meu agente", "bichinho", 30)
    headers = {"Authorization": f"Bearer {token}"}
    pid = pet.hatch(con, user.id, None, "Musgo")
    assert client.post("/api/pet/act", json={"action": "ir", "arg": "praca"}, headers=headers).status_code == 200
    with con:
        con.execute("INSERT INTO pet_lairs(user_id, boss, best, week, won, day, tries) VALUES (?, 'reigosma', 12, NULL, '[]', NULL, 0)",
                    (user.id,))
    bag = {"biscoito": 8, "amora_noite": petlair.rare_food(12)}
    with con:
        con.execute("UPDATE pets SET state = json_set(state, '$.items', json(?)) WHERE id = ?", (json.dumps(bag), pid))
    r = client.post("/api/pet/lair", json={"place": "praca", "tier": 12, "only_new": True}, headers=headers)
    assert r.status_code == 429 and "já foi vencido" in r.text and "13" in r.text
    after = json.loads(con.execute("SELECT state FROM pets WHERE id = ?", (pid,)).fetchone()[0])
    assert after["items"] == bag  # nada saiu da sacola
    # sem a guarda, repetir o grau vencido continua valendo (o farm da beira não muda)
    r = client.post("/api/pet/lair", json={"place": "praca", "tier": 12}, headers=headers)
    assert r.status_code == 200, r.text
    assert r.json()["result"]["spent"] == bag


def test_only_new_checks_the_fall_between_preview_and_call_before_paying_with_cake(world):
    client, con, user = world
    token, _ = auth.new_token(con, user.id, "Meu agente", "bichinho", 30)
    headers = {"Authorization": f"Bearer {token}"}
    pid = pet.hatch(con, user.id, None, "Musgo")
    assert client.post("/api/pet/act", json={"action": "ir", "arg": "praca"}, headers=headers).status_code == 200
    bag = {"biscoito": 20, "bolo": 10}
    with con:
        con.execute("UPDATE pets SET state = json_set(state, '$.items', json(?)) WHERE id = ?", (json.dumps(bag), pid))
    body = {"place": "praca", "tier": 1, "only_new": True, "use_cake": True}
    for invalid in (0, -1):
        r = client.post("/api/pet/lair", json=body | {"tier": invalid}, headers=headers)
        assert r.status_code == 429 and "Vença o grau I antes" in r.text
    called = client.post("/api/pet/lair", json=body, headers=headers)
    assert called.status_code == 200, called.text
    preview = client.get("/api/pet/lair", headers=headers).json()
    assert next(b for b in preview["bosses"] if b["key"] == "reigosma")["best"] == 0

    # A queda já conta, mesmo antes de o prêmio atualizar o melhor grau em pet_lairs.
    with con:
        con.execute("UPDATE pet_bosses SET hp = 0, done = ? WHERE owner = ?", (time.time(), user.id))

    def items():
        return json.loads(con.execute("SELECT state FROM pets WHERE id = ?", (pid,)).fetchone()[0])["items"]

    before = items()
    r = client.post("/api/pet/lair", json=body, headers=headers)
    assert r.status_code == 429 and "já foi vencido" in r.text and "grau II" in r.text
    assert items() == before
    assert con.execute("SELECT COUNT(*) FROM pet_bosses WHERE owner = ?", (user.id,)).fetchone()[0] == 1
    jump = client.post("/api/pet/lair", json=body | {"tier": 6}, headers=headers)
    assert jump.status_code == 200 and jump.json()["result"]["grades"] == 5, jump.text


def test_the_token_collects_escape_dust_once_without_opening_the_next_grade(world):
    client, con, user = world
    token, _ = auth.new_token(con, user.id, "Meu agente", "bichinho", 30)
    headers = {"Authorization": f"Bearer {token}"}
    pid = pet.hatch(con, user.id, None, "Musgo")
    end = time.time() - 60
    start = end - petlair.STAY
    with con:
        con.execute("INSERT INTO pet_lairs(user_id, boss, best, won, tries) VALUES (?, 'reigosma', 467, '[]', 0)", (user.id,))
        con.execute("INSERT INTO pet_bosses(slot, place, hp, hp_max, starts_at, ends_at, owner, tier, t0, t1)"
                    " VALUES (-1, 'praca', 7, 100, ?, ?, ?, 468, ?, ?)",
                    (petdefense._iso(start), petdefense._iso(end), user.id, start, end))
        con.execute("INSERT INTO pet_boss_hits(slot, user_id, pet_id, dmg, combos) VALUES (-1, ?, ?, 93, 0)", (user.id, pid))
    for _ in range(2):
        assert client.get("/api/pet", headers=headers).status_code == 200
        assert con.execute("SELECT n FROM pet_mats WHERE user_id = ? AND key = 'po'", (user.id,)).fetchone()[0] == 91
    bosses = client.get("/api/pet/lair", headers=headers).json()["bosses"]
    assert next(b for b in bosses if b["key"] == "reigosma")["open"] == 468
