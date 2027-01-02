"""O Torneio dos Trios (`pettrios`): o calendário, a inscrição, as rodadas, a tabela, os robôs, o prêmio e a API."""
import json
import random
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from cardline import auth, db, pet, petagenda, petarena, petchest, petgear, petleague, petnoite, petrobo, petsessions, petskills, pettrios
from cardline.config import Settings
from cardline.server import create_app

pytestmark = pytest.mark.contas
NAMES = ("Ana", "Bia", "Caio")


def ts(text: str) -> float:
    return datetime.fromisoformat(f"{text}-03:00").timestamp()


START = ts("2027-01-07T20:00")
OPEN, CLOSE = ts("2027-01-05T11:00"), ts("2027-01-07T19:30")
DEBUT = ts("2026-12-31T13:00")  # a estreia, no horário de antes e com três duelos
LAST = START + 40 * 60  # a última rodada
END = LAST + 150  # a final já acabou na tela


def play(con, until: float = END) -> None:
    """A agenda do servidor de 30 em 30 segundos, da primeira rodada até `until`."""
    t = START + 1
    while t < until:
        pettrios.advance(con, t)
        t += 30
    pettrios.advance(con, until)


def fights(con) -> list[dict]:
    return [json.loads(r["duels"]) for r in con.execute("SELECT duels FROM pet_trio_matches WHERE duels IS NOT NULL ORDER BY round, idx")]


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


def test_the_trios_come_every_thursday_night_and_last_forty_minutes(world):
    _, con = world
    assert pettrios.start_of(ts("2026-12-24T12:00")) == pettrios.start_of(ts("2026-12-31T23:59")) == DEBUT
    assert pettrios.start_of(ts("2027-01-01T00:00")) == pettrios.start_of(ts("2027-01-07T23:59")) == START
    assert pettrios.start_of(ts("2027-01-08T00:00")) == ts("2027-01-14T20:00")
    assert [pettrios._clock(pettrios.round_at(START, n)) for n in range(1, 6)] == ["20h", "20h10", "20h20", "20h30", "20h40"]
    assert [pettrios._clock(pettrios.round_at(DEBUT, n)) for n in range(1, 6)] == ["13h", "15h", "17h", "19h", "21h"]  # a estreia, na lista do que passou
    assert START - pettrios.CLOSE == CLOSE and CLOSE - pettrios.OPEN == OPEN
    assert [a for a, _ in pettrios.days(DEBUT - 60, START + 60)] == [DEBUT, START]
    ahead = petagenda.view(con, ts("2027-01-02T12:00"))["next"]
    assert [(x["starts_at"], x["place"]) for x in ahead if x["kind"] == "trios"] == [(pettrios._iso(START), "arena")]
    assert [x["kind_label"] for x in petagenda.view(con, START + 60)["now"] if x["kind"] == "trios"] == ["Torneio dos Trios"]


def test_he_enters_the_trios_whole_and_keeps_his_own_bars(world):
    """O Torneio é um evento (`pet.event_fit`): o inscrito luta com as quatro barras cheias, com a mesma força do descansado, e o que ele tem
    guardado não muda."""
    _, con = world
    u, (pid,) = account(con, "Ana")
    rested = pettrios._own(con, u.id, OPEN)[0]
    worn_out = state(con, pid) | {"food": 20.0, "joy": 20.0, "energy": 5.0, "health": 40.0}
    with con:
        con.execute("UPDATE pets SET state = ? WHERE id = ?", (json.dumps(worn_out), pid))
    entry = pettrios._own(con, u.id, OPEN)[0]
    assert {k: entry["state"][k] for k in pet.EVENT_BARS} == pet.EVENT_BARS
    assert pettrios._power(entry, OPEN) == pettrios._power(rested, OPEN)
    assert state(con, pid)["energy"] == 5.0 and state(con, pid)["health"] == 40.0


