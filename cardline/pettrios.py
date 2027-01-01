"""O Torneio dos Trios: toda quinta, o time de três bichinhos de uma conta contra o de outra, os seis na areia ao mesmo tempo.

O pedido do dono (25/12/2026): "quero mais um de arena, esse vai ser de time exemplo 3* e você monta com seus personagens que você
tem"; e "vai ter bichinhos robos que são medianos pra quem quiser usar eles no lugar dos seus [...] ou até mesmo pra quando não tiver
dois times pra fechar a batalha um é só de robô". A estreia (31/12/2026) saiu em três duelos de um contra um, e em 01/01/2027 ele
corrigiu: "ele é de times 3x3 (a ideia é composição de times) e não de 1x1".

**O time:** três vagas. Cada uma leva um bichinho da conta (o ativo ou um morador) ou um dos quatro robôs (`BOTS`, os
Tampinhas, um por build); pelo menos um é da conta, e robô não se repete. A inscrição abre na terça às 11h e fecha meia hora antes da
primeira rodada. Quem luta é a foto da ficha e dos itens naquela hora (`snap`): ninguém sai da defesa, da expedição nem do ofício.

**O ponto de partida:** cada um começa num dos nove pontos da metade do time (`SPAWNS`: no fundo, no meio ou na frente, e em cada
fileira no centro ou numa das bordas); o outro lado é o espelho. Vale até a hora da rodada, e o adversário só vê na luta.

**A rodada:** são cinco, de dez em dez minutos, das 20h às 20h40 (até 01/01/2027, das 13h às 21h: "levou bastante tempo"). Cada conta vê
os três do outro time e ajusta os pontos. A luta é a da Arena (`petarena.brawl`, com `team`): os aliados se curam, se cobrem e fazem
combo, quem cai não volta, e vence o time que ficar com alguém em pé. Passado o tempo, a areia fecha.

**Ao vivo:** na hora, a luta é calculada e guardada (`_open`), e começa na tela `LEAD` segundos depois, no mesmo segundo para os dois. O
placar, a tabela, o aviso e o próximo confronto só saem quando ela acaba (`_round`).

**A tabela:** cada rival derrubado vale 1 ponto, e vencer o confronto vale mais 1. O rival que só os robôs derrubaram não dá ponto.
Os adversários são os vizinhos na tabela, sem repetir o último. Na última rodada, o 1º e o 2º fazem a final: quem vence é o
campeão. Com número ímpar de contas, quem sobra enfrenta um time só de robôs, que não entra na tabela.

**Os robôs** são iguais para todos: o nível e o Poder do meio dos três melhores bichinhos de cada conta que jogou na semana,
fixados quando a inscrição abre (`robots`), e nunca abaixo do piso (`BOT_FLOOR`: nível 100 e Poder 1.500, pedido do dono em
29/12/2026, "pelo menos lvl 100 e 1500 de poder").

**O prêmio** é o baú da Noite da Arena pela parte dos pontos do 1º (`petnoite.prize`, sem a metade da defesa); até quem perde
tudo leva. O pódio leva o baú inteiro várias vezes, com mais pedras e os fragmentos de uma relíquia (`PODIUM`, o dono, 01/01/2027: a do
1º estava "extremamente desapontadora"). O campeão ganha o título, contado no cartão da Arena.

**O sorteio** é o dos outros eventos da semana (o dono: "quando atinge uma certa quantidade sorteia algo (pensei que seria em uma arma)
entre todos"): um por torneio, entre todos os times, com a mesma chance. Se os pontos somados de todos chegam a `GOAL`, sai uma arma
(`petarms`); senão, um item com as chances de sempre, como na Noite e na Hora dos Chefes.

Perder não tira nada: nem alegria, nem saúde, nem desafio do
dia, nem deixa Marca. Cada luta entra em `pet_battles` como rodada da Arena, sem ser ciclo (`round` sem `cycle`): fora da liga
e do placar do dia.
"""

from __future__ import annotations

import json
import math
import random
import sqlite3
import statistics
from datetime import datetime, timedelta, timezone

from . import notify

LABEL = "Torneio dos Trios"
KIND = "trios"
DAY, HOUR, TZ = 3, 20, -3  # a quinta (segunda é 0), a primeira rodada às 20h, no horário de Brasília (UTC-3): fora da hora do chefão de evento
ROUNDS = 5
EVERY = 10 * 60.0  # de uma rodada à outra: a luta (até `petarena.TIME` mais a areia que fecha) e o tempo de ver o próximo time
LEAD = 45.0  # da hora da rodada ao começo da luta: a agenda passa a cada 30 s, e quem abre a Arena vê os times nos pontos antes de começar
END = 5 * 60.0  # da última rodada ao fim do evento, na agenda: a final inteira cabe
STAY = (ROUNDS - 1) * EVERY + END
CLOSE = 30 * 60.0  # a inscrição fecha tanto antes da primeira rodada: dá tempo de ver o adversário e escolher os pontos
OPEN = 56.5 * 3600.0  # e abre tanto antes de fechar (a terça às 11h)
WARN = 3600.0  # o aviso de que a inscrição vai fechar
FROM = datetime(2026, 12, 31, 13, tzinfo=timezone(timedelta(hours=TZ))).timestamp()  # a estreia
# até a estreia, o torneio ia das 13h às 21h, uma rodada a cada duas horas. O que já estava andando nesse horário termina nele
OLD_HOUR, OLD_EVERY = 13, 2 * 3600.0
SHORT_FROM = datetime(2027, 1, 1, tzinfo=timezone(timedelta(hours=TZ))).timestamp()  # o horário de agora vale daqui em diante
BACK = 8 * 86400.0  # até quando o prêmio espera e o resultado aparece (as reprises ficam `pet.ROUND_KEEP`)
TAIL = 4.0  # o resultado sai tantos segundos depois de a última luta da rodada acabar na tela
SLOTS = 3
WIN_POINTS = 1  # vencer o confronto; cada rival derrubado vale `FOE_POINTS`
FOE_POINTS = 1
# o pódio (o dono, 01/01/2027: "pro primeiro 4* o ouro, 3* o pó, 3 pedras e um fragmento, aí precisa ajustar do segundo e terceiro"): do
# 1º ao 3º, quantas vezes as moedas e o pó do baú inteiro, as pedras e os fragmentos de uma relíquia. Os 15 são os do chefão de evento
# para quem fez todo o dano (`petdefense`, 3 + 12 x a parte). Os outros levam o baú de sempre, pela parte dos pontos
PODIUM = ({"coins": 4, "po": 3, "pedra": 3, "frags": 15}, {"coins": 3, "po": 2, "pedra": 2, "frags": 10}, {"coins": 2, "po": 1.5, "pedra": 2, "frags": 5})
GOAL = 50  # a soma dos pontos de todos os times que põe uma arma no sorteio (`scripts/trios_regua.py meta`)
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
    midnight = (day + (DAY - (day + 3) % 7) % 7) * 86400.0 - shift  # 01/01/1970 foi uma quinta (3)
    return max(FROM, midnight + (HOUR if midnight >= SHORT_FROM else OLD_HOUR) * 3600.0)


