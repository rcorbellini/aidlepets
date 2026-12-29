"""A que distância cada um luta de verdade na Arena (29/12/2026, o dono: "o jogo incentiva várias build pra atacar de longe mas não
de ir lá perto [...] precisa ajustar o olho de águia pq ele quase não faz diferença alguma hoje na batalha real fica todo mundo
embolado"). Não toca no banco: `--reais` só lê as reprises guardadas.

    PYTHONPATH=. python scripts/bichinho_distancia.py --reais data/cardline.db        # as lutas gravadas
    PYTHONPATH=. python scripts/bichinho_distancia.py --niveis 400,600 --lutas 36     # um contra um, com e sem o Olho de águia
    PYTHONPATH=. python scripts/bichinho_distancia.py --partes ciclo --rodadas 120    # a arena de seis, com volta e placar
    PYTHONPATH=. python scripts/bichinho_distancia.py --antes --segundo --vestidos    # o jogo de antes do par, para comparar
    PYTHONPATH=. python scripts/bichinho_distancia.py --vivos 12,72,114,163 --lutas 40 --rodadas 60    # os bichinhos de verdade

De cada um, por luta:
- **bate a**: a distância mediana dos golpes dele;
- **livre**: a parte da luta em que ele alcança o outro e o outro não o alcança;
- **colado**: a parte da luta com alguém a menos de `NEAR` dele;
- **primeiro**: quantos segundos ele bate antes de levar o primeiro golpe.
"""

from __future__ import annotations

import argparse
import bisect
import json
import math
import random
import sqlite3
import statistics as st
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

NEAR = 14.0  # colado: o dobro da distância mínima entre dois (`petarena.SEP`)


def at(track: list, ts: list, t: float) -> tuple[float, float]:
    """Onde ele estava no segundo `t`, pela reprise."""
    k = bisect.bisect_right(ts, t)
    if k == 0:
        return track[0][1], track[0][2]
    if k == len(track):
        return track[-1][1], track[-1][2]
    a, b = track[k - 1], track[k]
    f = (t - a[0]) / ((b[0] - a[0]) or 1)
    return a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f


def read(replay: dict, reaches: list[float], limit: float = 60.0, side: list[int] | None = None) -> list[dict]:
    """O que a reprise diz de cada um, contra os rivais (com `side`, os aliados não contam): `hit` (a distância mediana dos golpes), `free` e `glued` (partes do tempo), `first` (a dianteira) e
    `reach` (o alcance na areia desta luta)."""
    from cardline import pet, petarena  # noqa: F401 (o `pet` primeiro: o `petarena` sozinho fecha um círculo)
    n, zoom = len(reaches), max(1.0, max(reaches) / petarena.ZOOM)
    r = [x / zoom for x in reaches]
    tracks = replay["tracks"]
    ts = [[k[0] for k in x] for x in tracks]
    falls: dict[int, list] = defaultdict(list)
    for t, j in replay["downs"]:
        falls[j].append((t, 0))
    for t, j in replay.get("ups", []):
        falls[j].append((t, 1))

    def alive(j: int, t: float) -> bool:
        past = [x for x in sorted(falls[j]) if x[0] <= t]
        return bool(tracks[j]) and (not past or past[-1][1] == 1)

    hits: dict[int, list] = defaultdict(list)
    first_out, first_in = {}, {}
    for s in replay["shots"]:
        t, a, b, dmg, kind = s[:5]
        if a < 0 or a == b or kind not in (0, 1, 2, 3, 8) or not tracks[a] or not tracks[b]:
            continue
        pa, pb = at(tracks[a], ts[a], t), at(tracks[b], ts[b], t)
        hits[a].append(math.dist(pa, pb))
        first_out.setdefault(a, t)
        first_in.setdefault(b, t)
    free, glued, seen = [0] * n, [0] * n, [0] * n
    sides, breaks = list(side) if side else list(range(n)), sorted(replay.get("breaks", ()), key=lambda b: b[0])
    t = .5
    while t < min(replay["time"], limit):
        while breaks and breaks[0][0] <= t:  # os lados novos
            for who, new in zip(breaks[0][1], breaks[0][2]):
                sides[who] = new
            breaks.pop(0)
        live = [j for j in range(n) if alive(j, t)]
        ps = {j: at(tracks[j], ts[j], t) for j in live}
        for a in live:
            ds = {b: math.dist(ps[a], ps[b]) for b in live if b != a and sides[a] != sides[b]}
            if not ds:
                continue
            seen[a] += 1
            glued[a] += min(ds.values()) <= NEAR
            free[a] += any(d <= r[a] for d in ds.values()) and all(d > r[b] for b, d in ds.items())
        t += .5
    return [{"reach": r[i], "hit": st.median(hits[i]) if hits[i] else None, "free": free[i] / seen[i] if seen[i] else 0.0,
             "glued": glued[i] / seen[i] if seen[i] else 0.0,
             "first": first_in.get(i, replay["time"]) - first_out.get(i, replay["time"])} for i in range(n)]