def test_the_team_takes_own_pets_and_robots_until_the_enrollment_closes(world):
    _, con = world
    u, ids = account(con, "Ana", extra=1)
    other, theirs = account(con, "Bia")
    with pytest.raises(ValueError, match="abre na terça, 05/01, às 11h"):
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
    with pytest.raises(ValueError, match="14/01|12/01.*fecha na quinta às 19h30"):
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
    assert seen["phase"] == "rodadas" and len(match["foes"]) == 3 and not match["live"] and not {"slot", "spawn"} & set(match["foes"][0])
    before = {pid: state(con, pid) for _, all_ in people.values() for pid in all_}
    with con:  # soltar um bichinho depois da foto não muda a luta
        con.execute("UPDATE pets SET retired_at = ? WHERE id = ?", (pet._iso(CLOSE + 90), ids[2]))
    play(con, START + 150)
    pettrios.advance(con, START + 151)  # de novo: a rodada só vale uma vez
    first = pettrios.view(con, ana.id, START + 152)["matches"]
    assert len(first) == 2 and [x["slot"] for x in first[0]["mine"]] == [0, 1, 2] and "foes" in first[1]
    assert all(x["pet"] == pid for x, pid in zip(first[0]["mine"], ids))  # os três lutam juntos, na mesma luta
    assert len(first[0]["battles"]) == 1 and len(pet.battle_json(con, first[0]["battles"][0], ana)["fighters"]) == 6
    with pytest.raises(ValueError, match="já começou"):  # a rodada das 20h10 deu a hora e o servidor ainda não lutou
        pettrios.set_spawns(con, ana.id, ["meio_cima", "frente", "fundo"], START + 601)
    pettrios.advance(con, LAST + 1)  # o servidor ficou parado: as que faltavam saem em ordem, e a última vai para a tela
    assert pettrios.edition(con, START)["round"] == 4
    pettrios.advance(con, END)
    ed = pettrios.edition(con, START)
    assert ed["round"] == 5 and ed["finished"]
    table = pettrios.standing(con, START)
    assert all(t["played"] == 5 for t in table)
    rows = fights(con)
    assert len(rows) == 10 and all(len(f["battles"]) == 1 and max(f["score"]) == 3 for f in rows)  # vence quem derruba os três
    # os pontos: um por rival derrubado com um bichinho da conta na briga, mais um pelo confronto
    for t in table:
        got = 0
        for m in con.execute("SELECT * FROM pet_trio_matches WHERE ? IN (a_user, b_user)", (t["user"],)):
            side, f = int(m["b_user"] == t["user"]), json.loads(m["duels"])
            fell = sum(x["caiu"] is not None for x in f["ba"[side]])
            assert f["score"][side] == fell and f["points"][side] <= fell and (m["winner"] == side) == (fell == 3)
            got += (m["winner"] == side) + f["points"][side]
        assert t["points"] == got
    assert Counter(m["b_user"] == 0 for m in con.execute("SELECT b_user FROM pet_trio_matches")) == {False: 5, True: 5}
    final = con.execute("SELECT * FROM pet_trio_matches WHERE round = 5 AND idx = 0").fetchone()
    assert final["b_user"] and pettrios.champion(con, START) == (final["b_user"] if final["winner"] else final["a_user"])  # o título é de quem vence a final
    # a derrota não tira nada: nem alegria, nem saúde, nem o desafio do dia, nem Marca; a liga e o placar da Arena não contam
    for _, all_ in people.values():
        for pid in all_[:1]:
            st = state(con, pid)
            assert st["wins"] == before[pid]["wins"] and st["losses"] == before[pid]["losses"] and st["coins"] == before[pid]["coins"]
            assert (st.get("moments") or {}).get("open") is None or st["moments"]["open"]["kind"] in ("grande_vitoria", "salvou", "caiu_protegendo")
    assert pet.arena_tally(con, START - 1, END + 60) == {}
    assert petleague.points(con, START - 1, END + 60) == {}
    # a reprise, com o robô no desenho dele e o lado de quem olha
    caio = people["Caio"][0]
    match = pettrios.view(con, caio.id, END)["matches"][0]
    fight = pet.battle_json(con, match["battles"][0], caio)
    me = fight["fighters"][fight["mine"]]
    team = [f for f in fight["fighters"] if f["side"] == me["side"]]
    assert fight["team"] and me["owner"]["id"] == caio.id and not me.get("robot") and "seed" not in me
    assert Counter(f.get("robot") for f in team) == {None: 1, "tanque": 1, "golpe": 1} and all(f["sprite"]["body"] == "robo" for f in team if f.get("robot"))
    assert [i for i, f in enumerate(fight["fighters"]) if (f["side"] == me["side"]) == match["winner"]] == fight["winners"]  # vence o time todo
    house = next(m for m in pettrios.view(con, caio.id, END)["matches"] if m["robots"])
    assert sum(f["owner"] is None for f in pet.battle_json(con, house["battles"][0], caio)["fighters"]) == 3
    # o baú: o do lugar no pódio, uma vez só, e o título do campeão
    end = END + 600
    order = pettrios.places(con, START)
    for u, _ in people.values():
        for _ in range(2):
            pet.view(con, u.id, u, now=end)
        chests = [d for r in con.execute("SELECT data FROM pet_chests WHERE user_id = ?", (u.id,)) if "trios" in (d := json.loads(r["data"]))]
        place = order.index(u.id) + 1
        assert len(chests) == 1 and chests[0]["trios"]["rank"] == place
        want, mats = pettrios.prize(1.0, 1, place), chests[0]["mats"]
        assert chests[0]["coins"] == want["coins"] and (mats["po"], mats["pedra"]) == (want["po"], want["pedra"])
        assert [n for k, n in mats.items() if k.startswith("frag:")] == [want["frags"]]
        assert pettrios.titles(con, u.id) == (u.id == pettrios.champion(con, START))
    before_open = pettrios.view(con, ana.id, end)
    assert before_open["chest"] == "fechado" and petchest.open_place(con, ana.id, "arena", end + 60) and pettrios.view(con, ana.id, end + 90)["chest"] == "aberto"
    late = pettrios.brief(con, ana.id, ts("2027-01-09T12:00"))
    assert late["phase"] == "fechado" and late["last"]["day"] == "07/01" and late["last"]["of"] == 3


