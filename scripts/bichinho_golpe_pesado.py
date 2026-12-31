"""A troca do tanque no nível 400, sem ler o banco.

    uv run python scripts/bichinho_golpe_pesado.py --lutas 1 --procs 4
    uv run python scripts/bichinho_golpe_pesado.py --vestidos --arma perfeita --campos
    uv run python scripts/bichinho_golpe_pesado.py --chefes --lutas 4 --procs 4
    uv run python scripts/bichinho_golpe_pesado.py --kit-chefes --lutas 2 --campos

A régua dos únicos dá as forças, a árvore e os conjuntos. O tanque de referência gasta os últimos nove pontos em
magias. O segundo fecha o Golpe pesado no lugar delas. O terceiro também veste os quatro únicos e o Sinete.
A opção --vestidos inclui a mistura que preserva a regeneração do Coração da Raiz Antiga em vez de usar o Amuleto.
Com --vestidos, todos começam com os seis únicos de sempre e os quatro novos substituem os do mesmo espaço.
Sem a opção, as peças de sempre vêm sem efeito. A arma usa o céu e o entalhe da régua das armas.

Cada rodada cruza os seis elementos dos dois lados contra as três builds, com os mesmos bichinhos nas três variantes.
A frequência conta as tentativas do golpe comum da reprise, inclusive os erros. A maior pancada inclui o crítico.
As duas colunas mostram a mediana das lutas. Com --campos, mede também o muro sozinho e o dano líquido nos doze
chefões de evento, com os seis elementos do tanque.

--chefes roda só a comparação solo dos quatro kits, sempre com os seis únicos de referência da build e o mesmo
Sinete. O pesado troca a Capa do Kraken pelo Lenço da Espreita e fecha o Golpe pesado. Em cada elemento mede as
três fases sem afixos. No evento, a parte da barra por rodada e o tempo no chão. No Covil, o grau estimado que
ainda cai dentro de uma hora, somando o tempo de cada terço da barra pela média de dano da fase dele.
Com --kit-chefes, leva esses mesmos equipamentos aos duelos e, com --campos, também à defesa.
"""

from __future__ import annotations

import argparse
import copy
import statistics
from concurrent.futures import ProcessPoolExecutor

import arena_balance as arena
import bichinho_armas as arms
import bichinho_chefoes_habilidades as bosses
import bichinho_muro as wall
import bichinho_unicos_situacao as gear

from cardline import pet, petarena, petarms, petdefense, petlair, petlive, petreunion, petskills, petunique

LEVEL = 400
VARIANTS = ("referência", "talento", "completo")
PIECES = ("elmo_fortaleza", "amuleto_retorno", "lenco_espreita", "botas_arranque")
PLACES = ("bosque", "forte")
SOLO = ("tanque", "pesado", "arcano", "golpe")


def variants(args):
    if args.kit_chefes:
        return ("referência", "lenço")
    return VARIANTS + ("com coração",) if args.vestidos else VARIANTS


def setup() -> None:
    gear.install({})
    petarms.skies = lambda place, now: {"neve"}  # como em bichinho_armas, só a perfeita pega o tempo bom


def make(build, element, seed, variant, args):
    worn = gear.full_dress(build) if args.vestidos else {}
    if variant in ("completo", "com coração"):
        worn.update({petunique.UNIQUES[key]["kind"]: key for key in PIECES if variant == "completo" or key != "amuleto_retorno"})
    elif variant == "lenço":
        worn["lenco"] = "lenco_espreita"
    spec = gear.build_cell(build, element, LEVEL, worn)
    if build == "tanque":
        order = [key for key in petskills.ORDER[build] if key != "golpe_pesado"]
        if variant != "referência":
            order.insert(order.index("corpo_a_corpo") + 1, "golpe_pesado")
        spec.update(petskills.tree_kit(build, LEVEL, element, order=order))
    row, state, items = arena.make(seed, **spec)
    if variant in ("completo", "com coração") or args.kit_chefes:
        items.append(arms.item("sinete", args.arma))
    return row, state, items