def real(paths: list[str], since: str) -> None:
    seen: dict[int, dict] = {}
    for p in paths:
        con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
        for i, log in con.execute("SELECT id, log FROM pet_battles WHERE at >= ? AND log LIKE '%\"tracks\"%'", (since,)):
            if i not in seen:
                seen[i] = json.loads(log)
    rows = []
    for log in seen.values():
        fs = log["fighters"]
        if len(fs) > 1 and all("reach" in f for f in fs):
            rows += [r | {"n": len(fs)} for r in read(log["replay"], [f["reach"] for f in fs], limit=1e9, side=[f.get("side", i) for i, f in enumerate(fs)]) if r["hit"] is not None]
    print(f"{len(seen)} lutas gravadas desde {since}")
    print(f"   {'na areia':<10}{'alcance':>12}{'lutadores':>11}{'alcança':>9}{'bate a':>8}{'livre':>8}{'colado':>8}")
    for lo, hi in ((2, 2), (3, 4), (5, 99)):
        for a, b in ((0, 20), (20, 26), (26, 33), (33, 60)):
            q = [r for r in rows if lo <= r["n"] <= hi and a <= r["reach"] < b]
            if len(q) >= 8:
                m = lambda k: st.median(r[k] for r in q)  # noqa: E731, B023
                print(f"   {f'{lo} a {hi}' if hi < 99 else f'{lo} ou mais':<10}{f'{a} a {b}':>12}{len(q):>11}{m('reach'):>9.1f}{m('hit'):>8.1f}"
                      f"{st.mean(r['free'] for r in q):>8.0%}{st.mean(r['glued'] for r in q):>8.0%}")


# --- a régua simulada -------------------------------------------------------------------------------------------------------

OPTS: dict = {}
AGUIA_BEFORE = {"far": 1.15, "reach_band": 2.0}  # o Olho de águia até 29/12/2026: sem o preço, e o tanque sem o Corpo a corpo (`--antes`)


def install(opts: dict) -> None:
    """Prepara o processo. `opts`: `antes` (o jogo de antes do par), `talentos` ({CHAVE: {campo: valor}}), `arena` ({CONSTANTE: valor}),
    `v2`, `curva` e `forcas` (as de `bichinho_item_arena.py`, `[P, R]`) e `s` (as opções de `bichinho_unicos_situacao.install`)."""
    import bichinho_unicos_situacao as S
    S.install({"skills": False} | opts.get("s", {}))
    OPTS.update(opts)
    from cardline import petarena, petpower, petskills
    if opts.get("antes"):
        petpower.TALENTS["aguia"]["mod"] = dict(AGUIA_BEFORE)
        petskills.ORDER["tanque"] = tuple(k for k in petskills.ORDER["tanque"] if k != "corpo_a_corpo")
    for key, mod in (opts.get("talentos") or {}).items():
        petpower.TALENTS[key]["mod"].update(mod)
    petpower.V2.update(opts.get("v2") or {})
    for name, value in (opts.get("arena") or {}).items():
        setattr(petarena, name, value)
    if (opts.get("curva") or opts.get("forcas")) and not getattr(petarena.fighter, "bent", False):  # a curva do Poder dos itens e a das forças, só na Arena
        import bichinho_item_arena as IA
        plain = petarena.fighter

        def bent(row, state, items, now, *a, **kw):
            f = plain(row, state, items, now, *a, **kw)
            if opts.get("forcas"):
                whole = max(1.0, sum(f["stats"].values()))
                k = IA.bend(whole, *opts["forcas"]) / whole
                f = plain(row, state | {"stats": {x: v * k for x, v in state["stats"].items()}}, items, now, *a, **kw)
            if opts.get("curva"):
                new = IA.bend(f["rating"], *opts["curva"])
                IA.rescale(f, petarena.power_scale(new) / petarena.power_scale(f["rating"]),
                           (1 + petarena.GEAR_K * new / 10) / (1 + petarena.GEAR_K * f["rating"] / 10))
            return f
        bent.bent = True
        petarena.fighter = bent