def _old(start: float) -> bool:
    """Se o torneio é do horário de antes (o das 13h)."""
    return (start + TZ * 3600.0) % 86400 == OLD_HOUR * 3600.0


def every(start: float) -> float:
    return OLD_EVERY if _old(start) else EVERY


def end_of(start: float) -> float:
    return start + (ROUNDS - 1) * OLD_EVERY if _old(start) else start + STAY


def days(t0: float, t1: float) -> list[tuple[float, float]]:
    """Os torneios que cruzam [t0, t1): o começo da primeira rodada e o fim."""
    out, s = [], start_of(t0)
    while s < t1:
        if end_of(s) > t0:
            out.append((s, end_of(s)))
        s = start_of(s + 86400.0)
    return out


def round_at(start: float, n: int) -> float:
    """A hora da rodada `n` (a primeira é a 1)."""
    return start + (n - 1) * every(start)


def _clock(ts: float) -> str:
    at = datetime.fromtimestamp(ts, timezone(timedelta(hours=TZ)))
    return at.strftime("%Hh%M") if at.minute else at.strftime("%Hh")


def clock_at(s: float) -> str:
    """A hora (de Brasília) `s` segundos depois da primeira rodada, para o manual e o guia dos agentes."""
    return _clock(SHORT_FROM + HOUR * 3600.0 + s)


def _date(ts: float) -> str:
    return datetime.fromtimestamp(ts, timezone(timedelta(hours=TZ))).strftime("%d/%m")


# --- o time -----------------------------------------------------------------------------------------------------------------

def _own(con: sqlite3.Connection, user_id: int, now: float) -> list[dict]:
    """Quem pode ir pela conta: o ativo e os moradores vivos, com a ficha e os itens de agora, inteiros (como em todo
    evento, `pet.event_fit`: a fome, a tristeza, o cansaço e a doença não tiram força)."""
    from . import pet, petranch
    a = pet.active(con, user_id)
    rows = ([(a, pet._open(a, now))] if a is not None else []) + [(r, pet._stored(r, now)) for r in petranch.residents(con, user_id)]
    return [_entry(con, r, st) for r, st in rows if not st.get("dead")]


def _entry(con: sqlite3.Connection, row: sqlite3.Row, state: dict) -> dict:
    from . import pet, petgear
    return {"row": {k: row[k] for k in ("id", "user_id", "name", "element", "seed")}, "state": pet.event_fit(state),
            "items": [dict(i) for i in petgear.worn(con, row["id"])]}


def current(con: sqlite3.Connection, now: float) -> float:
    """A primeira rodada do torneio de agora ou do próximo: a do calendário, ou a do torneio que já tinha fechado a inscrição no
    horário de antes (`_old`) neste mesmo dia e termina nele."""
    start = start_of(now)
    row = con.execute("SELECT start FROM pet_trios WHERE closed IS NOT NULL AND start < ? AND start > ?", (start, start - 86400.0)).fetchone()
    return float(row["start"]) if row else start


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


def _spread(spawns: list[str]) -> list[str]:
    """Dois não começam no mesmo ponto: o repetido (e quem a inscrição antiga deixou no padrão) vai para o ponto livre mais perto."""
    taken, out = set(spawns), []
    for p in spawns:
        if p in out:
            x, y = SPAWNS[p]
            p = min((k for k in SPAWNS if k not in taken), key=lambda k: math.hypot(SPAWNS[k][0] - x, SPAWNS[k][1] - y))
            taken.add(p)
        out.append(p)
    return out


def _team_plan(t: sqlite3.Row | None) -> tuple[list | None, list[str]]:
    """As vagas e o ponto de partida de cada uma. A inscrição antiga gravava só a lista de vagas."""
    data = json.loads(t["slots"]) if t is not None else None
    if isinstance(data, dict):
        return data["slots"], _spread(data["spawns"])
    return data, _spread([SPAWN] * SLOTS)


def _plan(slots: list, spawns: list[str] | None) -> str:
    if spawns is None:
        return json.dumps(slots)
    if len(spawns) != SLOTS or any(p not in SPAWNS for p in spawns):
        raise ValueError(f"Escolha um ponto de partida para cada uma das três vagas: {', '.join(SPAWNS)}.")
    return json.dumps({"slots": slots, "spawns": _spread(spawns)})


def enroll(con: sqlite3.Connection, user_id: int, slots: list, now: float, spawns: list[str] | None = None) -> str:
    """Inscreve (ou troca) o time: três vagas, cada uma com o número de um bichinho da conta, a build de um robô ou None (a vaga
    vazia, que já conta como derrubada). A lista vazia tira a inscrição."""
    start = current(con, now)
    if not start - CLOSE - OPEN <= now < start - CLOSE or edition(con, start) is None:
        nxt = start if now < start - CLOSE else start_of(start + 86400.0)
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


