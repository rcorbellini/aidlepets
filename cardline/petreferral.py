"""A indicação (30/12/2026, o pedido do dono): "se um outro agente ou pessoa iniciar o jogo por ele, a pessoa que indicou e a
pessoa indicada ganham algo. Se a pessoa que foi indicada vincular conta, ambos ganham algo melhor (pode ser um ovo). E pra
cada fase que a pessoa indicada evoluir, dá um presente pra ambos também. Podemos ser generosos aqui."

- **O link:** cada conta tem um código fixo (`code_of`), e o link é a entrada com ele: `https://aidlepets.com/?indicacao=CÓDIGO`.
  A página guarda o código num cookie (`COOKIE`, `server.home`); o agente pela API manda `?indicacao=CÓDIGO` no
  `POST /api/auth/agent`. A indicação só vale para a conta que nasce pelo link (visitante, agente ou Google novo): a conta que já
  existe não ganha indicação depois.
- **Os presentes** (`GIFTS`) esperam numa caixa da conta (`referral_gifts`) até a pessoa abrir (`open_gifts`, a ação
  `presente_indicacao`), porque as moedas e as comidas moram no bichinho ativo (o bolso, `pet.purse_take`). Abrir sem bichinho
  não dá: primeiro se choca o ovo.
  - **A entrada:** quando a conta indicada nasce, só para ela. Quem indicou não ganha nada só por alguém entrar (30/12/2026, o
    dono: "deixa pros prêmios de quem referenciou ter que ter um esforço, ser do Google em diante"): o presente dele começa no
    vínculo.
  - **O vínculo:** quando a conta indicada passa a ter o Google (a visitante que vincula, ou quem já entra pelo Google). Os dois
    ganham um ovo do raro para cima.
  - **As fases:** a primeira vez que um bichinho da conta indicada chega a jovem, adulto e veterano (`pet.STAGES`), uma vez por
    fase e por conta: o segundo bichinho que chega a jovem não paga de novo. Pular uma fase (a experiência que sobe de uma vez)
    paga as do caminho. Quem indicou só leva a fase depois do vínculo; a fase que veio antes paga a ele na hora do vínculo.
  - **O teto da semana** (31/12/2026, o dono: "um teto de até 5 indicações por semana"): das contas que nascem pelo link numa
    semana (de segunda a domingo, no horário de Brasília), só as `WEEK_CAP` primeiras pagam quem indicou (`pays_referrer`).
    As outras ganham os presentes delas normalmente; quem indicou não ganha nada por elas. Sem o teto, um agente criava contas
    pelo próprio código e as levava às fases, sem limite de moedas e ovos.
- **A regra do dono:** nenhum presente muda o poder de luta (o golpe, a vida, o poder). Só moedas, comidas de cuidado (o bolo,
  o açaí, o guaraná), cápsulas do rancho e ovos, as mesmas coisas que os eventos já dão.
- **Os cuidados contra o abuso:** ninguém se indica (o código da própria conta não vale, e quem já entrou não cria conta nova
  no mesmo navegador); a conta é indicada uma vez só, na criação; quem indicou só ganha com esforço da conta indicada: o
  vínculo pede um Google que nunca entrou no aidlepets (`auth.bind_guest`), as fases pedem o bichinho crescer de verdade
  (o jovem no nível 25, uns dois dias de jogo) e o vínculo, e no máximo `WEEK_CAP` contas por semana pagam quem indicou. Nada guarda IP nem identifica o aparelho (a política de privacidade).
"""

from __future__ import annotations

import json
import re
import secrets
import sqlite3
import zlib
from datetime import datetime, timedelta, timezone

