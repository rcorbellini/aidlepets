"""O Torneio dos Trios: toda quinta, o time de três bichinhos de uma conta contra o de outra, em três duelos (25/12/2026).

O pedido do dono: "quero mais um de arena, esse vai ser de time exemplo 3* e você monta com seus personagens que você tem, e aí
vai ser estilo 1*1 um time contra um time"; e "vai ter bichinhos robos que são medianos pra quem quiser usar eles no lugar dos
seus [...] ou até mesmo pra quando não tiver dois times pra fechar a batalha um é só de robô".

**O time:** três vagas. Cada uma leva um bichinho da conta (o ativo ou um morador) ou um dos quatro robôs (`BOTS`, os
Tampinhas, um por build); pelo menos um é da conta, e robô não se repete. A inscrição abre na terça às 11h e fecha na quinta às
11h. Quem luta é a foto da ficha e dos itens naquela hora (`snap`): ninguém sai da defesa, da expedição nem do ofício.

**A rodada:** são cinco (13h, 15h, 17h, 19h e 21h). Cada conta vê os três do outro time, sem a ordem, e escolhe a sua até a hora
(sem escolha, sai sorteada). O 1º enfrenta o 1º, o 2º o 2º, o 3º o 3º; quem cai perde, e os três duelos sempre acontecem. Vence
o confronto quem leva mais duelos.

**A tabela:** cada duelo vencido por um bichinho da conta vale 1 ponto, e vencer o confronto vale mais 1. O duelo que o robô vence
ajuda no confronto e não dá ponto. Os adversários são os vizinhos na tabela, sem repetir o último. Na rodada das 21h, o 1º e o
2º fazem a final: quem vence é o campeão. Com número ímpar de contas, quem sobra enfrenta um time só de robôs, que não
entra na tabela.

**Os robôs** são iguais para todos: o nível e o Poder do meio dos três melhores bichinhos de cada conta que jogou na semana,
fixados quando a inscrição abre (`robots`), e nunca abaixo do piso (`BOT_FLOOR`: nível 100 e Poder 1.500, pedido do dono em
29/12/2026, "pelo menos lvl 100 e 1500 de poder").

**O prêmio** é o baú da Noite da Arena pela parte dos pontos do 1º (`petnoite.prize`, sem a metade da defesa); até quem perde
tudo leva. O campeão ganha o título, contado no cartão da Arena. Perder não tira nada: nem alegria, nem saúde, nem desafio do
dia, nem deixa Marca. Cada duelo entra em `pet_battles` como rodada da Arena, sem ser ciclo (`round` sem `cycle`): fora da liga
e do placar do dia.
"""

from __future__ import annotations

import json
import random
import sqlite3
import statistics
from datetime import datetime, timedelta, timezone

from . import notify

LABEL = "Torneio dos Trios"
KIND = "trios"
DAY, HOUR, TZ = 3, 13, -3  # a quinta (segunda é 0), a primeira rodada às 13h, no horário de Brasília (UTC-3)
ROUNDS = 5
EVERY = 2 * 3600.0  # de uma rodada à outra
STAY = (ROUNDS - 1) * EVERY  # da primeira à última
CLOSE = 2 * 3600.0  # a inscrição fecha tanto antes da primeira rodada: dá tempo de ver o adversário e montar a ordem
OPEN = 48 * 3600.0  # e abre tanto antes de fechar (a terça às 11h)
WARN = 3600.0  # o aviso de que a inscrição vai fechar
WEEK = 7 * 86400.0
FROM = datetime(2026, 12, 31, HOUR, tzinfo=timezone(timedelta(hours=TZ))).timestamp()  # a estreia
BACK = 8 * 86400.0  # até quando o prêmio espera e o resultado aparece (as reprises ficam `pet.ROUND_KEEP`)
SLOTS = 3
WIN_POINTS = 1  # vencer o confronto; cada duelo vencido por um bichinho da conta vale `DUEL_POINTS`
DUEL_POINTS = 1
SRC = "trios"
CHAMP_KEY = "trios_campeao"  # na conta (`pet_mats`): quantos torneios ela venceu
LINK = "#/inicio/bichinho?aba=lugares"

# --- os Tampinhas -----------------------------------------------------------------------------------------------------------

BOTS = {"tanque": "Tampinha Tanque", "golpe": "Tampinha Golpe", "arcano": "Tampinha Arcano", "suporte": "Tampinha Suporte"}
ACTIVE_DAYS = 7  # as contas que jogaram nestes dias dizem o que é mediano
BOT_FLOOR = {"level": 100, "power": 1500}  # o piso dos robôs, com ou sem gente para medir (o dono, 29/12/2026)
BOT_RARITY = "epico"
BOT_GEAR = (25, 6000)  # entre que níveis de item se procura o que dá o Poder do meio
BOT_TRAIN = {"golpe": {"forca": 2.0}, "arcano": {"inteligencia": 2.0}, "tanque": {"vida": 1.0, "defesa": 1.0},
             "suporte": None}  # o treino, em vezes o nível, como na régua (`scripts/arena_balance.BUILDS`); None: .35 em todas
BOT_EVEN = .35
BOT_STEPS = ("grau", "grau", "1", "grau", "2", "grau", "grau", "3", "4")  # o caminho de um talento, como na régua
BOT_NODE = {"suporte": "aid_force", "golpe": "forca", "tanque": "vida", "arcano": "inteligencia"}
BOT_PATHS = {"tanque": ("guarda", "eco", "colosso", "tita", "lua", "montanha"), "golpe": ("furia", "cadencia", "cacador", "fenix", "sol", "dragao"),
             "arcano": ("arcano", "estouro", "vidente", "ampulheta", "lua", "oraculo"),
             "suporte": ("dupla_confianca", "cupula_emergencia", "tomar_frente", "tita", "mare_socorro", "ultimo_de_pe")}


def _bot_kit(build: str, level: int) -> dict:
    """Os talentos do robô: o galho da build na ordem da régua (`petskills.ORDER`), até onde os pontos do nível dão."""
    from . import petpower, petskills, pettalents
    points, talents, gates, spent, branch = pettalents.earned(level), [], {}, {}, 0
    gone = set(petpower.V2.get("tira", ()))
    known = [k for k in petskills.ORDER[build] if k in petpower.TALENTS and k not in gone]  # sem elemento: o "elemento" da ordem não entra
    stones = [k for k in known if petpower.TALENTS[k].get("tier") == "pedra"]
    for key in known:
        spec = petpower.TALENTS[key]
        if spec.get("tier") == "pedra" or spec.get("element"):
            continue
        for step in BOT_STEPS:
            if not points:
                break
            if step == "grau":
                if "trava" in petskills.LIVE and spec["build"] != build and talents.count(key) + 1 >= petskills.LOCK_RANK \
                        and spent.get(spec["build"], 0) < petskills.LOCK_NEED:
                    break
                talents.append(key)
            else:
                gates.setdefault(key, {})[step] = BOT_NODE[spec["build"]]
            points -= 1
            spent[spec["build"]] = spent.get(spec["build"], 0) + 1
            branch += spec["build"] == build
            while stones and branch >= petpower.TALENTS[stones[0]]["need"] and points >= petskills.STONE_COST:
                talents.append(stones.pop(0))
                points -= petskills.STONE_COST
                branch += petskills.STONE_COST
    variants = {k: next(iter(options)) for k, options in pettalents.VARIANTS.items() if talents.count(k) == 5}
    return {"talents": talents, "talent_tree": pettalents.new_tree() | {"gates": gates, "variants": variants},
            "paths": {str(10 * (i + 1)): p for i, p in enumerate(BOT_PATHS[build])}}