def test_the_fight_plays_live_in_the_arena_before_the_result_comes_out(world):
    """A rodada abre na hora e a Arena a toca; o placar, a tabela, o aviso e o próximo confronto só saem quando ela acaba na tela. A final
    abre para quem vê as duas contas; as outras rodadas, só para quem luta."""
    _, con = world
    people = [account(con, n, level, 2) for n, level in (("Ana", 60), ("Bia", 58))]
    (ana, _), (bia, _) = people
    out, _ = account(con, "Elis")
    pettrios.advance(con, OPEN + 1)
    for u, ids in people:
        pettrios.enroll(con, u.id, ids, OPEN + 60)
    pettrios.advance(con, CLOSE + 1)
    con.execute("DELETE FROM notifications")
    assert pettrios.brief(con, ana.id, START - 1)["live"] is None
    pettrios.advance(con, START + 12)
    live = pettrios.brief(con, ana.id, START + 13)["live"]
    assert live["round"] == 1 and live["mine"] and not live["final"] and live["at"] == pettrios._iso(START + pettrios.LEAD)
    assert live == pettrios.brief(con, bia.id, START + 13)["live"]  # a mesma luta, do mesmo segundo: a contagem dá tempo de a página chegar
    fight = pet.battle_json(con, live["battle"], ana)
    assert fight["live"]["start"] == pet._iso(START + pettrios.LEAD) and fight["replay"]["time"] + pettrios.TAIL == pytest.approx(
        datetime.fromisoformat(live["until"]).timestamp() - START - pettrios.LEAD, abs=1)
    match = pettrios.view(con, ana.id, START + 13)["matches"]
    assert len(match) == 1 and match[0]["live"] and "winner" not in match[0] and not any(t["points"] for t in pettrios.standing(con, START))
    assert not con.execute("SELECT 1 FROM notifications").fetchone()
    assert pettrios.brief(con, out.id, START + 13)["live"] is None  # de fora, o time de cada um só aparece no fim
    with pytest.raises(LookupError):
        pet.battle_json(con, live["battle"], out)
    with pytest.raises(ValueError, match="já começou"):
        pettrios.set_spawns(con, ana.id, ["meio_cima", "frente", "fundo"], START + 13)
    pettrios.advance(con, START + 13)
    assert pettrios.edition(con, START)["round"] == 0  # ainda na tela
    over = datetime.fromisoformat(live["until"]).timestamp() + 1  # acabou na tela, e a agenda ainda não passou: nem ao vivo, nem por começar
    assert pettrios.brief(con, ana.id, over)["live"] is None and pettrios.brief(con, ana.id, over)["next"]["open"]
    wait = pettrios.view(con, ana.id, over)["matches"][0]
    assert wait["open"] and not wait["live"] and "winner" not in wait
    pettrios.advance(con, START + 150)
    assert pettrios.edition(con, START)["round"] == 1 and pettrios.brief(con, ana.id, START + 151)["live"] is None
    told = [r["text"] for r in con.execute("SELECT text FROM notifications WHERE user_id = ?", (ana.id,)) if r["text"].startswith("Torneio")]
    assert len(told) == 1 and "Às 20h10" in told[0]
    play(con, LAST + 5)
    final = pettrios.brief(con, out.id, LAST + 6)["live"]
    assert final["final"] and not final["mine"] and pet.battle_json(con, final["battle"], out)["mine"] is None  # a final, para todos
    with con:
        con.execute("UPDATE users SET public = 0 WHERE id = ?", (bia.id,))
    assert pettrios.brief(con, out.id, LAST + 6)["live"] is None and pettrios.brief(con, ana.id, LAST + 6)["live"]