COOKIE = "aidlepets_indicacao"  # o código que veio no link, até a conta nascer
COOKIE_DAYS = 7
PARAM = "indicacao"  # o nome do parâmetro do link e do POST /api/auth/agent
CODE_LEN = 8
CODE = re.compile(r"[a-z2-9]{%d}" % CODE_LEN)
ALPHABET = "abcdefghjkmnpqrstuvwxyz23456789"  # sem 0/o, 1/l/i: o código se lê e se dita
SRC = "indicacao"  # a origem no fluxo da economia e nos ovos
TZ = timezone(timedelta(hours=-3))  # a semana do teto é a de Brasília, como os outros limites
WEEK_CAP = 5  # quantas contas indicadas por semana pagam quem indicou (as outras ganham só os presentes delas)
EGG_LABEL = "da indicação"
STEPS = ("entrada", "vinculo", "jovem", "adulto", "veterano")
STAGE_STEPS = ("jovem", "adulto", "veterano")  # as fases que pagam, na ordem de pet.STAGES
SIDES = ("indicado", "indicou")
STEP_LABELS = {"entrada": "Começou pelo link", "vinculo": "Vinculou a conta", "jovem": "Chegou a jovem",
               "adulto": "Chegou a adulto", "veterano": "Chegou a veterano"}
# O que cada passo dá a cada lado (a entrada, só a quem entrou). As moedas, contra os 7 a 32 mil por dia de uma conta ativa (docs/bichinho-mecanicas.md):
# a entrada é meio dia de renda de quem começa, o vínculo um dia, e as fases crescem com o tempo que levam (o veterano, no
# nível 200, vem depois de umas duas semanas). Os ovos: a tabela do ovo da Reunião (`petreunion.egg_odds`, do raro para
# cima), e o veterano a da Rainha (do épico para cima). As cápsulas giram a máquina do rancho (só enfeite).
GIFTS: dict[str, dict[str, dict]] = {
    "entrada": {"indicado": {"coins": 5_000, "items": {"bolo": 2, "acai": 2, "guarana": 5}, "capsules": 2},
                "indicou": {}},
    "vinculo": {side: {"coins": 10_000, "egg": "raro", "capsules": 2} for side in SIDES},
    "jovem": {side: {"coins": 15_000, "items": {"bolo": 3, "acai": 3}, "capsules": 3} for side in SIDES},
    "adulto": {side: {"coins": 30_000, "egg": "raro", "capsules": 5} for side in SIDES},
    "veterano": {side: {"coins": 60_000, "items": {"bolo": 5}, "egg": "epico", "capsules": 5} for side in SIDES},
}


def _now(now: float | None) -> float:
    return datetime.now().timestamp() if now is None else now


def clean(code: str | None) -> str | None:
    """O código como veio do link, conferido pela forma (minúsculas, sem espaço). Fora da forma, nenhum."""
    code = (code or "").strip().lower()
    return code if CODE.fullmatch(code) else None


def code_of(con: sqlite3.Connection, user_id: int) -> str:
    """O código da conta: nasce na primeira vez que alguém pede e não muda (um link que já circulou continua valendo)."""
    row = con.execute("SELECT code FROM referral_codes WHERE user_id = ?", (user_id,)).fetchone()
    if row:
        return row["code"]
    with con:
        while True:
            code = "".join(secrets.choice(ALPHABET) for _ in range(CODE_LEN))
            if con.execute("INSERT OR IGNORE INTO referral_codes(user_id, code, created_at) VALUES (?, ?, ?)",
                           (user_id, code, datetime.now().astimezone().isoformat(timespec="seconds"))).rowcount:
                return code
            row = con.execute("SELECT code FROM referral_codes WHERE user_id = ?", (user_id,)).fetchone()
            if row:  # outra requisição criou o da conta ao mesmo tempo
                return row["code"]


def owner_of(con: sqlite3.Connection, code: str | None) -> int | None:
    code = clean(code)
    if not code:
        return None
    row = con.execute("SELECT user_id FROM referral_codes WHERE code = ?", (code,)).fetchone()
    return row["user_id"] if row else None


def url(base: str, code: str) -> str:
    return f"{base.rstrip('/')}/?{PARAM}={code}"


def _week(ts: float) -> tuple[float, float]:
    """O começo (segunda, 0h) e o fim da semana de `ts`, no horário de Brasília."""
    d = datetime.fromtimestamp(ts, TZ).replace(hour=0, minute=0, second=0, microsecond=0)
    start = d - timedelta(days=d.weekday())
    return start.timestamp(), (start + timedelta(days=7)).timestamp()


