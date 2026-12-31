"""A Semana do Natal (24/12/2026, o pedido do dono): "criar essa semana o evento natalino, que traz alteração visual, nos baús
que eles abrem vão ficar com visual de presente e todo mapa vai ficar com clima de neve [...] fica registrado nos eventos
todos os dias dessa semana do natal, ele se repete todo ano". E o presente: "uma aura do ateliê versão natalina [...] e
deixar um botão de resgatar gratuito no evento da aba evento".

Fora os presentes e o Ladrão de Presentes, é só enfeite. Nenhum número do jogo muda: os baús pagam o mesmo, e o tempo de cada lugar (`pet.weather`) continua sorteado
como sempre, com o peso dele no humor. A neve, os presentes e a aura são desenho da página (`web/petnatal.js`).

- **Quando:** a semana do dia 25 de dezembro, da segunda ao domingo, no horário de Brasília. Quando o 25 cai na segunda, ela
  abre no domingo, para a véspera ficar dentro.
- **O presente:** a aura `GIFT`, de graça, uma por conta, pela ação `estilo` com `resgatar:CHAVE` (`petlook.act`). Ela fica com a
  conta depois do evento, como todo visual, e volta a ser oferecida no Natal seguinte a quem não a tem.
- **A arma do primeiro Natal** (24/12/2026, o dono: "como presente do primeiro evento de natal do jogo vamos dá uma arma a escolha
  do jogador"): só em `ARM_YEAR`, do dia 25 ao fim da semana, uma por conta. A pessoa escolhe o modelo; o tempo, o entalhe, a
  qualidade e o conjunto saem no sorteio de toda arma (`petarms.roll_model`), e a página diz isso sem mostrar o clima antes. O
  registro é uma linha em `pet_mats` (como o tamanho do baú), que fica mesmo que a arma se gaste.
- **O Ladrão de Presentes** (25/12/2026, a sugestão #85 da caixa; o dono: "deixa ele uns segundos invulnerável pra conseguir ver ele, dá um
  destaque visual e as recompensas ser as coisas limitadas tipo açaí, remédio e comida rara [...] pode ser generoso"): uma vez a
  cada `THIEF_EVERY` rodadas da defesa, numa delas sorteada por lugar, ele aparece entre as ondas (`thief`): a leva espera ele sair de cena, senão quem está no muro cairia antes de pegá-lo. A rodada é de
  todos (`petlive`), então todo mundo do lugar vê o mesmo. Ele passa `THIEF_SAFE` segundos intocável e depois cai em
  `THIEF_HITS` acertos, de qualquer força: num nível alto um golpe só o derrubaria antes de alguém ver, e quem está no muro
  também o pega. Ele não morde, não conta na leva e não tira a rodada de ninguém. Quem estava na sala ganha o saco (`thief_gift`). O
  teto é o próprio ritmo: um por janela em cada lugar.
"""

from __future__ import annotations

import random
import secrets
import sqlite3
import zlib
from collections import Counter
from datetime import datetime, timedelta, timezone

from . import petarms, petlook

LABEL = "Semana do Natal"
KIND = "natal"
TZ = timezone(timedelta(hours=-3))  # o horário de Brasília, como nos outros eventos
DAY = 86400.0
GIFT = "flocos_natal"
ARM_YEAR = 2026  # o primeiro Natal do jogo: a arma à escolha é só dele
ARM_KEY = f"natal_arma_{ARM_YEAR}"
THIEF = "Ladrão de Presentes"
THIEF_EVERY = 18  # a janela, em rodadas da defesa (18 de 100 s: meia hora): um Ladrão de Presentes em cada uma, por lugar
THIEF_AT = 1.0  # em que segundo da rodada ele entra: antes da leva, que espera ele sair de cena
THIEF_SAFE = 6.0  # quanto ele fica intocável, para dar tempo de ver
THIEF_HITS = 5  # os acertos que o derrubam, de qualquer força
THIEF_GAP = .4  # o intervalo entre dois acertos que valem: a sala cheia não o derruba num instante
THIEF_RARE = 3  # as comidas raras do saco (o dono: "pode fazer ele dar mais comida rara")
THIEF_STAY = 14.0  # solto por tanto tempo, ele foge com o saco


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