def set_spawns(con: sqlite3.Connection, user_id: int, spawns: list[str] | None, now: float) -> str:
    """Os pontos de partida do time, até a hora da próxima rodada. Valem para ela e para as seguintes."""
    start = current(con, now)
    m = _next_match(con, start, user_id)
    if m is None:
        raise ValueError(f"Sua conta não tem confronto marcado no {LABEL}.")
    at = round_at(start, m["round"])
    if now >= at or m["duels"] is not None:
        raise ValueError(f"A rodada das {_clock(at)} já começou. Escolha os pontos da próxima quando ela aparecer.")
    if spawns is None:
        raise ValueError("Os três lutam juntos: a ordem não vale mais. Mande `spawns`, o ponto de partida de cada vaga.")
    slots, _ = _team_plan(team(con, start, user_id))
    con.execute("UPDATE pet_trio_teams SET slots = ? WHERE start = ? AND user_id = ?", (_plan(slots, spawns), int(start), user_id))
    return f"Pontos de partida salvos para a rodada das {_clock(at)}."


def _next_match(con: sqlite3.Connection, start: float, user_id: int) -> sqlite3.Row | None:
    return con.execute("SELECT * FROM pet_trio_matches WHERE start = ? AND ? IN (a_user, b_user) AND done IS NULL ORDER BY round LIMIT 1",
                       (int(start), user_id)).fetchone()


# --- a tabela e os confrontos -------------------------------------------------------------------------------------------------

def _fight_of(m: sqlite3.Row) -> dict | None:
    """A luta de um confronto que já acabou: quem venceu, quantos rivais cada lado derrubou (`score`), os pontos que isso deu
    (`points`), quem lutou de cada lado e as reprises. O confronto da estreia (31/12/2026) foi de três duelos: cada duelo vencido é um
    rival derrubado, e são três reprises."""
    if m["done"] is None:
        return None
    d = json.loads(m["duels"])
    if isinstance(d, dict):
        return d
    out = {"winner": m["winner"], "score": [sum(x["winner"] == k for x in d) for k in (0, 1)],
           "points": [sum(x["winner"] == k and not x["robot"][k] for x in d) for k in (0, 1)], "battles": [x["battle"] for x in d if x["battle"]]}
    for k, key in enumerate("ab"):
        out[key] = [x[key] | {"abates": int(x["winner"] == k), "dano": x["dano"][k] if x["dano"] else 0} if x[key] else None for x in d]
    return out


def standing(con: sqlite3.Connection, start: float) -> list[dict]:
    """A tabela, do 1º ao último: os pontos, os confrontos vencidos e os rivais que os bichinhos da conta derrubaram (`downs`). No
    empate, o time mais forte na inscrição vem antes. `rivals` são os adversários, na ordem (0: o time de robôs)."""
    out = {r["user_id"]: {"user": r["user_id"], "points": 0, "wins": 0, "downs": 0, "played": 0, "power": r["power"], "rivals": []}
           for r in con.execute("SELECT user_id, power FROM pet_trio_teams WHERE start = ? AND snap IS NOT NULL", (int(start),))}
    for m in con.execute("SELECT * FROM pet_trio_matches WHERE start = ? AND done IS NOT NULL ORDER BY round, idx", (int(start),)):
        f = _fight_of(m)
        for side, uid, other in ((0, m["a_user"], m["b_user"]), (1, m["b_user"], m["a_user"])):
            t = out.get(uid)
            if t is None:
                continue
            won = m["winner"] == side
            t["downs"] += f["points"][side]
            t["wins"] += won
            t["points"] += FOE_POINTS * f["points"][side] + WIN_POINTS * won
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
    """Os três de um lado, cada um com o ponto de partida dele: a foto de cada bichinho ou o robô (None: a vaga vazia)."""
    uid, robots = m[f"{side}_user"], json.loads(ed["robots"])
    t = team(con, ed["start"], uid) if uid else None
    _, spawns = _team_plan(t)
    slots = json.loads(m["house"]) if not uid else json.loads(t["snap"]) if t is not None else [None] * SLOTS
    return [None if s is None else (bot(s, robots, ed["closed"], uid) | {"robot": s} if isinstance(s, str) else s) | {"slot": i, "spawn": spawns[i]}
            for i, s in enumerate(slots)]


def _fight(left: list[dict | None], right: list[dict | None], now: float, salt: int) -> dict:
    """A luta: todos na areia ao mesmo tempo, cada um no ponto que escolheu, até um time inteiro cair. Devolve quem lutou, o lado de
    cada um, quem venceu (0 ou 1) e a reprise."""
    from . import petarena
    people = [x for duo in zip(left, right) for x in duo if x]  # intercalados: quem decide primeiro a cada passo não é sempre do mesmo time
    sides = [k for duo in zip(left, right) for k, x in enumerate(duo) if x]
    fighters = [petarena.fighter(x["row"], x["state"], x["items"], now) for x in people]
    for f, x, k in zip(fighters, people, sides):
        f["spot"] = spawn_at(x["spawn"], k)
    winners, replay = petarena.brawl(fighters, sides, now, salt, last=True, hunt=False, team=True)
    return {"people": people, "sides": sides, "fighters": fighters, "replay": replay, "winner": sides[winners[0]]}


def _play(con: sqlite3.Connection, ed: sqlite3.Row, m: sqlite3.Row) -> dict:
    """A luta de um confronto, só a conta (nada é gravado). O time sem ninguém perde sem luta."""
    teams = [_lineup(con, ed, m, "a"), _lineup(con, ed, m, "b")]
    here = [any(t) for t in teams]
    fight = _fight(*teams, ed["closed"], _rng(ed, "luta", m["round"], m["idx"]).randrange(2 ** 31)) if all(here) else None
    return {"teams": teams, "fight": fight, "winner": fight["winner"] if fight else here.index(True) if any(here) else None}


