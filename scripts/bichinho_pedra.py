"""A pedra do lendário (05/12/2026; a garantia, 24/12/2026, a sugestão #83): quanto custa chegar a um elemento escolhido.

Cada tentativa gasta `petgear.GEM_FOOD` da comida rara da pedra de agora, `GEM_CRYSTALS` cristais e as moedas do refino
+10; encaixa `GEM_CHANCE` das vezes, e a pedra nova sai entre as outras cinco. O item conta as tentativas, e a `GEM_SURE`ª é
certa, com a pedra escolhida. Sem a proteção, a falha parte o item `BREAK` das vezes. A conta é exata (sem sorteio).

    uv run python scripts/bichinho_pedra.py            # a regra de hoje, com e sem a proteção
    uv run python scripts/bichinho_pedra.py --tabela   # a de antes, a pedida e as outras garantias, lado a lado
    uv run python scripts/bichinho_pedra.py --valor    # quanto a pedra certa vale: o muro e a arena, único por único

Fica de fora: o contador que sobra no item depois de um acerto (ele adianta a próxima troca do mesmo item). O `--valor` é o
bichinho de `bichinho_unicos.py` (nível 60, itens 280 épicos), com a pedra certa contra o mesmo com a pedra errada; não mede
os chefões, os conjuntos nem o fim do jogo.
"""

from __future__ import annotations

import argparse
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from cardline import petgear, petunique  # noqa: E402

LONG = 2000  # sem garantia: até onde a conta vai
OTHERS = len(petgear.GEMS) - 1


def spread(fit: float, sure: int | None, wanted: int = 1) -> list[float]:
    """A chance de a busca acabar em cada tentativa (com a proteção): `fit` de encaixar, `wanted` pedras que servem."""
    p, alive, out = fit * wanted / OTHERS, 1.0, []
    for n in range(1, (sure or LONG) + 1):
        out.append(alive if n == sure else alive * p)
        alive -= out[-1]
    return out


def quantile(d: list[float], q: float) -> int:
    total = 0.0
    for n, w in enumerate(d, 1):
        total += w
        if total >= q - 1e-9:
            return n
    return len(d)


def line(name: str, fit: float, sure: int | None, wanted: int = 1) -> None:
    d, c = spread(fit, sure, wanted), petgear.GEM_CRYSTALS
    mean = sum(n * w for n, w in enumerate(d, 1))
    print(f"{name:<30} média {mean * c:5.1f} cristais, {mean * petgear.GEM_GUARD:4.0f} pedras, {mean * petgear.GEM_FOOD:4.0f} comidas | "
          f"mediana {quantile(d, .5) * c}, p90 {quantile(d, .9) * c}, pior {sure * c if sure else 'sem fim'} | acaba escolhendo {d[-1] if sure else 0:.0%}")


def reach(fit: float, sure: int | None) -> float:
    """Sem a proteção: a chance de chegar à pedra escolhida antes de o item partir."""
    p, alive, won = fit / OTHERS, 1.0, 0.0
    for n in range(1, (sure or LONG) + 1):
        if n == sure:
            return won + alive
        won += alive * p
        alive *= 1 - p - (1 - fit) * petgear.BREAK
    return won


def _put(items: list, key: str, gem: str) -> list:
    u = petunique.UNIQUES[key]
    for it in items:
        if it["kind"] == u["kind"]:
            it.update(rarity="lendario", effect=key, shape=u["shape"], element=gem)
    return items


def _wrong(element: str) -> str:
    gems = list(petgear.GEMS)
    return gems[(gems.index(element) + 1) % len(gems)]


def _wall(job) -> int:
    import arena_balance as ab
    import bichinho_muro as muro
    import bichinho_unicos as unicos
    key, right = job
    u = petunique.UNIQUES[key]
    place = unicos.HOME[u["element"]]
    row, st, items = ab.make(seed=7, **unicos._kit(key, u["build"]))
    return muro.wall(place, muro.fighter(row, st, _put(items, key, u["element"] if right else _wrong(u["element"])), ab.NOW, place))


def _mirror(job) -> bool:
    import arena_balance as ab
    import bichinho_unicos as unicos
    key, k = job
    u, real = petunique.UNIQUES[key], ab.make

    def with_gem(seed, gem=None, **kw):
        row, st, items = real(seed=seed, **kw)
        return row, st, _put(items, key, gem)

    ab.make = with_gem
    try:
        base = unicos._kit(key, u["build"])
        a, b = dict(base, gem=u["element"], seed=1000 + 2 * k), dict(base, gem=_wrong(u["element"]), seed=1001 + 2 * k)
        r = ab.fight([b, a] if k % 2 else [a, b], k)
        return (1 if k % 2 else 0) in r["winners"]
    finally:
        ab.make = real


def value(n: int) -> None:
    keys = list(petunique.UNIQUES)
    with ProcessPoolExecutor() as pool:
        walls = list(pool.map(_wall, [(k, r) for k in keys for r in (False, True)]))
        wins = list(pool.map(_mirror, [(k, i) for k in keys for i in range(n)], chunksize=5))
    moved, arena = [], []
    for j, k in enumerate(keys):
        wrong, right = walls[2 * j], walls[2 * j + 1]
        moved.append(right / wrong - 1)
        arena.append(sum(wins[j * n:(j + 1) * n]) / n)
        u = petunique.UNIQUES[k]
        print(f"{u['label']:<28} {u['build']:<7} muro {wrong} → {right} ({moved[-1]:+.1%})  arena, contra o espelho {arena[-1]:.0%}")
    print(f"mediana: muro {statistics.median(moved):+.1%}, arena {statistics.median(arena):.1%}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tabela", action="store_true")
    ap.add_argument("--valor", action="store_true")
    ap.add_argument("--lutas", type=int, default=100)
    a = ap.parse_args()
    if a.valor:
        return value(a.lutas)
    fit, sure = petgear.GEM_CHANCE, petgear.GEM_SURE
    line("hoje", fit, sure)
    line("hoje, duas pedras servem", fit, sure, 2)
    print(f"sem a proteção, chega antes de partir: {reach(fit, sure):.0%}")
    if a.tabela:
        line("antes (50%, sem garantia)", .5, None)
        line("antes, duas pedras servem", .5, None, 2)
        print(f"antes, sem a proteção: {reach(.5, None):.0%}")
        for f, s in ((.5, 8), (.5, 10), (.5, 15), (.5, 20), (.4, 20), (.35, 16), (.3, 15)):
            line(f"encaixe {f:.0%}, a {s}ª certa", f, s)


if __name__ == "__main__":
    main()
