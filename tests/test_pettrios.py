"""O Torneio dos Trios (`pettrios`): o calendário, a inscrição, as rodadas, a tabela, os robôs, o prêmio e a API."""
import json
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from cardline import auth, db, pet, petagenda, petchest, petgear, petleague, petnoite, petrobo, petsessions, petskills, pettrios
from cardline.config import Settings
from cardline.server import create_app

pytestmark = pytest.mark.contas
NAMES = ("Ana", "Bia", "Caio")


def ts(text: str) -> float:
    return datetime.fromisoformat(f"{text}-03:00").timestamp()


START = ts("2026-12-31T13:00")
OPEN, CLOSE = ts("2026-12-29T11:00"), ts("2026-12-31T11:00")


@pytest.fixture
def world(tmp_path):
    settings = Settings(root=tmp_path, admin_email="dono@teste.dev")
    con = db.connect(settings.db_path)
    petsessions.clear()
    yield settings, con
    petsessions.clear()


def state(con, pid: int) -> dict:
    return json.loads(con.execute("SELECT state FROM pets WHERE id = ?", (pid,)).fetchone()[0])


def account(con, name: str, level: int = 40, extra: int = 0) -> tuple:
    """Uma conta com o ativo no nível `level` e `extra` moradores no rancho, dez níveis abaixo um do outro."""
    u = auth.upsert_user(con, f"{name.lower()}@teste.dev", name)
    ids = []
    for k in range(extra + 1):
        pid = pet.hatch(con, u.id, None, f"{name}{k}", now=OPEN - 5) if not k else None
        if k:
            src = con.execute("SELECT * FROM pets WHERE id = ?", (ids[0],)).fetchone()
            pid = con.execute("INSERT INTO pets(user_id, name, element, seed, state, place, born_at, updated_at, stash) SELECT user_id, ?, element, seed + ?,"
                              " state, place, born_at, updated_at, 1 FROM pets WHERE id = ?", (f"{name}{k}", k, src["id"])).lastrowid
        n = level - 10 * k
        st = state(con, pid) | {"food": 90.0, "energy": 100.0, "joy": 90.0, "health": 100.0, "xp": pet.xp_for(n), "stats": {s: 15 + 2 * n for s in pet.STATS}}
        if k:
            st["job"] = {"at": OPEN, "acc": 0.0, "xp": 0.0}
        with con:
            con.execute("UPDATE pets SET state = ? WHERE id = ?", (json.dumps(st), pid))
        ids.append(pid)
    return u, ids


def test_the_trios_come_every_thursday_from_new_years_eve(world):
    _, con = world
    assert pettrios.start_of(ts("2026-12-24T12:00")) == START
    assert pettrios.start_of(ts("2026-12-31T23:59")) == START
    assert pettrios.start_of(ts("2027-01-01T00:00")) == START + pettrios.WEEK
    assert START + pettrios.WEEK == ts("2027-01-07T13:00")
    assert [pettrios._clock(pettrios.round_at(START, n)) for n in range(1, 6)] == ["13h", "15h", "17h", "19h", "21h"]
    ahead = petagenda.view(con, ts("2026-12-26T12:00"))["next"]
    assert [(x["starts_at"], x["place"]) for x in ahead if x["kind"] == "trios"] == [(pettrios._iso(START), "arena")]
    assert [x["kind_label"] for x in petagenda.view(con, START + 60)["now"] if x["kind"] == "trios"] == ["Torneio dos Trios"]


