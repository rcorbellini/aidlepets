"""A Semana do Natal (24/12/2026, o pedido do dono): "criar essa semana o evento natalino, que traz alteração visual, nos baús
que eles abrem vão ficar com visual de presente e todo mapa vai ficar com clima de neve [...] fica registrado nos eventos
todos os dias dessa semana do natal, ele se repete todo ano". E o presente: "uma aura do ateliê versão natalina [...] e
deixar um botão de resgatar gratuito no evento da aba evento".

Fora os presentes, é só enfeite. Nenhum número do jogo muda: os baús pagam o mesmo, e o tempo de cada lugar (`pet.weather`) continua sorteado
como sempre, com o peso dele no humor. A neve, os presentes e a aura são desenho da página (`web/petnatal.js`).

- **Quando:** a semana do dia 25 de dezembro, da segunda ao domingo, no horário de Brasília. Quando o 25 cai na segunda, ela
  abre no domingo, para a véspera ficar dentro.
- **O presente:** a aura `GIFT`, de graça, uma por conta, pela ação `estilo` com `resgatar:CHAVE` (`petlook.act`). Ela fica com a
  conta depois do evento, como todo visual, e volta a ser oferecida no Natal seguinte a quem não a tem.
- **A arma do primeiro Natal** (24/12/2026, o dono: "como presente do primeiro evento de natal do jogo vamos dá uma arma a escolha
  do jogador"): só em `ARM_YEAR`, do dia 25 ao fim da semana, uma por conta. A pessoa escolhe o modelo; o tempo, o entalhe, a
  qualidade e o conjunto saem no sorteio de toda arma (`petarms.roll`), e a página diz isso sem mostrar o clima antes. O
  registro é uma linha em `pet_mats` (como o tamanho do baú), que fica mesmo que a arma se gaste.
"""

from __future__ import annotations

import secrets
import sqlite3
from datetime import datetime, timedelta, timezone

from . import petarms, petlook

LABEL = "Semana do Natal"
KIND = "natal"
TZ = timezone(timedelta(hours=-3))  # o horário de Brasília, como nos outros eventos
DAY = 86400.0
GIFT = "flocos_natal"
ARM_YEAR = 2026  # o primeiro Natal do jogo: a arma à escolha é só dele
ARM_KEY = f"natal_arma_{ARM_YEAR}"


def week(year: int) -> tuple[float, float]:
    """O começo e o fim da semana do Natal de um ano."""
    christmas = datetime(year, 12, 25, tzinfo=TZ)
    monday = christmas - timedelta(days=christmas.weekday())
    start = min(monday, christmas - timedelta(days=1))
    return start.timestamp(), (monday + timedelta(days=7)).timestamp()


def at(ts: float) -> tuple[float, float] | None:
    """A semana que está acontecendo em `ts`, ou None. Ela pode terminar em 1º de janeiro, então o ano de antes também conta."""
    year = datetime.fromtimestamp(ts, TZ).year
    return next((w for w in (week(year - 1), week(year)) if w[0] <= ts < w[1]), None)


def days(t0: float, t1: float) -> list[tuple[float, float]]:
    """Cada dia da semana do Natal que começa em [t0, t1): a agenda registra um por dia."""
    out = []
    for year in range(datetime.fromtimestamp(t0, TZ).year - 1, datetime.fromtimestamp(t1, TZ).year + 1):
        start, end = week(year)
        while start < end:
            if t0 <= start < t1:
                out.append((start, start + DAY))
            start += DAY
    return out


def arm_window() -> tuple[float, float]:
    """De quando a quando o presente da arma abre: do dia 25 ao fim da Semana do Natal de `ARM_YEAR`."""
    return datetime(ARM_YEAR, 12, 25, tzinfo=TZ).timestamp(), week(ARM_YEAR)[1]


def arm_taken(con: sqlite3.Connection, user_id: int) -> bool:
    return con.execute("SELECT 1 FROM pet_mats WHERE user_id = ? AND key = ?", (user_id, ARM_KEY)).fetchone() is not None


def arm_options() -> list[dict]:
    """As doze armas para escolher, sem o clima: a força é a de base (+0, qualidade 50, tempo neutro)."""
    from . import petdefense
    boss = {b["key"]: b["label"] for b in petdefense.BOSSES.values()}
    return [{"key": k, "label": a["label"], "skill": a["skill"], "text": a["text"], "lore": a["lore"], "boss": a["boss"],
             "boss_label": boss[a["boss"]], "build": a["build"], "cd": a["cd"], "value_text": petarms.value_text(k, a["v"]),
             "fields": petarms.FIELDS[k]} for k, a in petarms.ARMS.items()]


def arm_view(con: sqlite3.Connection, user_id: int | None, now: float) -> dict | None:
    """O presente da arma para a página e os programas: a contagem até abrir, as opções e se a conta já pegou. None fora dele."""
    start, end = arm_window()
    if not week(ARM_YEAR)[0] <= now < end:
        return None
    taken = user_id is not None and arm_taken(con, user_id)
    return {"opens_at": petlook._iso(start), "ends_at": petlook._iso(end), "open": now >= start, "taken": taken,
            "options": [] if taken else arm_options()}


def take_arm(con: sqlite3.Connection, user_id: int, key: str | None, now: float, state: dict) -> tuple[int, dict]:
    """A pessoa abriu o presente e escolheu a arma `key`: ela entra no baú, mesmo cheio. Uma vez por conta. Chame numa transação."""
    from . import petgear
    start, end = arm_window()
    if key not in petarms.ARMS:
        raise ValueError("Escolha uma das doze armas.")
    if now < start:
        raise ValueError("O presente só abre no Natal, dia 25, à meia-noite.")
    if now >= end:
        raise ValueError("O presente do primeiro Natal já foi embora.")
    if not con.execute("INSERT OR IGNORE INTO pet_mats(user_id, key, n) VALUES (?, ?, 1)", (user_id, ARM_KEY)).rowcount:
        raise ValueError("Você já abriu o seu presente de Natal.")
    item = petarms.roll(petarms.ARMS[key]["boss"], secrets.randbelow(2 ** 31))
    lost: list = []
    return petgear.add(con, user_id, item, "natal:arma", now, state, force=True, lost=lost), {"lost": lost}


def view(con: sqlite3.Connection, user_id: int | None, now: float) -> dict | None:
    """O evento de agora para a página e os programas: até quando vai e o presente da conta. Fora da semana, None."""
    w = at(now)
    if w is None:
        return None
    return {"label": LABEL, "starts_at": petlook._iso(w[0]), "ends_at": petlook._iso(w[1]),
            "gift": {"key": GIFT, "label": petlook.LOOKS[GIFT]["label"],
                     "owned": user_id is not None and GIFT in petlook.owned(con, user_id)},
            "arm": arm_view(con, user_id, now)}