def duel(job):
    variant, foe, k, args = job
    n = len(pet.WHEEL)
    element, rival = pet.WHEEL[k % n], pet.WHEEL[k // n % n]
    now = arena.NOW + k * 3 * 3600
    side = (k + k // (n * n)) % 2  # quem desafia se alterna e inverte na próxima volta pelos 36 pares
    seed = 7000 + 7 * k
    pair = [make("tanque", element, seed, variant, args), make(foe, rival, seed + 1, "referência", args)]
    if side:
        pair.reverse()
    fighters = [petarena.fighter(*entry, now) for entry in pair]
    teams = petarena.pacts(fighters, k, (0, 1))
    wins, replay = petarena.brawl(fighters, teams, now, k, last=True, hunt=True)
    shots = [s for s in replay["shots"] if s[1] == side and s[4] in (0, 1, 3, 8, 12)]
    # A segunda pancada de um golpe duplo tem o mesmo instante e não custa outra tentativa.
    tries = len({s[0] for s in shots})
    return side in wins, tries / replay["time"], max((s[3] for s in shots), default=0)


def field(job):
    variant, place, element, event, args = job
    row, state, items = make("tanque", element, 11, variant, args)
    if not event:
        return wall.wall(place, wall.fighter(row, state, items, arena.NOW, place))
    fighter = petreunion.brawler(row, state, items, arena.NOW, place, True) | {"awake": True, "auto_k": 0}
    damage, _ = bosses.run(place, "evento", [fighter], (0,), args.lutas)
    return damage[0]


def fields(pool, args) -> None:
    places = [x for x in petdefense.BOSSES if x in petreunion.ROLE_OF]
    print("\nMuro médio por lugar e dano total nos chefões em relação à referência")
    base = None
    for variant in variants(args):
        jobs = [(variant, p, e, False, args) for e in pet.WHEEL for p in PLACES]
        jobs.extend((variant, p, e, True, args) for e in pet.WHEEL for p in places)
        results = list(pool.map(field, jobs))
        edge = len(PLACES) * len(pet.WHEEL)
        damage = sum(results[edge:])
        if base is None:
            base = damage
        walls = [statistics.mean(results[i:edge:len(PLACES)]) for i in range(len(PLACES))]
        print(f"{variant:12} Bosque {walls[0]:7.1f} · Forte {walls[1]:7.1f} · chefões {damage / base:.2f}×", flush=True)


def solo(job):
    place, element, build, args = job
    kit, variant = ("tanque", "lenço") if build == "pesado" else (build, "referência")
    row, state, items = make(kit, element, 11, variant, args)
    state["place"] = place
    bros, _ = bosses.brothers(place, "evento")
    duration = petdefense.LEVEL_TIME

    def fighter(profile):
        return petreunion.brawler(row, state, items, arena.NOW, place, profile == "chefoes", profile) | {"awake": True, "auto_k": 0}

    def phase_mean(member, phase, tier=0):
        ref = petreunion.lair_ref(petlair.level(tier)) | {"rounds": petlair.ROUNDS} if tier else None
        ev = petreunion.solo_event(place, {"keys": []}, phase, False, ref)
        hp = petlair.tier_hp(place, tier) if tier else petdefense.event_hp(place)
        points = down = 0.0
        for seed in range(args.lutas):
            # O mesmo sorteio para todos, inclusive no Covil, pela semente da régua do tanque.
            salt = f"ci-covil:tanque:{LEVEL}:{seed + 1}" if tier else f"pesado:{place}:{phase}:{seed}"
            team = [copy.deepcopy(member)]
            result = petreunion.fight(team, [0], [True], bros, salt, length=duration, record=not tier, event=ev)
            room = {"pets": team, "crowd": 1, "event": ev, "hp_max": hp}
            points += sum(petlive.free_points(room, result, duration).values()) / hp
            if not tier:
                replay = result["replay"]
                # Quem ainda está caído no fim só perde o que sobrou da rodada.
                down += sum(up[0] - fall[0] for fall, up in zip(replay["downs"], replay["ups"] + [[duration]]))
        return points / args.lutas, down / args.lutas

    event = fighter("chefoes")
    bar, down = zip(*(phase_mean(event, phase) for phase in (1, 2, 3)))
    lair = fighter("covil")
    lo, hi = 0, 1001  # o mesmo teto de scripts/ci/reguas.py
    while hi - lo > 1:
        tier = (lo + hi) // 2
        seconds = 0.0
        for phase in (1, 2, 3):
            rate, _ = phase_mean(lair, phase, tier)
            seconds += duration / (3 * rate) if rate else float("inf")
            if seconds > petlair.STAY:
                hi = tier
                break
        else:
            lo = tier
    return statistics.mean(bar), statistics.mean(down), lo


def compare_bosses(pool, args) -> None:
    print(f"Nível {LEVEL} · Sinete +{arms.POINTS[args.arma][0]} · sorteios por fase: {args.lutas} · média dos seis elementos")
    print(f"Evento em {petdefense.LEVEL_TIME:g} s (barra e segundos no chão) e grau do Covil, nessa ordem")
    print(f"{'Chefão':22}" + "".join(f"  {b.capitalize():^22}" for b in SOLO))
    totals = {b: [] for b in SOLO}

    def show(label, rows):
        cells = []
        for build in SOLO:
            bar, down, tier = map(statistics.mean, zip(*rows[build]))
            cells.append(f"{bar:7.2%} {down:5.1f} s {tier:6.1f}")
        print(f"{label:22}  " + "  ".join(cells), flush=True)

    for place, spec in petlair.bosses().items():
        rows = {b: [] for b in SOLO}
        jobs = [(place, e, b, args) for e in pet.WHEEL for b in SOLO]
        for (_, _, build, _), result in zip(jobs, pool.map(solo, jobs)):
            rows[build].append(result)
            totals[build].append(result)
        show(spec["label"], rows)
    show("Média", totals)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lutas", type=int, default=1, help="repetições por par de elementos e sementes por chefão")
    parser.add_argument("--procs", type=int, default=4)
    parser.add_argument("--vestidos", action="store_true")
    parser.add_argument("--arma", choices=arms.POINTS, default="meio")
    parser.add_argument("--campos", action="store_true", help="inclui a defesa e os chefões")
    parser.add_argument("--chefes", action="store_true", help="compara os quatro kits no evento e no Covil, sem duelos")
    parser.add_argument("--kit-chefes", action="store_true", help="leva os kits de --chefes aos duelos, com o mesmo Sinete dos dois lados")
    args = parser.parse_args()
    if min(args.procs, args.lutas) < 1:
        parser.error("Escolha pelo menos uma luta e um processo.")
    if args.chefes or args.kit_chefes:
        args.vestidos = args.kit_chefes = True
    if args.chefes:
        with ProcessPoolExecutor(args.procs, initializer=setup) as pool:
            compare_bosses(pool, args)
        return
    count = len(pet.WHEEL) ** 2 * args.lutas
    print(f"Nível {LEVEL} · {count} duelos por linha · {'com' if args.vestidos else 'sem'} únicos de referência · arma {args.arma}")
    print(f"{'tanque':12} {'contra':9} {'vitórias':>8}  {'golpes/s':>8}  {'maior pancada':>13}")
    with ProcessPoolExecutor(args.procs, initializer=setup) as pool:
        for foe in gear.FOES:
            for variant in variants(args):
                jobs = [(variant, foe, k, args) for k in range(count)]
                wins, rate, hit = zip(*pool.map(duel, jobs))
                print(f"{variant:12} {foe:9} {statistics.mean(wins):8.1%}  {statistics.median(rate):8.2f}  {statistics.median(hit):13.0f}", flush=True)
        if args.campos:
            fields(pool, args)


if __name__ == "__main__":
    main()