def test_the_team_takes_own_pets_and_robots_until_the_enrollment_closes(world):
    _, con = world
    u, ids = account(con, "Ana", extra=1)
    other, theirs = account(con, "Bia")
    with pytest.raises(ValueError, match="abre na terça, 29/12, às 11h"):
        pettrios.enroll(con, u.id, [ids[0], None, None], OPEN - 60)
    pettrios.advance(con, OPEN + 1)
    for slots, why in (([ids[0], ids[0], None], "uma vez só"), ([ids[0], "tanque", "tanque"], "uma vez só"), (["golpe", "tanque", "arcano"], "bichinho seu"),
                       ([ids[0], "ninja", None], "não existe"), ([ids[0]], "3 vagas")):
        with pytest.raises(ValueError, match=why):
            pettrios.enroll(con, u.id, slots, OPEN + 5)
    with pytest.raises(LookupError, match="morador"):  # o de outra conta não entra
        pettrios.enroll(con, u.id, [theirs[0], None, None], OPEN + 5)
    con.execute("UPDATE pets SET state = json_remove(state, '$.job') WHERE id = ?", (ids[1],))  # foi para a reserva
    with pytest.raises(LookupError, match="reserva"):
        pettrios.enroll(con, u.id, [ids[0], ids[1], None], OPEN + 5)
    pettrios.enroll(con, u.id, [ids[0], "tanque", None], OPEN + 5)
    text = pettrios.enroll(con, u.id, ["golpe", ids[0], "suporte"], OPEN + 9)  # trocar é inscrever de novo
    assert "Tampinha Golpe" in text and pettrios.view(con, u.id, OPEN + 10)["team"] == ["golpe", ids[0], "suporte"]
    pettrios.enroll(con, u.id, [], OPEN + 11)
    assert pettrios.view(con, u.id, OPEN + 12)["team"] is None
    with pytest.raises(ValueError, match="fecha na quinta"):
        pettrios.enroll(con, u.id, [ids[0], None, None], CLOSE + 1)


def test_the_warning_goes_once_to_who_is_not_enrolled(world):
    _, con = world
    (a, mine), (b, _) = account(con, "Ana"), account(con, "Bia")
    pettrios.advance(con, OPEN + 1)
    pettrios.enroll(con, a.id, [mine[0], "tanque", "golpe"], OPEN + 5)
    assert pettrios.advance(con, CLOSE - 1800) == 1 and pettrios.advance(con, CLOSE - 1700) == 0
    told = [r["user_id"] for r in con.execute("SELECT user_id FROM notifications WHERE text LIKE 'A inscrição do Torneio%'")]
    assert told == [b.id]


def test_neighbours_meet_without_repeating_and_the_first_two_decide_the_title():
    def table(*rivals, points=None):
        return [{"user": i + 1, "rivals": list(r), "points": 0} for i, r in enumerate(rivals)]
    assert pettrios.pair(table((), (), (), ())) == [(1, 2), (3, 4)]
    assert pettrios.pair(table((2,), (1,), (4,), (3,))) == [(1, 3), (2, 4)]  # quem acabou de se enfrentar não repete
    assert pettrios.pair(table((3,), (4,), (1,), (2,))) == [(1, 2), (3, 4)]
    assert pettrios.pair(table((2,), (1,), (4,), (3,)), final=True) == [(1, 2), (3, 4)]  # menos na final, e com duas contas
    assert pettrios.pair(table((2,), (1,))) == [(1, 2)]
    assert pettrios.pair(table((), (), ())) == [(1, 2), (3, 0)]  # ímpar: o último enfrenta os robôs
    assert pettrios.pair(table((2,), (1,), (0,))) == [(1, 3), (2, 0)]  # e na próxima vai quem ainda não foi
    assert pettrios.pair(table(())) == [(1, 0)] and pettrios.pair([]) == []


