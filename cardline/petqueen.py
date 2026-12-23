"""O desfecho da Rainha das Doze (22/12/2026, o dono: "não tem um ranking, não informa quem foi que mais contribuiu... e
principalmente se alguém ganhou a relíquia da rainha. Esse é o maior evento do jogo e não teve um desfecho final, foi muito
anti climax"). É o irmão do resultado da Noite da Arena (`petnoite.report`): a última Rainha da Reunião que caiu ou foi
embora, com a colocação e o que cada conta fez, o que cada uma ganhou, para quem foi a relíquia e para quem foi o ovo.

Só leitura das regras: o prêmio continua em `petreunion.settle_queen` e `petlair.settle_queen`, e o que cada um ganhou sai
da arca que eles gravaram (`pet_chests`). A única coisa que se grava aqui é a soma da luta (`book`): o dano, o que segurou,
o que ajudou, os combos e as quedas ficam só nas rodadas ao vivo, que somem em `petlive.KEEP`."""

from __future__ import annotations

import collections
import json
import sqlite3
from datetime import datetime, timedelta, timezone

from . import auth, feed, pet, petdefense, petgear, petlair, petreunion

BACK = 7 * 86400.0  # o desfecho fica à vista uma semana, até a Reunião seguinte (a arca aberta também fica uma semana, `petchest.KEEP`)
STATS = ("dealt", "held", "support", "combos", "falls")  # o que se soma das rodadas, e os destaques


def last(con: sqlite3.Connection, now: float) -> sqlite3.Row | None:
    """A última Rainha da Reunião que acabou (caiu ou foi embora), até `BACK`."""
    return con.execute("SELECT * FROM pet_bosses WHERE slot >= ? AND tier = 0 AND MIN(COALESCE(done, t1), t1) BETWEEN ? AND ?"
                       " ORDER BY t0 DESC LIMIT 1", (petreunion.QUEEN_BASE, now - BACK, now)).fetchone()


def _ended(q: sqlite3.Row) -> float:
    return q["done"] if q["done"] is not None else q["t1"]


def book(con: sqlite3.Connection, slot: int) -> dict[int, dict]:
    """O que cada conta fez na luta, somado das rodadas fechadas; fica em `pet_reunion.combat` (`queen`) na primeira leitura
    depois do fim, porque as rodadas não duram. Vazio se as rodadas já saíram sem ninguém somar."""
    rslot = slot - petreunion.QUEEN_BASE
    rows = con.execute("SELECT user_id, combat FROM pet_reunion WHERE rslot = ?", (rslot,)).fetchall()
    combat = {r["user_id"]: json.loads(r["combat"]) if r["combat"] else {} for r in rows}
    saved = {u: c["queen"] for u, c in combat.items() if c.get("queen")}
    if saved:
        return saved
    sums: dict[int, collections.Counter] = {}
    open_ = False
    for r in con.execute("SELECT result, closed FROM pet_live WHERE fight = ? ORDER BY idx", (f"chefao:{slot}",)):
        open_ = open_ or r["closed"] is None
        for p in (json.loads(r["result"]) if r["result"] else {}).get("pets", {}).values():
            a = sums.setdefault(p["user"], collections.Counter())
            a.update(dealt=sum(p["dealt"]), held=p.get("held", 0.0), support=p.get("support", 0.0), combos=len(p["combos"]), falls=p["falls"], rounds=1)
    out = {u: {k: round(a[k]) for k in (*STATS, "rounds")} for u, a in sums.items()}
    if out and not open_:
        with con:
            for u, a in out.items():
                con.execute("INSERT INTO pet_reunion(rslot, user_id) VALUES (?, ?) ON CONFLICT(rslot, user_id) DO NOTHING", (rslot, u))
                con.execute("UPDATE pet_reunion SET combat = ? WHERE rslot = ? AND user_id = ?", (json.dumps(combat.get(u, {}) | {"queen": a}), rslot, u))
    return out


def keep(con: sqlite3.Connection, now: float) -> None:
    """Guarda a soma da última Rainha antes de as rodadas dela sumirem (na varredura)."""
    if (q := last(con, now)) is not None:
        book(con, q["slot"])


