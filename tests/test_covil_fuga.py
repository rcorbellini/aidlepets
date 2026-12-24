"""O consolo de fuga do covil (a sugestão #84 da caixa, 24/12/2026): o grau novo que escapa com 7% da vida depois da
hora inteira pagava zero, enquanto o grau anterior caído instantâneo com 0% de participação pagava metade."""

import pytest

from cardline import auth, db, petlair
from cardline.config import Settings


def test_the_escape_consolation_follows_the_life_removed_and_the_share():
    full = petlair.po(468) * petlair.NEW_PART  # o pó da vitória no grau novo, com a participação cheia
    assert petlair.escape_po(468, 0.93, 1.0) == round(full * petlair.ESCAPE_PART * 0.93)
    assert petlair.escape_po(468, 0.93, 1.0) < full  # fugir nunca paga o que vencer paga
    assert petlair.escape_po(468, 0.0, 1.0) == 0  # não tirou vida, não há consolo
    assert petlair.escape_po(468, 0.5, 1.0) > petlair.escape_po(468, 0.5, 0.0) > 0  # a participação conta (`cut`)


@pytest.fixture
def world(tmp_path):
    con = db.connect(Settings(root=tmp_path, admin_email="dono@teste.dev").db_path)
    user = auth.upsert_user(con, "dono@teste.dev", "Dono Silva")
    with con:
        con.execute("INSERT INTO pet_lairs(user_id, boss, best, week, won, day, tries) VALUES (?, 'reigosma', 467, NULL, '[]', NULL, 0)",
                    (user.id,))
    yield con, {"user_id": user.id}
    con.close()


def test_the_consolation_pays_once_per_grade_per_week_and_only_on_a_new_grade(world):
    con, row = world
    ends = "2026-12-24T07:20:00"  # uma quinta; a semana começa na segunda, 21/12
    with con:
        dust = petlair.settle_escape(con, row, "praca", 468, 0.93, 1.0, ends)
    assert dust == petlair.escape_po(468, 0.93, 1.0) > 0
    with con:  # a fuga anterior no mesmo grau, na mesma semana: a rechamada que escapa de novo não paga
        con.execute("INSERT INTO pet_bosses(slot, place, hp, hp_max, starts_at, ends_at, owner, tier)"
                    " VALUES (-1, 'praca', 7, 100, '2026-12-24T06:20:00', ?, ?, 468)", (ends, row["user_id"]))
        assert petlair.settle_escape(con, row, "praca", 468, 0.93, 1.0, "2026-12-24T09:20:00") == 0
        assert petlair.settle_escape(con, row, "praca", 467, 0.93, 1.0, "2026-12-24T09:20:00") == 0  # grau já vencido