def test_after_the_final_everyone_sees_the_podium_the_prizes_and_every_match(world):
    """O pós-evento (o dono, 25/12/2026: todo evento tem preparação e pós): o pódio pela final, o prêmio de cada conta, todos os
    confrontos com a reprise, também para quem não lutou, e os destaques. A conta privada aparece sem nome, sem bichinho e sem reprise."""
    _, con = world
    people = [account(con, n, level, 2) for n, level in (("Ana", 60), ("Bia", 55), ("Caio", 50), ("Duda", 45))]
    out, _ = account(con, "Elis")
    pettrios.advance(con, OPEN + 1)
    for u, ids in people:
        pettrios.enroll(con, u.id, ids, OPEN + 60)
    play(con, START + 150)
    during = pettrios.view(con, out.id, START + 150)
    assert "games" not in during and "podium" not in during and all("prize" not in t for t in during["table"])  # durante, ninguém vê o time dos outros antes da hora
    early = fights(con)[0]["battles"][0]
    with pytest.raises(LookupError):
        pet.battle_json(con, early, out)
    play(con)
    seen, table = pettrios.view(con, out.id, END), pettrios.standing(con, START)
    champ = pettrios.champion(con, START)
    final = next(g for g in seen["games"] if g["final"])
    ends = [s["owner"]["id"] for s in final["sides"]]
    assert [p["owner"]["id"] for p in seen["podium"]] == [champ, *(u for u in ends if u != champ), next(t["user"] for t in table if t["user"] not in ends)]
    assert all(len(p["team"]) == 3 for p in seen["podium"]) and len(seen["games"]) == 10 and "matches" not in seen and "chest" not in seen
    order = pettrios.places(con, START)
    assert [t["owner"]["id"] for t in seen["table"]] == order and order[:3] == [p["owner"]["id"] for p in seen["podium"]]
    last = next(t for t in table if t["user"] == order[3])
    want = [pettrios.prize(1.0, 1, k) for k in (1, 2, 3)] + [petnoite.prize(last["points"] / table[0]["points"], 1)]
    assert [{k: t["prize"][k] for k in w} for t, w in zip(seen["table"], want)] == want and [t["prize"]["place"] for t in seen["table"]] == [1, 2, 3, 4]
    assert all("drawn" not in t["prize"] for t in seen["table"])
    assert pet.battle_json(con, final["battles"][0], out)["trios"] and pet.battle_json(con, early, out)
    assert all(len(g["sides"][k]["team"]) == 3 and g["score"][g["winner"]] == 3 for g in seen["games"] for k in (0, 1))
    tops = {h["key"]: h for h in seen["highlights"]}
    sums = Counter()
    for f in fights(con):
        for x in f["a"] + f["b"]:
            sums["abates", x["pet"]] += x["abates"]
            sums["levado", x["pet"]] += x["levado"]
    assert {"abates", "dano", "levado"} <= set(tops) <= set(pettrios.TOPS)
    assert all(tops[key]["value"] == max(v for (k, _), v in sums.items() if k == key) for key in ("abates", "levado"))
    with con:  # o recorde da defesa que sobe depois não muda o que já foi mostrado
        con.execute("INSERT INTO pet_defense(user_id, place, best, updated_at) VALUES (?, 'bosque', 900, '2027-01-08')", (champ,))
        con.execute("UPDATE users SET public = 0 WHERE id = ?", (champ,))
    hidden = pettrios.view(con, out.id, END)
    row = next(t for t in hidden["table"] if t["champion"])
    assert hidden["podium"][0]["owner"] is None and hidden["podium"][0]["team"] == [] and row["owner"] is None and row["prize"] is None
    closed = next(g for g in hidden["games"] if g["final"])
    k = ends.index(champ)
    assert closed["sides"][k]["owner"] is None and closed["sides"][k]["team"] == [] and len(closed["sides"][1 - k]["team"]) == 3 and closed["battles"] == []
    assert all(h["name"] is None and h["owner"] is None for h in hidden["highlights"] if tops[h["key"]]["owner"]["id"] == champ)
    with pytest.raises(LookupError):
        pet.battle_json(con, final["battles"][0], out)
    u = auth.get_user(con, champ)
    pet.view(con, champ, u, now=END)
    chest = next(d for r in con.execute("SELECT data FROM pet_chests WHERE user_id = ?", (champ,)) if "trios" in (d := json.loads(r["data"])))
    want = next(t["prize"] for t in seen["table"] if t["champion"])
    assert (chest["coins"], chest["mats"]["po"]) == (want["coins"], want["po"])


