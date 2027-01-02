"""O Avatar do elemento mais forte só na defesa e nos chefões (24/12/2026, o dono: "tô achando o avatar fraco demais [...] valida
o muro dele, valida contra os chefes que o arcano deveria ganhar, e valida na arena [...] ele não pode ser soberano também").

`hoje` é o Avatar de antes e `raio+sobra25`, o escolhido (docs/bichinho-avatar.md). As alavancas (`petpower.V2`): `avatar_sobra` (a parte da garra acima do teto que vai para os estouros),
`avatar_raio` (o raio do estouro, em vezes o do poder) e `avatar_tinta` (na tinta do Kraken o estouro não erra, como o poder).
As células são as da régua equilibrada (`bichinho_equilibrio.py`). As partes: `muro`, `tempo`, `chefoes` e `reuniao`. A arena é do
`bichinho_equilibrio.py` (o `matriz` e o `ciclo`).

    PYTHONPATH=. python scripts/bichinho_avatar.py muro chefoes --niveis 120,220,400 --saida /tmp/avatar.json
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import arena_balance as AB  # noqa: E402
import bichinho_equilibrio as EQ  # noqa: E402
from cardline import petdefense, petfighter, petpower, petreunion as R, petskills  # noqa: E402

PLACES = ("praca", "dunas", "abismo", "cidadela", "geleira", "pantano", "forte")
OLD = {"avatar_raio": .6, "avatar_tinta": 0.0, "avatar_sobra": 0.0}  # o Avatar de antes de 24/12/2026
VARIANTS = {"hoje": OLD, "raio": OLD | {"avatar_raio": 1.0}, "tinta": OLD | {"avatar_tinta": 1.0},
            "sobra25": OLD | {"avatar_sobra": .25}, "sobra50": OLD | {"avatar_sobra": .5}, "sobra100": OLD | {"avatar_sobra": 1.0},
            "raio+sobra25": {"avatar_raio": 1.0, "avatar_tinta": 1.0, "avatar_sobra": .25},  # a escolhida
            "raio+sobra50": {"avatar_raio": 1.0, "avatar_tinta": 1.0, "avatar_sobra": .5},
            "raio+sobra100": {"avatar_raio": 1.0, "avatar_tinta": 1.0, "avatar_sobra": 1.0},
            "jogo": {}}  # o que está no código
KEYS = ("avatar_raio", "avatar_tinta", "avatar_sobra")
_SKILL = petfighter._skill
_LEVELS: dict = {}


def rows(variants) -> list[tuple[str, str, str]]:
    """(o nome, a build, a habilidade): as referências e o Avatar em cada variante."""
    out = [("arcano/sem", "arcano", "sem"), ("arcano/leque", "arcano", "leque"), ("arcano/meteoro", "arcano", "meteoro")]
    out += [(f"avatar:{v}", "arcano", "avatar") for v in variants]
    return out + [(f"{b}/{s}", b, s) for b in ("golpe", "tanque") for s in petskills.menu(b)]


def prepare(name: str, build: str, skill: str, el: str, level: int, seed: int):
    for k in KEYS:
        petpower.V2.pop(k, None)
    if name.startswith("avatar:"):
        petpower.V2.update(VARIANTS[name[7:]])
    petfighter._skill = (lambda f: {}) if skill == "sem" else _SKILL
    return AB.make(**dict(EQ.cell(build, el, level, skill=None if skill == "sem" else skill), seed=seed))


def _wall(job):
    import bichinho_muro as MU
    name, build, skill, el, level, place, seed = job
    keep = petdefense.GRADES, petdefense.PROTECTED
    petdefense.GRADES, petdefense.PROTECTED = (), ((10 ** 9, 2),)  # sem os degraus, que param todos no mesmo nível
    try:
        f = MU.fighter(*prepare(name, build, skill, el, level, seed), AB.NOW, place)
        w = MU.wall(place, f)
        lo = max(1, w - 30)  # de 2 em 2 níveis em volta: a busca ao meio pula com o ruído de uma rodada só
        return job, lo + 2 * sum(petdefense.simulate(place, lv, [f])["passed"] for lv in range(lo, w + 30, 2))
    finally:
        petdefense.GRADES, petdefense.PROTECTED = keep


def _real(job):
    import bichinho_muro as MU
    name, build, skill, el, level, place, seed = job
    return job, MU.wall(place, MU.fighter(*prepare(name, build, skill, el, level, seed), AB.NOW, place))


def _time(job):
    import bichinho_muro as MU
    name, build, skill, el, level, place, seed = job
    f = MU.fighter(*prepare(name, build, skill, el, level, seed), AB.NOW, place)
    return job, petdefense.simulate(place, int(level * 2.25), [f])["time"]


def _boss(job):
    import bichinho_chefoes_habilidades as H
    name, build, skill, el, level, place, seed = job
    p = R.brawler(*prepare(name, build, skill, el, level, seed), AB.NOW, place, True) | {"awake": True, "auto_k": 0}
    return job, H.run(place, "evento", [p], (0,), 6)[0][0]


def _reunion(job):
    import bichinho_chefoes_habilidades as H
    name, build, skill, el, level, place, seed = job
    others = [R.brawler(*prepare("x", b, s, e, level, seed + 50 + n), AB.NOW, place, True) | {"awake": True, "auto_k": (n + 1) % 3}
              for n, (b, s, e) in enumerate((("golpe", "furia", "neutro"), ("tanque", "investida", "neutro"), ("golpe", "tiro", "neutro"),
                                             ("tanque", "brado", "neutro"), ("arcano", "leque", "neutro")))]
    p = R.brawler(*prepare(name, build, skill, el, level, seed), AB.NOW, place, True) | {"awake": True, "auto_k": 0}
    return job, H.run(place, "reuniao", [p] + others, tuple(range(6)), 6)[0][0]


def levels(got, names, places, level, base="arcano/sem") -> None:
    """O muro em níveis a mais que a base (cada nível são de 0,6% a 1,1% de vida nos monstrinhos, pela fase)."""
    print(f"   {'':22}" + "".join(f"{p[:8]:>9}" for p in places) + "    média")
    for n in names:
        rel = [statistics.mean(got[n, e, level, p, s] - got[base, e, level, p, s] for (m, e, lv, q, s) in got if m == n and q == p and lv == level)
               for p in places]
        print(f"   {n:22}" + "".join(f"{x:+9.1f}" for x in rel) + f"{statistics.mean(rel):+9.1f}")


def table(got, names, places, level, base="arcano/sem") -> None:
    gm = lambda xs: math.exp(statistics.mean(math.log(max(1e-9, x)) for x in xs))  # noqa: E731
    print(f"   {'':22}" + "".join(f"{p[:8]:>9}" for p in places) + "    média")
    for n in names:
        rel = [gm([got[n, e, level, p, s] / max(1e-9, got[base, e, level, p, s]) for (m, e, lv, q, s) in got if m == n and q == p and lv == level])
               for p in places]
        print(f"   {n:22}" + "".join(f"{x:9.3f}" for x in rel) + f"{gm(rel):9.3f}")


PARTS = {"muro": (_wall, PLACES), "degraus": (_real, PLACES), "tempo": (_time, PLACES), "chefoes": (_boss, None), "reuniao": (_reunion, None)}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("parts", nargs="+", choices=list(PARTS))
    p.add_argument("--niveis", default="120,220,400")
    p.add_argument("--variantes", default=",".join(VARIANTS))
    p.add_argument("--elementos", default=",".join(EQ.ELEMENTS))
    p.add_argument("--sementes", type=int, default=1)
    p.add_argument("--lugares")
    p.add_argument("--so-arcano", action="store_true", help="sem as linhas do golpe e do tanque")
    p.add_argument("--procs", type=int, default=12)
    p.add_argument("--saida")
    a = p.parse_args()
    out = json.loads(Path(a.saida).read_text()) if a.saida and Path(a.saida).exists() else {}
    opts = {"lever": {"nivel": 1.0, "item": 1.0}, "v2": True, "skills": True}
    names = rows(a.variantes.split(","))
    names = [n for n in names if n[1] == "arcano"] if a.so_arcano else names
    bosses = [x for x in petdefense.BOSSES if x in R.ROLE_OF]
    with ProcessPoolExecutor(a.procs, initializer=EQ._install, initargs=(opts,)) as pool:
        for part in a.parts:
            fn, places = PARTS[part]
            places = a.lugares.split(",") if a.lugares else places or bosses
            t0 = time.time()
            jobs = [(n, b, s, e, lv, q, 7 + 11 * k) for n, b, s in names for e in a.elementos.split(",") for lv in map(int, a.niveis.split(","))
                    for q in places for k in range(a.sementes)]
            got = {(j[0], j[3], j[4], j[5], j[6]): v for j, v in pool.map(fn, jobs, chunksize=2)}
            out[part] = {"|".join(map(str, k)): v for k, v in got.items()}
            for lv in map(int, a.niveis.split(",")):
                print(f"\n== {part}, nível {lv} (contra o arcano sem habilidade; {len(jobs)} medidas, {time.time() - t0:.0f} s)")
                (levels if part in ("muro", "degraus") else table)(got, [n for n, _, _ in names], places, lv)
            sys.stdout.flush()
            if a.saida:
                Path(a.saida).write_text(json.dumps(out))


if __name__ == "__main__":
    main()