def test_a_whole_thursday_counts_points_teaches_and_pays_without_taking_anything(world):
    """Três contas, uma delas com um bichinho e dois robôs: cinco rodadas, a tabela, a final, a reprise, o que não muda no bichinho e o
    baú, uma vez só."""
    _, con = world
    people = {n: account(con, n, level, extra) for n, level, extra in (("Ana", 60, 2), ("Bia", 58, 2), ("Caio", 30, 0))}
    pettrios.advance(con, OPEN + 1)
    for n, (u, ids) in people.items():
        pettrios.enroll(con, u.id, ids if len(ids) == 3 else [ids[0], "tanque", "golpe"], OPEN + 60)
    assert pettrios.advance(con, CLOSE + 1) == 3  # cada um sabe quem enfrenta
    ana, ids = people["Ana"]
    seen = pettrios.view(con, ana.id, CLOSE + 60)
    match = seen["matches"][0]
    assert seen["phase"] == "rodadas" and len(match["foes"]) == 3 and match["order"] is None and "slot" not in match["foes"][0]
    with pytest.raises(ValueError, match="três vagas"):
        pettrios.set_order(con, ana.id, [0, 0, 1], CLOSE + 60)
    pettrios.set_order(con, ana.id, [2, 0, 1], CLOSE + 60)
    before = {pid: state(con, pid) for _, all_ in people.values() for pid in all_}
    with con:  # soltar um bichinho depois da foto não muda a luta
        con.execute("UPDATE pets SET retired_at = ? WHERE id = ?", (pet._iso(CLOSE + 90), ids[2]))
    pettrios.advance(con, START + 1)
    pettrios.advance(con, START + 2)  # de novo: a rodada só vale uma vez
    first = pettrios.view(con, ana.id, START + 60)["matches"]
    assert len(first) == 2 and [d["mine"]["slot"] for d in first[0]["duels"]] == [2, 0, 1] and "foes" in first[1]
    with pytest.raises(ValueError, match="já começou"):  # a rodada das 15h deu a hora e o servidor ainda não lutou
        pettrios.set_order(con, ana.id, [0, 1, 2], START + 2 * 3600 + 1)
    pettrios.advance(con, START + pettrios.STAY + 1)  # o servidor ficou parado: as que faltavam saem em ordem
    ed = pettrios.edition(con, START)
    assert ed["round"] == 5 and ed["finished"]
    table = pettrios.standing(con, START)
    assert all(t["played"] == 5 for t in table)
    rows = [json.loads(m["duels"]) for m in con.execute("SELECT duels FROM pet_trio_matches")]
    assert len(rows) == 10 and all(len(d) == 3 for d in rows)
    # os pontos: um por duelo do bichinho, mais um pelo confronto; o duelo do robô não dá ponto
    for t in table:
        got = 0
        for m in con.execute("SELECT * FROM pet_trio_matches WHERE ? IN (a_user, b_user)", (t["user"],)):
            side = int(m["b_user"] == t["user"])
            got += (m["winner"] == side) + sum(d["winner"] == side and not d["robot"][side] for d in json.loads(m["duels"]))
        assert t["points"] == got
    assert Counter(m["b_user"] == 0 for m in con.execute("SELECT b_user FROM pet_trio_matches")) == {False: 5, True: 5}
    final = con.execute("SELECT * FROM pet_trio_matches WHERE round = 5 AND idx = 0").fetchone()
    assert final["b_user"] and pettrios.champion(con, START) == (final["b_user"] if final["winner"] else final["a_user"])  # o título é de quem vence a final
    # a derrota não tira nada: nem alegria, nem saúde, nem o desafio do dia, nem Marca; a liga e o placar da Arena não contam
    for _, all_ in people.values():
        for pid in all_[:1]:
            st = state(con, pid)
            assert st["wins"] == before[pid]["wins"] and st["losses"] == before[pid]["losses"] and st["coins"] == before[pid]["coins"]
            assert (st.get("moments") or {}).get("open") is None or st["moments"]["open"]["kind"] in ("grande_vitoria", "salvou")
    assert pet.arena_tally(con, START - 1, START + pettrios.STAY + 60) == {}
    assert petleague.points(con, START - 1, START + pettrios.STAY + 60) == {}
    # a reprise de cada duelo, com o robô no desenho dele e o lado de quem olha
    caio = people["Caio"][0]
    duel = next(d for m in pettrios.view(con, caio.id, START + pettrios.STAY + 60)["matches"] for d in m["duels"] if d["battle"] and d["mine"]["robot"])
    fight = pet.battle_json(con, duel["battle"], caio)
    me = fight["fighters"][fight["mine"]]
    assert me["owner"]["id"] == caio.id and me["robot"] == duel["mine"]["robot"] and me["sprite"]["body"] == "robo" and "seed" not in me
    house = next(d for m in pettrios.view(con, caio.id, START + pettrios.STAY + 60)["matches"] if m["robots"] for d in m["duels"] if d["battle"])
    assert any(f["owner"] is None for f in pet.battle_json(con, house["battle"], caio)["fighters"])
    # o baú: a parte dos pontos, uma vez só, e o título do campeão
    end = START + pettrios.STAY + 600
    top = table[0]["points"]
    for u, _ in people.values():
        for _ in range(2):
            pet.view(con, u.id, u, now=end)
        chests = [d for r in con.execute("SELECT data FROM pet_chests WHERE user_id = ?", (u.id,)) if "trios" in (d := json.loads(r["data"]))]
        mine = next(t for t in table if t["user"] == u.id)
        assert len(chests) == 1 and chests[0]["trios"]["rank"] == table.index(mine) + 1
        want = petnoite.prize(mine["points"] / top, 1)
        assert chests[0]["coins"] == want["coins"] >= 1000 and chests[0]["mats"]["pedra"] == 1
        assert pettrios.titles(con, u.id) == (u.id == pettrios.champion(con, START))
    before_open = pettrios.view(con, ana.id, end)
    assert before_open["chest"] == "fechado" and petchest.open_place(con, ana.id, "arena", end + 60) and pettrios.view(con, ana.id, end + 90)["chest"] == "aberto"
    late = pettrios.brief(con, ana.id, ts("2027-01-02T12:00"))
    assert late["phase"] == "fechado" and late["last"]["day"] == "31/12" and late["last"]["of"] == 3