def test_the_podium_pays_many_times_the_chest_and_the_fragments_of_a_useful_relic(world):
    """O dono, 01/01/2027: "pro primeiro 4* o ouro, 3* o pó, 3 pedras e um fragmento", e o 2º e o 3º melhores também."""
    _, con = world
    full = petnoite.prize(1.0, 30)
    first, second, third = (pettrios.prize(1.0, 30, k) for k in (1, 2, 3))
    assert (first["coins"], first["po"], first["pedra"]) == (4 * full["coins"], 3 * full["po"], 3)
    assert all(a[k] >= b[k] for a, b in ((first, second), (second, third)) for k in first) and third["coins"] > full["coins"] and third["po"] > full["po"]
    assert pettrios.prize(.4, 30) == pettrios.prize(.4, 30, 4) == petnoite.prize(.4, 30)  # fora do pódio, o baú de sempre
    # os fragmentos são da relíquia que o ativo veste e ainda sobe; depois, de outra da conta; sem nenhuma, de um chefão sorteado
    u, (pid, _) = account(con, "Ana", extra=1)
    roll = lambda: pettrios._relic(con, u.id, random.Random(1))
    assert roll() in set(petgear.RELICS) - set(petgear.LEGEND_RELICS)
    with con:
        for effect, stars, on in (("grifo", 2, None), ("dragao", 5, pid), ("escama", 1, None)):
            con.execute("INSERT INTO pet_gear(user_id, kind, shape, rarity, level, seed, found_at, source, effect, refine, pet_id)"
                        " VALUES (?, 'reliquia', 0, 'lendario', 10, 1, '2027-01-01', 'covil', ?, ?, ?)", (u.id, effect, stars, on))
    assert roll() == "grifo"  # a vestida já tem as cinco estrelas, e a da Rainha das Doze não entra
    with con:
        con.execute("UPDATE pet_gear SET refine = 4 WHERE effect = 'dragao'")
    assert roll() == "dragao"


@pytest.mark.parametrize("goal", (1, 10 ** 6))
def test_one_draw_for_every_team_is_a_weapon_when_the_points_reach_the_goal(world, monkeypatch, goal):
    """O dono, 01/01/2027: "quando atinge uma certa quantidade sorteia algo (pensei que seria em uma arma) entre todos"."""
    _, con = world
    monkeypatch.setattr(pettrios, "GOAL", goal)
    people = {u.id: (u, ids) for u, ids in (account(con, n, level, 2) for n, level in (("Ana", 60), ("Bia", 55), ("Caio", 50)))}
    out, _ = account(con, "Elis")
    pettrios.advance(con, OPEN + 1)
    for u, ids in people.values():
        pettrios.enroll(con, u.id, ids, OPEN + 60)
    assert "raffle" not in pettrios.view(con, out.id, OPEN + 90) and pettrios.view(con, out.id, OPEN + 90)["prizes"]["goal"] == goal
    play(con, START + 150)
    during = pettrios.view(con, out.id, START + 150)["raffle"]
    assert during == {"points": sum(t["points"] for t in pettrios.standing(con, START)), "goal": goal} and during["points"]
    play(con)
    seen = pettrios.view(con, out.id, END)["raffle"]
    lucky, full = seen["owner"]["id"], goal == 1
    assert lucky in people and bool(seen["arm"]) == full and not seen["me"] and seen["points"] == sum(t["points"] for t in pettrios.standing(con, START))
    assert pettrios.view(con, lucky, END)["raffle"]["me"]
    told = {r["user_id"] for r in con.execute("SELECT user_id, text FROM notifications") if "O sorteio saiu para ela" in r["text"]}
    assert told == {lucky}
    for u, _ in people.values():
        for _ in range(2):
            pet.view(con, u.id, u, now=END + 60)
    got = con.execute("SELECT user_id, kind, rarity, source FROM pet_gear WHERE source LIKE 'trios:%'").fetchall()
    assert [(r["user_id"], r["source"]) for r in got] == [(lucky, f"trios:{'arma' if full else 'sorteio'}:{int(START)}")]
    assert not full or (got[0]["kind"], got[0]["rarity"]) == ("arma", "lendario")
    chest = next(c for c in petchest.open_place(con, lucky, "arena", END + 90) if c.get("trios"))
    assert chest["trios"]["drawn"] == ("arma" if full else "item") and len(chest["gear"]) == 1 and (not full or chest["gear"][0]["name"] == seen["arm"])
    with con:  # quem não vê a conta não sabe quem levou, e o torneio de antes do sorteio não mostra nenhum
        con.execute("UPDATE users SET public = 0 WHERE id = ?", (lucky,))
    assert pettrios.view(con, out.id, END)["raffle"]["owner"] is None
    with con:
        con.execute("UPDATE pet_trio_teams SET prize = ?", (json.dumps(petnoite.prize(1.0, 1)),))
    assert pettrios.view(con, out.id, END)["raffle"] is None


