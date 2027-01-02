"""A régua do Torneio dos Trios (01/01/2027, o dono: "a ideia é composição de times"): as vinte composições de três builds, todas
contra todas, e o ponto de partida. Não toca no banco.

    uv run python scripts/trios_regua.py composicoes              # os times de 3 contra 3, em cada faixa de nível
    uv run python scripts/trios_regua.py composicoes --duelos     # os mesmos times na regra da estreia (três duelos), para comparar
    uv run python scripts/trios_regua.py pontos                   # cada formação contra a do padrão, com times gêmeos
    uv run python scripts/trios_regua.py lados                    # times iguais: o lado da areia não pode valer nada
    uv run python scripts/trios_regua.py meta                     # quantos pontos um torneio inteiro soma, pelo número de times (`pettrios.GOAL`)
    uv run python scripts/trios_regua.py composicoes --faixas 100 --lutas 4 --procs 4

Os bichinhos são os da régua da Arena (`arena_balance.live_kit`): a árvore do nível, o treino da build, os elementos sorteados sem repetir
no time e a rede de cada um. Em cada faixa, os seis itens são do mesmo nível e da mesma raridade. O que fica de fora: as armas, os
únicos, as relíquias e os laços. Os números da última medição estão em docs/decisoes.md ("O Torneio dos Trios em três contra três").
"""

from __future__ import annotations

import argparse
import itertools
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import arena_balance as AB  # noqa: E402
from cardline import pet, petarena, pettrios  # noqa: E402

BUILDS = ("tanque", "golpe", "arcano", "suporte")
TRAIN = {"golpe": "forte", "arcano": "sabio", "tanque": "tanque", "suporte": "equilibrado"}  # como em `arena_balance.support_match`
TIERS = {100: (4225, "epico"), 120: (900, "epico"), 300: (3600, "lendario"), 500: (6000, "lendario")}  # o nível e os itens: a dos robôs (o
# piso), a do meio da régua da Arena e as duas de quem já tem os itens no teto (12 vezes o nível)
PLANS = {  # as formações medidas, para o primeiro, o segundo e o terceiro do time
    "todos no fundo (o padrão)": ("fundo", "fundo_cima", "fundo_baixo"),
    "todos no meio": ("meio", "meio_cima", "meio_baixo"),
    "todos na frente": ("frente", "frente_cima", "frente_baixo"),
    "na borda de cima": ("frente_cima", "meio_cima", "fundo_cima"),
    "em fila, da frente ao fundo": ("frente", "meio", "fundo"),
    "o 1º na frente, dois nas bordas": ("frente", "fundo_cima", "fundo_baixo"),
}


def member(build: str, level: int, rng: random.Random, element: str, slot: int, spawn: str) -> dict:
    gear = TIERS[level]
    row, st, items = AB.make(rng.randrange(1, 2 ** 30), level=level, gear=gear, build=TRAIN[build], **AB.live_kit(build, level, element=element))
    return {"row": row, "state": st, "items": items, "slot": slot, "spawn": spawn}


def squad(roles: tuple, level: int, rng: random.Random, spawns: tuple) -> list[dict]:
    elements = rng.sample(list(pet.WHEEL), pettrios.SLOTS)
    return [member(b, level, rng, e, i, s) for i, (b, e, s) in enumerate(zip(roles, elements, spawns))]


def run(job: tuple) -> tuple[bool, float, int]:
    """Uma luta: se o primeiro time venceu, quanto durou e quantos caíram. Os lados da areia se alternam."""
    mode, level, one, two, plan_one, plan_two, k = job
    key = f"{level}:{one}:{two}:{k}"
    rng = random.Random(key)
    a = squad(one, level, rng, plan_one)
    b = squad(two, level, random.Random(key) if mode == "pontos" else rng, plan_two)  # nos pontos, os dois times são gêmeos: só a formação muda
    now = AB.NOW + k * 3 * 3600
    if mode == "duelos":
        rng.shuffle(a)
        wins = 0
        for x, y in zip(a, b):
            fs = [petarena.fighter(z["row"], z["state"], z["items"], now) for z in (x, y)]
            wins += petarena.brawl(fs, [0, 1], now, k, last=True, hunt=True)[0][0] == 0
        return wins >= 2, 0.0, 0
    swap = mode != "lados" and k % 2
    f = pettrios._fight(*((b, a) if swap else (a, b)), now, k)
    return (f["winner"] == 0) != bool(swap), f["replay"]["time"], len(f["replay"]["downs"])


def compositions(pool, level: int, n: int, mode: str) -> None:
    comps = list(itertools.combinations_with_replacement(BUILDS, pettrios.SLOTS))
    default = PLANS["todos no fundo (o padrão)"]
    jobs = [(mode, level, a, b, default, default, k) for a, b in itertools.combinations(comps, 2) for k in range(n)]
    got: dict[tuple, list] = {}
    times = []
    for (_, _, a, b, _, _, _), (won, secs, _) in zip(jobs, pool.map(run, jobs, chunksize=8)):
        got.setdefault((a, b), []).append(won)
        got.setdefault((b, a), []).append(not won)
        times.append(secs)
    rate = {a: statistics.mean(statistics.mean(got[a, b]) for b in comps if b != a) for a in comps}
    gear, rarity = TIERS[level]
    last = "" if mode == "duelos" else f", a luta dura {statistics.median(times):.0f} s no meio e até {max(times):.0f} s"
    print(f"\n== nível {level}, itens {gear} ({rarity}), {'três duelos' if mode == 'duelos' else '3 contra 3'}, {n} lutas por par{last}")
    for a in sorted(comps, key=lambda c: -rate[c]):
        worst = min((b for b in comps if b != a), key=lambda b: statistics.mean(got[a, b]))
        loses = sum(statistics.mean(got[a, b]) < .5 for b in comps if b != a)
        print(f"{' + '.join(a):<28} vence {rate[a]:4.0%} · pior par: {' + '.join(worst)} ({statistics.mean(got[a, worst]):.0%}) · perde de {loses}")
    for kinds, label in ((1, "três iguais"), (2, "dois iguais"), (3, "três diferentes")):
        print(f"  {label}: {statistics.mean(rate[c] for c in comps if len(set(c)) == kinds):.0%} na média", flush=True)


