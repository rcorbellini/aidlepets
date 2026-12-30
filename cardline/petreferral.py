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
  - **A entrada:** quando a conta indicada nasce. Quem indicou leva o dele em até `REFERRER_DAY` indicações por dia; as outras
    ficam registradas e seguem valendo para o vínculo e as fases.
  - **O vínculo:** quando a conta indicada passa a ter o Google (a visitante que vincula, ou quem já entra pelo Google). Os dois
    ganham um ovo do raro para cima.
  - **As fases:** a primeira vez que um bichinho da conta indicada chega a jovem, adulto e veterano (`pet.STAGES`), uma vez por
    fase e por conta: o segundo bichinho que chega a jovem não paga de novo. Pular uma fase (a experiência que sobe de uma vez)
    paga as do caminho.
- **A regra do dono:** nenhum presente muda o poder de luta (o golpe, a vida, o poder). Só moedas, comidas de cuidado (o bolo,
  o açaí, o guaraná), cápsulas do rancho e ovos, as mesmas coisas que os eventos já dão.
- **Os cuidados contra o abuso:** ninguém se indica (o código da própria conta não vale, e quem já entrou não cria conta nova
  no mesmo navegador); a conta é indicada uma vez só, na criação; o presente de entrada de quem indicou tem o teto do dia; o
  vínculo pede um Google que nunca entrou no aidlepets (`auth.bind_guest`); e as fases pedem o bichinho crescer de verdade
  (o jovem no nível 25, uns dois dias de jogo). Nada guarda IP nem identifica o aparelho (a política de privacidade).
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
EGG_LABEL = "da indicação"
TZ = timezone(timedelta(hours=-3))  # o dia do teto é o de Brasília, como os outros limites do dia
REFERRER_DAY = 5  # quantas indicações por dia pagam a entrada a quem indicou
STEPS = ("entrada", "vinculo", "jovem", "adulto", "veterano")
STAGE_STEPS = ("jovem", "adulto", "veterano")  # as fases que pagam, na ordem de pet.STAGES
SIDES = ("indicado", "indicou")
STEP_LABELS = {"entrada": "Começou pelo link", "vinculo": "Vinculou a conta", "jovem": "Chegou a jovem",
               "adulto": "Chegou a adulto", "veterano": "Chegou a veterano"}
# O que cada passo dá a cada lado. As moedas, contra os 7 a 32 mil por dia de uma conta ativa (docs/bichinho-mecanicas.md):
# a entrada é meio dia de renda de quem começa, o vínculo um dia, e as fases crescem com o tempo que levam (o veterano, no
# nível 200, vem depois de umas duas semanas). Os ovos: a tabela do ovo da Reunião (`petreunion.egg_odds`, do raro para
# cima), e o veterano a da Rainha (do épico para cima). As cápsulas giram a máquina do rancho (só enfeite).
GIFTS: dict[str, dict[str, dict]] = {
    "entrada": {"indicado": {"coins": 5_000, "items": {"bolo": 2, "acai": 2, "guarana": 5}, "capsules": 2},
                "indicou": {"coins": 3_000, "items": {"bolo": 1, "acai": 1}, "capsules": 1}},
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


def _day(ts: float) -> tuple[float, float]:
    d = datetime.fromtimestamp(ts, TZ).replace(hour=0, minute=0, second=0, microsecond=0)
    return d.timestamp(), (d + timedelta(days=1)).timestamp()


def _gift(con: sqlite3.Connection, user_id: int | None, step: str, side: str, other_id: int | None, now: float) -> None:
    """Põe o presente na caixa da conta e avisa. O conteúdo fica gravado como era na hora."""
    if user_id is None:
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
    """A conta que acaba de nascer pelo link: grava quem indicou e dá o presente de entrada. Grava dentro da transação de quem
    chama. Devolve se valeu (o código existe, não é da própria conta e a conta ainda não foi indicada)."""
    now = _now(now)
    referrer = owner_of(con, code)
    if referrer is None or referrer == referred_id:
        return False
    if con.execute("SELECT 1 FROM referrals WHERE referred_id = ?", (referred_id,)).fetchone():
        return False
    start, end = _day(now)
    paid_today = con.execute("SELECT COUNT(*) FROM referrals WHERE referrer_id = ? AND paid_start = 1 AND at >= ? AND at < ?",
                             (referrer, start, end)).fetchone()[0]
    pays = paid_today < REFERRER_DAY
    con.execute("INSERT INTO referrals(referred_id, referrer_id, at, via, paid_start) VALUES (?, ?, ?, ?, ?)",
                (referred_id, referrer, now, via, int(pays)))
    _gift(con, referred_id, "entrada", "indicado", referrer, now)
    if pays:
        _gift(con, referrer, "entrada", "indicou", referred_id, now)
    return True


def linked(con: sqlite3.Connection, user_id: int, now: float | None = None) -> bool:
    """A conta indicada passou a ter o Google: os dois ganham o presente do vínculo, uma vez. Dentro da transação de quem chama."""
    now = _now(now)
    row = con.execute("SELECT referrer_id FROM referrals WHERE referred_id = ? AND linked_at IS NULL", (user_id,)).fetchone()
    if row is None:
        return False
    con.execute("UPDATE referrals SET linked_at = ? WHERE referred_id = ?", (now, user_id))
    _gift(con, user_id, "vinculo", "indicado", row["referrer_id"], now)
    _gift(con, row["referrer_id"], "vinculo", "indicou", user_id, now)
    return True


def grew(con: sqlite3.Connection, user_id: int, stage: str, now: float | None = None) -> list[str]:
    """Um bichinho da conta chegou a `stage`: as fases até ela que a conta indicada ainda não tinha pagam aos dois, uma vez
    por conta. Dentro da transação de quem chama (`pet._grow`). Devolve as fases que pagaram."""
    if stage not in STAGE_STEPS:
        return []
    row = con.execute("SELECT referrer_id, stages FROM referrals WHERE referred_id = ?", (user_id,)).fetchone()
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
                        "stages": json.loads(r["stages"])})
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
            "daily_cap": REFERRER_DAY, "rewards": rewards(), "labels": labels()}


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