def test_a_lone_account_plays_the_robots_and_nobody_is_champion(world):
    _, con = world
    u, ids = account(con, "Ana")
    pettrios.advance(con, OPEN + 1)
    pettrios.enroll(con, u.id, [ids[0], None, None], OPEN + 5)
    play(con)
    seen = pettrios.view(con, u.id, END)
    assert [m["robots"] for m in seen["matches"]] == [True] * 5 and pettrios.champion(con, START) is None
    assert seen["podium"] == [] and len(seen["games"]) == 5 and all(g["sides"][1]["robots"] for g in seen["games"])
    assert all(sum(x is None for x in m["mine"]) == 2 and m["score"][1] == 3 and m["winner"] is False for m in seen["matches"])  # a vaga vazia já conta como derrubada
    assert all(len(pet.battle_json(con, m["battles"][0], u)["fighters"]) == 4 for m in seen["matches"])
    st = json.loads(con.execute("SELECT state FROM pets WHERE id = ?", (ids[0],)).fetchone()[0])
    pet.view(con, u.id, u, now=END + 60)
    assert state(con, ids[0])["coins"] >= st["coins"] + 1000
    end = pettrios.end_of(START) + 60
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
    pettrios.advance(con, START + 1)  # a primeira luta está na tela
    gone = people[0][0].id
    with con:
        pet.forget(con, gone)
    pettrios.advance(con, START + 31)  # quem a enfrentava luta de novo, contra os robôs
    left = [t["user"] for t in pettrios.standing(con, START)]
    assert gone not in left and len(left) == 2
    play(con)
    assert pettrios.edition(con, START)["finished"] and pettrios.champion(con, START) in left
    assert con.execute("SELECT COUNT(*) FROM pet_trio_matches WHERE ? IN (a_user, b_user)", (gone,)).fetchone()[0] == 0
    assert all(t["played"] == 5 for t in pettrios.standing(con, START)) and pettrios.view(con, left[0], END + 5)["matches"]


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
        assert done.json()["trios"]["spawns"] == ["fundo", "fundo_cima", "fundo_baixo"] and set(done.json()["trios"]["spawn_options"]) == set(pettrios.SPAWNS)
        plan = {"slots": [ids[0], "arcano", None], "spawns": ["meio_cima", "meio_baixo", "fundo"]}
        assert client.post("/api/pet/trios/time", headers=head, json=plan).json()["trios"]["spawns"] == plan["spawns"]
        for invalid in (["meio_cima"], ["meio_cima", "meio_baixo", "fora"]):
            assert client.post("/api/pet/trios/time", headers=head, json=plan | {"spawns": invalid}).status_code == 400
        assert client.post("/api/pet/trios/time", headers=head, json={"slots": ["arcano", None, None]}).status_code == 400
        assert client.post("/api/pet/trios/ordem", headers=head, json={"spawns": plan["spawns"]}).status_code == 400  # ainda sem confronto
        assert client.get("/api/pet", headers=head).json()["pet"]["arena_board"]["trios"]["enrolled"]
        pettrios.advance(con, CLOSE + 1)
        monkeypatch.setattr("cardline.server.time.time", lambda: CLOSE + 60)
        moved = client.post("/api/pet/trios/ordem", headers=head, json={"order": [2, 1, 0], "spawns": ["frente", "meio_baixo", "meio_cima"]})  # o programa de antes ainda manda a ordem
        assert moved.status_code == 200 and moved.json()["trios"]["spawns"] == ["frente", "meio_baixo", "meio_cima"]
        assert client.post("/api/pet/trios/ordem", headers=head, json={"order": [0, 1, 2]}).status_code == 400
        play(con, START + 20)
        monkeypatch.setattr("cardline.server.time.time", lambda: START + 21)
        live = client.get("/api/pet", headers=head).json()["pet"]["arena_board"]["trios"]["live"]
        assert client.get(f"/api/pet/battles/{live['battle']}", headers=head).json()["team"]
        later = OPEN + 7 * 86400 + 60
        play(con)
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


def test_each_one_starts_at_its_point_and_the_other_side_is_the_mirror(world):
    _, con = world
    teams = [account(con, name) for name in NAMES[:2]]
    pettrios.advance(con, OPEN + 1)
    for u, ids in teams:
        pettrios.enroll(con, u.id, [ids[0], "tanque", "golpe"], OPEN + 5, ["meio_baixo", "meio_cima", "fundo"])
    pettrios.advance(con, CLOSE + 1)
    for u, ids in teams:
        assert pettrios.view(con, u.id, CLOSE + 2)["spawns"] == ["meio_baixo", "meio_cima", "fundo"]
        with pytest.raises(ValueError, match="ponto de partida"):
            pettrios.set_spawns(con, u.id, ["meio_baixo", "meio_cima", "lua"], CLOSE + 3)
        with pytest.raises(ValueError, match="a ordem não vale mais"):
            pettrios.set_spawns(con, u.id, None, CLOSE + 3)
        pettrios.set_spawns(con, u.id, ["meio_baixo", "frente_cima", "meio"], CLOSE + 4)
        assert all("spawn" not in c for c in pettrios.view(con, u.id, CLOSE + 5)["matches"][0]["foes"])
    match = con.execute("SELECT * FROM pet_trio_matches").fetchone()
    fight = pettrios._play(con, pettrios.edition(con, START), match)["fight"]
    starts = {(k, x["slot"]): track[0] for x, k, track in zip(fight["people"], fight["sides"], fight["replay"]["tracks"])}
    assert starts == {(0, 0): [0, 28, 27], (0, 1): [0, 44, 3], (0, 2): [0, 28, 15], (1, 0): [0, 72, 27], (1, 1): [0, 56, 3], (1, 2): [0, 72, 15]}


