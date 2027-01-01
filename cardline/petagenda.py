"""A agenda dos eventos (10/12/2026): o que está acontecendo agora e o que vem nos próximos sete dias, em todos os lugares.

O dono: "Dentro de lugar poderia ter uma aba de eventos pra informar os evento atual e os próximos eventos programados
(uma semana pra frente?) os eventos acontecendo e covil invocados, e seus lugares. Sempre que puder uma invocação ou
agendamento do admin mostrar aqui também e informar que é uma sessão experimental para validação." E a sugestão #51 da
caixa: os avisos do chat ficavam desatualizados (o chefão anunciado já tinha caído, ou nem existia).

A escalação de uma luta usa a mesma agenda que a página e confere a ocorrência de novo antes de viajar.

- o chefão de evento: `petdefense.boss_at`, que é uma função do tempo (o de amanhã já está sorteado hoje);
- os chamados no covil e a Rainha das Doze: as linhas de `pet_bosses` com dono que estão no campo;
- a Reunião dos Filhos: `petreunion.next_start` e `spec`;
- a Noite da Arena: `petnoite.nights`;
- o Torneio dos Trios: `pettrios.days`, da primeira à última rodada;
- a Hora dos Chefes: `pethora.hours`, com a vida de cada um dos chefões dela;
- a Semana do Natal: `petnatal.days`, um item por dia;
- as sessões do painel do administrador (`petsessions`): vêm com `experimental` e a potência, que muda a luta.

A rota (`GET /api/pet/eventos`) pede a sessão ou o token, como o resto da API (10/12/2026, o dono: "Nenhum endpoint fica
exposto sem token/login"). O chamado no covil, a Rainha chamada com as relíquias e o chefão da Trombeta do Desafiante vêm
com quem chamou (`by`, o pedido do dono no mesmo dia): o bichinho com que chamou, como aparece no chat, e o @ só para quem
pode ver a conta, a mesma regra do aviso no diário (`petlair.tell_here`).
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime

from . import auth, feed, pet, petchest, petdefense, pethora, petnatal, petnoite, petreunion, petsessions, pettrios

HORIZON = 7 * 86400.0  # até onde a agenda olha para a frente
PAST = 7 * 86400.0  # até onde o histórico olha para trás (o baú aberto fica o mesmo tempo, `petchest.KEEP`)
PODIUM = 3  # quantos do placar vêm com o desenho, para o pódio do resultado
PAST_TOP = 10  # quantos do placar de cada luta vão na resposta (a conta de quem olha vai sempre)
REWARD_WAIT = 36 * 3600.0  # até quanto depois do fim o baú de uma luta ainda é dela (ele sai quando alguém olha o jogo)
EXPERIMENTAL = ("Sessão experimental: a equipe está testando esta luta para validar o jogo. A potência pode deixar o "
                "chefão mais forte ou mais fraco que o de sempre, e o prêmio sai igual, pela participação.")
KINDS = {"evento": "Chefão de evento", "trombeta": petsessions.HORN_LABEL, "covil": "Chamado no covil", "rainha": "Rainha das Doze", "reuniao": "Reunião dos Filhos",
         "arena": "Noite da Arena", "hora": pethora.LABEL, petnatal.KIND: petnatal.LABEL, pettrios.KIND: pettrios.LABEL}


def _place(key: str) -> dict:
    return {"place": key, "place_label": pet.PLACES[key]["label"], "where": petdefense.IN.get(key, "na Arena")}


def _life(con: sqlite3.Connection, slot: int, now: float) -> dict:
    """A vida que sobra, em %, e se já caiu (cheio, se ninguém bateu ainda)."""
    r = con.execute("SELECT hp, hp_max, done FROM pet_bosses WHERE slot = ?", (slot,)).fetchone()
    if r is None:
        return {"hp_pct": 100, "down": False}
    down = r["done"] is not None and r["done"] <= now
    return {"hp_pct": 0 if down else max(1, round(100 * r["hp"] / max(1e-9, r["hp_max"]))), "down": down}


def _item(kind: str, start: float, end: float, now: float, place: str, session: dict | None = None, **extra) -> dict:
    out = {"kind": kind, "kind_label": KINDS[kind], **_place(place), "starts_at": petdefense._iso(start), "ends_at": petdefense._iso(end),
           "live": start <= now < end, "experimental": session is not None}
    if session is not None:
        out["session"] = session["id"]
        out["power"] = session["power"]
    return out | extra


def _queen(con: sqlite3.Connection | None, start: float, now: float) -> str | None:
    """A Rainha na terça (pedido do dono, 14/12/2026: a oferenda é o evento maior e fica em destaque): "oferecida" com a
    oferenda feita, "aberta" enquanto ela pode ser feita, e None sem a Rainha (a sessão do painel decide por si)."""
    if con is None or petreunion.auto_queen(start) or petreunion.tail(start) <= 0:
        return None
    rv = petreunion.spec(start)
    if petreunion.offering(con, rv["rslot"]) is not None:
        return "oferecida"
    return "aberta" if start - petreunion.TEASE <= now and not petreunion.over(con, rv) and now < rv["end"] else None


def _by(con: sqlite3.Connection, slot: int, user_id: int, viewer: auth.User | None, seen: set[int] | None) -> dict:
    """Quem chamou: o bichinho com que chamou (o que entrou na luta ao chamar; senão, o ativo de agora), o @ só para quem pode
    ver a conta, e `mine`."""
    r = con.execute("SELECT p.name FROM pet_boss_hits h JOIN pets p ON p.id = h.pet_id WHERE h.slot = ? AND h.user_id = ? LIMIT 1",
                    (slot, user_id)).fetchone()
    r = r or con.execute("SELECT name FROM pets WHERE user_id = ? AND retired_at IS NULL AND stash IS NULL ORDER BY id DESC LIMIT 1",
                         (user_id,)).fetchone()
    u = auth.get_user(con, user_id)
    handle = f"@{u.handle}" if u and u.handle and seen is not None and user_id in seen else None
    return {"pet": r["name"] if r else None, "handle": handle, "mine": viewer is not None and viewer.id == user_id}


def _sessions(kind: str) -> dict[int, dict]:
    return {s["id"]: s for s in petsessions._of(kind)}


def _queen_session(slot: int) -> dict | None:
    return next((s for s in petsessions._of("rainha") if s["slot"] == slot), None)


def _natal(start: float, end: float, now: float) -> dict:
    return _item(petnatal.KIND, start, end, now, pet.SHOP, where="em todos os lugares", place_label="Todos os lugares")


def now_items(con: sqlite3.Connection, now: float, viewer: auth.User | None = None) -> list[dict]:
    """O que está acontecendo agora: o chefão de evento (ou o da Trombeta), a Reunião, a Noite da Arena e os chefões
    chamados no campo."""
    out = []
    seen = feed.visible(con, viewer) if viewer is not None and viewer.id else None
    hora = pethora.at(now)
    if hora is not None:  # a Hora dos Chefes: um chefão em cada lugar, num item só
        s = _sessions(pethora.KIND).get(hora["session"]) if hora["session"] else None
        by = petsessions.caller(hora["session"])  # a da Trombeta dos Chefes: quem tocou
        out.append(_item("hora", hora["start"], hora["end"], now, pethora.CHEST_PLACE, s, bosses=pethora.lives(con, hora, now),
                         where="em todos os lugares", place_label="Todos os lugares",
                         **({"by": _by(con, -1, by, viewer, seen)} if by else {})))
    if (xmas := petnatal.at(now)) is not None:  # a Semana do Natal: o enfeite de todos os lugares, sem luta
        out.append(_natal(*xmas, now))
    ev = petdefense.boss_at(now) if hora is None or petsessions.event_at(now) else None
    if ev is not None:
        life = [{"key": ev["key"], "label": ev["label"], **_life(con, ev["slot"], now)}]
        horn = _sessions(petsessions.HORN).get(ev.get("session")) if ev.get("session") else None
        if horn is not None:  # a Trombeta do Desafiante: um chefão de evento de verdade, chamado por quem joga
            out.append(_item("trombeta", ev["start"], ev["end"], now, ev["place"], None, bosses=life,
                             by=_by(con, ev["slot"], horn["by"], viewer, seen)))
        else:
            s = _sessions("evento").get(ev.get("session")) if ev.get("session") else None
            out.append(_item("evento", ev["start"], ev["end"], now, ev["place"], s, bosses=life))
    rv = petreunion.at(now)
    if rv is not None:
        bros = petreunion.brothers(con, rv, now)
        s = petsessions.reunion_from(rv["start"])
        by = petsessions.caller(s["id"]) if s else None  # a da Trombeta dos Filhos: quem tocou
        out.append(_item("reuniao", rv["start"], rv["end"], now, rv["place"], None if petsessions.is_horn(s) else s,
                         **({"by": _by(con, -1, by, viewer, seen)} if by else {}),
                         bosses=[{"key": b["key"], "label": b["label"], "role": b["role"], **_life(con, b["slot"], now)} for b in bros],
                         queen=_queen(con, rv["start"], now)))
    night = petnoite.at(now)
    if night is not None:
        s = _sessions("arena").get(night["session"]) if night["session"] else None
        out.append(_item("arena", night["start"], night["end"], now, pet.ARENA, s))
    out += [_item(pettrios.KIND, a, b, now, pet.ARENA) for a, b in pettrios.days(now, now + 1) if a <= now]
    for r in con.execute("SELECT slot, place, owner, tier, t0, t1 FROM pet_bosses WHERE (owner IS NOT NULL OR tier = 0) AND t0 <= ? AND t1 > ?"
                         " AND (done IS NULL OR done > ?) ORDER BY t0", (now, now, now)):
        if r["tier"] == 0:  # a Rainha das Doze: a do painel ou a chamada com as doze relíquias
            boss = petdefense.called_at(con, r["place"], now)
            heads = {"key": boss["key"], "label": petdefense.QUEEN_LABEL} if boss and boss["slot"] == r["slot"] else {"key": "rainha", "label": petdefense.QUEEN_LABEL}
            if r["owner"] is None:  # a da Reunião (a fase 2): ninguém chamou, a Reunião trouxe
                rv = petreunion.of_slot(r["slot"])[0]
                out.append(_item("rainha", r["t0"], r["t1"], now, r["place"], petsessions.reunion_from(rv["start"]),
                                 bosses=[heads | _life(con, r["slot"], now)], reunion=True))
                continue
            s = _queen_session(r["slot"])  # a do painel é da equipe: sem quem chamou
            out.append(_item("rainha", r["t0"], r["t1"], now, r["place"], s, bosses=[heads | _life(con, r["slot"], now)],
                             **({} if s else {"by": _by(con, r["slot"], r["owner"], viewer, seen)})))
            continue
        b = petdefense.BOSSES[r["place"]]
        out.append(_item("covil", r["t0"], r["t1"], now, r["place"], None, tier=r["tier"], roman=petdefense._roman(r["tier"]),
                         bosses=[{"key": b["key"], "label": b["label"], **_life(con, r["slot"], now)}],
                         by=_by(con, r["slot"], r["owner"], viewer, seen)))
    # o que já caiu sai de "agora" e vai para o que passou (`past_items`), mesmo com a janela ainda aberta (29/12/2026, o dono:
    # "já derrotamos os 3 chefes do evento de hoje e continua aparecendo, tanto no mapa quanto na cena")
    return sorted((x for x in out if not fell(x)), key=lambda x: x["ends_at"])


def fell(item: dict) -> bool:
    """Se a luta do item já acabou porque todos os chefões dela caíram (o de evento, o da Trombeta, os três irmãos da Reunião e os
    doze da Hora). Sem chefão (a Noite, os Trios, o Natal), nunca."""
    bosses = item.get("bosses") or []
    return bool(bosses) and all(b.get("down") for b in bosses)


def next_items(now: float, horizon: float = HORIZON, con: sqlite3.Connection | None = None) -> list[dict]:
    """O que vem até `horizon` segundos daqui, do mais perto para o mais longe (o que já começou fica em `now_items`)."""
    t1, out = now + horizon, []
    slot = int(now // petdefense.BOSS_EVERY)
    while (start := slot * petdefense.BOSS_EVERY + petdefense.BOSS_DELAY) < t1:  # os chefões de evento do relógio
        if start > now and (ev := petdefense.boss_at(start + 1)) is not None and not ev.get("session") and not ev.get("hora"):
            out.append(_item("evento", ev["start"], ev["end"], now, ev["place"], None, bosses=[{"key": ev["key"], "label": ev["label"]}]))
        slot += 1
    for s in petsessions._of("evento"):  # e os do painel
        if now < s["start"] < t1:
            b = petdefense.BOSSES[s["place"]]
            out.append(_item("evento", s["start"], s["end"], now, s["place"], s, bosses=[{"key": b["key"], "label": b["label"]}]))
    t = now
    while (start := petreunion.next_start(t)) < t1:
        rv = petreunion.spec(start)
        if start > now:
            out.append(_item("reuniao", start, rv["end"], now, rv["place"], petsessions.reunion_from(start),
                             bosses=[{"key": petdefense.BOSSES[p]["key"], "label": petdefense.BOSSES[p]["label"],
                                      "role": petreunion.ORDER[k]} for k, p in enumerate(rv["trio"])], queen=_queen(con, start, now)))
        t = max(rv["end"], start + 1)
    horas = _sessions(pethora.KIND)
    for h in pethora.hours(now, t1):  # a Hora dos Chefes: todos os chefões de evento, cada um no lugar dele
        if h["start"] > now:
            out.append(_item("hora", h["start"], h["end"], now, pethora.CHEST_PLACE, horas.get(h["session"]) if h["session"] else None,
                             bosses=[{"key": b["key"], "label": b["label"], "place": b["place"], "place_label": pet.PLACES[b["place"]]["label"]}
                                     for b in pethora.bosses(h)], where="em todos os lugares", place_label="Todos os lugares"))
    out += [_natal(a, b, now) for a, b in petnatal.days(now, t1) if a > now]  # um por dia
    out += [_item(pettrios.KIND, a, b, now, pet.ARENA) for a, b in pettrios.days(now, t1) if a > now]
    arenas = _sessions("arena")
    for n in petnoite.nights(now, t1):
        if n["start"] > now:
            out.append(_item("arena", n["start"], n["end"], now, pet.ARENA, arenas.get(n["session"]) if n["session"] else None))
    for s in petsessions._of("rainha"):
        if now < s["start"] < t1:
            out.append(_item("rainha", s["start"], s["end"], now, s["place"], s, bosses=[{"key": "rainha", "label": petdefense.QUEEN_LABEL}]))
    return sorted(out, key=lambda x: x["starts_at"])


# As lutas de um lugar usam a mesma ida e volta. Cada evento semanal conserva a preparação própria.
SINGLE = {"evento", "trombeta", "rainha", "covil"}


def _id(item: dict) -> str:
    return f"{item['kind']}:{item['place']}:{item['starts_at']}"


def lineup(con: sqlite3.Connection, user_id: int, event: str, on: bool, now: float) -> str:
    """Só a agenda escolhe o destino e os horários. A conta pode reservar mais de uma ocorrência."""
    from . import petrupture

    with petrupture._write(con):
        row, st = pet._mine(con, user_id, now)
        plans = st.setdefault("event_lineup", {})
        if not on:
            if event not in plans:
                raise ValueError("Atualize a agenda para ver as escalações de agora.")
            plans.pop(event)
            if (st.get("event_return") or {}).get("id") == event:
                _back(con, row, st, now)
            text = f"{row['name']} saiu da escalação."
        else:
            items = now_items(con, now) + next_items(now, con=con)
            x = next((x for x in items if x["kind"] in SINGLE and _id(x) == event), None)
            if x is None:
                raise ValueError("Esse evento não está mais disponível. Atualize a agenda e escolha outro.")
            if event in plans:
                raise ValueError("Ele já está escalado para esse evento.")
            if x["kind"] in ("rainha", "covil") and pet.locked_for(st, x["place"]):  # só o chefão de evento abre a fronteira
                here = pet.PLACES[x["place"]]
                raise ValueError(f"{here['label']} abre no nível {here['min']}, e {row['name']} ainda não chegou lá.")
            plans[event] = {"kind": x["kind"], "place": x["place"], "start": _epoch(x["starts_at"]),
                            "end": _epoch(x["ends_at"]), "at": now}
            text = f"{row['name']} está escalado para {pet._to(x['place'])}."
        guide(con, row, st, now)
        pet._save(con, row, st, now)
    return text


def _back(con, row, st, now):
    trip = st.pop("event_return")
    dest = trip["from"]
    # Uma volta automática não inscreve o ativo na Noite nem tira a vaga de outro morador.
    if dest not in pet.PLACES or pet.locked_for(st, dest) or (dest == pet.ARENA and petnoite.at(now)):
        dest = "rancho"
    if st["place"] != dest and not st.get("trip") and not petnoite.holding(st, now):
        pet._travel(con, row, st, dest, now)
        pet._event(con, row, "fight", f"{row['name']} voltou para {pet._to(dest)} depois da escalação.", now)


def _ended(con, trip, now):
    if "rupture" in trip:
        return now >= trip["end"] or not con.execute(
            "SELECT 1 FROM pet_ruptures WHERE id = ? AND finished_at IS NULL", (trip["rupture"],)).fetchone()
    slots = trip["slots"]
    if len(slots) > 1 and (queen := petreunion.queen_end(con, slots)) is not None:
        return now >= queen
    return now >= trip["end"] or all(con.execute("SELECT 1 FROM pet_bosses WHERE slot = ? AND done <= ?", (slot, now)).fetchone()
                                     for slot in slots)


def guide(con: sqlite3.Connection, row: sqlite3.Row, st: dict, now: float) -> bool:
    """Leva uma vez. Uma viagem manual apaga a volta e a escala já atendida não puxa o ativo de novo."""
    if st.get("dead"):
        return False
    changed = False
    trip = st.get("event_return")
    plans = st.get("event_lineup", {})
    if trip and not st.get("called") and _ended(con, trip, now):  # chamado por um amigo, ele volta quando o chamado acabar
        plans.pop(trip.get("id"), None)
        _back(con, row, st, now)
        changed = True
    for key, mark in list(plans.items()):
        if now < mark["start"]:
            continue
        if now >= mark["end"]:
            plans.pop(key)
            changed = True
            continue
        if mark.get("placed"):
            continue
        place = mark["place"]
        boss = petdefense.present(con, place, now)
        if not boss or int(boss["start"]) != int(mark["start"]) or _life(con, boss["slot"], now)["down"]:
            # Uma sessão cancelada ou um chefão que caiu antes da chegada não leva ninguém.
            if now >= mark["start"] + 1:
                plans.pop(key)
                changed = True
            continue
        if st.get("trip") or petnoite.pending(st) or st.get("event_return") or pethora.pending(st, now):
            continue  # primeiro ele volta de onde está: a origem é sempre o lugar que o dono escolheu
        if pet.locked_for(st, place) and not petdefense.event_open(con, place, now):
            continue
        went = pet.go_alone(con, row, st, place, now)
        if went["blocked"]:
            continue
        mark["placed"] = now
        st["event_return"] = {"id": key, "from": went["origin"], "end": boss["end"], "slots": [boss["slot"]]}
        pet._event(con, row, "fight", f"{row['name']} entrou na luta {petdefense.IN[place]} pela sua escalação.", now)
        changed = True
    if not plans:
        st.pop("event_lineup", None)
    return changed


def drive(con: sqlite3.Connection, now: float) -> None:
    """Na agenda do servidor, só disputa a escrita para quem tem uma ida ou volta na hora, ou cochilou sozinho num lugar onde um
    evento começou (`pet.rouse`)."""
    from . import petrupture

    rows = con.execute(f"SELECT id, state FROM pets WHERE {pet.LIVE} AND (json_type(state, '$.event_lineup') IS NOT NULL"
                       " OR json_type(state, '$.event_return') IS NOT NULL OR json_type(state, '$.doze') IS NOT NULL)").fetchall()
    for saved in rows:
        st = json.loads(saved["state"])
        if not ((st.get("event_return") and not st.get("called") and _ended(con, st["event_return"], now)) or any(
                now >= (m["end"] if m.get("placed") else m["start"]) for m in st.get("event_lineup", {}).values())
                or st.get("doze") is not None and pet.asleep(st, now) and pet.fighting(con, st, now)):
            continue
        with petrupture._write(con):
            row = con.execute(f"SELECT * FROM pets WHERE id = ? AND {pet.LIVE}", (saved["id"],)).fetchone()
            if row:
                st = pet._open(row, now)
                moved = guide(con, row, st, now)
                if pet.rouse(con, row, st, now) or moved:
                    pet._save(con, row, st, now)


def view(con: sqlite3.Connection, now: float, viewer: auth.User | None = None) -> dict:
    """A agenda inteira: `now` (acontecendo), `next` (os próximos sete dias) e o texto das sessões experimentais."""
    from . import petrupture
    rupture = petrupture.view(con, viewer.id if viewer else None, now)
    rupture["upcoming"] = petrupture.upcoming(con, now)
    mine = pet.active(con, viewer.id) if viewer is not None and viewer.id else None  # a rota da Hora mora no estado do ativo
    state = json.loads(mine["state"]) if mine else {}
    hora = pethora.view(con, viewer.id if viewer else None, state or None, now)
    live, upcoming = now_items(con, now, viewer), next_items(now, con=con)
    for x in live + upcoming:
        if x["kind"] in SINGLE:
            key = _id(x)
            plan = state.get("event_lineup", {}).get(key)
            x["lineup"] = {"id": key, "on": bool(plan), "placed": bool(plan and plan.get("placed"))}
    return {"rupture": rupture, "hora": hora, "natal": petnatal.view(con, viewer.id if viewer else None, now), "now": live, "next": upcoming, "until": petdefense._iso(now + HORIZON),
            "experimental_text": EXPERIMENTAL, "kinds": KINDS}


# --- o que passou (29/12/2026, o dono: "os últimos 7 dias que passaram, pra poder consultar o resultado pós evento, com a
# participação de dano, recompensa e etc") -------------------------------------------------------------------------------
# Nada novo é guardado: o placar de cada chefão fica em `pet_bosses` e `pet_boss_hits`, o prêmio no baú (`pet_chests`), a
# Noite nas reprises da Arena e a Ruptura na linha dela. Como o desfecho da Rainha, o nome só aparece para quem pode ver a conta.


def _epoch(iso: str) -> float:
    return datetime.fromisoformat(iso).timestamp()


def _group(row: sqlite3.Row) -> tuple[str, str]:
    """O evento a que uma linha de `pet_bosses` pertence: o tipo e a chave (os três irmãos e os chefões da Hora são um só)."""
    slot = row["slot"]
    if row["owner"] is not None:
        return ("rainha" if row["tier"] == 0 else "covil"), f"{slot}"
    if slot >= petreunion.QUEEN_BASE:
        return "rainha", f"{slot}"
    if slot >= petreunion.BASE:
        return "reuniao", f"{(slot - petreunion.BASE) // 4}"
    if slot >= petsessions.EVENT_BASE:
        return "evento", f"{slot}"
    if pethora.of_slot(slot):
        return "hora", f"{(slot - pethora.BASE) // pethora.PER_DAY}"
    return "evento", f"{slot}"


def _head(row: sqlite3.Row) -> dict:
    """O chefão de uma linha: o desenho e o nome. O lugar da linha é o da luta; na Reunião, cada irmão é de outra casa."""
    slot = row["slot"]
    if row["tier"] == 0 and (row["owner"] is not None or slot >= petreunion.QUEEN_BASE):
        return {"key": "rainha", "label": petdefense.QUEEN_LABEL}
    place = row["place"]
    if row["owner"] is None and petreunion.BASE <= slot < petreunion.QUEEN_BASE:
        rv, k = petreunion.of_slot(slot)
        place = rv["trio"][k]
    b = petdefense.BOSSES[place]
    return {"key": b["key"], "label": b["label"]}


def _board(con: sqlite3.Connection, slots: list[int], user_id: int, seen: set[int], people: dict, looks: dict, now: float
           ) -> tuple[list[dict], dict | None, int]:
    """O placar de uma luta: quem mais bateu (até `PAST_TOP`), a linha da conta de quem olha e quantos lutaram. Quem subiu ao
    pódio leva `look`, a chave do desenho dele em `looks` (o mesmo bichinho sobe a muitos pódios na semana, e vai uma vez só)."""
    q = ",".join("?" * len(slots))
    sums: dict[int, dict] = {}
    for h in con.execute(f"SELECT user_id, pet_id, dmg, combos FROM pet_boss_hits WHERE slot IN ({q}) ORDER BY rowid", slots):
        w = sums.setdefault(h["user_id"], {"pet_id": h["pet_id"], "dmg": 0.0, "combos": 0})
        w["dmg"] = petdefense.capped(w["dmg"] + petdefense.capped(h["dmg"]))
        w["combos"] += h["combos"]
    total = petdefense.capped(sum(w["dmg"] for w in sums.values()))
    order = sorted((u for u, w in sums.items() if w["dmg"] > 0 or w["combos"]), key=lambda u: (-sums[u]["dmg"], u))
    rows, mine = [], None
    for rank, uid in enumerate(order, 1):
        w = sums[uid]
        if rank > PAST_TOP and uid != user_id:
            continue
        row = {"rank": rank, "me": uid == user_id, "share": round(w["dmg"] / total, 4) if total else 0.0, "combos": w["combos"]}
        if uid in seen:
            p = con.execute("SELECT * FROM pets WHERE id = ? AND user_id = ?", (w["pet_id"], uid)).fetchone() or pet.active(con, uid)
            row |= {"owner": feed._person(con, uid, people), "pet": p["name"] if p else None}
            if p and rank <= PODIUM:
                row["look"] = str(p["id"])
                if row["look"] not in looks:
                    looks[row["look"]] = pet._sprite(p, pet._open(p, now), ("idle",))
        rows.append(row)
        if uid == user_id:
            mine = row
    return rows, mine, len(order)


def _reward(con: sqlite3.Connection, user_id: int, chests: list, used: set[int], kind: str, key: str, item: dict, end: float,
            now: float) -> dict | None:
    """O baú que a conta ganhou nesta luta: o da Reunião e o da Rainha dela pelo número guardado; os outros pelo lugar, pelo
    chefão e pela hora (o primeiro depois do fim)."""
    for c in chests:
        if c["id"] in used:
            continue
        data = c["data"]
        if kind == "reuniao":
            ok = c["kind"] == "reuniao" and data.get("rslot") == int(key)
        elif kind == "rainha" and int(key) >= petreunion.QUEEN_BASE:
            ok = data.get("queen_rslot") == int(key) - petreunion.QUEEN_BASE
        elif "event_slot" in data:
            ok = kind in ("evento", "trombeta") and data["event_slot"] == int(key)
        elif kind == "hora":
            ok = data.get("hora", {}).get("day") == pettrios._date(_epoch(item["starts_at"])) and c["at"] >= end - 60
        elif not end - 60 <= c["at"] <= end + REWARD_WAIT:
            ok = False
        else:
            ok = (c["kind"] == ("chefao" if kind in ("evento", "trombeta") else "covil") and "hora" not in data
                  and c["place"] == item["place"] and data.get("boss") == item["bosses"][0]["key"])
        if ok:
            used.add(c["id"])
            return petchest._things(con, user_id, data, now) | {"chest": c["id"], "opened": c["opened"] is not None, "place": c["place"]}
    return None


def _fights(con: sqlite3.Connection, now: float, viewer: auth.User, seen: set[int], looks: dict) -> list[dict]:
    """O covil continua no mapa e na agenda ao vivo. Do covil, só a Rainha entra no histórico."""
    since = now - PAST
    groups: dict[tuple[str, str], list] = {}
    for r in con.execute("SELECT slot, place, hp, hp_max, starts_at, ends_at, done, owner, tier, t1 FROM pet_bosses"
                         " WHERE (owner IS NULL OR tier = 0) AND (ends_at >= ? OR done >= ? OR t1 >= ?) ORDER BY slot", (petdefense._iso(since - 86400), since, since)):
        groups.setdefault(_group(r), []).append(r)
    chests = [dict(r) | {"data": json.loads(r["data"])} for r in con.execute(
        "SELECT id, place, kind, at, opened, data FROM pet_chests WHERE user_id = ? AND kind IN ('chefao', 'covil', 'reuniao') ORDER BY at", (viewer.id,))]
    people: dict = {}
    used: set[int] = set()
    found = []
    for (kind, key), rows in groups.items():
        limit = max((r["t1"] if r["owner"] is not None or r["tier"] == 0 else None) or _epoch(r["ends_at"]) for r in rows)
        over = all(r["done"] is not None and r["done"] <= now for r in rows)
        if (kind == "reuniao" and len(rows) < 3) or (kind == "hora" and len(rows) < len(pethora.places())):
            over = False
        end = min(limit, max(r["done"] for r in rows)) if over else limit
        if not since <= end <= now:
            continue
        found.append((end, kind, key, rows))
    out = []
    for end, kind, key, rows in sorted(found, key=lambda f: f[0]):  # do mais velho para o mais novo: cada baú casa uma vez
        first = rows[0]
        players, mine, total = _board(con, [r["slot"] for r in rows], viewer.id, seen, people, looks, now)
        if kind != "hora" and not total:
            continue  # ninguém lutou: não há resultado para mostrar
        session = None
        if kind == "evento" and first["slot"] >= petsessions.EVENT_BASE:
            s = con.execute("SELECT kind FROM pet_sessions WHERE id = ?", (first["slot"] - petsessions.EVENT_BASE,)).fetchone()
            if s and s["kind"] == petsessions.HORN:
                kind = "trombeta"
            else:
                session = True
        bosses = [_head(r) | {"down": r["done"] is not None and r["done"] <= now,
                              "hp_pct": 0 if r["done"] is not None and r["done"] <= now else max(1, round(100 * r["hp"] / max(1e-9, r["hp_max"]))),
                              "place": r["place"], "place_label": pet.PLACES[r["place"]]["label"]} for r in rows]
        item = {"id": f"{kind}:{key}", "kind": kind, "kind_label": KINDS[kind], **_place(first["place"]),
                "starts_at": petdefense._iso(min(_epoch(r["starts_at"]) for r in rows)), "ends_at": petdefense._iso(end),
                "experimental": bool(session), "fell": all(b["down"] for b in bosses), "bosses": bosses, "players": players,
                "mine": mine, "fighters": total}
        if kind == "hora":
            item |= {"place_label": "Todos os lugares", "where": "em todos os lugares", "fell": False, "down": sum(b["down"] for b in bosses)}
        if first["owner"] is not None and kind == "rainha":
            item["by"] = _by(con, first["slot"], first["owner"], viewer, seen)
        item["reward"] = _reward(con, viewer.id, chests, used, kind, key, item, end, now) if mine else None
        out.append(item)
    return out


def past_items(con: sqlite3.Connection, now: float, viewer: auth.User) -> dict:
    """O que acabou nos últimos sete dias, do mais novo para o mais velho, com o placar, a parte e o prêmio da conta. Em
    `looks`, o desenho de quem subiu ao pódio das lutas com chefão."""
    from . import petrupture
    seen = feed.visible(con, viewer) | {viewer.id}
    since, looks = now - PAST, {}
    out = _fights(con, now, viewer, seen, looks)
    for n in petnoite.nights(since - 86400, now):
        if not since <= n["end"] <= now:
            continue
        report = petnoite.report(con, viewer.id, now, night=n)
        if not report["players"]:
            continue
        out.append({"id": f"arena:{int(n['start'])}", "kind": "arena", "kind_label": KINDS["arena"], **_place(pet.ARENA),
                    "starts_at": report["starts_at"], "ends_at": report["ends_at"], "experimental": n["session"] is not None, "night": report})
    for a, b in pettrios.days(since - 86400, now):
        if since <= b <= now and con.execute("SELECT 1 FROM pet_trios WHERE start = ? AND closed IS NOT NULL", (int(a),)).fetchone():
            out.append({"id": f"trios:{int(a)}", "kind": pettrios.KIND, "kind_label": KINDS[pettrios.KIND], **_place(pet.ARENA),
                        "starts_at": petdefense._iso(a), "ends_at": petdefense._iso(b), "experimental": False})
    for r in con.execute("SELECT id, starts_at, ends_at, finished_at, won FROM pet_ruptures WHERE finished_at >= ? AND finished_at <= ?", (since, now)):
        out.append({"id": f"ruptura:{r['id']}", "kind": "ruptura", "kind_label": petrupture.LABEL, "place": None, "place_label": "Todos os lugares",
                    "where": "em todos os lugares", "starts_at": petdefense._iso(r["starts_at"]), "ends_at": petdefense._iso(r["finished_at"]),
                    "experimental": False, "won": bool(r["won"])})
    # Os baús da Arena e dos Trios guardam o dia de Brasília. A Ruptura guarda o número da edição.
    rewards = {}
    for c in con.execute("SELECT id, place, opened, data FROM pet_chests WHERE user_id = ? AND kind IN ('liga', 'ruptura')"
                         " AND at >= ? ORDER BY at", (viewer.id, since)):
        data = json.loads(c["data"])
        for kind, field in (("arena", "night"), ("trios", "trios"), ("ruptura", "ruptura")):
            if field in data:
                key = data[field]["id" if kind == "ruptura" else "day"]
                rewards[kind, key] = c, data
    for x in out:
        if x["kind"] not in ("arena", "trios", "ruptura"):
            continue
        key = int(x["id"].split(":")[1]) if x["kind"] == "ruptura" else pettrios._date(_epoch(x["starts_at"]))
        match = rewards.get((x["kind"], key))
        x["reward"] = None
        if match:
            c, data = match
            x["reward"] = petchest._things(con, viewer.id, data, now) | {"chest": c["id"], "opened": c["opened"] is not None, "place": c["place"]}
    return {"items": sorted(out, key=lambda x: x["ends_at"], reverse=True), "looks": looks, "since": petdefense._iso(since)}
