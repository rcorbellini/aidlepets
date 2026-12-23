"""O baú cheio: qual item sai quando um novo chega (a sugestão #81 da caixa, `docs/bichinho-sugestoes/81-bau-cheio-raro.md`).

    uv run python scripts/bichinho_bau_cheio.py [--banco data/cardline.db] [--itens 60] [--vezes 200]

Lê o banco só para ler. Mostra os itens novos que viraram pó nos boletins desde `--desde` e simula a chegada de itens nos
baús quase cheios (90% ou mais, com 15 raros ou mais), com três regras: a de 08/12 (só raridade menor), a do PR original
(poupar o elemento) e a do jogo (`petgear.spare_for`). Os níveis saem dos itens reais; o tipo, a raridade (`EPIC` de épicos)
e o elemento (`GEMMED`) são sorteados. As contas aparecem por letra.
"""

import argparse
import json
import random
import sqlite3
import statistics
from collections import Counter, defaultdict

from cardline import petgear

EPIC, GEMMED = .2, .55  # a parte de épicos nos itens que chegam e a de itens com elemento (a dos raros guardados em 23/12/2026)
ORDER = list(petgear.RARITIES)


def lower(items: list[dict], new: dict) -> list[dict]:
    return [i for i in items if not i["refine"] and i["kind"] != petgear.RELIC and ORDER.index(i["rarity"]) < ORDER.index(new["rarity"])]


def before(items: list[dict], new: dict) -> dict | None:
    return min(lower(items, new), key=lambda i: (ORDER.index(i["rarity"]), i["level"], i["id"]), default=None)


def spare_element(items: list[dict], new: dict) -> dict | None:
    same = [i for i in items if i["rarity"] == new["rarity"] and i["level"] < new["level"] and not i["refine"]
            and not i["element"] and not i["effect"] and i["kind"] != petgear.RELIC]
    return min(lower(items, new) + same, default=None,
               key=lambda i: (ORDER.index(i["rarity"]), bool(i["element"]), bool(i["effect"]), i["level"], i["id"]))


def game(items: list[dict], new: dict) -> dict | None:
    """A regra do jogo, pela própria `petgear.spare_for`, num baú na memória."""
    con = sqlite3.connect(":memory:")
    con.row_factory = sqlite3.Row
    con.execute("CREATE TABLE pet_gear(id, user_id, pet_id, kind, rarity, level, element, effect, refine)")
    con.executemany("INSERT INTO pet_gear VALUES (:id, 1, NULL, :kind, :rarity, :level, :element, :effect, :refine)", items)
    got = petgear.spare_for(con, 1, new["rarity"], new["level"])
    con.close()
    return next(i for i in items if i["id"] == got["id"]) if got else None


RULES = {"até 23/12": before, "poupar o elemento": spare_element, "a do jogo": game}


def fuel(items: list[dict]) -> float:
    """O nível médio do melhor combustível de cada tipo."""
    top = dict.fromkeys(petgear.KINDS, 0)
    for i in items:
        if i["rarity"] in petgear.FUEL:
            top[i["kind"]] = max(top.get(i["kind"], 0), i["level"])
    return statistics.mean(top.values())


def run(base: list[dict], rares: list[int], epics: list[int], rule, n: int, seed: int) -> tuple[int, float]:
    """Quantos raros viraram pó tendo um raro pior guardado e, no fim, o nível médio do combustível."""
    rng, items, wasted = random.Random(seed), list(base), 0
    for k in range(n):
        epic = rng.random() < EPIC
        new = {"id": 10 ** 9 + k, "kind": rng.choice(list(petgear.KINDS)), "rarity": "epico" if epic else "raro",
               "level": rng.choice(epics if epic else rares), "element": "mare" if rng.random() < GEMMED else None,
               "effect": "x" if epic else None, "refine": 0}
        out = rule(items, new)
        if out:
            items.remove(out)
            items.append(new)
        elif not epic:
            wasted += any(i["rarity"] == "raro" and not i["refine"] and i["level"] < new["level"] for i in items)
    return wasted, fuel(items)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--banco", default="data/cardline.db")
    p.add_argument("--desde", default="2026-12-16")
    p.add_argument("--itens", type=int, default=60)
    p.add_argument("--vezes", type=int, default=200)
    a = p.parse_args()
    con = sqlite3.connect(f"file:{a.banco}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row

    dust: dict = defaultdict(list)
    for r in con.execute("SELECT user_id, data FROM pet_events WHERE at >= ? AND data LIKE '%dusted%'", (a.desde,)):
        for x in json.loads(r["data"]).get("dusted") or []:
            if x.get("new", True):
                dust[r["user_id"], x["rarity"]].append(x["level"])
    total = Counter()
    for (_, rarity), levels in dust.items():
        total[rarity] += len(levels)
    print(f"Itens novos que viraram pó desde {a.desde} (o boletim guarda os primeiros de cada hora, então é o mínimo):",
          ", ".join(f"{total[r]} {petgear.RARITIES[r]['label'].lower()}" for r in ORDER))

    letters = iter("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    for (uid,) in con.execute("SELECT DISTINCT user_id FROM pet_gear ORDER BY user_id").fetchall():
        base = [{k: r[k] for k in ("id", "kind", "rarity", "level", "element", "effect")} | {"refine": r["refine"] or 0}
                for r in con.execute("SELECT * FROM pet_gear WHERE user_id = ? AND pet_id IS NULL", (uid,))]
        rares, epics = ([i["level"] for i in base if i["rarity"] == r] for r in ("raro", "epico"))
        cap = petgear.chest(con, uid)
        if len(base) < .9 * cap or len(rares) < 15 or not epics:
            continue
        print(f"\nConta {next(letters)}: {len(base)}/{cap}, {len(rares)} raros. {a.itens} itens, {a.vezes} vezes")
        for name, rule in RULES.items():
            got = [run(base, dust.get((uid, "raro")) or rares, epics, rule, a.itens, s) for s in range(a.vezes)]
            print(f"  {name:18} raro em pó com um pior guardado: {statistics.mean(x[0] for x in got):5.1f}"
                  f"   combustível médio: {statistics.mean(x[1] for x in got):6.0f}")


if __name__ == "__main__":
    main()