def spec_of(name: str, element: str, level: int, dressed: bool) -> dict:
    """`golpe`; `golpe-aguia` (sem o Olho de águia: os pontos seguem a ordem da régua); `arcano^aguia` (com o talento logo depois do
    primeiro do galho); `arcano+aguia` (depois do sexto); `tanque/carapaca` (outra habilidade); `golpe=PEÇA.PEÇA` (os únicos no lugar dos de
    sempre)."""
    import bichinho_unicos_situacao as S
    from cardline import petskills
    name, _, worn = name.partition("=")
    name, _, skill = name.partition("/")
    build = name.replace("+", "-").replace("^", "-").split("-")[0]
    dress = (S.full_dress(build) if dressed else {}) | {S.slot_of(k, build): k for k in worn.split(".") if k}
    spec = S.build_cell(build, element, level, dress | ({"skill": skill} if skill else {}))
    if "-" in name:
        spec |= petskills.tree_kit(build, level, element.partition("+")[0], skip=tuple(name.split("-")[1:]))
    if "^" in name:
        extra = tuple(name.split("^")[1:])
        order = tuple(k for k in petskills.ORDER[build] if k not in extra)
        spec |= petskills.tree_kit(build, level, element.partition("+")[0], order=order[:1] + extra + order[1:])
    if "+" in name:
        extra = tuple(name.split("+")[1:])
        order = tuple(k for k in petskills.ORDER[build] if k not in extra)
        spec |= petskills.tree_kit(build, level, element.partition("+")[0], order=order[:6] + extra + order[6:])
    return spec


def _duel(job):
    import arena_balance as AB
    from cardline import pet, petarena  # noqa: F401 (o `pet` primeiro: o `petarena` sozinho fecha um círculo)
    a, b, k, level, dressed, ea, eb, seed = job
    specs = [dict(spec_of(a, ea, level, dressed), seed=seed), dict(spec_of(b, eb, level, dressed), seed=seed + 1)]
    if k % 2:
        specs.reverse()
    now = AB.NOW + k * 3 * 3600
    fs = [petarena.fighter(*AB.make(**x), now) for x in specs]
    winners, rp = petarena.brawl(fs, [0, 1], now, k, petarena.TIME)
    me = k % 2
    got = read(rp, [f["reach"] for f in fs])
    got[me]["uses"] = sum(1 for x in rp.get("skills", ()) if x[1] == me)
    win = .5 if len(winners) != 1 else float(winners[0] == me)
    return win, got[me], got[1 - me], rp["time"]


def _cycle(job):
    """Uma rodada da arena de seis: `name` no lugar `slot`. `mode` é o `ciclo` de verdade (com volta e placar) ou `seis` (até sobrar um)."""
    import arena_balance as AB
    from cardline import pet, petarena
    name, others, slot, k, level, dressed, mode = job
    picks = list(others)
    picks.insert(slot, name)
    now = AB.NOW + k * 3 * 3600
    fs = [petarena.fighter(*AB.make(**dict(spec_of(b, e, level, dressed), seed=600_000 + 13 * k + i)), now) for i, (b, e) in enumerate(picks)]
    side = petarena.pacts(fs, k, None)
    first = list(side)
    if mode == "ciclo":
        winners, rp = petarena.brawl(fs, side, now, k, limit=pet.ROUND_FIGHT, last=True, hunt=False, respawn=pet.RESPAWN)
        acts = petarena.score(rp, side, winners[0])
        value = acts[slot]["pontos"] / max(1e-9, st.mean(a["pontos"] for a in acts))
    else:
        winners, rp = petarena.brawl(fs, side, now, k, petarena.TIME, last=True, hunt=False)
        value = 6.0 * (winners[0] == slot)
    got = read(rp, [f["reach"] for f in fs], limit=1e9, side=first)[slot]
    return value, got | {"uses": sum(1 for x in rp.get("skills", ()) if x[1] == slot)}