def week_used(con: sqlite3.Connection, referrer_id: int, now: float | None = None) -> int:
    """Quantas contas indicadas nesta semana já contam no teto de quem indicou."""
    start, end = _week(_now(now))
    return con.execute("SELECT COUNT(*) FROM referrals WHERE referrer_id = ? AND pays_referrer = 1 AND at >= ? AND at < ?",
                       (referrer_id, start, end)).fetchone()[0]


def _gift(con: sqlite3.Connection, user_id: int | None, step: str, side: str, other_id: int | None, now: float) -> None:
    """Põe o presente na caixa da conta e avisa. O conteúdo fica gravado como era na hora. O lado sem presente (a entrada de
    quem indicou) não grava nada."""
    if user_id is None or not GIFTS[step][side]:
        return
    from . import notify
    con.execute("INSERT INTO referral_gifts(user_id, step, side, other_id, at, data) VALUES (?, ?, ?, ?, ?, ?)",
                (user_id, step, side, other_id, now, json.dumps(GIFTS[step][side])))
    who = "Sua indicação" if side == "indicou" else "Você"
    what = {"entrada": "começou a jogar" if side == "indicou" else "começou pelo link de indicação",
            "vinculo": "vinculou a conta", "jovem": "teve o primeiro bichinho jovem", "adulto": "teve o primeiro bichinho adulto",
            "veterano": "teve o primeiro bichinho veterano"}[step]
    notify.add(con, user_id, "pet", f"{who} {what}: tem um presente de indicação esperando no Início.", link="#/inicio/bichinho")


def attach(con: sqlite3.Connection, referred_id: int, code: str | None, via: str, now: float | None = None) -> bool:
    """A conta que acaba de nascer pelo link: grava quem indicou e dá a ela o presente de entrada (quem indicou ganha do vínculo
    em diante, e só pelas `WEEK_CAP` primeiras contas da semana). Grava dentro da transação de quem chama. Devolve se valeu
    (o código existe, não é da própria conta e a conta ainda não foi indicada)."""
    now = _now(now)
    referrer = owner_of(con, code)
    if referrer is None or referrer == referred_id:
        return False
    if con.execute("SELECT 1 FROM referrals WHERE referred_id = ?", (referred_id,)).fetchone():
        return False
    pays = week_used(con, referrer, now) < WEEK_CAP
    con.execute("INSERT INTO referrals(referred_id, referrer_id, at, via, pays_referrer) VALUES (?, ?, ?, ?, ?)",
                (referred_id, referrer, now, via, int(pays)))
    _gift(con, referred_id, "entrada", "indicado", referrer, now)
    return True


def linked(con: sqlite3.Connection, user_id: int, now: float | None = None) -> bool:
    """A conta indicada passou a ter o Google: os dois ganham o presente do vínculo, uma vez, e quem indicou leva também as fases
    que a conta já tinha alcançado (antes do vínculo, elas pagavam só a ela). Quem indicou só ganha se a conta está dentro do
    teto da semana dele. Dentro da transação de quem chama."""
    now = _now(now)
    row = con.execute("SELECT referrer_id, stages, pays_referrer FROM referrals WHERE referred_id = ? AND linked_at IS NULL",
                      (user_id,)).fetchone()
    if row is None:
        return False
    con.execute("UPDATE referrals SET linked_at = ? WHERE referred_id = ?", (now, user_id))
    _gift(con, user_id, "vinculo", "indicado", row["referrer_id"], now)
    if row["pays_referrer"]:
        for step in ("vinculo", *json.loads(row["stages"])):
            _gift(con, row["referrer_id"], step, "indicou", user_id, now)
    return True


