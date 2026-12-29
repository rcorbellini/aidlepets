"""O Olho de águia mudou (29/12/2026: alcança bem mais longe, e cobra nos passos e na vida). A conta com algum bichinho fora do salão que
já tinha o talento ganha um Elixir do esquecimento, uma vez, e o diário de cada um deles conta o que mudou."""
import json
import sqlite3

from cardline import db


def test_each_account_whose_pet_already_had_the_eagle_talent_gets_one_elixir_once(tmp_path):
    path = tmp_path / "antes.db"
    db.connect(path).close()
    eagle, other = {"talents": ["aguia", "aguia", "firme"]}, {"talents": ["firme"]}
    pets = [  # (id, a conta, o estado, o salão, a reserva)
        (1, 1, eagle, None, None), (2, 1, eagle, None, "2026-12-28"),  # dois na mesma conta: um elixir, e o aviso nos dois diários
        (3, 2, other, None, None),  # sem o talento: nada
        (4, 3, eagle, "2026-12-01", None),  # só no salão: nada
        (5, 4, eagle, None, None),  # já tinha dois elixires guardados: fica com três
    ]
    with sqlite3.connect(path) as raw:
        raw.executemany("INSERT INTO users(id, email, name, created_at) VALUES (?, ?, 'X', '2026-12-01')", [(u, f"{u}@teste.dev") for u in (1, 2, 3, 4)])
        raw.executemany("INSERT INTO pets(id, user_id, name, element, seed, born_at, state, updated_at, retired_at, stash)"
                        " VALUES (?, ?, 'P', 'mare', 1, '2026-12-01', ?, '2026-12-01', ?, ?)", [(i, u, json.dumps(s), r, st) for i, u, s, r, st in pets])
        raw.execute("INSERT INTO pet_mats VALUES (4, 'esquecimento', 2)")
        raw.execute("PRAGMA user_version = 105")
    with db.connect(path) as con:
        assert dict(con.execute("SELECT user_id, n FROM pet_mats WHERE key = 'esquecimento'").fetchall()) == {1: 1, 4: 3}
        told = con.execute("SELECT pet_id, user_id, kind, text FROM pet_events ORDER BY pet_id").fetchall()
        assert [(r[0], r[1], r[2]) for r in told] == [(1, 1, "talent"), (2, 1, "talent"), (5, 4, "talent")]
        assert all("Olho de águia" in r[3] and "Elixir do esquecimento" in r[3] for r in told)
        db.MIGRATIONS[106](con)  # de novo: o diário já tem o aviso, então nada
        assert dict(con.execute("SELECT user_id, n FROM pet_mats WHERE key = 'esquecimento'").fetchall()) == {1: 1, 4: 3}
