"""As três formas da Trombeta do Desafiante (23/12/2026, o pedido do dono): a do Desafiante chama um chefão de evento, a dos Filhos
chama a Reunião dos Filhos e a dos Chefes chama a Hora dos Chefes. O ferreiro sobe a forma, com mais uma trombeta e recursos."""
import json

import pytest
from fastapi.testclient import TestClient
from test_petsessions import HOUR, crowd, row_of, settings, state_of  # noqa: F401  (a `settings` é a fixture)

from cardline import auth, db, pet, petagenda, petdefense, petgear, pethora, petlair, petlive, petreunion, petsessions, petshop
from cardline.server import create_app

FILHOS, CHEFES = "trombeta_filhos", "trombeta_chefes"


def free_time(con) -> tuple[float, dict]:
    """Uma hora em que as três formas tocam: o chefão da agenda acabou de cair, sem Reunião nem Hora no dia. Devolve a hora e ele."""
    slot = int(1_800_000_000.0 // petdefense.BOSS_EVERY)
    while True:
        slot += 1
        start = slot * petdefense.BOSS_EVERY + petdefense.BOSS_DELAY
        boss, now = petdefense.boss_at(start + 1), start + 1800
        day = pethora.day_bounds(now)
        if (boss is None or boss.get("hora") or pethora.hours(*day) or pethora.day_bounds(now + 3 * HOUR) != day
                or petreunion.next_start(now - 12 * HOUR) < now + 24 * HOUR):
            continue
        with con:
            con.execute("INSERT INTO pet_bosses(slot, place, hp, hp_max, starts_at, ends_at, sync_v, done) VALUES (?, ?, 0, 100, ?, ?, 1, ?)",
                        (boss["slot"], boss["place"], petdefense._iso(boss["start"]), petdefense._iso(boss["end"]), now - 60))
        return now, boss


def give(con, uid: int, **mats) -> None:
    with con:
        for k, n in mats.items():
            petgear.give(con, uid, k, n, "teste")


def fall(con, slot: int, place: str, start: float, done: float, hits: dict[int, tuple[int, float]]) -> None:
    with con:
        con.execute("INSERT OR REPLACE INTO pet_bosses(slot, place, hp, hp_max, starts_at, ends_at, sync_v, done) VALUES (?, ?, 0, 100, ?, ?, 1, ?)",
                    (slot, place, petdefense._iso(start), petdefense._iso(start + 3 * HOUR), done))
        con.executemany("INSERT OR REPLACE INTO pet_boss_hits(slot, user_id, pet_id, dmg) VALUES (?, ?, ?, ?)",
                        [(slot, uid, pid, dmg) for uid, (pid, dmg) in hits.items()])


def horn_gear(con, uid: int) -> list[str]:
    return [r["rarity"] for r in con.execute("SELECT rarity FROM pet_gear WHERE user_id = ? AND source LIKE 'trombeta:%'", (uid,))]


def test_the_smith_makes_each_form_from_the_one_before_plus_a_horn_and_resources(settings):  # noqa: F811
    """A forma 2 pede duas Trombetas do Desafiante; a 3, a dos Filhos e mais uma. Sem o bastante, nada é gasto."""
    con = db.connect(settings.db_path)
    now, _ = free_time(con)
    [(u, pid)] = crowd(con, "feira", ["Ana"], now)
    with con:
        con.execute("UPDATE pets SET state = ? WHERE id = ?", (json.dumps(state_of(con, pid) | {"coins": 1_000_000}), pid))
    give(con, u.id, trombeta=1, po=10_000)
    with pytest.raises(ValueError, match="pede 2 Trombetas do Desafiante"):
        pet.act(con, u.id, "melhorar_trombeta", FILHOS, now=now + 1)
    assert petgear.mats(con, u.id)["trombeta"] == 1 and petgear.mats(con, u.id)["po"] == 10_000
    give(con, u.id, trombeta=2)
    pet.act(con, u.id, "melhorar_trombeta", FILHOS, now=now + 2)
    mats = petgear.mats(con, u.id)
    assert (mats["trombeta"], mats[FILHOS], mats["po"]) == (1, 1, 10_000 - petshop.HORN_UP[FILHOS]["po"])
    pet.act(con, u.id, "melhorar_trombeta", CHEFES, now=now + 3)
    mats = petgear.mats(con, u.id)
    assert (mats.get("trombeta", 0), mats.get(FILHOS, 0), mats[CHEFES]) == (0, 0, 1)
    spent = sum(up["moedas"] for up in petshop.HORN_UP.values())
    assert state_of(con, pid)["coins"] == 1_000_000 - spent
    with pytest.raises(ValueError, match="Escolha a forma"):
        pet.act(con, u.id, "melhorar_trombeta", "trombeta", now=now + 4)


def test_the_upgrade_spends_nothing_without_the_coins_or_away_from_the_market(settings):  # noqa: F811
    con = db.connect(settings.db_path)
    now, _ = free_time(con)
    (u, pid), (v, _) = crowd(con, "feira", ["Ana"], now) + crowd(con, "praca", ["Bia"], now)
    for x in (u, v):
        give(con, x.id, trombeta=2, po=10_000)
    with con:
        con.execute("UPDATE pets SET state = ? WHERE id = ?", (json.dumps(state_of(con, pid) | {"coins": 10}), pid))
    with pytest.raises(ValueError, match="Faltam moedas"):
        pet.act(con, u.id, "melhorar_trombeta", FILHOS, now=now + 1)
    with pytest.raises(ValueError, match="Feira"):
        pet.act(con, v.id, "melhorar_trombeta", FILHOS, now=now + 1)
    for x in (u, v):
        mats = petgear.mats(con, x.id)
        assert mats["trombeta"] == 2 and mats["po"] == 10_000 and not mats.get(FILHOS)


def test_the_second_form_calls_the_three_brothers_without_the_queen(settings):  # noqa: F811
    """A Reunião da trombeta: os três no lugar de quem tocou, para todos, sem oferenda; o chefão da agenda que já caiu segue sendo o
    daquela hora; o prêmio é o da terça para todos, e quem tocou leva também um épico ou melhor."""
    con = db.connect(settings.db_path)
    now, regular = free_time(con)
    (u, pid), (other, oid) = crowd(con, "praca", ["Ana", "Bia"], now)
    with pytest.raises(pet.Limit, match="não tem a Trombeta dos Filhos"):
        pet.act(con, u.id, "trombeta", FILHOS, now=now + 1)
    give(con, u.id, **{FILHOS: 2})
    out = pet.act(con, u.id, "trombeta", FILHOS, now=now + 2)
    assert "três filhos" in out["text"] and petgear.mats(con, u.id)[FILHOS] == 1
    rv = petreunion.at(now + 60)
    assert rv["place"] == "praca" and rv["end"] - rv["start"] == petsessions.HORN_FORMS[FILHOS]["stay"]
    assert petlive.at(con, "praca", now + 60)["kind"] == "reuniao"
    assert petreunion.live(con, "praca", now + 60) and petdefense.boss_at(now + 60) is None
    assert petdefense.boss_at(now - 600)["slot"] == regular["slot"]
    assert petreunion.tail(rv["start"]) == 0 and petreunion.offer_open(con, now + 60)[0] is None
    item = next(x for x in petagenda.now_items(con, now + 60, auth.get_user(con, u.id)) if x["kind"] == "reuniao")
    assert item["by"]["mine"] and not item["experimental"]
    assert con.execute("SELECT 1 FROM notifications WHERE user_id = ? AND text LIKE '%Trombeta dos Filhos%'", (other.id,)).fetchone()
    with pytest.raises(pet.Limit):  # uma por vez
        pet.act(con, u.id, "trombeta", FILHOS, now=now + 120)
    done = now + 900
    for k, slot in enumerate(rv["slots"]):
        fall(con, slot, rv["trio"][k], rv["start"], done + k, {u.id: (pid, 60.0), other.id: (oid, 40.0)})
    later = done + 60
    for p in (pid, oid):
        row = row_of(con, p)
        with con:
            assert petdefense.collect_boss(con, row, pet._open(row, later), later)
    assert horn_gear(con, u.id)[0] in ("epico", "lendario") and horn_gear(con, other.id) == []
    assert con.execute("SELECT COUNT(*) FROM pet_chests WHERE kind = 'reuniao'").fetchone()[0] == 2
    assert not petreunion.descend(con, rv)


def test_the_third_form_calls_a_boss_to_every_place(settings):  # noqa: F811
    con = db.connect(settings.db_path)
    now, regular = free_time(con)
    (u, pid), (other, oid) = crowd(con, "praca", ["Ana", "Bia"], now)
    give(con, u.id, **{CHEFES: 2})
    pet.act(con, u.id, "trombeta", CHEFES, now=now + 2)
    h = pethora.at(now + 60)
    assert h["horn"] and len(petdefense.event_bosses(now + 60)) == len(pethora.places())
    assert petdefense.boss_at(now - 600)["slot"] == regular["slot"]  # o de antes não some
    assert not pethora.view(con, u.id, None, now + 60)["experimental"]
    with pytest.raises(pet.Limit, match="Hora dos Chefes"):
        pet.act(con, u.id, "trombeta", CHEFES, now=now + 120)
    for k, place in enumerate(pethora.places()[:2]):
        fall(con, pethora.slot_of(h, place), place, h["start"], now + 900 + k, {u.id: (pid, 60.0), other.id: (oid, 40.0)})
    later = h["end"] + pethora.SETTLE + 1
    for p in (pid, oid):
        row = row_of(con, p)
        with con:
            assert pethora.settle(con, row, pet._open(row, later), later)
    assert horn_gear(con, u.id)[0] in ("epico", "lendario") and horn_gear(con, other.id) == []


def test_the_bigger_forms_wait_for_the_next_event_and_for_the_lair_calls(settings):  # noqa: F811
    """As três horas precisam caber antes do próximo chefão da agenda, e ninguém perde o chefão que pagou para chamar no covil."""
    con = db.connect(settings.db_path)
    now, regular = free_time(con)
    [(u, _)] = crowd(con, "praca", ["Ana"], now)
    nxt = (int(now // petdefense.BOSS_EVERY) + 1) * petdefense.BOSS_EVERY + petdefense.BOSS_DELAY
    assert "nas próximas 3 horas" in petsessions.horn_why(con, "praca", nxt - 2 * HOUR, FILHOS)
    assert petsessions.horn_why(con, "praca", nxt - 2 * HOUR) is None  # a do Desafiante ainda cabe
    assert petsessions.horn_why(con, "praca", now, FILHOS) is None and petsessions.horn_why(con, "praca", now, CHEFES) is None
    with con:
        con.execute("INSERT INTO pet_bosses(slot, place, hp, hp_max, starts_at, ends_at, owner, tier, t0, t1) VALUES (-5, 'pico', 9, 9, ?, ?, ?, 1, ?, ?)",
                    (petdefense._iso(now), petdefense._iso(now + petlair.STAY), u.id, now, now + petlair.STAY))
    assert "chefão chamado" in petsessions.horn_why(con, "praca", now + 1, CHEFES)
    assert petsessions.horn_why(con, "praca", now + 1, FILHOS) is None  # a Reunião é só no lugar de quem toca


def test_the_bichinho_token_sees_makes_and_plays_the_forms(settings, monkeypatch):  # noqa: F811
    con = db.connect(settings.db_path)
    now, _ = free_time(con)
    [(u, pid)] = crowd(con, "feira", ["Ana"], now)
    with con:
        con.execute("UPDATE pets SET state = ? WHERE id = ?", (json.dumps(state_of(con, pid) | {"coins": 1_000_000}), pid))
    give(con, u.id, trombeta=2, po=5_000)
    monkeypatch.setattr(pet, "_ts", lambda t=None: now + 5 if t is None else float(t))
    token, _ = auth.new_token(con, u.id, "robô", "bichinho", 30)
    head = {"Authorization": f"Bearer {token}"}
    with TestClient(create_app(settings)) as client:
        ups = client.get("/api/pet/feira", headers=head).json()["horn_ups"]
        assert [(x["key"], x["can"]) for x in ups] == [(FILHOS, True), (CHEFES, False)]
        made = client.post("/api/pet/act", json={"action": "melhorar_trombeta", "arg": FILHOS}, headers=head)
        assert made.status_code == 200 and [(x["key"], x["n"]) for x in made.json()["pet"]["horns"]] == [(FILHOS, 1)]
        with con:
            con.execute("UPDATE pets SET state = json_set(state, '$.place', 'praca'), place = 'praca' WHERE id = ?", (pid,))
        got = client.get("/api/pet", headers=head).json()["pet"]["horns"]
        assert got[0]["why"] is None
        played = client.post("/api/pet/act", json={"action": "trombeta", "arg": FILHOS}, headers=head)
        assert played.status_code == 200 and played.json()["pet"]["horns"] == []
