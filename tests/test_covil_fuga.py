"""A fuga do Covil só paga pelo dano próprio e preserva o prêmio da vitória (sugestão 84)."""

import json
from datetime import datetime

import pytest

from cardline import auth, db, pet, petdefense, petlair
from cardline.config import Settings

START = datetime(2026, 12, 24, 8).timestamp()


@pytest.fixture
def world(tmp_path):
    con = db.connect(Settings(root=tmp_path).db_path)
    user = auth.upsert_user(con, "dono@teste.dev", "Dono Silva")
    pid = pet.hatch(con, user.id, None, "Musgo", now=START - 50)
    with con:
        con.execute("INSERT INTO pet_lairs(user_id, boss, best, won, tries) VALUES (?, 'reigosma', 467, '[]', 0)", (user.id,))
    row = con.execute("SELECT * FROM pets WHERE id = ?", (pid,)).fetchone()
    yield con, row, json.loads(row["state"])
    con.close()


def fight(world, slot, damage, *, tier=468, left=7, start=START, helper=False):
    con, row, _ = world
    owner = auth.upsert_user(con, "outro@teste.dev", "Outra Pessoa").id if helper else row["user_id"]
    end = start + petlair.STAY
    with con:
        con.execute("INSERT INTO pet_bosses(slot, place, hp, hp_max, starts_at, ends_at, owner, tier, t0, t1, done)"
                    " VALUES (?, 'praca', ?, 100, ?, ?, ?, ?, ?, ?, ?)",
                    (slot, left, petdefense._iso(start), petdefense._iso(end), owner, tier, start, end, None if left else start + 100))
        con.execute("INSERT INTO pet_boss_hits(slot, user_id, pet_id, dmg, combos) VALUES (?, ?, ?, ?, 0)",
                    (slot, row["user_id"], row["id"], damage))


def collect(world, now=START + 9000):
    con, row, state = world
    with con:
        petdefense.collect_boss(con, row, state, now)
    return con.execute("SELECT COALESCE(SUM(n), 0) FROM pet_mats WHERE user_id = ? AND key = 'po'", (row["user_id"],)).fetchone()[0]


def test_only_personal_damage_counts_and_the_cap_is_half_the_solo_win():
    assert petlair.escape_po(468, 93, 100) == 91
    assert petlair.escape_po(468, 40, 100) == 39
    assert petlair.escape_po(468, 0, 100) == 0
    for tier in range(1, 500):
        assert petlair.escape_po(tier, 100, 100) <= petlair.prize(tier, petlair.NEW_PART, True)["po"] / 2


@pytest.mark.parametrize("first", [0, 0.001])
def test_zero_does_not_use_the_week_and_a_paid_escape_does(world, first):
    con, row, state = world
    xp = state["xp"]
    fight(world, -1, first)
    assert collect(world, START + 3601) == 0
    fight(world, -2, 40, start=START + 3700)
    assert collect(world) == 39
    fight(world, -3, 93, start=START + 10000)
    assert collect(world, START + 14000) == 39
    assert state["xp"] == xp
    assert petlair._row(con, row["user_id"], "reigosma")["best"] == 467
    assert con.execute("SELECT COUNT(*) FROM pet_chests").fetchone()[0] == 0
    fight(world, -4, 93, start=START + 7 * 86400)
    assert collect(world, START + 8 * 86400) == 39 + 91


@pytest.mark.parametrize("options", [{"tier": 467}, {"helper": True}, {"tier": 0}])
def test_no_consolation_for_repeats_helpers_or_the_queen(world, options):
    fight(world, -1, 93, **options)
    assert collect(world) == 0


@pytest.mark.parametrize("escape", [False, True])
def test_full_victory_even_when_collected_together_with_an_earlier_escape(world, escape):
    if escape:
        fight(world, -1, 93)
    fight(world, -2, 100, left=0, start=START + 3700)
    # O mesmo prêmio da main no grau 468. O consolo vem separado, sem desconto nem segunda cobrança.
    expected = 196 + (91 if escape else 0)
    assert collect(world) == expected
    assert collect(world) == expected
    assert petlair._row(world[0], world[1]["user_id"], "reigosma")["best"] == 468
