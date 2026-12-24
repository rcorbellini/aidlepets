"""As crias da Gosmatriz contra a Fúria e o Meteoro (24/12/2026, o dono: "talvez falta mais spawn de bicho ou eles precisam puxar o
agro pra eles e quebrar a fúria"). Os bichinhos da régua dos alvos (`bichinho_chefoes_habilidades.pets_for`), sozinhos, no evento.
Por habilidade: o dano na mãe, a parte dos ataques que foi nas crias e as aberturas da habilidade por luta. `--v2 CHAVE=VALOR`
troca uma alavanca (`petpower.V2`), e `--brood` e `--every`, a ninhada (`petreunion.BROOD`, os segundos entre duas);
`--brood fury=0` tira a resposta à Fúria.

    PYTHONPATH=. python scripts/bichinho_crias.py --lugares praca,gruta --niveis 120,400
"""
from __future__ import annotations

import argparse
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

from cardline import pet  # noqa: E402,F401
from cardline import petpower, petreunion as R, petskills  # noqa: E402
from scripts import bichinho_chefoes_habilidades as H  # noqa: E402

MAKE = H.make


def job(args):
    place, level, build, skill, seeds, v2, brood, every = args
    petpower.V2.update(v2)
    R.BROOD.update(brood)
    if every:
        R.SKILLS["divide"]["every"] = every

    def make(*a, **kw):
        row, st, items = MAKE(*a, **kw)
        if kw.get("build") == H.TRAINING[build]:
            st["ability"] = skill
        return row, st, items
    H.make = make
    p = H.pets_for(place, level)[H.BUILDS.index(build)]
    bros, me = H.brothers(place, "evento")
    dmg, share, uses, fury = [], [], [], []
    for s in range(seeds):
        res = R.fight([dict(p)], [me], [False], bros, f"crias:{place}:{s}", 1.0, record=True,
                      event=R.solo_event(place, {"keys": []}, 1, False))
        mine = [x for x in res["replay"]["shots"] if x[1] == 0]
        dmg.append(res["pets"][0]["dealt"][me] * res["net"][me])
        share.append(sum(x[2] >= 10 for x in mine) / max(1, len(mine)))
        uses.append(res["log"].get("hab:" + skill, 0) * 60 / res["t"])
        fury.append(sum(x[4] - x[0] for x in res["replay"].get("skills", []) if x[2] == skill and skill in petskills.MODES and len(x) > 4) / res["t"])
    return args[:4], [statistics.mean(x) for x in (dmg, share, uses, fury)]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--lugares", default="praca")
    p.add_argument("--niveis", default="60,120,400")
    p.add_argument("--sementes", type=int, default=16)
    p.add_argument("--v2", action="append", default=[])
    p.add_argument("--brood", action="append", default=[])
    p.add_argument("--every", type=float)
    p.add_argument("--procs", type=int, default=8)
    a = p.parse_args()
    pairs = lambda xs: {k: float(v) for k, _, v in (x.partition("=") for x in xs)}  # noqa: E731
    jobs = [(q, lv, b, s, a.sementes, pairs(a.v2), pairs(a.brood), a.every) for q in a.lugares.split(",")
            for lv in map(int, a.niveis.split(",")) for b in ("golpe", "arcano") for s in petskills.menu(b)]
    with ProcessPoolExecutor(a.procs) as ex:
        got = dict(ex.map(job, jobs))
    for (q, lv, b, s), (d, share, uses, fury) in got.items():
        ref = got[q, lv, "arcano", "leque"][0]
        print(f"{q:8} {lv:4} {b:7} {s:11} dano ÷ o Leque {d / ref:6.2f} · ataques nas crias {share:4.0%} · usos por minuto {uses:4.1f} · tempo no modo {fury:4.0%}")


if __name__ == "__main__":
    main()
