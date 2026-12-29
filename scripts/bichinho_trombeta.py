"""Quanto paga cada forma da Trombeta do Desafiante (23/12/2026, o pedido do dono: "ver a ordem das formas de acordo com a que
mais dá recompensa": o chefão de evento, a Reunião dos Filhos e a Hora dos Chefes).

    uv run python scripts/bichinho_trombeta.py --banco data/cardline.db

- **a força de cada conta** sai das quedas de verdade dos últimos dias (`pet_boss_hits`): os pontos por minuto que ela tirou, sem o
  desconto da multidão da sala (`petdefense.crowd_k`), pela mediana das lutas em que bateu;
- **o evento** e **a Reunião** são os baús de verdade (`pet_chests`), a mediana por conta;
- **a Hora** é simulada: as contas em um, dois, quatro grupos ou cada uma num lugar, os chefões na ordem dos lugares, por
  `pethora.STAY`. Paga pelas funções do jogo (`petdefense.event_prize`, `petnoite.prize`).

O que fica de fora: quem chega no meio e quem dorme (a força mede quem bateu), o item épico de quem toca (igual nas três), a chance do
lendário (uma por evento) e o ovo no valor em moedas. O valor em moedas usa o preço da feira (a pedra, a rara e o bolo), só para pôr em
ordem. Só lê o banco (`mode=ro`).
"""
from __future__ import annotations

import argparse
import collections
import json
import sqlite3
import statistics as st
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cardline import pet  # noqa: E402,F401  (o pet carrega os módulos na ordem certa)
from cardline import petdefense, pethora, petlair, petnoite, petshop  # noqa: E402

COLS = ("moedas", "po", "pedra", "bolo", "rara", "capsula", "xp", "frag", "itens", "ovo")
PRICE = {"moedas": 1, "pedra": petshop.STONE_PRICE, "bolo": petshop.CAKE_PRICE, "rara": petshop.RARE_PRICE}


def strengths(con: sqlite3.Connection, since: float) -> dict[int, float]:
    """Os pontos por minuto de cada conta sozinha (sem o desconto da multidão), pela mediana das quedas."""
    out = collections.defaultdict(list)
    for b in con.execute("SELECT slot, starts_at, done, hp_max FROM pet_bosses WHERE owner IS NULL AND done > ? AND slot > 0 AND slot < 10000000", (since,)).fetchall():
        hits = con.execute("SELECT user_id, dmg FROM pet_boss_hits WHERE slot = ? AND dmg > 0", (b["slot"],)).fetchall()
        mins = (b["done"] - datetime.fromisoformat(b["starts_at"]).timestamp()) / 60
        total = sum(h["dmg"] for h in hits)
        for h in hits:
            out[h["user_id"]].append(h["dmg"] / total * b["hp_max"] / mins / petdefense.crowd_k(len(hits)))
    return {u: st.median(v) for u, v in out.items() if len(v) >= 3}


def chests(con: sqlite3.Connection, kind: str, since: float) -> dict[int, dict]:
    """A mediana do que cada conta levou por baú."""
    rows = collections.defaultdict(list)
    for r in con.execute("SELECT user_id, data FROM pet_chests WHERE kind = ? AND at > ?", (kind, since)):
        d = json.loads(r["data"])
        if d.get("queen") or d.get("boss") == "hora" or not d.get("coins"):
            continue
        mats, items = d.get("mats") or {}, d.get("items") or {}
        rows[r["user_id"]].append({"moedas": d["coins"], "po": mats.get("po", 0), "pedra": mats.get("pedra", 0), "bolo": items.get("bolo", 0),
                                   "rara": sum(n for k, n in items.items() if k in pet.RARE_OF.values()), "capsula": d.get("capsules", 0), "xp": d.get("xp", 0),
                                   "frag": sum(n for k, n in mats.items() if k.startswith("frag:")), "itens": 3 if kind == "reuniao" else 0,
                                   "ovo": len(d.get("egg_ids") or [])})
    return {u: {c: st.mean(x[c] for x in v) for c in COLS} for u, v in rows.items()}