def thief(place: str, t0: float) -> dict | None:
    """O Ladrão de Presentes da rodada da defesa que abre em `t0` no lugar: o segundo e o lado em que ele entra, ou None. Uma rodada sorteada
    em cada janela de `THIEF_EVERY`; fora da Semana do Natal, nenhuma."""
    from . import petdefense
    if at(t0) is None:
        return None
    n = int(t0 // petdefense.LEVEL_TIME)
    rng = random.Random(zlib.crc32(f"thief:{place}:{n // THIEF_EVERY}".encode()))
    if n % THIEF_EVERY != rng.randrange(THIEF_EVERY):
        return None
    return {"t": THIEF_AT, "lane": rng.randrange(16)}


def thief_gift(user_id: int, place: str, ts: float) -> dict[str, int]:
    """O saco que o Ladrão de Presentes larga, para cada conta da sala: `THIEF_RARE` comidas raras (o elemento de cada uma é
    sorteado, e pode repetir) e, meio a meio, um açaí ou um remédio: o que a feira vende contado por dia."""
    from . import pet
    rng = random.Random(zlib.crc32(f"saco:{user_id}:{place}:{round(ts)}".encode()))
    got = Counter(rng.choice(sorted(pet.RARE_OF.values())) for _ in range(THIEF_RARE))
    got[rng.choice(("acai", "remedio"))] += 1
    return dict(got)


def _thief_key(ts: float) -> str:
    return f"natal_ladrao_{datetime.fromtimestamp(ts, TZ).year}"


def thief_caught(con: sqlite3.Connection, user_id: int, ts: float) -> int:
    """Quantas vezes a conta pegou o Ladrão de Presentes neste Natal. O contador nasceu no meio do dia 25/12/2026: sem ele, vale
    o que o diário conta desde o começo da semana."""
    row = con.execute("SELECT n FROM pet_mats WHERE user_id = ? AND key = ?", (user_id, _thief_key(ts))).fetchone()
    if row:
        return row["n"]
    w = at(ts)
    return con.execute("SELECT COUNT(*) FROM pet_events WHERE pet_id IN (SELECT id FROM pets WHERE user_id = ?) AND kind = 'gear' AND at >= ?"
                       " AND text LIKE 'O % foi pego! O saco dele %'", (user_id, petlook._iso(w[0]))).fetchone()[0] if w else 0


def thief_catch(con: sqlite3.Connection, user_id: int, ts: float) -> None:
    """Mais um pego. Chame antes de escrever a linha do diário."""
    con.execute("INSERT INTO pet_mats(user_id, key, n) VALUES (?, ?, ?) ON CONFLICT(user_id, key) DO UPDATE SET n = n + 1",
                (user_id, _thief_key(ts), thief_caught(con, user_id, ts) + 1))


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
             "fields": petarms.FIELDS[k]} for k, a in petarms.ARMS.items() if k in petarms.OF_BOSS.values()]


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
    if key not in petarms.OF_BOSS.values():
        raise ValueError("Escolha uma das doze armas.")
    if now < start:
        raise ValueError("O presente só abre no Natal, dia 25, à meia-noite.")
    if now >= end:
        raise ValueError("O presente do primeiro Natal já foi embora.")
    if not con.execute("INSERT OR IGNORE INTO pet_mats(user_id, key, n) VALUES (?, ?, 1)", (user_id, ARM_KEY)).rowcount:
        raise ValueError("Você já abriu o seu presente de Natal.")
    item = petarms.roll_model(key, secrets.randbelow(2 ** 31))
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
            "arm": arm_view(con, user_id, now),
            "thief": {"label": THIEF, "every_min": round(THIEF_EVERY * 100 / 60), "safe": THIEF_SAFE, "hits": THIEF_HITS,
                      "caught": thief_caught(con, user_id, now) if user_id is not None else 0}}