def _result_of(game: dict) -> dict:
    """O resultado de uma luta, para a tabela e a página: os rivais que cada lado derrubou (a vaga vazia já conta), quantos deles com um
    bichinho da conta na briga (o último golpe ou a ajuda, `petarena.falls`) e os números de cada um."""
    from . import petarena
    teams, fight = game["teams"], game["fight"]
    gone = [sum(x is None for x in t) for t in teams]
    score, points = gone[::-1], [gone[1 - k] if any(x and not x.get("robot") for x in teams[k]) else 0 for k in (0, 1)]
    nums: dict[tuple[int, int], dict] = {}
    if fight:
        people, sides, replay = fight["people"], fight["sides"], fight["replay"]
        for (x, k, c) in zip(people, sides, petarena.combat(replay, len(people))):
            nums[k, x["slot"]] = {"abates": 0, "caiu": None, "dano": round(c["dealt_total"]), "levado": round(c["taken_total"]), "ajuda": round(c.get("support", 0))}
        for t, down, killer, helped in petarena.falls(replay):
            side = 1 - sides[down]
            nums[sides[down], people[down]["slot"]]["caiu"] = t
            score[side] += 1
            if killer is not None and sides[killer] == side:
                nums[side, people[killer]["slot"]]["abates"] += 1
                points[side] += any(sides[i] == side and not people[i].get("robot") for i in (killer, *helped))
    rows = [[None if x is None else {"slot": x["slot"], "name": x["row"]["name"], "robot": x.get("robot"), "pet": x["row"]["id"] or None}
             | nums.get((k, x["slot"]), {}) for x in t] for k, t in enumerate(teams)]
    return {"winner": game["winner"], "score": score, "points": points, "battles": [], "s": round(fight["replay"]["time"], 1) if fight else 0.0,
            "a": rows[0], "b": rows[1]}


def _store(con: sqlite3.Connection, ed: sqlite3.Row, m: sqlite3.Row, game: dict, at: float, now: float) -> None:
    """Abre um confronto: grava a luta, que a Arena toca de `at` em diante, e o que cada bichinho aprendeu. O resultado fica guardado, e
    só vale quando a rodada acaba (`_round`)."""
    from . import pet, petarena, petfighter
    where = (m["start"], m["round"], m["idx"])
    if not con.execute("UPDATE pet_trio_matches SET duels = '{}' WHERE start = ? AND round = ? AND idx = ? AND duels IS NULL", where).rowcount:
        return
    out, fight = _result_of(game) | {"at": at}, game["fight"]
    if fight:
        fs, people, sides, replay = fight["fighters"], fight["people"], fight["sides"], fight["replay"]
        rows = [(x["row"], x["state"], False) for x in people]
        snaps = pet._snaps(fs, [pet.stage_of(st["xp"])[0] for _, st, _ in rows], sides)
        for s, x in zip(snaps, people):
            if x.get("robot"):
                s["robot"] = x["robot"]
        firsts = [people[sides.index(k)]["row"]["id"] for k in (0, 1)]
        out["battles"] = [con.execute("INSERT INTO pet_battles(at, a_pet, b_pet, a_user, b_user, winner, log) VALUES (?, ?, ?, ?, ?, ?, ?)", (
            pet._iso(at), *firsts, m["a_user"], m["b_user"], "r",
            json.dumps({"fighters": snaps, "place": pet.ARENA, "replay": replay, "winners": [i for i, k in enumerate(sides) if k == fight["winner"]],
                        "users": sorted(u for u in (m["a_user"], m["b_user"]) if u), "round": 1, "trios": ed["start"], "team": m["round"],
                        "sheets": pet._round_sheets(fs, rows, sides), "combat": petarena.combat(replay, len(fs)),
                        "pace": pet.arena_pace(replay, len(fs)), "motor": petfighter.stage()}))).lastrowid]
        for i, x in enumerate(people):
            if not x.get("robot"):
                _learn(con, x, fs[i], sides[i] == fight["winner"], now)
    con.execute("UPDATE pet_trio_matches SET duels = ? WHERE start = ? AND round = ? AND idx = ?", (json.dumps(out), *where))


def _own_pet(con: sqlite3.Connection, pet_id: int, now: float) -> tuple[sqlite3.Row, dict] | None:
    """O bichinho de verdade por trás da foto, se ainda vive: a linha e o estado de agora."""
    from . import pet
    row = con.execute("SELECT * FROM pets WHERE id = ? AND retired_at IS NULL", (pet_id,)).fetchone()
    st = None if row is None else pet._open(row, now) if row["stash"] is None else pet._stored(row, now)
    return None if st is None or st.get("dead") else (row, st)


def _keep(con: sqlite3.Connection, row: sqlite3.Row, st: dict, now: float) -> None:
    from . import pet
    if row["stash"] is None:
        pet._save(con, row, st, now)
    else:
        pet._moment_diary(con, row, st, now)
        con.execute("UPDATE pets SET state = ? WHERE id = ?", (json.dumps(st), row["id"]))


def _learn(con: sqlite3.Connection, entry: dict, fighter: dict, won: bool, now: float) -> None:
    """A lição da luta no bichinho de verdade: a de uma rodada da Arena (`pet.ROUND_LEARN`). A derrota não tira nada."""
    from . import pet, petbehavior
    own = _own_pet(con, entry["row"]["id"], now)
    if own is None:
        return
    pet._learn_fight(*own, "arena", fighter, won, pet.ROUND_LEARN, now)
    petbehavior.note_fight(own[1], fighter.get("seen") or {}, now, "arena")
    _keep(con, *own, now)


def _moments(con: sqlite3.Connection, battle: int, now: float) -> None:
    """Os momentos bons da luta (`petmoments.after_cycle`), no fim dela: o socorro a um aliado e a vitória em que ele derrubou alguém
    muito mais forte. Robô não conta, nem como rival nem como aliado."""
    from . import pet, petarena, petmoments
    log = json.loads(con.execute("SELECT log FROM pet_battles WHERE id = ?", (battle,)).fetchone()[0])
    fs, replay, names = log["fighters"], log["replay"], [f["name"] for f in log["fighters"]]
    kills = {(killer, down) for _, down, killer, _ in petarena.falls(replay)}
    for i, f in enumerate(fs):
        own = None if f.get("robot") else _own_pet(con, f["pet"], now)
        if own is None:
            continue
        mine = log["sheets"][i]["rating"]
        ratings = [s["rating"] if (i, j) in kills and not fs[j].get("robot") else mine for j, s in enumerate(log["sheets"])]
        seen = replay | {"support": [e for e in replay.get("support") or () if not (0 <= e[2] < len(fs) and fs[e[2]].get("robot"))]}
        moment = petmoments.after_cycle(own[1], i, seen, ratings, names, i if i in log["winners"] else -1, now)
        if moment is not None:
            pet._moment_opened(con, own[0], moment, own[1], now)
            _keep(con, *own, now)