def _wall(job) -> int:
    """O muro dele, sozinho, num lugar da defesa."""
    import arena_balance as AB
    import bichinho_muro as MU
    name, element, place, level, dressed = job
    r, st_, it = AB.make(**dict(spec_of(name, element, level, dressed), seed=7))
    return MU.wall(place, MU.fighter(r, st_, it, AB.NOW, place))


def _boss(job) -> tuple[float, float]:
    """O dano e as quedas dele no chefão de evento de um lugar."""
    import bichinho_unicos_situacao as S
    name, element, place, level, dressed, seeds = job
    return S._boss((place, spec_of(name, element, level, dressed), seeds))


PAIRS = ("mare", "brasa", "folha", "raio", "sombra", "rocha")


# --- os bichinhos de verdade (o banco só para ler) ---------------------------------------------------------------------------

PEOPLE: dict = {}


def load_people(path: str, ids: list[int], opts: dict) -> None:
    """Põe em cada processo os bichinhos do banco, com o que vestem agora. `opts["ranks"]` troca o grau de um talento: {id: {talento: grau}}."""
    install(opts)
    from bichinho_critico import residents_dressed
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    for _, r, st_, items in residents_dressed(con, time.time()):
        if r["id"] in ids:
            state = json.loads(json.dumps(st_))
            for key, rank in (opts.get("ranks") or {}).get(str(r["id"]), {}).items():
                state["talents"] = [x for x in state.get("talents") or [] if x != key] + [key] * rank
            PEOPLE[r["id"]] = (dict(r), state, [dict(i) for i in items])


def _real(job):
    """Uma luta entre bichinhos de verdade: `ids[0]` é o medido. Com dois, um contra um; com mais, o ciclo da Arena."""
    import arena_balance as AB
    from cardline import pet, petarena
    ids, k = job
    order = list(ids)
    random.Random(k).shuffle(order)
    now = AB.NOW + k * 3 * 3600
    fs = [petarena.fighter(PEOPLE[i][0], json.loads(json.dumps(PEOPLE[i][1])), PEOPLE[i][2], now) for i in order]
    slot = order.index(ids[0])
    if len(order) == 2:
        side = [0, 1]
        winners, rp = petarena.brawl(fs, side, now, k, petarena.TIME)
        value = .5 if len(winners) != 1 else float(winners[0] == slot)
        got = read(rp, [f["reach"] for f in fs])[slot]
    else:
        side = petarena.pacts(fs, k, None)
        first = list(side)
        winners, rp = petarena.brawl(fs, side, now, k, limit=pet.ROUND_FIGHT, last=True, hunt=False, respawn=pet.RESPAWN)
        acts = petarena.score(rp, side, winners[0])
        value = acts[slot]["pontos"] / max(1e-9, st.mean(x["pontos"] for x in acts))
        got = read(rp, [f["reach"] for f in fs], limit=1e9, side=first)[slot]
    return value, got


def people(a, opts: dict) -> None:
    ids = [int(x) for x in a.vivos.split(",")]
    with ProcessPoolExecutor(a.procs, initializer=load_people, initargs=(a.banco, ids, opts)) as pool:
        me, others = ids[0], ids[1:]
        show = lambda name, xs, unit: print(f"   {name:<26}{unit(st.mean(x[0] for x in xs)):>8} ± {unit(st.stdev(x[0] for x in xs) / len(xs) ** .5):<6} alcança {st.mean(x[1]['reach'] for x in xs):>5.1f}   "  # noqa: E731
                                            f"bate a {st.median(x[1]['hit'] for x in xs if x[1]['hit'] is not None):>5.1f}   livre {st.mean(x[1]['free'] for x in xs):>4.0%}   colado {st.mean(x[1]['glued'] for x in xs):>4.0%}")
        for foe in others if a.lutas else ():
            show(f"#{me} contra o #{foe}", list(pool.map(_real, [((me, foe), k) for k in range(a.lutas)], chunksize=2)), lambda v: f"{v:.0%}")
        if a.rodadas:
            rng = random.Random(a.semente)
            tables = [(me, *rng.sample(others, min(5, len(others)))) for _ in range(a.rodadas)]
            show(f"#{me} na arena de seis", list(pool.map(_real, [(t, 10_000 + k) for k, t in enumerate(tables)], chunksize=1)), lambda v: f"{v:.2f}")


