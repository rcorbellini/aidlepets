"""A Semana do Natal (24/12/2026, o pedido do dono): "criar essa semana o evento natalino, que traz alteração visual, nos baús
que eles abrem vão ficar com visual de presente e todo mapa vai ficar com clima de neve [...] fica registrado nos eventos
todos os dias dessa semana do natal, ele se repete todo ano". E o presente: "uma aura do ateliê versão natalina [...] e
deixar um botão de resgatar gratuito no evento da aba evento".

É só enfeite. Nenhum número do jogo muda: os baús pagam o mesmo, e o tempo de cada lugar (`pet.weather`) continua sorteado
como sempre, com o peso dele no humor. A neve, os presentes e a aura são desenho da página (`web/petnatal.js`).

- **Quando:** a semana do dia 25 de dezembro, da segunda ao domingo, no horário de Brasília. Quando o 25 cai na segunda, ela
  abre no domingo, para a véspera ficar dentro.
- **O presente:** a aura `GIFT`, de graça, uma por conta, pela ação `estilo` com `resgatar:CHAVE` (`petlook.act`). Ela fica com a
  conta depois do evento, como todo visual, e volta a ser oferecida no Natal seguinte a quem não a tem.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta, timezone

from . import petlook

LABEL = "Semana do Natal"
KIND = "natal"
TZ = timezone(timedelta(hours=-3))  # o horário de Brasília, como nos outros eventos
DAY = 86400.0
GIFT = "flocos_natal"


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


def view(con: sqlite3.Connection, user_id: int | None, now: float) -> dict | None:
    """O evento de agora para a página e os programas: até quando vai e o presente da conta. Fora da semana, None."""
    w = at(now)
    if w is None:
        return None
    return {"label": LABEL, "starts_at": petlook._iso(w[0]), "ends_at": petlook._iso(w[1]),
            "gift": {"key": GIFT, "label": petlook.LOOKS[GIFT]["label"],
                     "owned": user_id is not None and GIFT in petlook.owned(con, user_id)}}