def _chests(con: sqlite3.Connection, q: sqlite3.Row, user_id: int) -> list[sqlite3.Row]:
    """As arcas da conta nesta Rainha: a da fase 2 e, de quem ofereceu, a do prêmio de quem chama."""
    rslot = q["slot"] - petreunion.QUEEN_BASE
    out = []
    for r in con.execute("SELECT * FROM pet_chests WHERE user_id = ? AND kind = 'covil' AND at >= ? ORDER BY id", (user_id, _ended(q))):
        d = json.loads(r["data"])
        if d.get("queen") and (d.get("queen_rslot") == rslot or (d.get("offering") and "queen_rslot" not in d)):
            out.append(r)
    return out


def _gear(con: sqlite3.Connection, d: dict) -> list[dict]:
    """O equipamento da arca pelo nome: o gravado nela (`named`) ou, nas de antes, o que ainda está no baú da conta."""
    if d.get("named"):
        return d["named"]
    out = []
    for i in d.get("gear") or []:
        r = con.execute("SELECT * FROM pet_gear WHERE id = ?", (i,)).fetchone()
        out.append({"name": petgear.name(dict(r)), "rarity": r["rarity"]} if r else {"name": "Um equipamento lendário", "rarity": "lendario"})
    return out


def spoils(con: sqlite3.Connection, q: sqlite3.Row, user_id: int) -> dict | None:
    """O que a conta ganhou da Rainha, somado das arcas dela; None enquanto o prêmio não saiu."""
    rows = _chests(con, q, user_id)
    if not rows:
        return None
    mats: collections.Counter = collections.Counter()
    out: dict = {"coins": 0, "gear": [], "relics": [], "eggs": 0, "egg_drawn": False, "egg_hatched": False}
    for r in rows:
        d = json.loads(r["data"])
        mats.update(d.get("mats") or {})
        out["coins"] += d.get("coins", 0)
        out["gear"] += _gear(con, d)
        out["relics"] += [x for t in d.get("relics") or [] if (x := petlair.relic_of(t))]
        out["eggs"] += bool(d.get("egg"))
        out["egg_drawn"] = out["egg_drawn"] or bool(d.get("legend"))
        out["egg_hatched"] = out["egg_hatched"] or bool(d.get("egg_hatched"))
    return out | {"po": mats["po"], "crystals": mats["cristal"], "stones": mats["pedra"], "frags": mats["frag:rainha"]}


def summary(con: sqlite3.Connection, user_id: int, now: float) -> dict | None:
    """O aviso do desfecho para a tela do bichinho (`pet.queen_result`): se há um para ver, se a conta lutou e se o prêmio
    dela já saiu (`settled`: é quando a página o abre sozinha, uma vez)."""
    q = last(con, now)
    if q is None:
        return None
    hit = con.execute("SELECT paid FROM pet_boss_hits WHERE slot = ? AND user_id = ?", (q["slot"], user_id)).fetchone()
    return {"slot": q["slot"], "fell": q["done"] is not None, "place": q["place"], "place_label": pet.PLACES[q["place"]]["label"],
            "ended_at": petdefense._iso(_ended(q)), "fought": hit is not None, "settled": hit is None or bool(hit["paid"])}


def _relic(con: sqlite3.Connection, q: sqlite3.Row, off: dict | None, players: list[dict], owners: list[int], viewer: int) -> dict:
    """A relíquia lendária: só concorre quem ofereceu as doze. `state`: `saiu` (com qual e para quem), `nao_saiu`,
    `a_caminho` (o prêmio dele ainda não saiu), `sem_oferenda`, `faltou` (faltava uma das doze na queda) ou `de_pe`."""
    out: dict = {"chance": petlair.QUEEN_RELIC, "pity": petlair.QUEEN_PITY, "player": None, "hidden": False}
    if q["done"] is None:
        return out | {"state": "de_pe"}
    if off is None:
        return out | {"state": "sem_oferenda"}
    uid = off["user_id"]
    spent = con.execute("SELECT n FROM pet_mats WHERE user_id = ? AND key = ?", (uid, petreunion.spent_key(q["slot"] - petreunion.QUEEN_BASE))).fetchone()
    if spent is not None and not spent["n"]:
        return out | {"state": "faltou"}
    out |= {"player": owners.index(uid) if uid in owners else None, "mine": uid == viewer}
    out["hidden"] = out["player"] is None or not (players[out["player"]].get("owner") or uid == viewer)
    won = spoils(con, q, uid)
    if won is None:
        return out | {"state": "a_caminho"}
    if uid == viewer:  # a garantia é da conta: só ela vê quanto falta
        out["pity_left"] = max(1, petlair.QUEEN_PITY - petgear.mats(con, uid).get("pity:rainha", 0))
    return out | ({"state": "saiu", **won["relics"][0]} if won["relics"] else {"state": "nao_saiu"})