# --- o andar do torneio (na agenda do servidor, a cada 30 s) --------------------------------------------------------------------

def advance(con: sqlite3.Connection, now: float) -> int:
    """Abre a inscrição, avisa quem não se inscreveu, fecha com a foto de cada time, abre a luta das rodadas que já deram a hora e
    conta cada uma quando ela acaba na tela (com o servidor parado, as que faltaram saem em ordem, sem esperar). Cada passo tem
    um dono só: quem marca a linha primeiro. Devolve quantos avisos saíram."""
    sent = _reschedule(con)
    start = current(con, now)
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
            n = ed["round"] + 1
            until = _open(con, ed, n, now)
            if now < until and now < round_at(ed["start"], n) + every(ed["start"]):  # ainda na tela, e a próxima não deu a hora
                break
            got = _round(con, ed, n, now)
            if got is None:
                break
            sent += got
    return sent


def _reschedule(con: sqlite3.Connection) -> int:
    """A inscrição que abriu no horário de antes (`OLD_HOUR`) passa para o de agora, com os times, e quem está inscrito fica sabendo.
    O torneio que já fechou a inscrição termina no horário dele (`current`)."""
    sent = 0
    for ed in con.execute("SELECT * FROM pet_trios WHERE closed IS NULL AND finished IS NULL").fetchall():
        start = start_of(ed["start"])
        if start == ed["start"]:
            continue
        with con:
            con.execute("INSERT OR IGNORE INTO pet_trios(start, seed, robots, warned) VALUES (?, ?, ?, ?)", (int(start), ed["seed"], ed["robots"], ed["warned"]))
            con.execute("UPDATE pet_trio_teams SET start = ? WHERE start = ?", (int(start), ed["start"]))
            if not con.execute("DELETE FROM pet_trios WHERE start = ?", (ed["start"],)).rowcount:
                continue
            for (uid,) in con.execute("SELECT user_id FROM pet_trio_teams WHERE start = ?", (int(start),)).fetchall():
                sent += _tell(con, uid, f"O {LABEL} de {_date(start)} mudou de hora: a primeira rodada é às {_clock(start)}, e a final, às "
                                        f"{_clock(round_at(start, ROUNDS))}. O seu time segue inscrito.")
    return sent


def _open(con: sqlite3.Connection, ed: sqlite3.Row, n: int, now: float) -> float:
    """Abre a rodada `n`: calcula e guarda as lutas que ainda não saíram, para a Arena tocar. A conta sai fora da transação (o banco
    não espera a luta). Devolve quando a última acaba na tela."""
    where = "SELECT * FROM pet_trio_matches WHERE start = ? AND round = ? ORDER BY idx"
    games = [(m, _play(con, ed, m)) for m in con.execute(where, (ed["start"], n)).fetchall() if m["duels"] is None]
    if games:
        with con:
            for m, game in games:
                _store(con, ed, m, game, max(now, round_at(ed["start"], n) + LEAD), now)
    return max((_until(json.loads(m["duels"])) for m in con.execute(where, (ed["start"], n)).fetchall() if m["duels"]), default=now)


def _until(fight: dict) -> float:
    """Quando a luta que está na tela acaba (sem luta, na hora)."""
    return fight.get("at", 0.0) + (fight["s"] + TAIL if fight.get("battles") else 0.0)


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
            sent += _tell(con, uid, f"{LABEL}: às {_clock(ed['start'])}, o seu time enfrenta {_rival(con, other)}. Veja os três dele e escolha onde cada um dos seus começa.")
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
    """Conta a rodada `n`, que já acabou na tela: o resultado de cada confronto, os momentos, os avisos e os confrontos da próxima. Só
    uma chamada vale."""
    from . import pet, petgear
    sent = 0
    if con.execute("SELECT 1 FROM pet_trio_matches WHERE start = ? AND round = ? AND duels IS NULL", (ed["start"], n)).fetchone():
        return None  # uma conta foi excluída no meio (`forget`): a luta dela sai de novo na próxima passada
    with con:
        if not con.execute("UPDATE pet_trios SET round = ? WHERE start = ? AND round = ?", (n, ed["start"], n - 1)).rowcount:
            return None
        results = {}
        for m in con.execute("SELECT * FROM pet_trio_matches WHERE start = ? AND round = ? ORDER BY idx", (ed["start"], n)).fetchall():
            f = json.loads(m["duels"])
            con.execute("UPDATE pet_trio_matches SET winner = ?, done = ? WHERE start = ? AND round = ? AND idx = ?", (f["winner"], now, m["start"], n, m["idx"]))
            for battle in f["battles"]:
                _moments(con, battle, now)
            for side, uid in enumerate((m["a_user"], m["b_user"])):
                if uid:
                    word = "empatou" if f["winner"] is None else "venceu" if f["winner"] == side else "perdeu"
                    results[uid] = f"O seu time {word} por {f['score'][side]} a {f['score'][1 - side]} contra {_rival(con, m['b_user'] if side == 0 else m['a_user'])}."
        if n < ROUNDS:
            at = _clock(round_at(ed["start"], n + 1))
            for uid, other in _both(_draw(con, ed, n + 1)):
                results[uid] = (f"{results.get(uid, '')} Às {at}, {'a final: ' if _is_final(con, ed, n + 1, uid) else ''}ele enfrenta {_rival(con, other)}. "
                                "Dá para mudar onde cada um começa.").strip()
        else:
            con.execute("UPDATE pet_trios SET finished = ? WHERE start = ?", (now, ed["start"]))
            order, champ = places(con, ed["start"]), champion(con, ed["start"])
            _fix_prizes(con, ed)
            for i, uid in enumerate(order):
                end = "Sua conta é a campeã!" if uid == champ else f"A conta terminou em {i + 1}º de {len(order)}."
                got = json.loads(team(con, ed["start"], uid)["prize"]).get("drawn")
                luck = f" O sorteio saiu para ela: {petgear.name(got['arm']) if got['arm'] else 'um item'}." if got else ""
                results[uid] = f"{results.get(uid, '')} {end}{luck} O baú está na Arena.".strip()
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