def grew(con: sqlite3.Connection, user_id: int, stage: str, now: float | None = None) -> list[str]:
    """Um bichinho da conta chegou a `stage`: as fases até ela que a conta indicada ainda não tinha pagam a ela, uma vez por
    conta, e a quem indicou só se ela já vinculou o Google e está no teto da semana dele (a fase de antes do vínculo paga a
    quem indicou no vínculo, `linked`). Dentro da transação de quem chama (`pet._grow`). Devolve as fases que pagaram."""
    if stage not in STAGE_STEPS:
        return []
    row = con.execute("SELECT referrer_id, stages, linked_at, pays_referrer FROM referrals WHERE referred_id = ?", (user_id,)).fetchone()
    if row is None:
        return []
    now = _now(now)
    done = json.loads(row["stages"])
    new = [s for s in STAGE_STEPS[:STAGE_STEPS.index(stage) + 1] if s not in done]
    if not new:
        return []
    con.execute("UPDATE referrals SET stages = ? WHERE referred_id = ?", (json.dumps(done + new), user_id))
    for s in new:
        _gift(con, user_id, s, "indicado", row["referrer_id"], now)
        if row["linked_at"] is not None and row["pays_referrer"]:
            _gift(con, row["referrer_id"], s, "indicou", user_id, now)
    return new


def _things(data: dict) -> list[str]:
    """O que tem dentro, em palavras (o diário e a resposta)."""
    from . import pet
    out = []
    if data.get("coins"):
        out.append(f"{data['coins']:,} moedas".replace(",", "."))
    for key, n in (data.get("items") or {}).items():
        out.append(f"{n} {pet.ITEMS[key]['label'].lower()}")
    if data.get("capsules"):
        out.append(f"{data['capsules']} cápsula{'s' if data['capsules'] > 1 else ''} do rancho")
    if data.get("egg"):
        out.append("um ovo do épico para cima" if data["egg"] == "epico" else "um ovo do raro para cima")
    return out


def _who(con: sqlite3.Connection, user_id: int | None) -> dict | None:
    """A outra conta, como a página mostra: o nome e o endereço, nunca o e-mail."""
    if user_id is None:
        return None
    row = con.execute("SELECT name, handle FROM users WHERE id = ?", (user_id,)).fetchone()
    return {"name": row["name"], "handle": row["handle"]} if row else None


def gift_view(con: sqlite3.Connection, row: sqlite3.Row) -> dict:
    data = json.loads(row["data"])
    return {"id": row["id"], "step": row["step"], "step_label": STEP_LABELS[row["step"]], "side": row["side"], "at": row["at"],
            "opened": row["opened"], "other": _who(con, row["other_id"]), "contents": data, "text": _things(data)}


def rewards() -> list[dict]:
    """A tabela dos presentes, para a página mostrar antes de alguém entrar (o pop-up e a faixa da entrada)."""
    return [{"step": s, "label": STEP_LABELS[s], "indicado": GIFTS[s]["indicado"], "indicou": GIFTS[s]["indicou"],
             "text": {side: _things(GIFTS[s][side]) for side in SIDES}} for s in STEPS]


def labels() -> dict[str, str]:
    """O nome de cada comida dos presentes (a página traduz pelo catálogo do jogo)."""
    from . import pet
    keys = {k for step in GIFTS.values() for g in step.values() for k in (g.get("items") or {})}
    return {k: pet.ITEMS[k]["label"] for k in sorted(keys)}