def plans(pool, level: int, n: int) -> None:
    """Cada formação contra a do padrão, com o mesmo trio dos dois lados, até nos itens (os trios se revezam)."""
    comps = list(itertools.combinations_with_replacement(BUILDS, pettrios.SLOTS))
    default = PLANS["todos no fundo (o padrão)"]
    print(f"\n== nível {level}: a formação contra a do padrão, com times gêmeos ({n} lutas cada)")
    for label, plan in list(PLANS.items())[1:]:
        out = list(pool.map(run, [("pontos", level, comps[k // 2 % len(comps)], comps[k // 2 % len(comps)], plan, default, k) for k in range(n)], chunksize=8))
        print(f"{label:<30} vence {statistics.mean(x[0] for x in out):4.0%}", flush=True)


def sides(pool, level: int, n: int) -> None:
    comps = list(itertools.combinations_with_replacement(BUILDS, pettrios.SLOTS))
    default = PLANS["todos no fundo (o padrão)"]
    out = list(pool.map(run, [("lados", level, comps[k % len(comps)], comps[k % len(comps)], default, default, k) for k in range(n)], chunksize=8))
    print(f"nível {level}, times iguais: o lado esquerdo vence {statistics.mean(x[0] for x in out):.0%} de {n}", flush=True)


def tournament(job: tuple) -> int:
    """Um torneio inteiro com `n` times: cada um com um a três bichinhos de uma faixa sorteada, e o resto de robôs. Devolve a soma dos pontos."""
    n, k = job
    rng = random.Random(f"meta:{n}:{k}")
    default, robots = PLANS["todos no fundo (o padrão)"], pettrios._fit(pettrios.BOT_FLOOR["level"], pettrios.BOT_FLOOR["power"], AB.NOW)
    teams = {}
    for u in range(1, n + 1):
        own = squad(tuple(rng.choices(BUILDS, k=pettrios.SLOTS)), rng.choice(list(TIERS)), rng, default)
        for i in range(rng.randint(1, pettrios.SLOTS), pettrios.SLOTS):
            own[i] = robot(rng.choice(BUILDS), robots, rng, i, default[i])
        teams[u] = own
    table = {u: {"user": u, "points": 0, "wins": 0, "rivals": []} for u in teams}
    for r in range(1, pettrios.ROUNDS + 1):
        order = sorted(table.values(), key=lambda t: (-t["points"], -t["wins"], t["user"]))
        for a, b in pettrios.pair(order, final=r == pettrios.ROUNDS):
            sides = [teams[a], teams[b] if b else [robot(x, robots, rng, i, default[i]) for i, x in enumerate(rng.sample(BUILDS, pettrios.SLOTS))]]
            fight = pettrios._fight(*sides, AB.NOW, rng.randrange(2 ** 31))
            got = pettrios._result_of({"teams": sides, "fight": fight, "winner": fight["winner"]})
            for side, (u, other) in enumerate(((a, b), (b, a))):
                if u:
                    won = got["winner"] == side
                    table[u]["points"] += pettrios.FOE_POINTS * got["points"][side] + pettrios.WIN_POINTS * won
                    table[u]["wins"] += won
                    table[u]["rivals"].append(other)
    return sum(t["points"] for t in table.values())


def robot(build: str, robots: dict, rng: random.Random, slot: int, spawn: str) -> dict:
    return pettrios.bot(build, robots, AB.NOW, rng.randrange(1, 99)) | {"robot": build, "slot": slot, "spawn": spawn}


def goal(pool, n: int, sizes: list[int]) -> None:
    """A soma dos pontos de todos num torneio, pelo número de times, e quantas vezes ela bate a meta do sorteio."""
    print(f"\n== a soma dos pontos de um torneio ({n} torneios por linha), contra a meta de {pettrios.GOAL}")
    for teams in sizes:
        out = sorted(pool.map(tournament, [(teams, k) for k in range(n)], chunksize=2))
        print(f"{teams:>2} times: de {out[0]} a {out[-1]}, {statistics.median(out):.0f} no meio · bate a meta em {statistics.mean(x >= pettrios.GOAL for x in out):.0%}", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("composicoes", "pontos", "lados", "meta"))
    ap.add_argument("--faixas", type=int, nargs="*", default=list(TIERS))
    ap.add_argument("--lutas", type=int, help="por par de times (composicoes, 6) ou por formação (pontos e lados, 200), ou os torneios de cada linha (meta, 40)")
    ap.add_argument("--duelos", action="store_true", help="a regra da estreia: três duelos de um contra um")
    ap.add_argument("--times", type=int, nargs="*", default=[3, 4, 5, 6, 8], help="quantos times tem o torneio (meta)")
    ap.add_argument("--procs", type=int, default=8)
    a = ap.parse_args()
    with ProcessPoolExecutor(a.procs) as pool:
        if a.what == "meta":
            goal(pool, a.lutas or 40, a.times)
            return
        for level in a.faixas:
            if a.what == "composicoes":
                compositions(pool, level, a.lutas or 6, "duelos" if a.duelos else "time")
            else:
                (plans if a.what == "pontos" else sides)(pool, level, a.lutas or 200)


if __name__ == "__main__":
    main()