def simulate(a, opts: dict) -> dict:
    out: dict = {}
    with ProcessPoolExecutor(a.procs, initializer=install, initargs=(opts,)) as pool:
        for level in a.niveis:
            if "duelo" in a.partes:
                print(f"\n== um contra um, nível {level}, {a.lutas} lutas por linha{', com os seis únicos da build' if a.vestidos else ''}")
                print(f"   {'quem':<22}{'contra':<16}{'vence':>7}{'alcança':>9}{'bate a':>8}{'livre':>8}{'colado':>8}{'dianteira':>11}{'dura':>7}{'usa':>6}")
                jobs, keys, kins = [], [], []  # `kins`: o rival é de um dos dois elementos dele
                for q in a.quem:
                    for foe in a.contra:
                        for k in range(a.lutas):
                            ea, eb = PAIRS[k % 6], PAIRS[(k // 6 + k) % 6]
                            if a.segundo:
                                ea, eb = (f"{x}+{PAIRS[(PAIRS.index(x) + 1 + n % 5) % 6]}" for x, n in ((ea, k // 36), (eb, k // 36 + k)))
                            jobs.append((q, foe, k, level, a.vestidos, ea, eb, 1_000_000 * a.semente + 50_000 + 101 * k))
                            keys.append((q, foe))
                            kins.append(eb.partition("+")[0] in ea.split("+"))
                got, kin = defaultdict(list), defaultdict(list)
                for key, near, x in zip(keys, kins, pool.map(_duel, jobs, chunksize=4)):
                    got[key].append(x)
                    kin[key, near].append(x[0])
                for (q, foe), xs in got.items():
                    me = [x[1] for x in xs]
                    hit = [m["hit"] for m in me if m["hit"] is not None]
                    row = {"vence": st.mean(x[0] for x in xs), "alcance": st.mean(m["reach"] for m in me), "bate": st.median(hit) if hit else 0,
                           "livre": st.mean(m["free"] for m in me), "colado": st.mean(m["glued"] for m in me),
                           "dianteira": st.median(m["first"] for m in me), "dura": st.median(x[3] for x in xs), "usa": st.mean(m["uses"] for m in me)}
                    out[f"{level}:{q}:{foe}"] = row
                    print(f"   {q:<22}{foe:<16}{row['vence']:>7.0%}{row['alcance']:>9.1f}{row['bate']:>8.1f}{row['livre']:>8.0%}{row['colado']:>8.0%}"
                          f"{row['dianteira']:>10.1f}s{row['dura']:>6.0f}s{row['usa']:>6.1f}"
                          + (f"   de um dos dois elementos dele {st.mean(kin[(q, foe), True]):.0%}, os outros {st.mean(kin[(q, foe), False]):.0%}" if a.segundo else ""))
            if "defesa" in a.partes:
                from cardline import pet, petdefense  # noqa: F401 (o `pet` primeiro)
                spots = [(e, pl) for pl in petdefense.BOSSES for e in PAIRS[:a.elementos]]
                print(f"\n== a defesa, sozinho, nível {level}: a média do muro nos {len(petdefense.BOSSES)} lugares")
                for q in a.quem:
                    xs = list(pool.map(_wall, [(q, e, pl, level, a.vestidos) for e, pl in spots], chunksize=1))
                    out[f"{level}:{q}:defesa"] = dict(zip([f"{pl}:{e}" for e, pl in spots], xs))
                    print(f"   {q:<22}muro {st.mean(xs):>7.1f}   (de {min(xs)} a {max(xs)})")
            if "chefoes" in a.partes:
                from cardline import pet, petdefense, petreunion  # noqa: F401
                spots = [(e, pl) for pl in petdefense.BOSSES if pl in petreunion.ROLE_OF for e in PAIRS[:a.elementos]]
                print(f"\n== os chefões de evento, nível {level}: o dano da rodada, na média (geométrica) dos doze")
                for q in a.quem:
                    xs = list(pool.map(_boss, [(q, e, pl, level, a.vestidos, a.sementes) for e, pl in spots], chunksize=1))
                    out[f"{level}:{q}:chefoes"] = {f"{pl}:{e}": round(x[0], 1) for (e, pl), x in zip(spots, xs)}
                    print(f"   {q:<22}dano {math.exp(st.mean(math.log(max(1.0, x[0])) for x in xs)):>10.0f}   quedas {st.mean(x[1] for x in xs):.2f}")
            for mode in [m for m in ("seis", "ciclo") if m in a.partes]:
                print(f"\n== a arena de seis ({'com volta e placar, em vezes a média' if mode == 'ciclo' else 'até sobrar um, em vezes o esperado'}), nível {level}, {a.rodadas} rodadas")
                rng = random.Random(level * 1000 + a.semente)
                field = [(b, e) for b in a.mesa for e in PAIRS]
                tables = [(rng.sample(field, 5), rng.randrange(6)) for _ in range(a.rodadas)]
                for q in a.quem:
                    jobs = [((q, PAIRS[k % 6]), others, slot, k + 10_000 * a.semente, level, a.vestidos, mode) for k, (others, slot) in enumerate(tables)]
                    xs = list(pool.map(_cycle, jobs, chunksize=2))
                    me = [x[1] for x in xs]
                    hit = [m["hit"] for m in me if m["hit"] is not None]
                    row = {"vale": st.mean(x[0] for x in xs), "bate": st.median(hit) if hit else 0, "livre": st.mean(m["free"] for m in me),
                           "colado": st.mean(m["glued"] for m in me), "alcance": st.mean(m["reach"] for m in me)}
                    out[f"{level}:{q}:{mode}"] = row
                    print(f"   {q:<22}vale {row['vale']:.2f} ± {st.stdev(x[0] for x in xs) / len(xs) ** .5:.2f}   alcança {row['alcance']:.1f}   bate a {row['bate']:.1f}   "
                          f"livre {row['livre']:.0%}   colado {row['colado']:.0%}   usa {st.mean(m['uses'] for m in me):.1f}")
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--reais", nargs="*", help="os bancos com as reprises (abertos só para ler)")
    p.add_argument("--desde", default="2026-12-21")
    p.add_argument("--vivos", help="os números dos bichinhos de verdade; o primeiro é o medido, contra cada um dos outros e na arena de seis")
    p.add_argument("--banco", default="data/cardline.db")
    p.add_argument("--partes", default="duelo")
    p.add_argument("--quem", default="golpe,golpe-aguia,tanque,arcano")
    p.add_argument("--contra", default="tanque,golpe,arcano,suporte")
    p.add_argument("--mesa", default="tanque,golpe,arcano", help="as builds de quem enche a arena de seis")
    p.add_argument("--niveis", default="400")
    p.add_argument("--lutas", type=int, default=72)
    p.add_argument("--rodadas", type=int, default=120)
    p.add_argument("--vestidos", action="store_true")
    p.add_argument("--segundo", action="store_true", help="os dois lados com o segundo elemento (os seis pares da régua dos únicos)")
    p.add_argument("--elementos", type=int, default=1, help="quantos elementos dele entram na defesa e nos chefões")
    p.add_argument("--sementes", type=int, default=4, help="as rodadas de cada chefão")
    p.add_argument("--antes", action="store_true", help="o jogo de antes do par: o Olho de águia sem o preço, e o tanque sem o Corpo a corpo")
    p.add_argument("--opts", default="{}", help="em JSON, o que muda só nesta rodada (`install`): talentos, arena, curva, forcas...")
    p.add_argument("--semente", type=int, default=0)
    p.add_argument("--procs", type=int, default=14)
    p.add_argument("--saida")
    a = p.parse_args()
    if a.antes:
        a.opts = json.dumps(json.loads(a.opts) | {"antes": True})
    if a.reais is not None:
        return real(a.reais or ["data/cardline.db"], a.desde)
    if a.vivos:
        return people(a, json.loads(a.opts))
    a.partes, a.quem, a.contra, a.mesa = (x.split(",") for x in (a.partes, a.quem, a.contra, a.mesa))
    a.niveis = [int(x) for x in a.niveis.split(",")]
    t0 = time.time()
    out = simulate(a, json.loads(a.opts))
    print(f"\n({time.time() - t0:.0f} s)")
    if a.saida:
        Path(a.saida).write_text(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
