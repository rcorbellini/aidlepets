"""De onde vem a distância entre os bichinhos na Arena: do nível do item, do nível do bichinho ou da build (29/12/2026, o dono: "não faz
sentido o poder que os itens recebem por lvl não ser linear, talvez só pra arena, isso vai ajudar a encurtar a distância dos jogadores,
sem precisar mexer em todo balanceamento?"). O banco é só lido (`mode=ro`); os bichinhos aparecem pelo número.

    PYTHONPATH=. python scripts/bichinho_item_arena.py --banco data/cardline.db --ids 72,163,105,12,178,114,112,113,90,179
    PYTHONPATH=. python scripts/bichinho_item_arena.py --banco ... --ids ... --regras hoje,curva:0.585@1900,forcas:0.585@14500

As regras (junte com `+`):

- `curva:P@R`, a proposta do dono: o Poder dos itens que vale na Arena rende menos a cada nível, `R × (poder ÷ R) ^ P`. Dobrar o nível rende
  `2 ^ P` vezes (0,585: 1,5 vez; 1: o dobro, como hoje). No Poder `R` nada muda; abaixo dele a curva dá mais do que hoje, e acima, menos;
- `forcas:P@F`, a mesma curva no total das forças do bichinho já com a porcentagem dos itens (o nível, o treino, a raridade, o refino e a
  qualidade), para comparar;
- `placar:M`, sem mexer na luta: o abate, a ajuda e o time valem mais contra quem tem nível maior, na proporção dos dois níveis, até `M` vezes.
  Contra quem é igual ou menor vale o de hoje;
- `item:P` e `forca:P`, o limite: juntam os seis da rodada para perto do meio deles; `P` é quanto da diferença fica (0 apaga). Não são
  proposta, só dizem o máximo que uma curva poderia encurtar.

- **arena de seis:** os pontos de cada um numa rodada de verdade (com volta e placar), em vezes a média;
- **a distância:** os três melhores ÷ os três piores;
- **o menor vence:** as lutas de um contra um em que o de nível menor ganhou;
- **a vida:** quantos segundos alguém fica de pé, na mediana;
- **pontos:** a soma dos pontos de uma rodada (a liga do dia paga por eles).
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import random
import statistics as st
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import bichinho_distancia as D  # noqa: E402


def parse(rule: str) -> dict:
    out: dict = {}
    for part in filter(None, rule.split("+")):
        key, _, value = part.partition(":")
        if key in ("curva", "forcas", "treino"):
            out[key] = tuple(float(x) for x in value.split("@"))
        elif key != "hoje":
            out[key] = float(value)
    return out


def toward(xs: list[float], keep: float) -> list[float]:
    """Cada um fica com a fração `keep` da diferença (no logaritmo) para o meio dos `xs`: o fator que o leva até lá."""
    mid = st.mean(math.log(x) for x in xs)
    return [math.exp((mid - math.log(x)) * (1 - keep)) for x in xs]


def bend(x: float, p: float, ref: float) -> float:
    """A curva que rende menos a cada ponto: `ref` fica igual, dobrar `x` rende `2 ^ p` vezes."""
    return ref * (max(0.0, x) / ref) ** p


def rescale(f: dict, life: float, hit: float) -> None:
    from cardline import petarena
    f["hp_max"] = max(1, round(f["hp_max"] * life))
    f["dmg"], f["splash"] = f["dmg"] * hit, f["splash"] * hit * life ** petarena.POWER_SCALE
    if f.get("arm") and "hit" in f["arm"]:
        f["arm"] = dict(f["arm"], hit=f["arm"]["hit"] * hit)


def fighters(order: list[int], rule: dict, now: float) -> list[dict]:
    from cardline import pet, petarena  # noqa: F401 (o `pet` primeiro)
    states = [json.loads(json.dumps(D.PEOPLE[i][1])) for i in order]
    if "forca" in rule:
        totals = [max(1.0, sum(s["stats"].values())) for s in states]
        for s, k in zip(states, toward(totals, rule["forca"])):
            s["stats"] = {a: v * k for a, v in s["stats"].items()}
    for key in ("treino", "forcas"):  # a porcentagem dos itens multiplica o treino: o fator que leva o total com itens até a curva é o mesmo
        for i, s in zip(order, states) if key in rule else ():
            whole = sum(s["stats"].values()) if key == "treino" else sum(petarena.fighter(D.PEOPLE[i][0], s, D.PEOPLE[i][2], now)["stats"].values())
            k = bend(max(1.0, whole), *rule[key]) / max(1.0, whole)
            s["stats"] = {a: v * k for a, v in s["stats"].items()}
    fs = [petarena.fighter(D.PEOPLE[i][0], s, D.PEOPLE[i][2], now) for i, s in zip(order, states)]
    if "curva" in rule:
        for f in fs:
            new = bend(f["rating"], *rule["curva"])
            rescale(f, petarena.power_scale(new) / petarena.power_scale(f["rating"]),
                    (1 + petarena.GEAR_K * new / 10) / (1 + petarena.GEAR_K * f["rating"] / 10))
    if "item" in rule:
        scales, items = [petarena.power_scale(f["rating"]) for f in fs], [f["gear"] for f in fs]
        for f, a, b in zip(fs, toward(scales, rule["item"]), toward(items, rule["item"])):
            rescale(f, a, b)
    return fs


def underdog(rp: dict, side: list[int], champ: int, levels: list[int], top: float) -> list[float]:
    """Os pontos de cada um com o abate de quem é maior valendo mais: queda por queda, pela conta do jogo (`petarena.score`)."""
    from cardline import petarena
    out = [x["pontos"] for x in petarena.score(dict(rp, downs=[]), side, champ)]
    for down in rp["downs"]:
        for i, x in enumerate(petarena.score(dict(rp, downs=[down]), side, None)):
            out[i] += x["pontos"] * min(top, max(1.0, levels[down[1]] / levels[i]))
    return out


def _round(job):
    import arena_balance as AB
    from cardline import pet, petarena
    ids, k, rule = job
    order = list(ids)
    random.Random(k).shuffle(order)
    now = AB.NOW + k * 3 * 3600
    fs = fighters(order, rule, now)
    if len(order) == 2:
        winners, rp = petarena.brawl(fs, [0, 1], now, k, petarena.TIME)
        return order[winners[0]] if len(winners) == 1 else None, rp["time"]
    side = petarena.pacts(fs, k, None)
    winners, rp = petarena.brawl(fs, side, now, k, limit=pet.ROUND_FIGHT, last=True, hunt=False, respawn=pet.RESPAWN)
    acts = petarena.score(rp, side, winners[0])
    got = [x["pontos"] for x in acts]
    if "placar" in rule:
        got = underdog(rp, side, winners[0], [pet.level_of(float(D.PEOPLE[i][1].get("xp") or 0)) for i in order], rule["placar"])
    mean = max(1e-9, st.mean(got))
    lives = []
    for j in range(len(order)):  # quanto dura cada vida: de quando volta até cair
        up = 0.0
        for t, kind in sorted([(t, 0) for t, i in rp["downs"] if i == j] + [(t, 1) for t, i in rp.get("ups", []) if i == j]):
            if kind:
                up = t
            else:
                lives.append(t - up)
    return {i: x / mean for i, x in zip(order, got)}, lives, sum(got)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--banco", default="data/cardline.db")
    p.add_argument("--ids", required=True)
    p.add_argument("--regras", default="hoje,curva:0.585@1900,item:0,forca:0")
    p.add_argument("--rodadas", type=int, default=150)
    p.add_argument("--lutas", type=int, default=6, help="os duelos de cada par")
    p.add_argument("--procs", type=int, default=14)
    a = p.parse_args()
    ids = [int(x) for x in a.ids.split(",")]
    from cardline import pet, petarena  # noqa: F401
    D.load_people(a.banco, ids, {})
    level = {i: (lambda x: x[0] if isinstance(x, tuple) else x)(pet.level_of(float(D.PEOPLE[i][1].get("xp") or 0))) for i in ids if i in D.PEOPLE}
    ids = sorted(level, key=lambda i: -level[i])
    rng = random.Random(1)
    tables = [tuple(rng.sample(ids, min(6, len(ids)))) for _ in range(a.rodadas)]
    pairs = [c for c in itertools.combinations(ids, 2) for _ in range(a.lutas)]
    print(f"{'a regra':<26}" + "".join(f"{'#' + str(i):>7}" for i in ids) + f"{'distância':>12}{'o menor vence':>15}{'a vida':>9}{'pontos':>9}")
    print(f"{'(o nível)':<26}" + "".join(f"{level[i]:>7}" for i in ids))
    with ProcessPoolExecutor(a.procs, initializer=D.load_people, initargs=(a.banco, ids, {})) as pool:
        for text in a.regras.split("|") if "|" in a.regras else a.regras.split(","):
            rule = parse(text)
            got, lives, paid = defaultdict(list), [], []
            for values, up, total in pool.map(_round, [(t, 10_000 + k, rule) for k, t in enumerate(tables)], chunksize=1):
                lives += up
                paid.append(total)
                for i, v in values.items():
                    got[i].append(v)
            mean = {i: st.mean(got[i]) for i in ids}
            order = sorted(mean.values(), reverse=True)
            low = [w == min(c, key=level.get) for c, (w, _) in zip(pairs, pool.map(_round, [(c, 500 + k, rule) for k, c in enumerate(pairs)], chunksize=2)) if w is not None]
            print(f"{text:<26}" + "".join(f"{mean[i]:>7.2f}" for i in ids) + f"{sum(order[:3]) / max(1e-9, sum(order[-3:])):>11.1f}x"
                  + (f"{st.mean(low):>15.0%}" if low else f"{'-':>15}") + f"{st.median(lives) if lives else 0:>8.1f}s{st.mean(paid):>9.0f}", flush=True)


if __name__ == "__main__":
    main()