def test_after_the_final_everyone_sees_the_podium_the_prizes_and_every_match(world):
    """O pós-evento (o dono, 25/12/2026: todo evento tem preparação e pós): o pódio pela final, o prêmio de cada conta, todos os
    confrontos com a reprise, também para quem não lutou, e os destaques. A conta privada aparece sem nome, sem bichinho e sem reprise."""
    _, con = world
    people = [account(con, n, level, 2) for n, level in (("Ana", 60), ("Bia", 55), ("Caio", 50), ("Duda", 45))]
    out, _ = account(con, "Elis")
    pettrios.advance(con, OPEN + 1)
    for u, ids in people:
        pettrios.enroll(con, u.id, ids, OPEN + 60)
    pettrios.advance(con, START + 1)
    during = pettrios.view(con, out.id, START + 60)
    assert "games" not in during and "podium" not in during and all("prize" not in t for t in during["table"])  # durante, ninguém vê o time dos outros antes da hora
    early = json.loads(con.execute("SELECT duels FROM pet_trio_matches WHERE round = 1").fetchone()[0])[0]["battle"]
    with pytest.raises(LookupError):
        pet.battle_json(con, early, out)
    end = START + pettrios.STAY + 60
    pettrios.advance(con, end)
    seen, table = pettrios.view(con, out.id, end), pettrios.standing(con, START)
    champ = pettrios.champion(con, START)
    final = next(g for g in seen["games"] if g["final"])
    ends = [s["owner"]["id"] for s in final["sides"]]
    assert [p["owner"]["id"] for p in seen["podium"]] == [champ, *(u for u in ends if u != champ), next(t["user"] for t in table if t["user"] not in ends)]
    assert all(len(p["team"]) == 3 for p in seen["podium"]) and len(seen["games"]) == 10 and "matches" not in seen and "chest" not in seen
    assert [t["prize"] for t in seen["table"]] == [petnoite.prize(t["points"] / table[0]["points"], 1) for t in table]
    assert pet.battle_json(con, final["duels"][0]["battle"], out)["trios"] and pet.battle_json(con, early, out)
    duels = [d for r in con.execute("SELECT duels FROM pet_trio_matches") for d in json.loads(r["duels"])]
    tops = {h["key"]: h for h in seen["highlights"]}
    assert set(tops) == {"vitorias", "dano", "rapido"} and tops["rapido"]["value"] == min(d["s"] for d in duels if d["winner"] is not None)
    assert tops["vitorias"]["value"] == max(Counter(d["ab"[d["winner"]]]["pet"] for d in duels if d["winner"] is not None).values())
    with con:  # o recorde da defesa que sobe depois não muda o que já foi mostrado
        con.execute("INSERT INTO pet_defense(user_id, place, best, updated_at) VALUES (?, 'bosque', 900, '2027-01-01')", (champ,))
        con.execute("UPDATE users SET public = 0 WHERE id = ?", (champ,))
    hidden = pettrios.view(con, out.id, end)
    row = next(t for t in hidden["table"] if t["champion"])
    assert hidden["podium"][0]["owner"] is None and hidden["podium"][0]["team"] == [] and row["owner"] is None and row["prize"] is None
    closed = next(g for g in hidden["games"] if g["final"])
    k = ends.index(champ)
    assert closed["sides"][k]["owner"] is None and all(d["names"][k] == "" and d["names"][1 - k] and d["battle"] is None for d in closed["duels"])
    assert all(h["name"] is None and h["owner"] is None for h in hidden["highlights"] if tops[h["key"]]["owner"]["id"] == champ)
    with pytest.raises(LookupError):
        pet.battle_json(con, final["duels"][0]["battle"], out)
    u = auth.get_user(con, champ)
    pet.view(con, champ, u, now=end)
    chest = next(d for r in con.execute("SELECT data FROM pet_chests WHERE user_id = ?", (champ,)) if "trios" in (d := json.loads(r["data"])))
    want = next(t["prize"] for t in seen["table"] if t["champion"])
    assert (chest["coins"], chest["mats"]["po"]) == (want["coins"], want["po"])


