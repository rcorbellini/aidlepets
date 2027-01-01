"""O baú cheio: qual item sai quando um novo chega (a sugestão #81 da caixa, `docs/bichinho-sugestoes/81-bau-cheio-raro.md`).

    uv run python scripts/bichinho_bau_cheio.py [--banco data/cardline.db] [--itens 60] [--vezes 200]
    uv run python scripts/bichinho_bau_cheio.py --semana   # o desmanche automático (a sugestão #88), sem banco

Lê o banco só para ler. Mostra os itens novos que viraram pó nos boletins desde `--desde` e simula a chegada de itens nos
baús quase cheios (90% ou mais, com 15 raros ou mais), com três regras: a de 08/12 (só raridade menor), a do PR original
(poupar o elemento) e a do jogo (`petgear.spare_for`). Os níveis saem dos itens reais; o tipo, a raridade (`EPIC` de épicos)
e o elemento (`GEMMED`) são sorteados. As contas aparecem por letra.

`--semana` não lê conta nenhuma: passa sete dias de saque de chefão da defesa (`petgear.make`, com a sorte 1) pela própria
`petgear.add`, num banco novo, em três contas inventadas (`WEEK`), com o desmanche automático desligado e com quatro regras da
pessoa (`RULES`). A semana não tem desmonte à mão além do lote do dia em que ela liga.
"""

import argparse
import json
import random
import sqlite3
import statistics
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from cardline import auth, db, pet, petgear, petscrap
from cardline.config import Settings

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


# as contas da semana: os lugares do baú, quantos itens já tem, o nível do que cai no começo, quanto ele sobe por dia, o teto
# (12 × o nível do bichinho) e os itens por dia (a sugestão #88 contou de 2 a 5 por hora)
WEEK = {
    "no fim, baú de 140 cheio": {"size": 140, "start": 140, "level": 5000, "climb": 30, "top": 6276, "day": 72},
    "no meio, baú de 60 vazio": {"size": 60, "start": 0, "level": 900, "climb": 60, "top": 1800, "day": 48},
    "no teto, baú de 60 vazio": {"size": 60, "start": 0, "level": 1200, "climb": 0, "top": 1200, "day": 24},
}
RULES: dict[str, dict | None] = {  # as regras da conta (`petscrap`), do que o baú faz hoje à mais aberta
    "desligado": None,
    "a de começo": {},
    "com o raro": {"rarities": ["comum", "incomum", "raro"]},
    "com o raro, trio": {"rarities": ["comum", "incomum", "raro"], "keep": 3},
    "raro, todo nível": {"rarities": ["comum", "incomum", "raro"], "level": "qualquer"},
}


def week(changes: dict | None, c: dict, seed: int) -> dict[str, float]:
    """Sete dias de saque numa conta inventada, com uma visita por dia que eleva cada peça vestida ao melhor combustível. Quem liga
    o automático marca pela regra uma vez, no começo. Diz quanto do tempo o baú passa cheio, os itens no fim, o nível médio do
    que ele veste no fim e quantos raros e épicos (ou melhores) viraram pó."""
    rng, source, n = random.Random(seed), "defesa:praca:1:chefao", c["day"] * 7
    with tempfile.TemporaryDirectory() as root:
        con = db.connect(Settings(root=Path(root), admin_email="regua@cardline.invalid").db_path)
        uid, full, gone = auth.upsert_user(con, "regua@cardline.invalid", "Régua").id, 0, Counter()
        pet.hatch(con, uid, None, "Gota")
        pid = pet.active(con, uid)["id"]
        with con:
            con.execute("DELETE FROM pet_gear WHERE user_id = ?", (uid,))
            con.execute("INSERT INTO pet_mats(user_id, key, n) VALUES (?, 'bau', ?)", (uid, c["size"]))
            for kind in petgear.KINDS:
                item = petgear.make(rng, c["level"] * 9 // 10) | {"kind": kind, "rarity": "lendario"}
                con.execute("UPDATE pet_gear SET pet_id = ? WHERE id = ?", (pid, petgear.add(con, uid, item, "presente", 0)))
            for _ in range(c["start"]):
                petgear.add(con, uid, petgear.make(rng, rng.randint(c["level"] * 6 // 10, c["level"]), 1), source, 0)
        if changes is not None:
            swept = petscrap.change(con, uid, changes | {"auto": True}, True)["marked"]
            gone.update(petgear.own(con, uid, i)["rarity"] for i in swept)
            with con:
                con.executemany("DELETE FROM pet_gear WHERE id = ?", [(i,) for i in swept])
        for day in range(7):
            with con:
                for worn in petgear.worn(con, pid):
                    if (best := petgear.fuel(con, uid, worn)) is not None:
                        con.execute("UPDATE pet_gear SET level = ? WHERE id = ?", (best["level"], worn["id"]))
                        con.execute("DELETE FROM pet_gear WHERE id = ?", (best["id"],))
                for k in range(day * c["day"], (day + 1) * c["day"]):
                    lost: list = []
                    petgear.add(con, uid, petgear.make(rng, c["level"] + c["climb"] * 7 * k // n, 1, top=c["top"]), source, 0, lost=lost)
                    gone.update(x["rarity"] for x in lost)
                    full += petgear.full(con, uid)
        items, wears = petgear.stored(con, uid), statistics.mean(i["level"] for i in petgear.worn(con, pid))
        con.close()
    return {"cheio": 100 * full / n, "itens": items, "vestido": wears, "raros em pó": gone["raro"],
            "épicos em pó": sum(n for k, n in gone.items() if k not in petgear.FUEL)}


def weeks(times: int) -> None:
    for name, c in WEEK.items():
        print(f"\n{name}: {c['day']} itens por dia, do nível {c['level']} subindo {c['climb']} por dia")
        for rule, changes in RULES.items():
            got = [week(changes, c, s) for s in range(times)]
            print(f"  {rule:18}" + "   ".join(f"{k}: {statistics.mean(g[k] for g in got):.0f}{'%' if k == 'cheio' else ''}" for k in got[0]))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--banco", default="data/cardline.db")
    p.add_argument("--desde", default="2026-12-16")
    p.add_argument("--itens", type=int, default=60)
    p.add_argument("--vezes", type=int, default=200)
    p.add_argument("--semana", action="store_true", help="a semana do desmanche automático, sem ler o banco")
    a = p.parse_args()
    if a.semana:
        weeks(min(a.vezes, 10))
        return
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