def prize(share: float, grade: int, place: int = 0) -> dict:
    """O baú da Noite da Arena pela parte dos pontos do 1º, sem a metade da defesa (aqui ninguém deixa de defender). No pódio (`place`, de
    1 a 3), o baú inteiro vezes o do lugar (`PODIUM`), com as pedras e os fragmentos dele."""
    from . import petnoite
    if not 1 <= place <= len(PODIUM):
        return petnoite.prize(share, grade)
    base, k = petnoite.prize(1.0, grade), PODIUM[place - 1]
    return {"coins": round(base["coins"] * k["coins"]), "po": round(base["po"] * k["po"]), "pedra": k["pedra"], "frags": k["frags"]}


def places(con: sqlite3.Connection, start: float) -> list[int]:
    """As contas na ordem final. O título é da final: o vice é quem a perdeu, e os outros seguem a tabela. Sem final, só a tabela."""
    table, champ = [t["user"] for t in standing(con, start)], champion(con, start)
    if champ is None:
        return table
    m = con.execute("SELECT a_user, b_user FROM pet_trio_matches WHERE start = ? AND round = ? AND idx = 0", (int(start), ROUNDS)).fetchone()
    top = [champ, *(u for u in m if u != champ)]
    return [u for u in [*top, *(u for u in table if u not in top)] if u in table]


def _relic(con: sqlite3.Connection, user_id: int, rng: random.Random) -> str:
    """O chefão dos fragmentos do pódio: o da relíquia que o ativo veste, se ainda sobe de estrela; senão, o de outra que a conta tem; sem
    nenhuma, um sorteado. As da Rainha das Doze ficam de fora: os fragmentos dela só saem dela."""
    from . import pet, petgear
    row = pet.active(con, user_id)
    have = [r for r in con.execute("SELECT * FROM pet_gear WHERE user_id = ? AND kind = ? ORDER BY id", (user_id, petgear.RELIC))
            if r["effect"] not in petgear.LEGEND_RELICS and max(1, petgear.refine_of(r)) < petgear.STARS_MAX]
    worn = [r for r in have if row is not None and r["pet_id"] == row["id"]]
    return rng.choice(sorted({r["effect"] for r in worn or have} or set(petgear.RELICS) - set(petgear.LEGEND_RELICS)))


def _grade(con: sqlite3.Connection, user_id: int) -> int:
    """O grau do recorde da conta na defesa, que dá o pó do baú dela."""
    from . import petlair
    return petlair.tier_at(con.execute("SELECT MAX(best) FROM pet_defense WHERE user_id = ?", (user_id,)).fetchone()[0] or 1)


def _fix_prizes(con: sqlite3.Connection, ed: sqlite3.Row) -> None:
    """O baú de cada conta e o sorteio, fixados no fim: o que o resultado mostra é o que ela recebe, abra quando abrir."""
    from . import petarms
    start = ed["start"]
    table, order = {t["user"]: t["points"] for t in standing(con, start)}, places(con, start)
    podium, top, total = champion(con, start) is not None, max(table.values(), default=0) or 1, sum(table.values())
    lucky = _rng(ed, "sorteio").choice(sorted(table)) if table else None
    for i, uid in enumerate(order):
        p = prize(table[uid] / top, _grade(con, uid), i + 1 if podium else 0) | {"place": i + 1}
        if p.get("frags"):
            p["relic"] = _relic(con, uid, _rng(ed, "fragmentos", uid))
        if uid == lucky:
            rng = _rng(ed, "arma")
            p["drawn"] = {"arm": petarms.roll_model(rng.choice(sorted(petarms.ARMS)), rng.randrange(2 ** 31)) if total >= GOAL else None}
        con.execute("UPDATE pet_trio_teams SET prize = ? WHERE start = ? AND user_id = ?", (json.dumps(p), int(start), uid))


def _shown(p: dict) -> dict:
    """O baú de uma conta para a página: sem o sorteio, que tem a parte dele (`_raffle`), e com o nome da relíquia dos fragmentos."""
    from . import petgear
    return {k: v for k, v in p.items() if k != "drawn"} | ({"relic_label": petgear.RELICS[p["relic"]]["label"]} if p.get("relic") else {})


