"""Os alvos de cada chefão (`bichinho_chefoes_habilidades.py --conferir`) com o arcano da régua levando cada habilidade, e o Avatar
em cada variante (`bichinho_avatar.VARIANTS`): a razão golpe ÷ arcano no evento e na Reunião, e os alvos que deixam de passar.

    PYTHONPATH=. python scripts/bichinho_avatar_alvos.py --niveis 60,120,400 --variantes hoje,raio+sobra50
"""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

from cardline import pet  # noqa: E402,F401
from cardline import petdefense as D, petpower, petreunion as R, petskills  # noqa: E402
from bichinho_avatar import KEYS, VARIANTS  # noqa: E402
from scripts import bichinho_chefoes_habilidades as H  # noqa: E402

MAKE = H.make


def job(args):
    name, place, level, seeds = args
    skill, _, v = name.partition(":")
    for k in KEYS:
        petpower.V2.pop(k, None)
    petpower.V2.update(VARIANTS.get(v, {}))

    def make(*a, **kw):
        row, st, items = MAKE(*a, **kw)
        if kw.get("build") == H.TRAINING["arcano"]:
            st["ability"] = skill
        return row, st, items
    H.make = make
    pets = H.pets_for(place, level)
    solo = [H.run(place, "evento", pets, (i,), seeds)[0][0] for i in (H.GOLPE, H.ARCANO)]
    rows = H.check(place, seeds, skip=("terca", "manha", "semana", "rainha"), level=level)
    room = next((r[3] for r in rows if r[1] == "reuniao" and r[2] == "razao"), None)
    return name, place, level, (pets[H.ARCANO].get("skill") or {}).get("key"), solo, room, [(r[0], r[1], r[2], r[3], r[4], r[5], bool(r[6])) for r in rows]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--niveis", default="60,120,400")
    p.add_argument("--variantes", default="hoje,raio+sobra25,raio+sobra50,raio+sobra100")
    p.add_argument("--sementes", type=int, default=8)
    p.add_argument("--procs", type=int, default=4)
    p.add_argument("--saida")
    a = p.parse_args()
    names = ["leque", "meteoro"] + [f"avatar:{v}" for v in a.variantes.split(",")]
    places = [x for x in D.BOSSES if x in R.ROLE_OF]
    jobs = [(n, q, lv, a.sementes) for lv in map(int, a.niveis.split(",")) for n in names for q in places]
    with ProcessPoolExecutor(a.procs) as ex:
        res = {(n, q, lv): rest for n, q, lv, *rest in ex.map(job, jobs)}
    if a.saida:
        Path(a.saida).write_text(json.dumps({"|".join(map(str, k)): v for k, v in res.items()}))
    for lv in map(int, a.niveis.split(",")):
        print(f"\n== nível {lv}: golpe ÷ arcano no evento (abaixo de 1, o arcano ganha) e os alvos que passam")
        print(f"   {'':22}" + "".join(f"{D.BOSSES[q]['key'][:8]:>9}" for q in places) + "   alvos")
        for n in names:
            print(f"   {n:22}" + "".join(f"{res[n, q, lv][1][0] / res[n, q, lv][1][1]:9.2f}" for q in places)
                  + f"   {sum(r[6] for q in places for r in res[n, q, lv][3])} de {sum(len(res[n, q, lv][3]) for q in places)}")
        base = {(q, r[0]) for q in places for r in res["leque", q, lv][3] if not r[6]}
        for n in names[1:]:
            for q in places:
                for r in res[n, q, lv][3]:
                    if not r[6] and (q, r[0]) not in base:
                        print(f"      {n} fura {D.BOSSES[q]['key']}: {r[0]} ({r[1]}, `{r[2]}` {r[3]:.2f}, {r[4]} {r[5]:g})")


if __name__ == "__main__":
    main()