def bot(build: str, robots: dict, now: float, user_id: int = 0) -> dict:
    """O robô da build pronto para lutar: a linha, o estado e os itens, como os de um bichinho. Não aprende nem guarda nada."""
    from . import pet, petgear
    seed = 1 + list(BOTS).index(build)
    level = robots["level"]
    stats = {s: 15 + pet.level_gain("comum", level) for s in pet.STATS}
    for s, k in (BOT_TRAIN[build] or dict.fromkeys(pet.STATS, BOT_EVEN)).items():
        stats[s] += round(k * level)
    st = pet._fresh(stats, now, seed)
    st.update(xp=pet.xp_for(level), food=80.0, joy=80.0, energy=90.0, health=100.0, element2=None, learned={}, bonds={}, rivals={},
              **_bot_kit(build, level))
    rng = random.Random(seed)
    items = [{"id": 0, "kind": kind, "shape": 0, "rarity": BOT_RARITY, "level": robots["gear"], "element": None,
              "seed": rng.randrange(2 ** 31), "pet_id": 0, "refine": 0, "quality": None} for kind in petgear.KINDS]
    return {"row": {"id": 0, "user_id": user_id, "name": BOTS[build], "element": "neutro", "seed": seed}, "state": st, "items": items}


def _power(entry: dict, now: float) -> float:
    from . import petarena
    return petarena.fighter(entry["row"], entry["state"], entry["items"], now)["rating"]


def _fit(level: int, goal: float, now: float) -> dict:
    """O nível de item épico que dá o Poder `goal` aos quatro robôs, na média deles. Fica um degrau abaixo do alvo, como
    sempre, a não ser que isso deixe o Poder abaixo do piso (`BOT_FLOOR`): aí sobe um degrau."""
    def mean(gear: int) -> float:
        return statistics.fmean(_power(bot(b, {"level": level, "gear": gear}, now), now) for b in BOTS)

    lo, hi = BOT_GEAR
    while hi - lo > BOT_GEAR[0]:
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if mean(mid) < goal else (lo, mid)
    gear = hi if mean(lo) < BOT_FLOOR["power"] else lo
    return {"level": level, "gear": gear, "power": round(mean(gear))}


def _below(robots: dict) -> bool:
    return robots["level"] < BOT_FLOOR["level"] or robots["power"] < BOT_FLOOR["power"]


def median_robots(con: sqlite3.Connection, now: float) -> dict:
    """O nível e o Poder do meio dos três melhores bichinhos (ativo e moradores) de cada conta que jogou nos últimos
    `ACTIVE_DAYS`, e o nível de item épico que dá esse Poder aos quatro robôs, na média deles. Nunca abaixo do piso
    (`BOT_FLOOR`), nem sem ninguém para medir."""
    from . import pet
    found = []
    since = pet._iso(now - ACTIVE_DAYS * 86400.0)
    for (uid,) in con.execute("SELECT DISTINCT user_id FROM pets WHERE retired_at IS NULL AND EXISTS"
                              " (SELECT 1 FROM pet_events e WHERE e.user_id = pets.user_id AND e.at >= ?)", (since,)).fetchall():
        mine = [(_power(e, now), pet.level_of(e["state"]["xp"])) for e in _own(con, uid, now)]
        found += sorted(mine, reverse=True)[:SLOTS]
    if not found:
        return _fit(BOT_FLOOR["level"], BOT_FLOOR["power"], now)
    goal, level = statistics.median(p for p, _ in found), round(statistics.median(n for _, n in found))
    return _fit(max(BOT_FLOOR["level"], level), max(BOT_FLOOR["power"], goal), now)


def lift_robots(con: sqlite3.Connection, now: float) -> int:
    """Sobe ao piso os robôs das edições que ainda não acabaram e foram fixadas antes dele (a da estreia, 31/12/2026). O que já
    estava acima do piso fica. Devolve quantas edições mudaram."""
    lifted = 0
    for ed in con.execute("SELECT start, robots FROM pet_trios WHERE finished IS NULL").fetchall():
        robots = json.loads(ed["robots"])
        if not _below(robots):
            continue
        new = _fit(max(BOT_FLOOR["level"], robots["level"]), max(BOT_FLOOR["power"], robots["power"]), now)
        with con:
            lifted += con.execute("UPDATE pet_trios SET robots = ? WHERE start = ? AND robots = ?",
                                  (json.dumps(new), ed["start"], ed["robots"])).rowcount
    return lifted


# --- o calendário -----------------------------------------------------------------------------------------------------------