def summary(con: sqlite3.Connection, user_id: int, base: str) -> dict:
    """A indicação da conta: o link, os presentes, quantas contas vieram pelo link e o que cada passo já pagou."""
    code = code_of(con, user_id)
    rows = con.execute("SELECT * FROM referrals WHERE referrer_id = ? ORDER BY at DESC", (user_id,)).fetchall()
    friends = []
    for r in rows[:50]:
        friends.append({"who": _who(con, r["referred_id"]), "at": r["at"], "linked": r["linked_at"] is not None,
                        "stages": json.loads(r["stages"]), "pays": bool(r["pays_referrer"])})
    mine = con.execute("SELECT referrer_id, linked_at, stages FROM referrals WHERE referred_id = ?", (user_id,)).fetchone()
    gifts = con.execute("SELECT * FROM referral_gifts WHERE user_id = ? AND (opened IS NULL OR opened >= ?) ORDER BY at",
                        (user_id, _now(None) - 7 * 86400)).fetchall()
    link = url(base, code)
    return {"code": code, "url": link, "agent_url": f"{base.rstrip('/')}/agente.md?{PARAM}={code}",
            "referred": len(rows), "linked": sum(1 for r in rows if r["linked_at"] is not None),
            "friends": friends, "referred_by": {"who": _who(con, mine["referrer_id"]), "linked": mine["linked_at"] is not None,
                                                "stages": json.loads(mine["stages"])} if mine else None,
            "waiting": [gift_view(con, g) for g in gifts if g["opened"] is None],
            "opened": [gift_view(con, g) for g in gifts if g["opened"] is not None],
            "week_cap": WEEK_CAP, "week_left": max(0, WEEK_CAP - week_used(con, user_id)),
            "rewards": rewards(), "labels": labels()}


def waiting(con: sqlite3.Connection, user_id: int) -> int:
    return con.execute("SELECT COUNT(*) FROM referral_gifts WHERE user_id = ? AND opened IS NULL", (user_id,)).fetchone()[0]


def open_gifts(con: sqlite3.Connection, user_id: int, arg: str | None, state: dict, now: float) -> tuple[list[dict], dict]:
    """Abre os presentes da caixa (`arg`: o número de um, ou "todos") no bichinho ativo: as moedas, as comidas e as cápsulas
    entram no bolso dele, e o ovo vai para a chocadeira. Grava dentro da transação de quem chama. Devolve os abertos e a
    soma do que entrou."""
    from . import pet, petgear, petreunion
    if (arg or "todos") == "todos":
        rows = con.execute("SELECT * FROM referral_gifts WHERE user_id = ? AND opened IS NULL ORDER BY at", (user_id,)).fetchall()
    else:
        try:
            gid = int(arg)
        except ValueError:
            raise ValueError("Diga qual presente abrir, pelo número, ou todos.") from None
        rows = con.execute("SELECT * FROM referral_gifts WHERE user_id = ? AND id = ? AND opened IS NULL", (user_id, gid)).fetchall()
    if not rows:
        raise ValueError("Não tem presente de indicação esperando.")
    total: dict = {"coins": 0, "items": {}, "capsules": 0, "egg_ids": []}
    for r in rows:
        data = json.loads(r["data"])
        coins = int(data.get("coins") or 0)
        state["coins"] = int(state.get("coins") or 0) + coins
        petgear.flow(con, user_id, "moedas", coins, SRC)
        total["coins"] += coins
        items = state.setdefault("items", {})
        for key, n in (data.get("items") or {}).items():
            items[key] = items.get(key, 0) + n
            total["items"][key] = total["items"].get(key, 0) + n
        if data.get("capsules"):
            state["capsules"] = state.get("capsules", 0) + data["capsules"]
            total["capsules"] += data["capsules"]
        if data.get("egg"):
            seed = zlib.crc32(f"indicacao:{user_id}:{r['id']}".encode())
            total["egg_ids"].append(pet.lay_egg(con, user_id, now, seed, SRC, EGG_LABEL, odds_=petreunion.egg_odds(data["egg"])))
        con.execute("UPDATE referral_gifts SET opened = ? WHERE id = ?", (now, r["id"]))
    return [gift_view(con, con.execute("SELECT * FROM referral_gifts WHERE id = ?", (r["id"],)).fetchone()) for r in rows], total


def total_text(total: dict) -> str:
    """A soma do que entrou, numa frase (o diário)."""
    parts = _things({"coins": total["coins"], "items": total["items"], "capsules": total["capsules"]})
    eggs = len(total["egg_ids"])
    if eggs:
        parts.append("um ovo na chocadeira" if eggs == 1 else f"{eggs} ovos na chocadeira")
    return ", ".join(parts[:-1]) + (" e " if len(parts) > 1 else "") + parts[-1] if parts else "nada"