def report(con: sqlite3.Connection, user_id: int, now: float) -> dict:
    """O desfecho da última Rainha que acabou: a queda (ou a vida que faltou), as cabeças, quem ofereceu, cada conta com a
    parte dela, o que fez e o que ganhou, os destaques, a relíquia, o ovo sorteado e a arca de quem olha. Quem a conta não
    vê (`feed.visible`, como na Noite) vem sem nome e sem prêmio. Sem Rainha acabada, LookupError."""
    from . import petlive
    q = last(con, now)
    if q is None:
        raise LookupError("Nenhuma Rainha das Doze acabou nesta semana. O desfecho aparece quando a próxima cair ou for embora.")
    rslot, place, fell = q["slot"] - petreunion.QUEEN_BASE, q["place"], q["done"] is not None
    rv, end = petreunion.spec(petreunion.begin(rslot)), _ended(q)
    sums, off = book(con, q["slot"]), petreunion.offering(con, rslot)
    seen = feed.visible(con, auth.get_user(con, user_id)) | {user_id}
    hits = con.execute("SELECT * FROM pet_boss_hits WHERE slot = ? ORDER BY dmg DESC, user_id", (q["slot"],)).fetchall()
    total = sum(h["dmg"] for h in hits)
    egg = con.execute("SELECT user_id FROM pet_reunion WHERE rslot = ? AND queen_egg = 1", (rslot,)).fetchone()
    people: dict = {}
    players, owners = [], []
    for h in hits:
        uid, did = h["user_id"], sums.get(h["user_id"]) or {}
        if not h["dmg"] and not did.get("rounds") and uid != (off or {}).get("user_id"):
            continue  # nem lutou nem ofereceu
        row = {"rank": len(players) + 1, "me": uid == user_id, "share": h["dmg"] / total if total else 0.0, "paid": bool(h["paid"]),
               "fought": bool(h["dmg"] or did.get("rounds")), "present": fell and petreunion.queen_present(con, rv, uid, q["done"]),
               "offering": off is not None and off["user_id"] == uid, **{k: did.get(k) for k in STATS}}
        row["combos"] = h["combos"] if row["combos"] is None else row["combos"]
        if uid in seen:
            p = con.execute("SELECT id, name FROM pets WHERE id = ? AND user_id = ?", (h["pet_id"], uid)).fetchone() or pet.active(con, uid)
            look = petlive.look(con, p["id"], end) if p else None
            row |= {"owner": feed._person(con, uid, people), "pet": p["name"] if p else None, "sprite": look["sprite"] if look else None,
                    "prize": spoils(con, q, uid) if fell else None}
        players.append(row)
        owners.append(uid)
    ranks = {}
    for k in STATS:
        top = max(range(len(players)), key=lambda i: players[i][k] or 0, default=None)
        if top is not None and players[top][k]:
            ranks[k] = {"player": top, "value": players[top][k]}
    mine = [r for r in _chests(con, q, user_id) if r["opened"] is None]
    day = datetime.fromtimestamp(q["t0"], timezone(timedelta(hours=petreunion.TZ))).strftime("%d/%m")
    return {"label": petdefense.QUEEN_LABEL, "slot": q["slot"], "fell": fell, "day": day, "place": place, "place_label": pet.PLACES[place]["label"],
            "in": petdefense.IN[place], "starts_at": petdefense._iso(q["t0"]), "ended_at": petdefense._iso(end), "secs": round(end - q["t0"]),
            "hp_pct": 0 if fell else max(1, round(100 * q["hp"] / q["hp_max"])),
            "heads": [{"key": petdefense.BOSSES[p]["key"], "label": petdefense.BOSSES[p]["label"]} for p in json.loads(q["heads"] or "[]")],
            "offering": petreunion.offer_view(con, rv, user_id), "players": players, "ranks": ranks,
            "relic": _relic(con, q, off, players, owners, user_id),
            "egg": {"player": owners.index(egg["user_id"]) if egg["user_id"] in owners else None, "mine": egg["user_id"] == user_id,
                    "hidden": egg["user_id"] not in seen} if egg and fell else None,
            "chests": len(mine)}