def hora(con: sqlite3.Connection, power: dict[int, float], groups: int) -> tuple[int, dict[int, dict]]:
    """Uma Hora com as contas em `groups` grupos: quantos chefões caem e o que cada conta leva."""
    teams = [[] for _ in range(groups)]
    for u in sorted(power, key=lambda u: -power[u]):  # a mais forte vai para o grupo mais fraco
        min(teams, key=lambda t: sum(power[x] for x in t)).append(u)
    left = {p: petdefense.event_hp(p) for p in pethora.places()}
    hp = dict(left)
    done_at: dict[str, float] = {}
    hits: dict[str, dict[int, float]] = collections.defaultdict(lambda: collections.defaultdict(float))
    at = {}
    for minute in range(int(pethora.STAY / 60)):
        for i, team in enumerate(teams):  # cada grupo fica no dele até cair, e vai para um que ninguém bate (ou o mais ferido)
            if not at.get(i) or at[i] in done_at:
                free = [p for p in left if p not in done_at]
                alone = [p for p in free if p not in at.values()]
                at[i] = (alone or sorted(free, key=lambda p: left[p]) or [None])[0]
        rooms = collections.defaultdict(list)
        for i, team in enumerate(teams):
            if at[i]:
                rooms[at[i]] += team
        for p, users in rooms.items():
            for u in users:
                d = power[u] * petdefense.crowd_k(len(users))
                hits[p][u] += d
                left[p] -= d
            if left[p] <= 0:
                done_at[p] = minute + 1.0
    total = sum(sum(h.values()) for h in hits.values())
    out = {}
    for u in power:
        best = con.execute("SELECT MAX(best) FROM pet_defense WHERE user_id = ?", (u,)).fetchone()[0] or 1
        falls = [p for p in done_at if hits[p].get(u)]
        got = dict.fromkeys(COLS, 0.0)
        for p in falls:
            share = hits[p][u] / sum(hits[p].values())
            pz = petdefense.event_prize(petdefense.event_worth(con, u, p), share, done_at[p] * 60, len(hits[p]))
            got["moedas"] += pz["coins"]
            got["xp"] += pz["xp"]
            got["frag"] += 3 + round(12 * share)
            for k in ("pedra", "bolo", "capsula"):
                got[k] += 1
        if falls:
            share = sum(h.get(u, 0) for h in hits.values()) / total
            h = {"start": time.time(), "end": time.time() + pethora.STAY}
            pz = petnoite.prize(share, petlair.tier_at(best), floor=petnoite.defense_coins(con, u, h, scrap=False))
            got["moedas"] += pz["coins"]
            got["po"] += pz["po"]
            got["pedra"] += pz["pedra"]
            got["ovo"] = min(1.0, len(falls) * pethora.EGG_STEP)
        out[u] = got
    return len(done_at), out


def line(name: str, per: dict[int, dict]) -> None:
    mean = {c: st.mean(v[c] for v in per.values()) for c in COLS}
    worth = sum(mean[k] * p for k, p in PRICE.items())
    bare = worth - mean["pedra"] * PRICE["pedra"]
    print(f"{name:<34}" + "".join(f"{mean[c]:>9.1f}" if mean[c] < 100 else f"{mean[c]:>9.0f}" for c in COLS) + f"{worth:>10.0f}{bare:>12.0f}{len(per):>7}")


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    a.add_argument("--banco", default="data/cardline.db")
    a.add_argument("--dias", type=float, default=5)
    x = a.parse_args()
    con = sqlite3.connect(f"file:{x.banco}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    since = time.time() - x.dias * 86400
    power = strengths(con, since)
    print("a força de cada conta sozinha, em minutos para derrubar um chefão:",
          ", ".join(f"{u}: {petdefense.BOSS_HP / (p * petdefense.crowd_k(1)):.0f}" for u, p in sorted(power.items(), key=lambda t: -t[1])))
    print(f"\no que uma conta leva, em média, por evento\n{'':<34}" + "".join(f"{c:>9}" for c in COLS) + f"{'na feira':>10}{'sem pedra':>12}{'contas':>7}")
    line("1 · chefão de evento (baús)", chests(con, "chefao", since))
    line("2 · Reunião dos Filhos (baús)", chests(con, "reuniao", since))
    for g in (1, 2, 4, len(power)):
        n, per = hora(con, power, g)
        line(f"3 · Hora, {g} grupo(s): {n} caem", per)


if __name__ == "__main__":
    main()