def test_a_lone_account_plays_the_robots_and_nobody_is_champion(world):
    _, con = world
    u, ids = account(con, "Ana")
    pettrios.advance(con, OPEN + 1)
    pettrios.enroll(con, u.id, [ids[0], None, None], OPEN + 5)
    pettrios.advance(con, START + pettrios.STAY + 1)
    seen = pettrios.view(con, u.id, START + pettrios.STAY + 2)
    assert [m["robots"] for m in seen["matches"]] == [True] * 5 and pettrios.champion(con, START) is None
    duels = [d for m in seen["matches"] for d in m["duels"]]
    assert seen["podium"] == [] and len(seen["games"]) == 5 and all(g["sides"][1]["robots"] for g in seen["games"])
    assert sum(d["mine"] is None for d in duels) == 10 and all(d["won"] is False and d["battle"] is None for d in duels if d["mine"] is None)
    st = json.loads(con.execute("SELECT state FROM pets WHERE id = ?", (ids[0],)).fetchone()[0])
    pet.view(con, u.id, u, now=START + pettrios.STAY + 60)
    assert state(con, ids[0])["coins"] >= st["coins"] + 1000
    end = START + pettrios.STAY + 60
    item = next(x for x in petagenda.past_items(con, end, u)["items"] if x["kind"] == "trios")
    reward = item["reward"]
    assert reward["row"] and not reward["opened"]
    petchest.open_place(con, u.id, "arena", end, reward["chest"])
    again = next(x for x in petagenda.past_items(con, end, u)["items"] if x["kind"] == "trios")
    assert again["reward"] == reward | {"opened": True}


def test_a_week_with_no_team_ends_quietly(world):
    _, con = world
    account(con, "Ana")
    pettrios.advance(con, OPEN + 1)
    pettrios.advance(con, CLOSE + 1)
    assert pettrios.edition(con, START)["finished"] and pettrios.brief(con, 1, CLOSE + 5)["last"] is None


def test_the_robots_are_the_median_of_the_week_and_follow_the_balance_builds(world):
    _, con = world
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import arena_balance
    for build in pettrios.BOTS:  # o robô é o da régua: mexeu na árvore ou na régua, os dois andam juntos
        for level in (20, 67, 200):
            want = petskills.tree_kit(build, level, "neutro")
            got = pettrios._bot_kit(build, level)
            assert Counter(got["talents"]) == Counter(want["talents"]) and got["talent_tree"]["gates"] == want["talent_tree"]["gates"]
            assert tuple(got["paths"].values()) == tuple(want["paths"])
    assert arena_balance.BUILDS["sabio"] == pettrios.BOT_TRAIN["arcano"]
    for name, level in (("Ana", 20), ("Bia", 40), ("Caio", 60)):
        account(con, name, level)
    robots = pettrios.median_robots(con, OPEN)  # o meio da semana (nível 40, sem itens) fica abaixo do piso: vale o piso
    assert robots["level"] == pettrios.BOT_FLOOR["level"] == 100 and robots["power"] >= pettrios.BOT_FLOOR["power"] == 1500
    assert robots["power"] < 1.05 * pettrios.BOT_FLOOR["power"]  # o piso, não muito acima dele
    away = pettrios.median_robots(con, OPEN + 30 * 86400)  # ninguém jogou na semana: o piso também
    assert away["level"] == 100 and away["power"] >= 1500


