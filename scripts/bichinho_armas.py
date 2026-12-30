"""A régua das armas (`petarms`, docs/bichinho-armas.md): o que cada uma muda nos três campos, com o antes ao lado.

    uv run python scripts/bichinho_armas.py duelo --lutas 6            # o um contra um da Arena no 400, todas nos três pontos
    uv run python scripts/bichinho_armas.py defesa chefoes             # o muro e a vida tirada dos chefões
    uv run python scripts/bichinho_armas.py efeito                     # cada arma em cada chefão: os usos e o que ela fez mesmo
    uv run python scripts/bichinho_armas.py duelo --armas trovao --mexe trovao.v=1.2

Os três **pontos** são os da vida de uma arma: `nova` (+0, qualidade 0), `meio` (+15, qualidade 50) e `perfeita` (+50, qualidade
100 e um tempo bom raro no céu). O bichinho é o da régua equilibrada (`bichinho_equilibrio.py`: lendário, seis itens lendários e o
conjunto do tipo), no nível 400. As metas: a perfeita rende até +7 pontos na média do duelo, a do meio de +1 a +3, e nenhuma
célula com arma ganha de todas (o mínimo abaixo de 45%). Não lê o banco.
"""

from __future__ import annotations

import argparse
import itertools
import statistics
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent)]

import arena_balance as AB  # noqa: E402
import bichinho_equilibrio as E  # noqa: E402

from cardline import pet, petarms  # noqa: E402

LEVEL = 400
POINTS = {"nova": (0, 0, False), "meio": (15, 50, False), "perfeita": (50, 100, True)}  # o refino, a qualidade e o tempo bom no céu
_MAKE = E._make_patched


def item(key: str, point: str) -> dict:
    refine, q, sky = POINTS[point]
    return {"id": 999, "kind": petarms.KIND, "shape": 0, "rarity": "lendario", "level": 1, "element": None, "seed": 1, "effect": key,
            "refine": refine, "source": "regua", "quality": None, "fails": None, "pet_id": 1,
            "arm": {"good": "neve" if sky else "sol", "bad": [], "notch": "fundo", "q": q, "set": None}}


def _make(seed: int, **kw):
    arm = kw.pop("arm", None)
    row, st, items = _MAKE(seed, **kw)
    return row, st, items + ([item(*arm)] if arm else [])


def _install(opts: dict, mexe: list) -> None:
    E._install(opts)
    AB.make = _make
    petarms.skies = lambda place, now: {"neve"}  # o céu da régua: só a perfeita tem este tempo como bom
    for key, field, value in mexe:
        petarms.ARMS[key][field] = value


def duel(pool, a) -> None:
    """O um contra um: build × elemento contra build × elemento, a arma só do lado de quem mede."""
    pairs = list(itertools.product(E.BUILDS, pet.WHEEL, E.BUILDS, pet.WHEEL))

    def run(arm):
        games = [(dict(E.cell(b, e, LEVEL), **({"arm": arm} if arm else {})), E.cell(fb, fe, LEVEL), 200_000 * (p + 1) + LEVEL)
                 for p, (b, e, fb, fe) in enumerate(pairs)]
        by, cell = defaultdict(list), defaultdict(list)
        for (b, e, fb, _), v in zip(pairs, E.duels(pool, games, a.lutas)):
            by[b, fb].append(v)
            cell[b, e].append(v)
        return {k: 100 * statistics.mean(v) for k, v in by.items()}, {k: min(v) for k, v in cell.items()}

    base, low = run(None)
    print("sem arma   " + "  ".join(f"{b[:3]}>{f[:3]} {base[b, f]:3.0f}" for b in E.BUILDS for f in E.BUILDS)
          + f"  (a célula de mínimo mais alto: {max(low, key=low.get)} {max(low.values()):.2f})", flush=True)
    for key in a.armas:
        for point in a.pontos:
            got, low = run((key, point))
            own = {b: statistics.mean(got[b, f] - base[b, f] for f in E.BUILDS) for b in E.BUILDS}
            top = [f"{b}/{e}" for (b, e), v in low.items() if v >= .45]
            print(f"{key:8} {point:8} média {statistics.mean(own.values()):+5.1f} | " + " | ".join(
                f"{b[:3]} {own[b]:+5.1f} (" + " ".join(f"{got[b, f] - base[b, f]:+3.0f}" for f in E.BUILDS) + ")" for b in E.BUILDS)
                + (f"  SOBERANA {top}" if top else ""), flush=True)


def _wall(args):
    build, element, place, seed, arm = args
    import bichinho_muro as MU
    row, st, items = AB.make(**dict(E.cell(build, element, LEVEL), seed=seed, **({"arm": arm} if arm else {})))
    return MU.wall(place, MU.fighter(row, st, items, AB.NOW, place))