def start_of(ts: float) -> float:
    """A primeira rodada do torneio de agora (até a meia-noite da quinta) ou do próximo, da estreia (`FROM`) em diante."""
    shift = TZ * 3600.0
    day = int((ts + shift) // 86400)
    ahead = (DAY - (day + 3) % 7) % 7  # 01/01/1970 foi uma quinta (3)
    return max(FROM, (day + ahead) * 86400.0 + HOUR * 3600.0 - shift)


def days(t0: float, t1: float) -> list[tuple[float, float]]:
    """Os torneios que cruzam [t0, t1): o começo da primeira rodada e o da última."""
    out, s = [], start_of(t0)
    while s < t1:
        if s + STAY > t0:
            out.append((s, s + STAY))
        s += WEEK
    return out


def round_at(start: float, n: int) -> float:
    """A hora da rodada `n` (a primeira é a 1)."""
    return start + (n - 1) * EVERY


def _clock(ts: float) -> str:
    return datetime.fromtimestamp(ts, timezone(timedelta(hours=TZ))).strftime("%Hh")


def _date(ts: float) -> str:
    return datetime.fromtimestamp(ts, timezone(timedelta(hours=TZ))).strftime("%d/%m")


# --- o time -----------------------------------------------------------------------------------------------------------------

def _own(con: sqlite3.Connection, user_id: int, now: float) -> list[dict]:
    """Quem pode ir pela conta: o ativo e os moradores vivos, com a ficha e os itens de agora e a saúde cheia (como na Noite da
    Arena: a doença não tira força; a fome e a tristeza, sim)."""
    from . import pet, petranch
    a = pet.active(con, user_id)
    rows = ([(a, pet._open(a, now))] if a is not None else []) + [(r, pet._stored(r, now)) for r in petranch.residents(con, user_id)]
    return [_entry(con, r, st) for r, st in rows if not st.get("dead")]


def _entry(con: sqlite3.Connection, row: sqlite3.Row, state: dict) -> dict:
    from . import petgear
    return {"row": {k: row[k] for k in ("id", "user_id", "name", "element", "seed")}, "state": state | {"health": 100.0},
            "items": [dict(i) for i in petgear.worn(con, row["id"])]}


def edition(con: sqlite3.Connection, start: float) -> sqlite3.Row | None:
    return con.execute("SELECT * FROM pet_trios WHERE start = ?", (int(start),)).fetchone()


def team(con: sqlite3.Connection, start: float, user_id: int) -> sqlite3.Row | None:
    return con.execute("SELECT * FROM pet_trio_teams WHERE start = ? AND user_id = ?", (int(start), user_id)).fetchone()


# Onde cada um pode começar, na metade da areia do time dele (100 por 30): três fileiras, do fundo até perto da linha do meio, e
# em cada uma o centro, a borda de cima e a de baixo (01/01/2027, o dono: "opções variadas, nas bordas no centro"). O primeiro é o padrão
SPAWNS = {"fundo": (12.0, 15.0), "fundo_cima": (12.0, 3.0), "fundo_baixo": (12.0, 27.0),
          "meio": (28.0, 15.0), "meio_cima": (28.0, 3.0), "meio_baixo": (28.0, 27.0),
          "frente": (44.0, 15.0), "frente_cima": (44.0, 3.0), "frente_baixo": (44.0, 27.0)}
SPAWN = "fundo"


def spawn_at(key: str | None, side: int) -> tuple[float, float]:
    """O ponto na areia de quem começa em `key`. O outro lado (`side` 1) é o espelho: a frente de cada time é a linha do meio."""
    from . import petarena
    x, y = SPAWNS[key or SPAWN]
    return (petarena.FIELD[0] - x if side else x), y


def _team_plan(t: sqlite3.Row | None) -> tuple[list | None, list[str]]:
    """A inscrição antiga gravava só a lista de vagas. Cada ponto acompanha a vaga, mesmo ao reordenar."""
    data = json.loads(t["slots"]) if t is not None else None
    if isinstance(data, dict):
        return data["slots"], data["spawns"]
    return data, [SPAWN] * SLOTS


def _plan(slots: list, spawns: list[str] | None) -> str:
    if spawns is None:
        return json.dumps(slots)
    if len(spawns) != SLOTS or any(p not in SPAWNS for p in spawns):
        raise ValueError(f"Escolha um ponto de partida para cada uma das três vagas: {', '.join(SPAWNS)}.")
    return json.dumps({"slots": slots, "spawns": spawns})


def enroll(con: sqlite3.Connection, user_id: int, slots: list, now: float, spawns: list[str] | None = None) -> str:
    """Inscreve (ou troca) o time: três vagas, cada uma com o número de um bichinho da conta, a build de um robô ou None (a vaga
    vazia, que perde o duelo). A lista vazia tira a inscrição."""
    start = start_of(now)
    if not start - CLOSE - OPEN <= now < start - CLOSE or edition(con, start) is None:
        nxt = start if now < start - CLOSE else start + WEEK
        opens = nxt - CLOSE - OPEN
        raise ValueError(f"A inscrição do {LABEL} abre na terça, {_date(opens)}, às {_clock(opens)}, e fecha na quinta às {_clock(nxt - CLOSE)}.")
    if not slots:
        if not con.execute("DELETE FROM pet_trio_teams WHERE start = ? AND user_id = ?", (int(start), user_id)).rowcount:
            raise ValueError("Sua conta não está inscrita.")
        return f"Sua conta saiu do {LABEL}."
    if len(slots) != SLOTS:
        raise ValueError(f"O time tem {SLOTS} vagas. Deixe vazia a que você não quer usar.")
    names = {e["row"]["id"]: e["row"]["name"] for e in _own(con, user_id, now)}
    filled = [s for s in slots if s is not None]
    for s in filled:
        if isinstance(s, str) and s not in BOTS:
            raise ValueError(f"Esse robô não existe. Os robôs são: {', '.join(BOTS)}.")
        if not isinstance(s, str) and s not in names:
            raise LookupError("Escolha o ativo ou um morador do rancho. Quem está na reserva não veste itens.")
    if len(set(filled)) != len(filled):
        raise ValueError("Cada bichinho e cada robô entra uma vez só no time.")
    if not any(not isinstance(s, str) for s in filled):
        raise ValueError("Pelo menos um dos três precisa ser um bichinho seu.")
    con.execute("INSERT INTO pet_trio_teams(start, user_id, slots) VALUES (?, ?, ?)"
                " ON CONFLICT(start, user_id) DO UPDATE SET slots = excluded.slots", (int(start), user_id, _plan(slots, spawns)))
    who = [BOTS[s] if isinstance(s, str) else names[s] for s in filled]
    from . import pet
    return (f"Time inscrito no {LABEL}: {pet._names(who)}. Eles lutam com os itens e a força que tiverem na quinta às "
            f"{_clock(start - CLOSE)}, e ninguém sai de onde está.")


def set_order(con: sqlite3.Connection, user_id: int, order: list[int], now: float, spawns: list[str] | None = None) -> str:
    """A ordem do time na próxima rodada: as vagas (0, 1 e 2) na ordem em que lutam. Vale até a hora da rodada."""
    start = start_of(now)
    m = _next_match(con, start, user_id)
    if m is None:
        raise ValueError(f"Sua conta não tem confronto marcado no {LABEL}.")
    at = round_at(start, m["round"])
    if now >= at:
        raise ValueError(f"A rodada das {_clock(at)} já começou. Escolha a ordem da próxima quando ela aparecer.")
    if (order or spawns is None) and sorted(order) != list(range(SLOTS)):
        raise ValueError("A ordem leva as três vagas do time (0, 1 e 2), cada uma uma vez.")
    if spawns is not None:
        slots, _ = _team_plan(team(con, start, user_id))
        con.execute("UPDATE pet_trio_teams SET slots = ? WHERE start = ? AND user_id = ?",
                    (_plan(slots, spawns), int(start), user_id))
        if not order:
            return "Posições salvas. A ordem será sorteada." if not m["a_order" if m["a_user"] == user_id else "b_order"] else "Posições salvas."
    side = "a" if m["a_user"] == user_id else "b"
    con.execute(f"UPDATE pet_trio_matches SET {side}_order = ? WHERE start = ? AND round = ? AND idx = ?",
                (json.dumps(order), m["start"], m["round"], m["idx"]))
    return f"Ordem salva para a rodada das {_clock(at)}."


def _next_match(con: sqlite3.Connection, start: float, user_id: int) -> sqlite3.Row | None:
    return con.execute("SELECT * FROM pet_trio_matches WHERE start = ? AND ? IN (a_user, b_user) AND done IS NULL ORDER BY round LIMIT 1",
                       (int(start), user_id)).fetchone()


# --- a tabela e os confrontos -------------------------------------------------------------------------------------------------

def standing(con: sqlite3.Connection, start: float) -> list[dict]:
    """A tabela, do 1º ao último: os pontos, os confrontos vencidos e os duelos vencidos por bichinho da conta. No empate, o time
    mais forte na inscrição vem antes. `rivals` são os adversários, na ordem (0: o time de robôs)."""
    out = {r["user_id"]: {"user": r["user_id"], "points": 0, "wins": 0, "duels": 0, "played": 0, "power": r["power"], "rivals": []}
           for r in con.execute("SELECT user_id, power FROM pet_trio_teams WHERE start = ? AND snap IS NOT NULL", (int(start),))}
    for m in con.execute("SELECT * FROM pet_trio_matches WHERE start = ? AND done IS NOT NULL ORDER BY round, idx", (int(start),)):
        duels = json.loads(m["duels"])
        for side, uid, other in ((0, m["a_user"], m["b_user"]), (1, m["b_user"], m["a_user"])):
            t = out.get(uid)
            if t is None:
                continue
            own = sum(d["winner"] == side and not d["robot"][side] for d in duels)
            won = m["winner"] == side
            t["duels"] += own
            t["wins"] += won
            t["points"] += DUEL_POINTS * own + WIN_POINTS * won
            t["played"] += 1
            t["rivals"].append(other)
    return sorted(out.values(), key=lambda t: (-t["points"], -t["wins"], -t["power"], t["user"]))


def pair(table: list[dict], final: bool = False) -> list[tuple[int, int]]:
    """Os confrontos da próxima rodada: cada um com o vizinho mais perto na tabela que não foi o último adversário dele. Com número
    ímpar, o mais baixo que menos enfrentou os robôs fica com o time deles (0). Na `final`, o 1º e o 2º lutam entre si."""
    order = [t["user"] for t in table]
    info = {t["user"]: t for t in table}
    last = {u: (t["rivals"] or [None])[-1] for u, t in info.items()}
    out = []
    if final and len(order) >= 2:
        out.append((order[0], order[1]))
        order = order[2:]
    house = None
    if len(order) % 2:
        house = min(reversed(order), key=lambda u: info[u]["rivals"].count(0))
        order.remove(house)

    def match(left: list[int]) -> list[tuple[int, int]] | None:
        if not left:
            return []
        for other in left[1:]:
            if last[left[0]] != other:
                rest = match([u for u in left[1:] if u != other])
                if rest is not None:
                    return [(left[0], other), *rest]
        return None

    # o vizinho repetido só quando não há outro jeito (duas contas): quem sobra, de dois em dois
    out += match(order) or list(zip(order[::2], order[1::2]))
    return out + ([(house, 0)] if house is not None else [])


def _rng(ed: sqlite3.Row, *key) -> random.Random:
    """O sorteio do torneio sai da semente guardada, que ninguém vê: a ordem sorteada não se adivinha pelo código."""
    return random.Random(":".join(map(str, (ed["seed"], *key))))


def _draw(con: sqlite3.Connection, ed: sqlite3.Row, n: int) -> list[tuple[int, int]]:
    """Marca os confrontos da rodada `n`."""
    pairs = pair(standing(con, ed["start"]), final=n == ROUNDS)
    for i, (a, b) in enumerate(pairs):
        house = json.dumps(_rng(ed, "casa", n).sample(list(BOTS), SLOTS)) if b == 0 else None
        con.execute("INSERT INTO pet_trio_matches(start, round, idx, a_user, b_user, house) VALUES (?, ?, ?, ?, ?, ?)", (ed["start"], n, i, a, b, house))
    return pairs


# --- a luta -------------------------------------------------------------------------------------------------------------------

def _lineup(con: sqlite3.Connection, ed: sqlite3.Row, m: sqlite3.Row, side: str) -> list[dict | None]:
    """Os três de um lado, na ordem em que lutam (a escolhida ou a sorteada): a foto de cada bichinho ou o robô."""
    uid, robots = m[f"{side}_user"], json.loads(ed["robots"])
    t = team(con, ed["start"], uid) if uid else None
    _, spawns = _team_plan(t)
    if uid:
        slots = json.loads(t["snap"]) if t is not None else [None] * SLOTS
    else:
        slots = json.loads(m["house"])
    order = json.loads(m[f"{side}_order"]) if m[f"{side}_order"] else _rng(ed, "ordem", m["round"], uid, m["idx"]).sample(range(SLOTS), SLOTS)
    out = []
    for i in order:
        s = slots[i]
        out.append(None if s is None else (bot(s, robots, ed["closed"], uid) | {"robot": s} if isinstance(s, str) else s) | {"slot": i, "spawn": spawns[i]})
    return out


def _duel(a: dict, b: dict, now: float, salt: int) -> dict:
    """Um duelo, um contra um, sem volta: quem cai perde. Devolve quem venceu (0, 1 ou None) e a luta inteira."""
    from . import petarena
    fighters = [petarena.fighter(x["row"], x["state"], x["items"], now) for x in (a, b)]
    for i, entry in enumerate((a, b)):
        fighters[i]["spot"] = spawn_at(entry.get("spawn"), i)
    winners, replay = petarena.brawl(fighters, [0, 1], now, salt, last=True, hunt=True)
    return {"winner": winners[0] if winners else None, "fighters": fighters, "replay": replay}


def _play(con: sqlite3.Connection, ed: sqlite3.Row, m: sqlite3.Row) -> list[dict]:
    """Os três duelos de um confronto, só a conta (nada é gravado). A vaga vazia perde sem luta."""
    left, right = _lineup(con, ed, m, "a"), _lineup(con, ed, m, "b")
    out = []
    for k, (a, b) in enumerate(zip(left, right)):
        d = {"pair": (a, b), "robot": [bool(x and x.get("robot")) for x in (a, b)], "winner": None, "fight": None}
        if a and b:
            d["fight"] = _duel(a, b, ed["closed"], _rng(ed, "duelo", m["round"], m["idx"], k).randrange(2 ** 31))
            d["winner"] = d["fight"]["winner"]
        elif a or b:
            d["winner"] = 0 if a else 1
        out.append(d)
    return out


def _side(entry: dict | None) -> dict | None:
    """Quem lutou, para a tabela do confronto: a vaga, o nome e a build do robô ou o número do bichinho."""
    if entry is None:
        return None
    return {"slot": entry["slot"], "name": entry["row"]["name"], "robot": entry.get("robot"), "pet": entry["row"]["id"] or None}


def _store(con: sqlite3.Connection, ed: sqlite3.Row, m: sqlite3.Row, duels: list[dict], now: float) -> dict:
    """Grava um confronto: cada luta com a reprise, o que cada bichinho aprendeu e o resultado."""
    from . import pet, petarena, petfighter
    log = []
    for d in duels:
        battle, hurt, lasted = None, None, None
        if d["fight"]:
            fs, replay, sides = d["fight"]["fighters"], d["fight"]["replay"], [0, 1]
            people = [(x["row"], x["state"], False) for x in d["pair"]]
            snaps = pet._snaps(fs, [pet.stage_of(st["xp"])[0] for _, st, _ in people], sides)
            for s, x in zip(snaps, d["pair"]):
                if x.get("robot"):
                    s["robot"] = x["robot"]
            w = d["winner"]
            battle = con.execute("INSERT INTO pet_battles(at, a_pet, b_pet, a_user, b_user, winner, log) VALUES (?, ?, ?, ?, ?, ?, ?)", (
                pet._iso(now), people[0][0]["id"], people[1][0]["id"], m["a_user"], m["b_user"], "r",
                json.dumps({"fighters": snaps, "place": pet.ARENA, "replay": replay, "winners": [] if w is None else [w],
                            "users": sorted(u for u in (m["a_user"], m["b_user"]) if u), "round": 1, "trios": ed["start"],
                            "sheets": pet._round_sheets(fs, people, sides), "combat": petarena.combat(replay, 2),
                            "pace": pet.arena_pace(replay, 2), "motor": petfighter.stage()}))).lastrowid
            hurt, lasted = [round(sum(c["dealt"].values())) for c in petarena.combat(replay, 2)], round(replay["time"], 1)
            for i, x in enumerate(d["pair"]):
                if not x.get("robot"):
                    _learn(con, x, fs, i, d, now)
        log.append({"winner": d["winner"], "robot": d["robot"], "battle": battle, "dano": hurt, "s": lasted, "a": _side(d["pair"][0]), "b": _side(d["pair"][1])})
    won = [sum(d["winner"] == side for d in log) for side in (0, 1)]
    winner = None if won[0] == won[1] else int(won[1] > won[0])
    con.execute("UPDATE pet_trio_matches SET duels = ?, winner = ?, done = ? WHERE start = ? AND round = ? AND idx = ?",
                (json.dumps(log), winner, now, m["start"], m["round"], m["idx"]))
    return {"won": won, "winner": winner}


def _learn(con: sqlite3.Connection, entry: dict, fighters: list[dict], i: int, duel: dict, now: float) -> None:
    """O que o duelo deixa no bichinho de verdade: a lição de uma rodada da Arena (`pet.ROUND_LEARN`) e, contra outro
    bichinho, só os momentos bons (`petmoments.after_cycle`). A derrota não tira nada nem conta para Marca."""
    from . import pet, petbehavior, petmoments
    row = con.execute("SELECT * FROM pets WHERE id = ? AND retired_at IS NULL", (entry["row"]["id"],)).fetchone()
    if row is None:
        return
    active = row["stash"] is None
    st = pet._open(row, now) if active else pet._stored(row, now)
    if st.get("dead"):
        return
    pet._learn_fight(row, st, "arena", fighters[i], duel["winner"] == i, pet.ROUND_LEARN, now)
    petbehavior.note_fight(st, fighters[i].get("seen") or {}, now, "arena")
    if not duel["robot"][1 - i]:
        pet._moment_opened(con, row, petmoments.after_cycle(st, i, duel["fight"]["replay"], [f["rating"] for f in fighters],
                                                            [f["row"]["name"] for f in fighters], duel["winner"], now), st, now)
    if active:
        pet._save(con, row, st, now)
    else:
        pet._moment_diary(con, row, st, now)
        con.execute("UPDATE pets SET state = ? WHERE id = ?", (json.dumps(st), row["id"]))


# --- o andar do torneio (na agenda do servidor, a cada 30 s) --------------------------------------------------------------------

def advance(con: sqlite3.Connection, now: float) -> int:
    """Abre a inscrição, avisa quem não se inscreveu, fecha com a foto de cada time e luta as rodadas que já deram a hora (com o
    servidor parado, as que faltaram saem em ordem). Cada passo tem um dono só: quem marca a linha primeiro. Devolve
    quantos avisos saíram."""
    sent = 0
    start = start_of(now)
    if start - CLOSE - OPEN <= now < start - CLOSE and edition(con, start) is None:
        robots = median_robots(con, now)
        with con:
            con.execute("INSERT OR IGNORE INTO pet_trios(start, seed, robots) VALUES (?, ?, ?)",
                        (int(start), random.SystemRandom().randrange(2 ** 53), json.dumps(robots)))
    lift_robots(con, now)
    for ed in con.execute("SELECT * FROM pet_trios WHERE finished IS NULL AND start - ? <= ? ORDER BY start", (CLOSE + WARN, now)).fetchall():
        if now < ed["start"] - CLOSE:
            sent += _warn(con, ed)
            continue
        if ed["closed"] is None:
            sent += _close(con, ed, now)
        while (ed := edition(con, ed["start"]))["finished"] is None and now >= round_at(ed["start"], ed["round"] + 1):
            got = _round(con, ed, ed["round"] + 1, now)
            if got is None:
                break
            sent += got
    return sent


def _tell(con: sqlite3.Connection, user_id: int, text: str) -> int:
    notify.add(con, user_id, "pet", text, link=LINK)
    return 1


def _warn(con: sqlite3.Connection, ed: sqlite3.Row) -> int:
    from . import pet
    sent = 0
    with con:
        if not con.execute("UPDATE pet_trios SET warned = 1 WHERE start = ? AND warned = 0", (ed["start"],)).rowcount:
            return 0
        for r in con.execute(f"SELECT DISTINCT user_id FROM pets WHERE {pet.LIVE} AND user_id NOT IN"
                             " (SELECT user_id FROM pet_trio_teams WHERE start = ?)", (ed["start"],)).fetchall():
            sent += _tell(con, r["user_id"], f"A inscrição do {LABEL} fecha às {_clock(ed['start'] - CLOSE)}. Monte um time de três: "
                                             "faltou bichinho, um robô completa. Todo time inscrito leva um baú.")
    return sent


def _close(con: sqlite3.Connection, ed: sqlite3.Row, now: float) -> int:
    """Fecha a inscrição: a foto de cada time e os confrontos da primeira rodada. Quem morreu ou foi solto deixa a vaga vazia."""
    from . import pet
    sent = 0
    with con:
        if not con.execute("UPDATE pet_trios SET closed = ? WHERE start = ? AND closed IS NULL", (now, ed["start"])).rowcount:
            return 0
        ed = edition(con, ed["start"])
        robots = json.loads(ed["robots"])
        for t in con.execute("SELECT * FROM pet_trio_teams WHERE start = ?", (ed["start"],)).fetchall():
            snap, power = [], 0.0
            slots, _ = _team_plan(t)
            for s in slots:
                if s is None or isinstance(s, str):
                    snap.append(s)
                    power += robots["power"] if s else 0
                    continue
                row = con.execute("SELECT * FROM pets WHERE id = ? AND user_id = ? AND retired_at IS NULL", (s, t["user_id"])).fetchone()
                st = None if row is None else pet._open(row, now) if row["stash"] is None else pet._stored(row, now)
                if st is None or st.get("dead"):
                    snap.append(None)
                    continue
                entry = _entry(con, row, st)
                entry["power"] = round(_power(entry, now))
                snap.append(entry)
                power += entry["power"]
            con.execute("UPDATE pet_trio_teams SET snap = ?, power = ? WHERE start = ? AND user_id = ?",
                        (json.dumps(snap), power, ed["start"], t["user_id"]))
        pairs = _draw(con, ed, 1)
        if not pairs:
            con.execute("UPDATE pet_trios SET finished = ? WHERE start = ?", (now, ed["start"]))
        for uid, other in _both(pairs):
            sent += _tell(con, uid, f"{LABEL}: às {_clock(ed['start'])}, o seu time enfrenta {_rival(con, other)}. Veja os três dele e escolha a sua ordem.")
    return sent


def _both(pairs: list[tuple[int, int]]) -> list[tuple[int, int]]:
    return [(u, v) for a, b in pairs for u, v in ((a, b), (b, a)) if u]


def _rival(con: sqlite3.Connection, user_id: int) -> str:
    """O adversário numa frase: o @ da conta, ou os robôs."""
    from . import auth
    if not user_id:
        return "um time de Tampinhas, os robôs do Professor Apito"
    u = auth.get_user(con, user_id)
    return f"o time de @{u.handle}" if u and u.handle else "o time de outra conta"


def _round(con: sqlite3.Connection, ed: sqlite3.Row, n: int, now: float) -> int | None:
    """Luta a rodada `n` e marca a próxima. A conta sai fora da transação (o banco não espera a luta), e só uma vale."""
    from . import pet
    matches = con.execute("SELECT * FROM pet_trio_matches WHERE start = ? AND round = ? ORDER BY idx", (ed["start"], n)).fetchall()
    played = [_play(con, ed, m) for m in matches]
    sent = 0
    with con:
        if not con.execute("UPDATE pet_trios SET round = ? WHERE start = ? AND round = ?", (n, ed["start"], n - 1)).rowcount:
            return None
        results = {}
        for m, duels in zip(matches, played):
            got = _store(con, ed, m, duels, now)
            for side, uid in enumerate((m["a_user"], m["b_user"])):
                if uid:
                    word = "empatou" if got["winner"] is None else "venceu" if got["winner"] == side else "perdeu"
                    results[uid] = f"O seu time {word} por {got['won'][side]} a {got['won'][1 - side]} contra {_rival(con, m['b_user'] if side == 0 else m['a_user'])}."
        if n < ROUNDS:
            at = _clock(round_at(ed["start"], n + 1))
            for uid, other in _both(_draw(con, ed, n + 1)):
                results[uid] = f"{results.get(uid, '')} Às {at}, {'a final: ' if _is_final(con, ed, n + 1, uid) else ''}ele enfrenta {_rival(con, other)}. Escolha a ordem.".strip()
        else:
            con.execute("UPDATE pet_trios SET finished = ? WHERE start = ?", (now, ed["start"]))
            table = [t["user"] for t in standing(con, ed["start"])]
            champ = champion(con, ed["start"])
            _fix_prizes(con, ed["start"])
            for i, uid in enumerate(table):
                end = "Sua conta é a campeã!" if uid == champ else f"A conta terminou em {i + 1}º de {len(table)}."
                results[uid] = f"{results.get(uid, '')} {end} O baú está na Arena.".strip()
        for uid, text in results.items():
            sent += _tell(con, uid, f"{LABEL}: {text}")
            row = pet.active(con, uid)
            if row is not None:
                pet._event(con, row, "fight", f"{LABEL}, rodada {n}. {text}", now)
    return sent


def _is_final(con: sqlite3.Connection, ed: sqlite3.Row, n: int, user_id: int) -> bool:
    if n != ROUNDS:
        return False
    m = con.execute("SELECT * FROM pet_trio_matches WHERE start = ? AND round = ? AND idx = 0", (ed["start"], n)).fetchone()
    return m is not None and bool(m["b_user"]) and user_id in (m["a_user"], m["b_user"])


def champion(con: sqlite3.Connection, start: float) -> int | None:
    """Quem venceu a final; no empate (só com vaga vazia), quem está na frente na tabela. Sem duas contas, ninguém."""
    m = con.execute("SELECT * FROM pet_trio_matches WHERE start = ? AND round = ? AND idx = 0 AND done IS NOT NULL", (int(start), ROUNDS)).fetchone()
    if m is None or not m["a_user"] or not m["b_user"]:
        return None
    if m["winner"] is not None:
        return m["b_user"] if m["winner"] else m["a_user"]
    return next(t["user"] for t in standing(con, start) if t["user"] in (m["a_user"], m["b_user"]))


# --- o prêmio -----------------------------------------------------------------------------------------------------------------

def prize(share: float, grade: int) -> dict:
    """O baú da Noite da Arena pela parte dos pontos do 1º, sem a metade da defesa (aqui ninguém deixa de defender)."""
    from . import petnoite
    return petnoite.prize(share, grade)


def _fix_prizes(con: sqlite3.Connection, start: float) -> None:
    """O baú de cada conta, fixado no fim: o que o resultado mostra é o que ela recebe, abra quando abrir."""
    from . import petlair
    table = standing(con, start)
    for t in table:
        best = con.execute("SELECT MAX(best) FROM pet_defense WHERE user_id = ?", (t["user"],)).fetchone()[0] or 1
        con.execute("UPDATE pet_trio_teams SET prize = ? WHERE start = ? AND user_id = ?",
                    (json.dumps(prize(t["points"] / (table[0]["points"] or 1), petlair.tier_at(best))), int(start), t["user"]))


def titles(con: sqlite3.Connection, user_id: int) -> int:
    from . import petnoite
    return petnoite._mat(con, user_id, CHAMP_KEY)


def settle(con: sqlite3.Connection, row: sqlite3.Row, state: dict, now: float) -> bool:
    """O baú dos torneios que acabaram e ainda não pagaram esta conta (até `BACK` para trás), no bichinho vivo dela, quando a
    pessoa o abre: uma vez por torneio."""
    from . import pet, petchest, petgear, petnoite
    uid, paid = row["user_id"], False
    for t in con.execute("SELECT t.start, t.prize FROM pet_trio_teams t JOIN pet_trios e ON e.start = t.start WHERE t.user_id = ? AND t.paid IS NULL"
                         " AND t.snap IS NOT NULL AND e.finished IS NOT NULL AND e.finished > ? ORDER BY t.start", (uid, now - BACK)).fetchall():
        if not con.execute("UPDATE pet_trio_teams SET paid = ? WHERE start = ? AND user_id = ? AND paid IS NULL", (now, t["start"], uid)).rowcount:
            continue
        table = standing(con, t["start"])
        mine = next(x for x in table if x["user"] == uid)
        p = json.loads(t["prize"])
        state["coins"] += p["coins"]
        petgear.flow(con, uid, "moedas", p["coins"], SRC)
        petgear.give(con, uid, "po", p["po"], SRC)
        petgear.give(con, uid, "pedra", p["pedra"], SRC)
        data = {"coins": p["coins"], "mats": {"po": p["po"], "pedra": p["pedra"]},
                "trios": {"day": _date(t["start"]), "points": mine["points"], "wins": mine["wins"], "rank": table.index(mine) + 1, "of": len(table)}}
        text = f"O {LABEL} de {_date(t['start'])} pagou: {p['coins']} moedas, {p['po']} de pó de forja e uma pedra de proteção."
        if champion(con, t["start"]) == uid:
            petnoite._set_mat(con, uid, CHAMP_KEY, titles(con, uid) + 1)
            data["trios"].update(champion=True, titles=titles(con, uid))
            text += f" A conta foi a campeã (a {data['trios']['titles']}ª vez)."
        petchest.league(con, uid, now, data)
        pet._event(con, row, "fight", text, now)
        paid = True
    return paid


# --- a página e o token ---------------------------------------------------------------------------------------------------------

def _iso(ts: float) -> str:
    from . import petdefense
    return petdefense._iso(ts)


def _last(con: sqlite3.Connection, now: float) -> sqlite3.Row | None:
    """O último torneio que acabou e teve time (até `BACK`)."""
    return con.execute("SELECT * FROM pet_trios WHERE finished IS NOT NULL AND finished > ? AND round > 0 ORDER BY start DESC LIMIT 1",
                       (now - BACK,)).fetchone()


def phase(ed: sqlite3.Row | None, start: float, now: float) -> str:
    """`fechado` (antes da inscrição), `inscricao`, `rodadas` ou `fim`."""
    if ed is not None and ed["finished"] is not None:
        return "fim"
    if now >= start - CLOSE:
        return "rodadas" if ed is not None and ed["closed"] is not None else "fechado"
    return "inscricao" if ed is not None else "fechado"


def brief(con: sqlite3.Connection, user_id: int, now: float, *, start: float | None = None) -> dict:
    """O resumo para o cartão da Arena (vai em todo `GET /api/pet`): em que pé está, o seu próximo confronto e o último
    campeão."""
    from . import auth, feed
    start = start if start is not None else start_of(now)
    ed = edition(con, start)
    t, m = team(con, start, user_id), _next_match(con, start, user_id)
    out = {"label": LABEL, "phase": phase(ed, start, now), "opens_at": _iso(start - CLOSE - OPEN), "closes_at": _iso(start - CLOSE),
           "starts_at": _iso(start), "ends_at": _iso(start + STAY), "enrolled": t is not None, "titles": titles(con, user_id),
           "teams": con.execute("SELECT COUNT(*) FROM pet_trio_teams WHERE start = ?", (int(start),)).fetchone()[0],
           "next": {"round": m["round"], "at": _iso(round_at(start, m["round"])), "ordered": bool(m["a_order" if m["a_user"] == user_id else "b_order"]),
                    "final": ed is not None and _is_final(con, ed, m["round"], user_id)} if m else None, "last": None}
    last = _last(con, now)
    if last is not None:
        champ = champion(con, last["start"])
        table = [x["user"] for x in standing(con, last["start"])]
        u = auth.get_user(con, user_id)
        seen = (feed.visible(con, u) if u else set()) | {user_id}
        out["last"] = {"day": _date(last["start"]), "mine": table.index(user_id) + 1 if user_id in table else None, "of": len(table),
                       "champion": feed._person(con, champ, {}) if champ in seen else None, "me": champ == user_id}
    return out


def _card(entry: dict | str | None, slot: int, robots: dict) -> dict | None:
    """Um do time para a página: o desenho, o elemento, a build, o nível e o Poder."""
    from . import petart, petlean, petpower, petrobo, pettalents
    if entry is None:
        return None
    from . import pet
    if isinstance(entry, str):
        return {"slot": slot, "robot": entry, "name": BOTS[entry], "element": "neutro", "element_label": pet.ELEMENTS["neutro"]["label"], "build": entry, "level": robots["level"],
                "power": robots["power"], "sprite": petrobo.sprite(entry, ("idle",))}
    row, st = entry["row"], entry["state"]
    f = pet._snaps([{"row": row, "state": st, "item": entry["items"], "element": row["element"], "element2": st.get("element2"),
                     "hp_max": 0, "reach": 0}], [pet.stage_of(st["xp"])[0]], [0])[0]
    return {"slot": slot, "pet": row["id"], "name": row["name"], "element": row["element"], "element2": st.get("element2"),
            "element_label": " e ".join(pet.ELEMENTS[e]["label"] for e in (row["element"], st.get("element2")) if e), "build": pettalents.lean(st), "level": pet.level_of(st["xp"]), "power": entry["power"],
            "sprite": petart.sprite(f["seed"], f["element"], f["stage"], f["form"], ("idle",), f["style"], f["form2"], f["element2"], f["body"],
                                    f["shiny"], f["gear"], f["rarity"], f["quirks"], f["marks"], f["origin"])}


def _cards(slots: list, robots: dict) -> list:
    return [_card(s, i, robots) for i, s in enumerate(slots)]


def _result(con: sqlite3.Connection, ed: sqlite3.Row, user_id: int, seen: set, people: dict) -> dict:
    """O pós-evento, igual para todos: o pódio com os times, todos os confrontos com a reprise (a final também para quem não chegou
    nela) e os destaques. De quem a conta não vê não sai nome, bichinho nem reprise, como na Noite da Arena."""
    from . import feed
    table, champ, robots = [t["user"] for t in standing(con, ed["start"])], champion(con, ed["start"]), json.loads(ed["robots"])
    person = lambda uid: feed._person(con, uid, people) if uid in seen else None
    games, tally, fast, finalists = [], {}, None, []
    for m in con.execute("SELECT * FROM pet_trio_matches WHERE start = ? AND done IS NOT NULL ORDER BY round, idx", (ed["start"],)):
        users, house = (m["a_user"], m["b_user"]), m["house"] is not None
        shown = [u in seen or not u and house for u in users]  # o time de robôs não esconde nada; a conta excluída, sim
        final = _is_final(con, ed, m["round"], m["a_user"])
        if final:
            finalists = list(users)
        duels = []
        for d in json.loads(m["duels"]):
            duels.append({"winner": d["winner"], "names": [None if s is None else s["name"] if ok else "" for s, ok in zip((d["a"], d["b"]), shown)],
                          "battle": d["battle"] if all(shown) or user_id in users else None})
            if not d["battle"]:
                continue
            for i, s in enumerate((d["a"], d["b"])):
                if d["robot"][i] or not users[i]:
                    continue
                who = tally.setdefault((users[i], s["pet"]), {"name": s["name"], "vitorias": 0, "dano": 0})
                who["dano"] += d["dano"][i]
                if d["winner"] == i:
                    who["vitorias"] += 1
                    if fast is None or d["s"] < fast[0]:
                        fast = (d["s"], (users[i], s["pet"]))
        games.append({"round": m["round"], "final": final, "winner": m["winner"], "duels": duels,
                      "sides": [{"owner": person(u) if u else None, "me": u == user_id, "robots": not u and house} for u in users]})
    tops = []
    for key in ("vitorias", "dano"):
        best = max(tally, key=lambda k: (tally[k][key], -table.index(k[0]) if k[0] in table else -len(table)), default=None)
        if best and tally[best][key]:
            tops.append((key, tally[best][key], best))
    if fast:
        tops.append(("rapido", fast[0], fast[1]))
    podium = []
    if champ is not None:  # o título é da final: o vice é quem a perdeu, e o 3º, o melhor dos outros na tabela
        for i, uid in enumerate([champ, *(u for u in finalists if u != champ), *(u for u in table if u not in finalists)][:3]):
            row = team(con, ed["start"], uid)
            podium.append({"rank": i + 1, "owner": person(uid), "me": uid == user_id, "champion": not i,
                           "team": _cards(json.loads(row["snap"]), robots) if uid in seen and row is not None else []})
    return {"podium": podium, "games": games,
            "highlights": [{"key": k, "value": v, "name": tally[w]["name"] if w[0] in seen else None, "owner": person(w[0]), "me": w[0] == user_id} for k, v, w in tops]}


def watch(con: sqlite3.Connection, log: dict, user) -> bool:
    """Se quem não lutou pode ver a reprise: o torneio acabou, e a conta vê os dois lados (`feed.visible`)."""
    from . import feed
    ed = edition(con, log["trios"]) if log.get("trios") else None
    return ed is not None and ed["finished"] is not None and set(log.get("users", [])) <= feed.visible(con, user)


def _chest(con: sqlite3.Connection, ed: sqlite3.Row, user_id: int) -> str:
    """O baú da conta: `ao_abrir` (entra quando ela abrir o bichinho), `fechado` ou `aberto`."""
    if team(con, ed["start"], user_id)["paid"] is None:
        return "ao_abrir"
    shut = con.execute("SELECT 1 FROM pet_chests WHERE user_id = ? AND kind = 'liga' AND opened IS NULL AND json_extract(data, '$.trios.day') = ?",
                       (user_id, _date(ed["start"]))).fetchone()
    return "fechado" if shut else "aberto"


def view(con: sqlite3.Connection, user_id: int, now: float, last: bool = False) -> dict:
    """O torneio inteiro para quem olha: a inscrição (com quem pode ir e os robôs), o próximo confronto (os três do outro time, sem a
    ordem dele), os confrontos da conta com a reprise de cada duelo e a tabela. Fora do dia, o último resultado."""
    from . import auth, feed
    if last:  # O resultado continua disponível durante a inscrição e as rodadas da semana seguinte.
        ed = _last(con, now)
        if ed is None:
            raise ValueError("Ainda não há resultado dos Trios para mostrar.")
        start = ed["start"]
    else:
        start = start_of(now)
        ed = edition(con, start)
    out = brief(con, user_id, now, start=start) | {"rounds": [_iso(round_at(start, n + 1)) for n in range(ROUNDS)], "team": None, "candidates": [], "robots": []}
    out["spawn_options"] = list(SPAWNS)
    step = out["phase"]
    if step == "inscricao":
        robots = json.loads(ed["robots"])
        out["candidates"] = sorted((_card(e | {"power": round(_power(e, now))}, 0, robots) for e in _own(con, user_id, now)), key=lambda c: -c["power"])
        out["robots"] = [_card(b, 0, robots) for b in BOTS]
        t = team(con, start, user_id)
        out["team"], out["spawns"] = _team_plan(t)
        return out
    shown = ed if step == "rodadas" or step == "fim" and ed["round"] else _last(con, now)
    if shown is None:
        return out
    robots = json.loads(shown["robots"])
    u = auth.get_user(con, user_id)
    people, seen = {}, (feed.visible(con, u) if u else set()) | {user_id}
    champ = champion(con, shown["start"])
    out["day"] = _date(shown["start"])
    out["table"] = [{"rank": i + 1, "owner": feed._person(con, t["user"], people) if t["user"] in seen else None, "me": t["user"] == user_id,
                     "points": t["points"], "wins": t["wins"], "duels": t["duels"], "played": t["played"], "champion": t["user"] == champ}
                    for i, t in enumerate(standing(con, shown["start"]))]
    if shown["finished"] is not None:
        out |= _result(con, shown, user_id, seen, people)
        prizes = {r["user_id"]: json.loads(r["prize"]) for r in con.execute(
            "SELECT user_id, prize FROM pet_trio_teams WHERE start = ? AND prize IS NOT NULL", (shown["start"],))}
        for t, row in zip(standing(con, shown["start"]), out["table"]):
            row["prize"] = prizes.get(t["user"]) if t["user"] in seen else None
    mine = team(con, shown["start"], user_id)
    if mine is None or mine["snap"] is None:
        return out
    out["team"] = _cards(json.loads(mine["snap"]), robots)
    _, out["spawns"] = _team_plan(mine)
    if shown["finished"] is not None:
        out["chest"] = _chest(con, shown, user_id)
    out["matches"] = []
    for m in con.execute("SELECT * FROM pet_trio_matches WHERE start = ? AND ? IN (a_user, b_user) ORDER BY round", (shown["start"], user_id)):
        side = 0 if m["a_user"] == user_id else 1
        other = m["b_user"] if side == 0 else m["a_user"]
        item = {"round": m["round"], "at": _iso(round_at(shown["start"], m["round"])), "final": _is_final(con, shown, m["round"], user_id),
                "rival": feed._person(con, other, people) if other else None, "robots": m["house"] is not None}
        if m["done"] is None:  # os três dele, do mais forte para o mais fraco: a ordem ninguém vê
            t = team(con, shown["start"], other) if other else None
            slots = json.loads(m["house"]) if not other else json.loads(t["snap"]) if t is not None else []
            item["foes"] = sorted((c for c in _cards(slots, robots) if c), key=lambda c: -c["power"])
            for c in item["foes"]:
                c.pop("slot")
            item["order"] = json.loads(m["ab"[side] + "_order"] or "null")
        else:
            item["winner"] = None if m["winner"] is None else m["winner"] == side
            item["duels"] = [{"won": None if d["winner"] is None else d["winner"] == side, "mine": d["ab"[side]], "foe": d["ba"[side]],
                              "battle": d["battle"], "point": d["winner"] == side and not d["robot"][side]} for d in json.loads(m["duels"])]
        out["matches"].append(item)
    return out


def forget(con: sqlite3.Connection, user_id: int) -> None:
    """A conta excluída sai do torneio. Nos confrontos que faltam, os robôs entram no lugar dela."""
    for m in con.execute("SELECT m.*, e.seed FROM pet_trio_matches m JOIN pet_trios e ON e.start = m.start WHERE ? IN (m.a_user, m.b_user)", (user_id,)).fetchall():
        side = "a" if m["a_user"] == user_id else "b"
        other = m["b_user"] if side == "a" else m["a_user"]
        where = (m["start"], m["round"], m["idx"])
        if m["done"] is None and not other:  # contra os robôs: o confronto não existe mais
            con.execute("DELETE FROM pet_trio_matches WHERE start = ? AND round = ? AND idx = ?", where)
        elif m["done"] is None:  # quem fica passa para o lado `a`, que é onde o outro time pode ser o dos robôs
            order = m["b_order"] if side == "a" else m["a_order"]
            house = json.dumps(random.Random(f"{m['seed']}:casa:{m['round']}:{m['idx']}").sample(list(BOTS), SLOTS))
            con.execute("UPDATE pet_trio_matches SET a_user = ?, b_user = 0, a_order = ?, b_order = NULL, house = ? WHERE start = ? AND round = ? AND idx = ?",
                        (other, order, house, *where))
        else:
            con.execute(f"UPDATE pet_trio_matches SET {side}_user = 0 WHERE start = ? AND round = ? AND idx = ?", where)
    con.execute("DELETE FROM pet_trio_teams WHERE user_id = ?", (user_id,))
