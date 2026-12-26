
from cardline import db


def test_schema_33_adds_the_crop_of_each_copy(tmp_path):
    import sqlite3
    path = tmp_path / "antigo.db"
    old = sqlite3.connect(path)
    old.execute("CREATE TABLE collection (id INTEGER PRIMARY KEY AUTOINCREMENT, card_id TEXT NOT NULL, foil INTEGER NOT NULL DEFAULT 0,"
                " run_id INTEGER, added_at TEXT NOT NULL, user_id INTEGER, scan_uid TEXT)")
    old.execute("PRAGMA user_version = 32")
    old.commit()
    old.close()
    con = db.connect(path)
    assert "crop" in {r[1] for r in con.execute("PRAGMA table_info(collection)")}


def test_open_boss_keeps_its_damage_scale_after_migration(tmp_path):
    import sqlite3
    path = tmp_path / "antigo.db"
    with sqlite3.connect(path) as old:
        old.execute("CREATE TABLE pet_bosses (slot INTEGER PRIMARY KEY, hp REAL, hp_max REAL)")
        old.execute("INSERT INTO pet_bosses VALUES (3, 2e80, 3e80)")
        old.execute("PRAGMA user_version = 66")
    con = db.connect(path)
    assert tuple(con.execute("SELECT hp, hp_max, sync_v FROM pet_bosses").fetchone()) == (2e80, 3e80, 0)
    con.close()


def test_pet_metrics_migrate_from_schema_67(tmp_path):
    path = tmp_path / "pet-metrics.db"
    con = db.connect(path)
    con.executescript("DROP TABLE pet_stats; DROP TABLE pet_fights; PRAGMA user_version = 67;")
    con.close()