def defense(pool, a) -> None:
    """O muro sozinho, na caça e no Forte: o quanto o nível que ele segura muda, em %, na média de `--sortes` bichinhos por célula.
    O muro do tanque na caça depende muito da sorte: o Catavento, que não sai na defesa, é o controle. O que ele "muda" é só sorte, e
    diferença menor que essa não diz nada."""
    keys = [(b, e, x, 7 + 10 * s) for x in a.lugares for b in E.BUILDS for e in pet.WHEEL for s in range(a.sortes)]
    base = dict(zip(keys, pool.map(_wall, [(*k, None) for k in keys])))
    print("o muro sem arma: " + "  ".join(f"{x} {statistics.mean(v for k, v in base.items() if k[2] == x):.0f}" for x in a.lugares), flush=True)
    for key in a.armas:
        for point in a.pontos:
            got = dict(zip(keys, pool.map(_wall, [(*k, (key, point)) for k in keys])))
            gain = {k: 100 * (got[k] / base[k] - 1) for k in keys}
            print(f"{key:8} {point:8} média {statistics.mean(gain.values()):+5.1f}% | " + "  ".join(
                f"{x} {statistics.mean(v for k, v in gain.items() if k[2] == x):+5.1f}" for x in a.lugares) + " | " + "  ".join(
                f"{b[:3]} {statistics.mean(v for k, v in gain.items() if k[0] == b):+5.1f}" for b in E.BUILDS), flush=True)


def _boss(args):
    import bichinho_chefoes_habilidades as H
    from cardline import petreunion as R
    place, build, element, arm, seeds, n = args
    team = []
    for k in range(n):
        row, st, items = AB.make(**dict(E.cell(build, element, LEVEL), seed=11 + k, **({"arm": arm} if arm else {})))
        team.append(R.brawler(row, st, items, AB.NOW, place, True) | {"awake": True, "auto_k": 0})
    return H.run(place, "evento", team, (0,) * n, seeds)


def bosses(pool, a) -> None:
    """O chefão de evento (nivelado): o dano de um bichinho sozinho e o de um time de cinco, todos com a mesma arma, em vezes o de
    sem arma. O time mostra se o controle de muitas armas prende o chefão. O `soma` é o que muda no dano das três builds juntas: no
    400 o tanque tira perto de um quarentavo do que o golpe tira, e um +30% só dele não é quase nada na luta."""
    from cardline import petdefense, petreunion
    places = [x for x in petdefense.BOSSES if x in petreunion.ROLE_OF]
    for n in (1, 5):
        keys = [(x, b, e) for x in places for b in E.BUILDS for e in pet.WHEEL[::2]]

        def total(arm):  # o dano da sala e as quedas de cada um, por célula
            runs = dict(zip(keys, pool.map(_boss, [(*k, arm, a.sementes, n) for k in keys])))
            return {k: sum(d) for k, (d, _) in runs.items()}, statistics.mean(x for _, falls in runs.values() for x in falls)

        base, fell = total(None)
        print(f"{n} sem arma: {fell:.2f} quedas", flush=True)
        for key in a.armas:
            for point in a.pontos:
                got, falls = total((key, point))
                rel = {k: 100 * (got[k] / base[k] - 1) for k in keys}
                by = {x: statistics.mean(v for k, v in rel.items() if k[0] == x) for x in places}
                top = max(by, key=by.get)
                print(f"{n} {key:8} {point:8} média {statistics.mean(rel.values()):+5.1f}%  soma "
                      f"{100 * (sum(got.values()) / sum(base.values()) - 1):+5.1f}% | " + "  ".join(
                    f"{b[:3]} {statistics.mean(v for k, v in rel.items() if k[1] == b):+5.1f}" for b in E.BUILDS)
                    + f" | mais em {top} {by[top]:+.0f}%, menos em {min(by, key=by.get)} {min(by.values()):+.0f}% | {falls:.2f} quedas", flush=True)


# o que a régua do efeito conta de cada arma, na unidade dela (`log["arma efeito:…"]` de `petreunion.fight`): os segundos em que a
# arma mexeu mesmo no irmão, ou o tanto do golpe que ela tirou (em vidas de quem a leva), ou o dano (em segundos do dano dele)
EFFECT = {"vulto": ("vulto", "s sumido"), "onda": ("onda", "s de passos"), "sopro": ("sopro", "s sem bater"), "raizes": ("raizes", "s preso"),
          "gelo": ("gelo", "s de golpe"), "lingua": ("lingua", "s chamado"), "vento": ("vento", "vidas"), "veneno": ("veneno", "s de dano"),
          "mordida": ("mordida", "s de dano"), "gosmas": ("gosmas", "vidas"), "trovao": ("trovao", "s de dano"), "pisao": ("pisao", "s atordoado"),
          "sinete": ("sinete", "marcas gastas")}