def _raffle(con: sqlite3.Connection, ed: sqlite3.Row, person, user_id: int) -> dict | None:
    """O sorteio do torneio para a página: a soma dos pontos de todos contra a meta e, no fim, quem levou e o nome da arma (None: um item
    com as chances de sempre). O torneio de antes do sorteio não traz nada."""
    from . import petgear
    out = {"points": sum(t["points"] for t in standing(con, ed["start"])), "goal": GOAL}
    if ed["finished"] is None:
        return out
    for r in con.execute("SELECT user_id, prize FROM pet_trio_teams WHERE start = ? AND prize IS NOT NULL", (ed["start"],)):
        got = json.loads(r["prize"]).get("drawn")
        if got:
            return out | {"owner": person(r["user_id"]), "me": r["user_id"] == user_id, "arm": petgear.name(got["arm"]) if got["arm"] else None}
    return None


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
        mats = {"po": p["po"], "pedra": p["pedra"], **({f"frag:{p['relic']}": p["frags"]} if p.get("frags") else {})}
        for key, n in mats.items():
            petgear.give(con, uid, key, n, SRC)
        data = {"coins": p["coins"], "mats": mats,
                "trios": {"day": _date(t["start"]), "points": mine["points"], "wins": mine["wins"], "rank": p.get("place", table.index(mine) + 1), "of": len(table)}}
        parts = [f"{p['coins']} moedas", f"{p['po']} de pó de forja", "uma pedra de proteção" if p["pedra"] == 1 else f"{p['pedra']} pedras de proteção"]
        if p.get("frags"):
            parts.append(f"{p['frags']} fragmentos da relíquia {petgear.RELICS[p['relic']]['label']}")
        if p.get("drawn"):
            item, lost = p["drawn"]["arm"], []
            if item is None:  # a meta não saiu: o item da Noite vazia, com as chances de sempre, pelo recorde da conta
                best = con.execute("SELECT MAX(best) FROM pet_defense WHERE user_id = ?", (uid,)).fetchone()[0] or 1
                item = petgear.make(random.Random(f"trios-item:{uid}:{int(t['start'])}"), max(1, best), 1, None, petgear.cap(pet.level_of(state["xp"]), now), None)
            item_id = petgear.add(con, uid, item, f"{SRC}:{'arma' if p['drawn']['arm'] else 'sorteio'}:{int(t['start'])}", now, state, force=True, lost=lost)
            data["gear"], data["dusted"] = [item_id], lost
            data["trios"]["drawn"] = "arma" if p["drawn"]["arm"] else "item"
            parts.append(f"{petgear.name(item)} ({petgear.RARITIES[item['rarity']]['label'].lower()}, no sorteio entre todos)")
        text = f"O {LABEL} de {_date(t['start'])} pagou: {pet._names(parts)}."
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


def live(con: sqlite3.Connection, ed: sqlite3.Row | None, user_id: int, now: float) -> dict | None:
    """A luta que está na tela agora ou começa em segundos (`at`): a da conta ou, na última rodada, a final, para quem vê as duas contas
    dela (`watch`)."""
    from . import auth, feed
    if ed is None or ed["closed"] is None or ed["finished"] is not None:
        return None
    rows = con.execute("SELECT * FROM pet_trio_matches WHERE start = ? AND duels IS NOT NULL AND done IS NULL ORDER BY idx", (ed["start"],)).fetchall()
    mine = next((m for m in rows if user_id in (m["a_user"], m["b_user"])), None)
    if mine is None:
        u = auth.get_user(con, user_id)
        seen = feed.visible(con, u) if rows and u else set()
        mine = next((m for m in rows if _is_final(con, ed, m["round"], m["a_user"]) and m["idx"] == 0 and {m["a_user"], m["b_user"]} <= seen), None)
    f = json.loads(mine["duels"]) if mine is not None else {}
    if not f.get("battles") or now >= _until(f):
        return None
    return {"battle": f["battles"][0], "at": _iso(f["at"]), "until": _iso(_until(f)), "round": mine["round"], "final": _is_final(con, ed, mine["round"], mine["a_user"])
            and mine["idx"] == 0, "mine": user_id in (mine["a_user"], mine["b_user"])}


def brief(con: sqlite3.Connection, user_id: int, now: float, *, start: float | None = None) -> dict:
    """O resumo para o cartão da Arena (vai em todo `GET /api/pet`): em que pé está, o seu próximo confronto e o último
    campeão."""
    from . import auth, feed
    start = start if start is not None else current(con, now)
    ed = edition(con, start)
    t, m = team(con, start, user_id), _next_match(con, start, user_id)
    out = {"label": LABEL, "phase": phase(ed, start, now), "opens_at": _iso(start - CLOSE - OPEN), "closes_at": _iso(start - CLOSE),
           "starts_at": _iso(start), "ends_at": _iso(end_of(start)), "enrolled": t is not None, "titles": titles(con, user_id),
           "teams": con.execute("SELECT COUNT(*) FROM pet_trio_teams WHERE start = ?", (int(start),)).fetchone()[0],
           "next": {"round": m["round"], "at": _iso(round_at(start, m["round"])), "open": m["duels"] is not None,
                    "final": ed is not None and _is_final(con, ed, m["round"], user_id)} if m else None, "live": live(con, ed, user_id, now), "last": None}
    last = _last(con, now)
    if last is not None:
        champ = champion(con, last["start"])
        table = places(con, last["start"])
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


TOPS = ("abates", "dano", "levado", "ajuda")  # os destaques, um de cada papel: o último golpe, o dano, o que segurou e o que curou e cobriu


def _result(con: sqlite3.Connection, ed: sqlite3.Row, user_id: int, seen: set, people: dict) -> dict:
    """O pós-evento, igual para todos: o pódio com os times, todos os confrontos com a reprise (a final também para quem não chegou
    nela) e os destaques. De quem a conta não vê não sai nome, bichinho nem reprise, como na Noite da Arena."""
    from . import feed
    table, champ, robots = [t["user"] for t in standing(con, ed["start"])], champion(con, ed["start"]), json.loads(ed["robots"])
    person = lambda uid: feed._person(con, uid, people) if uid in seen else None
    games, tally = [], {}
    for m in con.execute("SELECT * FROM pet_trio_matches WHERE start = ? AND done IS NOT NULL ORDER BY round, idx", (ed["start"],)):
        users, house, f = (m["a_user"], m["b_user"]), m["house"] is not None, _fight_of(m)
        shown = [u in seen or not u and house for u in users]  # o time de robôs não esconde nada; a conta excluída, sim
        final = _is_final(con, ed, m["round"], m["a_user"])
        for uid, key in zip(users, "ab"):
            for x in f[key]:
                if uid and x and not x["robot"]:
                    who = tally.setdefault((uid, x["pet"]), {"name": x["name"]} | dict.fromkeys(TOPS, 0))
                    for k in TOPS:
                        who[k] += x.get(k) or 0
        games.append({"round": m["round"], "final": final, "winner": m["winner"], "score": f["score"],
                      "battles": f["battles"] if all(shown) or user_id in users else [],
                      "sides": [{"owner": person(u) if u else None, "me": u == user_id, "robots": not u and house,
                                 "team": [x["name"] if x else None for x in f[key]] if ok else []} for u, key, ok in zip(users, "ab", shown)]})
    tops = []
    for key in TOPS:
        best = max(tally, key=lambda k: (tally[k][key], -table.index(k[0]) if k[0] in table else -len(table)), default=None)
        if best and tally[best][key]:
            tops.append((key, tally[best][key], best))
    podium = []
    if champ is not None:  # o título é da final: o vice é quem a perdeu, e o 3º, o melhor dos outros na tabela
        for i, uid in enumerate(places(con, ed["start"])[:3]):
            row = team(con, ed["start"], uid)
            podium.append({"rank": i + 1, "owner": person(uid), "me": uid == user_id, "champion": uid == champ,
                           "team": _cards(json.loads(row["snap"]), robots) if uid in seen and row is not None else []})
    return {"podium": podium, "games": games,
            "highlights": [{"key": k, "value": v, "name": tally[w]["name"] if w[0] in seen else None, "owner": person(w[0]), "me": w[0] == user_id} for k, v, w in tops]}