def test_talent_tree_returns_the_level_points_once_for_active_and_stashed_pets(tmp_path):
    import json
    import sqlite3

    from cardline import pettalents

    path = tmp_path / "talentos-antigos.db"
    with sqlite3.connect(path) as old:
        old.execute("CREATE TABLE pets (id INTEGER PRIMARY KEY, user_id INTEGER, state TEXT, retired_at TEXT, stash TEXT)")
        old.execute("PRAGMA user_version = 69")
        state = {"level": 180, "talents": ["firme", "espinhos"], "offers": [{"level": 180}], "paths": {"10": "furia"},
                 "respec": {"count": 2}, "stats": {"forca": 210}}
        old.executemany("INSERT INTO pets VALUES (?, 1, ?, ?, ?)", [(1, json.dumps(state), None, None),
                        (2, json.dumps(state), None, "reserva"), (3, json.dumps(state), "salão", None)])
    con = db.connect(path)
    rows = [json.loads(row[0]) for row in con.execute("SELECT state FROM pets ORDER BY id")]
    for migrated in rows[:2]:
        assert migrated["talent_tree"]["migrated"] and "free_reset" not in migrated["talent_tree"]
        assert migrated["talents"] == [] and "offers" not in migrated
        assert migrated["talents_before_tree"] == state["talents"]
        assert migrated["paths"] == state["paths"] and migrated["respec"] == state["respec"] and migrated["stats"] == state["stats"]
        assert pettalents.available(migrated, migrated["level"]) == 36
    assert rows[2] == state
    rows[0]["talents"] = ["firme"]
    with con:
        con.execute("UPDATE pets SET state = ? WHERE id = 1", (json.dumps(rows[0]),))
        db.MIGRATIONS[70](con)
    assert json.loads(con.execute("SELECT state FROM pets WHERE id = 1").fetchone()[0]) == rows[0]
    con.close()

    con = db.connect(path)
    tables = {row[0] for row in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    assert {"pet_flow", "pet_stats", "pet_fights"} <= tables
    assert con.execute("PRAGMA user_version").fetchone()[0] == db.SCHEMA_VERSION
    con.close()


def test_personal_talent_paths_migrate_the_shared_attributes_once(tmp_path, sem_v2):
    import json
    import sqlite3

    from cardline import pettalents

    path = tmp_path / "atributos-compartilhados.db"
    legacy = {"level": 50, "talents": ["firme"] * 5 + ["letal"] * 3, "paths": {"10": "furia"}, "respec": {"count": 2},
              "talent_tree": {"version": 1, "free_reset": False, "migrated": True, "gates": {"golpe": {"1": "forca", "2": "destreza"}},
                              "variants": {"firme": "corte"}, "heritage": []}}
    with sqlite3.connect(path) as old:
        old.execute("CREATE TABLE pets (id INTEGER PRIMARY KEY, user_id INTEGER, state TEXT, retired_at TEXT, stash TEXT)")
        old.execute("PRAGMA user_version = 70")
        old.executemany("INSERT INTO pets VALUES (?, 1, ?, ?, ?)", [(1, json.dumps(legacy), None, None), (2, json.dumps(legacy), "salão", None)])
    with db.connect(path) as con:
        migrated, archived = [json.loads(raw) for raw, in con.execute("SELECT state FROM pets ORDER BY id")]
        tree = migrated["talent_tree"]
        assert archived == legacy and con.execute("PRAGMA user_version").fetchone()[0] == db.SCHEMA_VERSION
        assert tree["version"] == pettalents.TREE_VERSION and "free_reset" not in tree
        assert tree["gates"] == {"firme": {"1": "forca", "2": "destreza"}, "letal": {"1": "forca"}}
        assert tree["variants"] == {"firme": "corte"}
        assert migrated["talents"] == legacy["talents"] and migrated["paths"] == legacy["paths"] and migrated["respec"] == legacy["respec"]
        assert pettalents.available(migrated, 50) == 0 and pettalents.next_level(50, pettalents.spent(migrated)) == 60
        db.MIGRATIONS[71](con)
        assert json.loads(con.execute("SELECT state FROM pets WHERE id = 1").fetchone()[0]) == migrated


def test_choices_migrate_by_completions_and_paid_masteries_return_the_point(tmp_path):
    import json
    import sqlite3

    from cardline import pettalents

    path = tmp_path / "maestrias.db"
    old_tree = {"version": 2, "migrated": True, "free_reset": True, "variants": {},
                "gates": {"casca": {str(n): "defesa" for n in range(1, 5)}}, "heritage": [], "masteries": ["casca"]}
    state = {"level": 50, "talents": ["casca"] * 5, "paths": {"10": "guarda", "20": "estouro"}, "path_due": [30],
             "talent_tree": old_tree}
    with sqlite3.connect(path) as con:
        con.execute("CREATE TABLE pets (id INTEGER PRIMARY KEY, user_id INTEGER, state TEXT, retired_at TEXT, stash TEXT)")
        con.execute("PRAGMA user_version = 71")
        con.executemany("INSERT INTO pets VALUES (?, 1, ?, ?, ?)", [(1, json.dumps(state), None, "reserva"),
                                                                    (2, json.dumps(state), "salão", None)])
    with db.connect(path) as con:
        migrated, archived = [json.loads(raw) for raw, in con.execute("SELECT state FROM pets ORDER BY id")]
        assert archived == state and con.execute("PRAGMA user_version").fetchone()[0] == db.SCHEMA_VERSION
        assert migrated["paths"] == state["paths"] and migrated["talents"] == state["talents"]
        assert "free_reset" not in migrated["talent_tree"] and migrated["talent_tree"]["gates"] == old_tree["gates"]
        assert "path_due" not in migrated and "masteries" not in migrated["talent_tree"]
        assert pettalents.spent(migrated) == 9 and pettalents.available(migrated, 50) == 1
        assert pettalents.active_paths(migrated) == ["guarda"]
        db.MIGRATIONS[72](con)
        assert json.loads(con.execute("SELECT state FROM pets WHERE id = 1").fetchone()[0]) == migrated


def test_defense_milestones_migrate_from_schema_68(tmp_path):
    import sqlite3
    path = tmp_path / "defesa.db"
    with sqlite3.connect(path) as old:
        old.execute("CREATE TABLE pet_defense (user_id INTEGER, place TEXT, level INTEGER, best INTEGER,"
                    " since REAL, state TEXT, updated_at TEXT, season INTEGER, PRIMARY KEY (user_id, place))")
        old.execute("INSERT INTO pet_defense VALUES (1, 'pico', 2267, 2266, NULL, '{}', '', 0)")
        old.execute("PRAGMA user_version = 68")

    with db.connect(path) as con:
        assert tuple(con.execute("SELECT level, best, milestones FROM pet_defense").fetchone()) == (2267, 2266, "[]")
        assert con.execute("PRAGMA user_version").fetchone()[0] == db.SCHEMA_VERSION


def test_the_reunion_table_is_born_when_migrating_from_schema_72(tmp_path):
    """A Reunião dos Filhos (esquema 73) guarda o foco, o aviso e o prêmio dos três de cada conta: o banco de antes ganha a
    tabela vazia, e o que já estava fica."""
    import sqlite3
    path = tmp_path / "reuniao.db"
    with sqlite3.connect(path) as old:
        old.execute("CREATE TABLE pet_bosses (slot INTEGER PRIMARY KEY, place TEXT NOT NULL, hp REAL NOT NULL, hp_max REAL NOT NULL,"
                    " starts_at TEXT NOT NULL, ends_at TEXT NOT NULL, done REAL)")
        old.execute("INSERT INTO pet_bosses VALUES (9, 'vulcao', 10, 195.8, '', '', NULL)")
        old.execute("PRAGMA user_version = 72")
    with db.connect(path) as con:
        cols = {r[1] for r in con.execute("PRAGMA table_info(pet_reunion)")}
        assert {"rslot", "user_id", "focus", "warned", "paid"} <= cols
        assert con.execute("SELECT COUNT(*) FROM pet_reunion").fetchone()[0] == 0
        assert con.execute("SELECT hp FROM pet_bosses WHERE slot = 9").fetchone()[0] == 10
        assert con.execute("PRAGMA user_version").fetchone()[0] == db.SCHEMA_VERSION >= 73


def test_the_reunion_combat_migration_keeps_earlier_results(tmp_path):
    import sqlite3
    path = tmp_path / "reuniao.db"
    with sqlite3.connect(path) as old:
        old.execute("CREATE TABLE pet_reunion (rslot INTEGER, user_id INTEGER, paid INTEGER, seen TEXT,"
                    " PRIMARY KEY (rslot, user_id))")
        old.execute("INSERT INTO pet_reunion VALUES (500000, 1, 1, '[[1, 2]]')")
        old.execute("PRAGMA user_version = 84")
    with db.connect(path) as con:
        assert tuple(con.execute("SELECT paid, seen, combat FROM pet_reunion").fetchone()) == (1, "[[1, 2]]", None)
        db.MIGRATIONS[85](con)  # pode rodar outra vez
        assert con.execute("PRAGMA user_version").fetchone()[0] == db.SCHEMA_VERSION >= 85


def test_panel_reunion_queen_migration_keeps_old_sessions(tmp_path):
    import sqlite3
    path = tmp_path / "sessoes.db"
    with sqlite3.connect(path) as old:
        old.execute("CREATE TABLE pet_sessions (id INTEGER PRIMARY KEY, kind TEXT)")
        old.execute("INSERT INTO pet_sessions VALUES (1, 'reuniao')")
        old.execute("PRAGMA user_version = 91")
    with db.connect(path) as con:
        assert con.execute("SELECT queen FROM pet_sessions WHERE id = 1").fetchone()[0] == 1
        db.MIGRATIONS[92](con)
        assert con.execute("SELECT queen FROM pet_sessions WHERE id = 1").fetchone()[0] == 1


def test_current_schema_opens_while_another_connection_writes(tmp_path):
    import sqlite3
    from cardline import db

    path = tmp_path / "banco.db"
    writer = db.connect(path)
    try:
        writer.execute("BEGIN IMMEDIATE")
        reader = sqlite3.connect(path, timeout=0)
        try:
            db._prepare(reader)
            assert reader.execute("SELECT flow_src()").fetchone() is not None
            assert reader.execute("SELECT COUNT(*) FROM sqlite_temp_schema WHERE type='trigger'").fetchone()[0]
        finally:
            reader.close()
    finally:
        writer.close()


def test_sqlite_health_is_read_only(tmp_path, capsys):
    import json
    import sqlite3
    from cardline import db, dbhealth

    path = tmp_path / "banco.db"
    dbhealth.snapshot(path)
    assert not path.exists()
    db.connect(path).close()
    dbhealth.snapshot(path)
    dbhealth.failure("agenda", sqlite3.OperationalError("dados privados"))
    out = capsys.readouterr().err
    assert "dados privados" not in out
    health, failure = map(json.loads, out.splitlines()[-2:])
    assert health["opens"] >= 1 and health["db_bytes"] == path.stat().st_size
    assert failure["stage"] == "agenda"


def test_busy_identifies_writer_without_sql_or_parameters(tmp_path, capsys):
    import json
    import sqlite3
    import pytest
    from cardline import dbhealth

    path = tmp_path / "concorrencia.db"
    a, b = db.connect(path), db.connect(path)
    b.execute("PRAGMA busy_timeout=0")

    def hold():
        a.execute("INSERT INTO users(email, name, created_at) VALUES (?, ?, ?)", ("privado@teste.dev", "Sigilo", "hoje"))

    hold()
    with pytest.raises(sqlite3.OperationalError):
        b.execute("BEGIN IMMEDIATE")
    a.rollback()
    with b:
        b.execute("BEGIN IMMEDIATE")
    dbhealth.snapshot(path)
    out = capsys.readouterr().err
    assert "privado" not in out and "Sigilo" not in out and "INSERT" not in out
    events = [json.loads(line) for line in out.splitlines()]
    wait = next(e for e in events if e["event"] == "sqlite_wait")
    assert ".hold:" in wait["writer"] and "test_busy_identifies_writer" in wait["site"]
    assert events[-1]["writer"] is None and events[-1]["busy"] >= 1
    a.close()
    b.close()


def test_schema_100_preserves_linked_cards_and_indexes_expiration(tmp_path):
    import sqlite3

    path = tmp_path / "legado.db"
    with sqlite3.connect(path) as old:
        old.executescript("""
            PRAGMA user_version = 99;
            CREATE TABLE price_history(card_id TEXT, day TEXT, usd REAL);
            INSERT INTO price_history VALUES ('solta','2026-12-21',5);
            CREATE TABLE cards(id TEXT PRIMARY KEY, set_code TEXT, number TEXT);
            INSERT INTO cards(id) VALUES ('solta'),('ficha'),('sorteio'),('colecao'),('lista'),('usada');
            CREATE TABLE pets(id INTEGER PRIMARY KEY, user_id INTEGER, state TEXT, retired_at TEXT, stash TEXT);
            INSERT INTO pets VALUES(1,1,'{"cards":[{"id":"ficha"}]}','ontem',NULL);
            CREATE TABLE pet_pulls(run_id INTEGER PRIMARY KEY, user_id INTEGER, cards TEXT);
            INSERT INTO pet_pulls VALUES(1,1,'["sorteio"]');
            CREATE TABLE collection(id INTEGER PRIMARY KEY, card_id TEXT REFERENCES cards(id), user_id INTEGER, run_id INTEGER);
            INSERT INTO collection VALUES(1,'colecao',1,1);
            CREATE TABLE list_cards(list_id INTEGER, card_id TEXT);
            INSERT INTO list_cards VALUES(1,'lista');
            CREATE TABLE pet_cards(user_id INTEGER, card_id TEXT);
            INSERT INTO pet_cards VALUES(1,'usada');
        """)
    con = db.connect(path)
    with con:
        db.MIGRATIONS[100](con)
    assert {r[0] for r in con.execute("SELECT id FROM cards")} == {"ficha", "sorteio", "colecao", "lista", "usada"}
    assert not con.execute("PRAGMA foreign_key_check").fetchall()
    assert con.execute("PRAGMA user_version").fetchone()[0] >= 100
    for current in (con, db.connect(tmp_path / "novo.db")):
        assert not current.execute("SELECT 1 FROM sqlite_schema WHERE name='price_history'").fetchone()
        for table, col, index in [("pet_live", "t0", "pet_live_t0"), ("pet_rounds", "at", "pet_rounds_at")]:
            plan = current.execute(f"EXPLAIN QUERY PLAN DELETE FROM {table} WHERE {col} < ?", (0,)).fetchone()[3]
            assert index in plan
        current.close()


def test_monitor_leaves_sqlite_finalizer_intact(tmp_path):
    import gc
    import sqlite3
    from pathlib import Path
    from cardline import dbhealth

    assert "__del__" not in dbhealth.Connection.__dict__
    path = tmp_path / "coleta.db"
    for _ in range(30):
        con = db.connect(path)
        con.execute("BEGIN IMMEDIATE")
        del con
        gc.collect()
    with sqlite3.connect(path, timeout=0) as other:
        other.execute("BEGIN IMMEDIATE")
    other.close()
    assert dbhealth._writer(str(path)) is None
    fds = Path("/proc/self/fd")
    if fds.is_dir():
        assert not any(link.resolve() == path for link in fds.iterdir())