def test_two_of_a_team_never_start_on_top_of_each_other():
    """A inscrição antiga deixava os três no mesmo ponto: agora o repetido vai para o livre mais perto, e o escolhido não sai do lugar."""
    assert pettrios._spread(["fundo"] * 3) == ["fundo", "fundo_cima", "fundo_baixo"]
    assert pettrios._spread(["frente", "frente", "frente_cima"]) == ["frente", "frente_baixo", "frente_cima"]
    assert pettrios._spread(["meio_cima", "meio", "meio_baixo"]) == ["meio_cima", "meio", "meio_baixo"]
    assert pettrios._team_plan({"slots": json.dumps([7, None, "golpe"])}) == ([7, None, "golpe"], ["fundo", "fundo_cima", "fundo_baixo"])
    assert all(0 < x < petarena.FIELD[0] / 2 and 0 <= y <= petarena.FIELD[1] for x, y in pettrios.SPAWNS.values())


def test_the_team_fight_keeps_the_allies_together_until_one_side_falls():
    """Com `team`, a aliança não se desfaz quando o outro time cai (na Arena contínua, desfaz), e vence o time todo, com quem caiu."""
    robots = {"level": 100, "gear": 1500}
    sides = [0, 1] * 3
    ends = Counter()
    for salt in range(6):
        fs = [petarena.fighter(b["row"], b["state"], b["items"], OPEN) for b in (pettrios.bot(k, robots, OPEN) for k in
              ("tanque", "golpe", "golpe", "arcano", "suporte", "tanque"))]
        winners, rp = petarena.brawl(fs, sides, OPEN, salt, last=True, hunt=False, team=True)
        won = sides[winners[0]]
        fell = {i for _, i in rp["downs"]}
        assert winners == [i for i in range(6) if sides[i] == won] and rp["breaks"] == []
        assert {i for i in range(6) if sides[i] != won} <= fell and not set(winners) <= fell
        assert rp["time"] <= petarena.TIME + petarena.CLOSE
        ends[won] += 1
    _, rp = petarena.brawl([petarena.fighter(b["row"], b["state"], b["items"], OPEN) for b in (pettrios.bot(k, robots, OPEN) for k in ("golpe", "arcano", "suporte"))],
                           [0, 0, 1], OPEN, 3, last=True, hunt=False)
    assert rp["breaks"]  # fora do torneio, a regra de sempre: até sobrar um


def test_the_three_duels_of_the_debut_still_show_and_still_pay(world):
    """A estreia saiu em três duelos: a tabela, o resultado e as reprises dela seguem de pé até ela sair da tela."""
    _, con = world
    (ana, a), (bia, b) = account(con, "Ana"), account(con, "Bia")
    side = lambda pid, name, robot=None: {"slot": 0, "name": name, "robot": robot, "pet": pid}  # noqa: E731
    duels = [{"winner": 0, "robot": [False, False], "battle": 11, "dano": [90, 40], "s": 9.0, "a": side(a[0], "Ana0"), "b": side(b[0], "Bia0")},
             {"winner": 0, "robot": [True, False], "battle": 12, "dano": [70, 30], "s": 8.0, "a": side(None, "Tampinha Golpe", "golpe"), "b": side(b[0], "Bia1")},
             {"winner": 1, "robot": [False, False], "battle": None, "dano": None, "s": None, "a": None, "b": side(b[0], "Bia2")}]
    with con:
        con.execute("INSERT INTO pet_trios(start, seed, robots, closed, round, finished) VALUES (?, 1, ?, ?, 5, ?)",
                    (int(DEBUT), json.dumps({"level": 100, "gear": 4225, "power": 1501}), DEBUT - 7200, DEBUT + 8 * 3600))
        for u in (ana, bia):
            con.execute("INSERT INTO pet_trio_teams(start, user_id, slots, snap, power, prize) VALUES (?, ?, ?, ?, 10, ?)",
                        (int(DEBUT), u.id, json.dumps([None] * 3), json.dumps([None] * 3), json.dumps(petnoite.prize(1.0, 1))))
        con.execute("INSERT INTO pet_trio_matches(start, round, idx, a_user, b_user, duels, winner, done) VALUES (?, 5, 0, ?, ?, ?, 0, ?)",
                    (int(DEBUT), ana.id, bia.id, json.dumps(duels), DEBUT + 8 * 3600))
    table = {t["user"]: t for t in pettrios.standing(con, DEBUT)}
    assert (table[ana.id]["points"], table[bia.id]["points"]) == (2, 1)  # o duelo do robô ajudou e não deu ponto
    now = ts("2027-01-02T12:00")
    seen = pettrios.view(con, ana.id, now)
    assert seen["matches"][0]["score"] == [2, 1] and seen["matches"][0]["battles"] == [11, 12] and seen["podium"][0]["me"]
    assert seen["games"][0]["sides"][0]["team"] == ["Ana0", "Tampinha Golpe", None] and {h["key"] for h in seen["highlights"]} == {"abates", "dano"}
    assert pettrios.brief(con, ana.id, now)["last"]["me"] and [x["starts_at"] for x in petagenda.past_items(con, now, ana)["items"] if x["kind"] == "trios"] == [pettrios._iso(DEBUT)]