def test_above_the_floor_the_robots_keep_the_median_of_the_week(world):
    _, con = world
    for name, level in (("Ana", 120), ("Bia", 150), ("Caio", 180)):
        account(con, name, level)
    robots = pettrios.median_robots(con, OPEN)
    assert robots["level"] == 150 and robots["power"] >= pettrios.BOT_FLOOR["power"]
    strong = pettrios._fit(150, 1900, OPEN)  # Poder acima do piso: fica perto do alvo, como antes
    assert abs(strong["power"] - 1900) < .05 * 1900 and strong["power"] <= 1900


def test_the_robots_fixed_before_the_floor_are_lifted_until_the_edition_ends(world):
    _, con = world
    account(con, "Ana")
    weak = {"level": 40, "gear": 400, "power": 146}  # como saíam antes do piso
    with con:
        con.execute("INSERT INTO pet_trios(start, seed, robots) VALUES (?, ?, ?)", (int(START), 7, json.dumps(weak)))
    pettrios.advance(con, OPEN + 60)
    robots = json.loads(pettrios.edition(con, START)["robots"])
    assert robots["level"] == 100 and robots["power"] >= 1500
    assert pettrios.lift_robots(con, OPEN + 90) == 0  # já no piso: não mexe de novo
    seen = pettrios.view(con, 1, OPEN + 120)
    assert {(r["level"], r["power"]) for r in seen["robots"]} == {(robots["level"], robots["power"])}
    fighter = pettrios.bot("golpe", robots, OPEN)
    assert pet.level_of(fighter["state"]["xp"]) == 100 and round(pettrios._power(fighter, OPEN)) >= 1500


def test_the_robot_drawings_fit_the_page_format():
    poses = ("idle", "walk", "attack", "guard", "hurt", "happy", "sad")
    looks = set()
    for build in pettrios.BOTS:
        s = petrobo.sprite(build)
        assert set(s["frames"]) >= set(poses) and all(len(f) == 48 and {len(r) for r in f} == {48} for p in poses for f in s["frames"][p])
        assert not any(petrobo.cut(build, p, i) for p in poses for i in range(len(s["frames"][p])))
        looks.add("".join(s["frames"]["idle"][0]))
    assert len(looks) == 4


def test_a_deleted_account_leaves_the_trios_and_the_robots_take_its_place(world):
    _, con = world
    people = [account(con, n) for n in NAMES]
    pettrios.advance(con, OPEN + 1)
    for u, ids in people:
        pettrios.enroll(con, u.id, [ids[0], "tanque", "golpe"], OPEN + 5)
    pettrios.advance(con, START + 1)
    gone = people[0][0].id
    with con:
        pet.forget(con, gone)
    left = [t["user"] for t in pettrios.standing(con, START)]
    assert gone not in left and len(left) == 2
    pettrios.advance(con, START + pettrios.STAY + 1)
    assert pettrios.edition(con, START)["finished"] and pettrios.champion(con, START) in left
    assert con.execute("SELECT COUNT(*) FROM pet_trio_matches WHERE ? IN (a_user, b_user)", (gone,)).fetchone()[0] == 0
    assert pettrios.view(con, left[0], START + pettrios.STAY + 5)["matches"]