def _effect(args):
    """Uma arma num chefão: quantas vezes saiu por luta e o que ela fez, na sala de três (tanque, golpe e arcano), com a arma num só."""
    import bichinho_chefoes_habilidades as H
    from cardline import petdefense, petlair
    from cardline import petreunion as R
    place, ctx, build, arm, seeds = args
    team = []
    for k, b in enumerate(E.BUILDS):
        row, st, items = AB.make(**dict(E.cell(b, "mare", LEVEL), seed=11 + k, **({"arm": arm} if b == build else {})))
        team.append((R.brawler(row, st, items, AB.NOW, place, False, "covil") if ctx == "covil" else R.brawler(row, st, items, AB.NOW, place, True))
                    | {"awake": True, "auto_k": 0})
    me = next(k for k, b in enumerate(E.BUILDS) if b == build)
    bros, aim = H.brothers(place, ctx if ctx in ("reuniao", "furia") else "evento")
    event = R.solo_event(place, {"keys": []}, 1, False) if ctx == "evento" else None
    if ctx == "covil":
        event = R.solo_event(place, {"keys": []}, 1, False, R.lair_ref(petlair.level(160)) | {"rounds": petlair.ROUNDS})
    elif ctx == "rainha":
        event = R.solo_event(place, {"keys": []}, 1, False, None, ["folha", petdefense.QUEEN_IMMUNE]) | {"fresh": petdefense.QUEEN_IMMUNE}
    unit = {"vidas": team[me]["hp_max"], "s de dano": R.dps(team[me])}.get(EFFECT[arm[0]][1], 1.0)
    uses, got, cut = 0, 0.0, 0.0
    for s in range(seeds):
        log = R.fight([dict(p) for p in team], [aim] * 3, [False] * 3, bros, f"efeito:{ctx}:{place}:{s}", 1.0, event=event)["log"]
        uses += log["arma:" + arm[0]]
        got += log["arma efeito:" + EFFECT[arm[0]][0]] / unit
        cut += log["arma efeito:cura cortada"]
    return uses / seeds, got / seeds, cut / seeds


def effects(pool, a) -> None:
    """A arma pega no chefão? Em cada um dos doze e em cada contexto: os usos por luta / o efeito por luta. O zero no efeito com uso é
    garra jogada fora; o zero nos dois é a arma que não tem hora ali."""
    from cardline import petdefense, petreunion
    places = [x for x in petdefense.BOSSES if x in petreunion.ROLE_OF]
    for ctx in a.contextos:
        for build in a.builds:
            print(f"== {ctx}, a arma no {build} ==\n{'':8}" + " ".join(f"{petdefense.BOSSES[x]['key'][:9]:>10}" for x in places), flush=True)
            for key in a.armas:
                got = list(pool.map(_effect, [(x, ctx, build, (key, a.pontos[-1]), a.sementes) for x in places]))
                print(f"{key:8}" + " ".join(f"{u:4.1f}/{e:<5.2f}" for u, e, _ in got) + f"  {EFFECT[key][1]}", flush=True)
                if key == "mordida":
                    print(f"{'  cura':8}" + " ".join(f"{c:10.3f}" for *_, c in got) + "  pontos de vida que ele não fechou", flush=True)


PARTS = {"duelo": duel, "defesa": defense, "chefoes": bosses, "efeito": effects}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("parts", nargs="+", choices=list(PARTS))
    p.add_argument("--armas", type=lambda s: s.split(","), default=list(petarms.ARMS))
    p.add_argument("--pontos", type=lambda s: s.split(","), default=list(POINTS))
    p.add_argument("--lutas", type=int, default=4, help="as lutas de cada par do duelo (324 pares)")
    p.add_argument("--lugares", type=lambda s: s.split(","), default=["pico", "bosque", "forte", "praca", "abismo"])
    p.add_argument("--sortes", type=int, default=6, help="os bichinhos de cada célula no muro")
    p.add_argument("--sementes", type=int, default=8, help="as sementes de cada luta de chefão")
    p.add_argument("--contextos", type=lambda s: s.split(","), default=["evento", "covil", "reuniao", "furia", "rainha"], help="os da parte `efeito`")
    p.add_argument("--builds", type=lambda s: s.split(","), default=["golpe", "tanque"], help="quem leva a arma na parte `efeito`")
    p.add_argument("--procs", type=int, default=14)
    p.add_argument("--mexe", action="append", default=[], help="ARMA.CAMPO=VALOR, só nesta rodada")
    a = p.parse_args()
    mexe = [(k, f, float(v)) for k, f, v in ((*x.partition("=")[0].split("."), x.partition("=")[2]) for x in a.mexe)]
    opts = {"v2": True, "skills": True}
    _install(opts, mexe)
    with ProcessPoolExecutor(a.procs, initializer=_install, initargs=(opts, mexe)) as pool:
        for part in a.parts:
            PARTS[part](pool, a)


if __name__ == "__main__":
    main()