def test_the_teams_enrolled_at_the_old_hour_move_to_the_new_one(world):
    """A troca de horário no meio da inscrição: o torneio das 13h passa para as 20h, com os times, e avisa quem está inscrito."""
    _, con = world
    u, ids = account(con, "Ana")
    old = int(START - 7 * 3600)  # a quinta, às 13h
    with con:
        con.execute("INSERT INTO pet_trios(start, seed, robots) VALUES (?, 9, ?)", (old, json.dumps({"level": 100, "gear": 4225, "power": 1501})))
        con.execute("INSERT INTO pet_trio_teams(start, user_id, slots) VALUES (?, ?, ?)", (old, u.id, json.dumps([ids[0], "tanque", None])))
    assert pettrios.advance(con, OPEN + 3600) == 1 and pettrios.advance(con, OPEN + 3700) == 0
    assert [r["start"] for r in con.execute("SELECT start FROM pet_trios")] == [START]
    seen = pettrios.view(con, u.id, OPEN + 3700)
    assert seen["enrolled"] and seen["team"] == [ids[0], "tanque", None]
    assert "às 20h, e a final, às 20h40" in con.execute("SELECT text FROM notifications WHERE user_id = ?", (u.id,)).fetchone()[0]
    play(con)
    assert pettrios.edition(con, START)["finished"]


def test_the_tournament_running_at_the_old_hour_ends_at_its_own_clock(world):
    """A publicação no meio de uma quinta das 13h: as rodadas que faltam saem nas horas delas, já de três contra três."""
    _, con = world
    people = [account(con, n, 40, 2) for n in NAMES[:2]]
    old, start = START - 7 * 3600, int(START - 7 * 3600)
    with con:
        con.execute("INSERT INTO pet_trios(start, seed, robots, closed) VALUES (?, 9, ?, ?)", (start, json.dumps({"level": 100, "gear": 4225, "power": 1501}), old - 7200))
        for u, ids in people:
            snap = [pettrios._entry(con, con.execute("SELECT * FROM pets WHERE id = ?", (i,)).fetchone(), state(con, i)) | {"power": 100} for i in ids]
            con.execute("INSERT INTO pet_trio_teams(start, user_id, slots, snap, power) VALUES (?, ?, ?, ?, 300)", (start, u.id, json.dumps(ids), json.dumps(snap)))
        con.execute("INSERT INTO pet_trio_matches(start, round, idx, a_user, b_user, a_order) VALUES (?, 1, 0, ?, ?, '[2, 0, 1]')", (start, people[0][0].id, people[1][0].id))
    pettrios.advance(con, old - 60)
    assert pettrios.brief(con, people[0][0].id, old - 50)["next"]["at"] == pettrios._iso(old)
    for n in range(5):
        pettrios.advance(con, old + n * 7200 + 5)
        assert pettrios.brief(con, people[0][0].id, old + n * 7200 + 6)["live"]["round"] == n + 1
        pettrios.advance(con, old + n * 7200 + 150)
        assert pettrios.edition(con, old)["round"] == n + 1
    assert pettrios.edition(con, old)["finished"] and con.execute("SELECT COUNT(*) FROM pet_trios").fetchone()[0] == 1  # nem abre outro às 20h
    assert pettrios.view(con, people[0][0].id, old + 9 * 3600)["podium"]