def test_the_trios_work_with_the_pet_token(world, monkeypatch):
    settings, con = world
    u, ids = account(con, "Ana")
    pettrios.advance(con, OPEN + 1)
    monkeypatch.setattr("cardline.server.time.time", lambda: OPEN + 60)
    token, _ = auth.new_token(con, u.id, "bot", "bichinho", 30)
    with TestClient(create_app(settings)) as client:
        head = {"Authorization": f"Bearer {token}"}
        seen = client.get("/api/pet/trios", headers=head).json()
        assert seen["phase"] == "inscricao" and [r["robot"] for r in seen["robots"]] == list(pettrios.BOTS) and seen["candidates"][0]["pet"] == ids[0]
        done = client.post("/api/pet/trios/time", headers=head, json={"slots": [ids[0], "arcano", None]})
        assert done.status_code == 200 and done.json()["trios"]["team"] == [ids[0], "arcano", None]
        assert done.json()["trios"]["spawns"] == ["fundo"] * 3
        plan = {"slots": [ids[0], "arcano", None], "spawns": ["meio_cima", "frente_baixo", "fundo"]}
        assert client.post("/api/pet/trios/time", headers=head, json=plan).json()["trios"]["spawns"] == plan["spawns"]
        for invalid in (["meio"], ["meio", "frente", "fora"]):
            assert client.post("/api/pet/trios/time", headers=head, json=plan | {"spawns": invalid}).status_code == 400
        assert client.post("/api/pet/trios/time", headers=head, json={"slots": ["arcano", None, None]}).status_code == 400
        assert client.post("/api/pet/trios/ordem", headers=head, json={"order": [0, 1, 2]}).status_code == 400
        assert client.get("/api/pet", headers=head).json()["pet"]["arena_board"]["trios"]["enrolled"]
        later = OPEN + 7 * 86400 + 60
        pettrios.advance(con, START + pettrios.STAY + 1)
        pettrios.advance(con, later)
        monkeypatch.setattr("cardline.server.time.time", lambda: later)
        assert client.get("/api/pet/trios", headers=head).json()["phase"] == "inscricao"
        last = client.get("/api/pet/trios?last=true", headers=head).json()
        assert last["phase"] == "fim" and last["starts_at"] == seen["starts_at"] and last["games"]


def test_the_trios_tables_migrate(tmp_path):
    settings = Settings(root=tmp_path, admin_email="dono@teste.dev")
    settings.db_path.parent.mkdir(parents=True, exist_ok=True)
    db.connect(settings.db_path).close()
    old = sqlite3.connect(settings.db_path)
    for t in ("pet_trio_matches", "pet_trio_teams", "pet_trios"):
        old.execute(f"DROP TABLE {t}")
    old.execute("PRAGMA user_version = 100")
    old.commit()
    old.close()
    con = db.connect(settings.db_path)
    assert con.execute("PRAGMA user_version").fetchone()[0] == db.SCHEMA_VERSION
    assert con.execute("SELECT COUNT(*) FROM pet_trios").fetchone()[0] == 0


def test_each_spawn_follows_its_member_on_both_sides_of_the_replay(world):
    _, con = world
    teams = [account(con, name) for name in NAMES[:2]]
    pettrios.advance(con, OPEN + 1)
    for u, ids in teams:
        pettrios.enroll(con, u.id, [ids[0], "tanque", "golpe"], OPEN + 5, ["meio_baixo", "fundo_cima", "fundo"])
    pettrios.advance(con, CLOSE + 1)
    for u, ids in teams:
        assert pettrios.view(con, u.id, CLOSE + 2)["spawns"] == ["meio_baixo", "fundo_cima", "fundo"]
        pettrios.set_order(con, u.id, [], CLOSE + 3, ["meio_baixo", "fundo_cima", "frente"])
        pettrios.set_order(con, u.id, [2, 0, 1], CLOSE + 4)
        assert all("spawn" not in c for c in pettrios.view(con, u.id, CLOSE + 5)["matches"][0]["foes"])
    match = con.execute("SELECT * FROM pet_trio_matches").fetchone()
    duels = pettrios._play(con, pettrios.edition(con, START), match)
    for duel, (x, y) in zip(duels, ((44, 15), (28, 27), (12, 3))):  # o outro lado é o espelho
        a, b = duel["fight"]["replay"]["tracks"]
        assert a[0] == [0, x, y] and b[0] == [0, 100 - x, y]