def watch(con: sqlite3.Connection, log: dict, user) -> bool:
    """Se quem não lutou pode ver a luta: o torneio acabou ou ela é da última rodada (o time de ninguém é mais segredo), e a conta vê os
    dois lados (`feed.visible`)."""
    from . import feed
    ed = edition(con, log["trios"]) if log.get("trios") else None
    return ed is not None and (ed["finished"] is not None or log.get("team") == ROUNDS) and set(log.get("users", [])) <= feed.visible(con, user)


def _chest(con: sqlite3.Connection, ed: sqlite3.Row, user_id: int) -> str:
    """O baú da conta: `ao_abrir` (entra quando ela abrir o bichinho), `fechado` ou `aberto`."""
    if team(con, ed["start"], user_id)["paid"] is None:
        return "ao_abrir"
    shut = con.execute("SELECT 1 FROM pet_chests WHERE user_id = ? AND kind = 'liga' AND opened IS NULL AND json_extract(data, '$.trios.day') = ?",
                       (user_id, _date(ed["start"]))).fetchone()
    return "fechado" if shut else "aberto"


def view(con: sqlite3.Connection, user_id: int, now: float, last: bool = False) -> dict:
    """O torneio inteiro para quem olha: a inscrição (com quem pode ir e os robôs), o próximo confronto (os três do outro time, sem onde
    cada um começa), os confrontos da conta com a reprise e a tabela. Fora do dia, o último resultado."""
    from . import auth, feed
    if last:  # O resultado continua disponível durante a inscrição e as rodadas da semana seguinte.
        ed = _last(con, now)
        if ed is None:
            raise ValueError("Ainda não há resultado dos Trios para mostrar.")
        start = ed["start"]
    else:
        start = current(con, now)
        ed = edition(con, start)
    out = brief(con, user_id, now, start=start) | {"rounds": [_iso(round_at(start, n + 1)) for n in range(ROUNDS)], "team": None, "candidates": [], "robots": []}
    out["spawn_options"] = list(SPAWNS)
    grade = _grade(con, user_id)
    out["prizes"] = {"podium": [prize(1.0, grade, i + 1) for i in range(len(PODIUM))], "goal": GOAL}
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
    person = lambda uid: feed._person(con, uid, people) if uid in seen else None
    champ, table = champion(con, shown["start"]), standing(con, shown["start"])
    if shown["finished"] is not None:  # no fim, a ordem é a do prêmio: a final decide o 1º e o 2º
        order = places(con, shown["start"])
        table.sort(key=lambda t: order.index(t["user"]))
    out["day"] = _date(shown["start"])
    out["table"] = [{"rank": i + 1, "owner": person(t["user"]), "me": t["user"] == user_id,
                     "points": t["points"], "wins": t["wins"], "downs": t["downs"], "played": t["played"], "champion": t["user"] == champ}
                    for i, t in enumerate(table)]
    out["raffle"] = _raffle(con, shown, person, user_id)
    if shown["finished"] is not None:
        out |= _result(con, shown, user_id, seen, people)
        prizes = {r["user_id"]: _shown(json.loads(r["prize"])) for r in con.execute(
            "SELECT user_id, prize FROM pet_trio_teams WHERE start = ? AND prize IS NOT NULL", (shown["start"],))}
        for t, row in zip(table, out["table"]):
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
        f = _fight_of(m)
        if f is None:  # os três dele, do mais forte para o mais fraco: onde cada um começa só se vê na luta
            t = team(con, shown["start"], other) if other else None
            slots = json.loads(m["house"]) if not other else json.loads(t["snap"]) if t is not None else []
            item["foes"] = sorted((c for c in _cards(slots, robots) if c), key=lambda c: -c["power"])
            for c in item["foes"]:
                c.pop("slot")
            item["open"] = m["duels"] is not None  # a luta já abriu: os pontos não mudam mais
            item["live"] = item["open"] and now < _until(json.loads(m["duels"]))  # e está na tela (depois dela, o resultado sai na próxima passada da agenda)
        else:
            won = m["winner"] == side
            item |= {"winner": None if m["winner"] is None else won, "score": [f["score"][side], f["score"][1 - side]],
                     "points": FOE_POINTS * f["points"][side] + WIN_POINTS * won, "mine": f["ab"[side]], "foe": f["ba"[side]], "battles": f["battles"]}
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
            house = json.dumps(random.Random(f"{m['seed']}:casa:{m['round']}:{m['idx']}").sample(list(BOTS), SLOTS))
            # a luta que já estava na tela sai de novo, contra os robôs
            con.execute("UPDATE pet_trio_matches SET a_user = ?, b_user = 0, house = ?, duels = NULL WHERE start = ? AND round = ? AND idx = ?", (other, house, *where))
        else:
            con.execute(f"UPDATE pet_trio_matches SET {side}_user = 0 WHERE start = ? AND round = ? AND idx = ?", where)
    con.execute("DELETE FROM pet_trio_teams WHERE user_id = ?", (user_id,))
