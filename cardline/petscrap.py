"""A regra do desmanche do baú (a sugestão #88 da caixa, 01/01/2027): o que a pessoa não quer guardar.

Uma regra por conta, com a mesma conta nos dois lugares: o que o seletor em massa marca (`marked`) e o que o desmanche
automático tira do que a defesa e o covil trazem (`arrival`). Assim a pessoa testa no lote antes de ligar o automático (o
dono: "precisa ser configurável e dinâmico", "eu achei perigoso").

A regra (`DEFAULT`) diz as raridades, até que nível, quantas das melhores de cada tipo ficam e os tipos. Nunca entram: o épico,
o lendário, a relíquia, a arma, o item refinado, o que está em uso e o de um equipamento salvo. O automático nasce
desligado e só mexe no que caiu depois de ligado (`since`): o que já estava no baú é escolha de quem joga.
"""

import json
import math
import sqlite3

from . import petgear

KEY = "scrap"  # o lugar da regra nas preferências da conta (`users.prefs`)
FROM = ("defesa", "covil")  # só o item de rotina: a compra, o presente e o prêmio de evento entram como sempre
LEVELS = {  # até que nível a peça entra na regra: o da que o ativo veste no lugar, o das que ele e os outros vestem, ou qualquer um
    "equipado": "até o nível da equipada nele",
    "rancho": "até o nível das equipadas nele e no rancho",
    "qualquer": "de qualquer nível",
}
KEEP_MAX = 9  # quantas das melhores de cada tipo dá para guardar (o cubo pede três iguais)
# o começo é cauteloso: só o que não serve para vestir nem para elevar, e a melhor de cada tipo fica
DEFAULT = {"rarities": ["comum", "incomum"], "level": "equipado", "keep": 1, "by_set": False, "kinds": list(petgear.KINDS), "auto": False}


def _picks(value, options, what: str) -> list[str]:
    """Uma lista de escolhas, na ordem do jogo. Vazia ou com algo de fora, diz o que vale."""
    chosen = set(value) if isinstance(value, list) else set()
    if not chosen or not chosen <= set(options):
        raise ValueError(f"Escolha {what}: {', '.join(options)}.")
    return [k for k in options if k in chosen]


def _level(value) -> str | int:
    if isinstance(value, str) and value.isdecimal() and len(value) <= 4:
        value = int(value)
    if value in LEVELS or (isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= petgear.LEVEL_MAX):
        return value
    raise ValueError(f"O nível é {', '.join(LEVELS)} ou um número de 1 a {petgear.LEVEL_MAX}.")


def merge(base: dict, changes: dict) -> dict:
    """A regra com as mudanças (o que não veio fica como está), já conferida."""
    new = {k: base[k] for k in DEFAULT} | {k: v for k, v in changes.items() if k in DEFAULT and v is not None}
    if isinstance(new["keep"], bool) or not isinstance(new["keep"], int) or not 0 <= new["keep"] <= KEEP_MAX:
        raise ValueError(f"Guarde de 0 a {KEEP_MAX} peças de cada tipo.")
    return {"rarities": _picks(new["rarities"], petgear.FUEL, "as raridades"), "level": _level(new["level"]), "keep": new["keep"],
            "by_set": bool(new["by_set"]), "kinds": _picks(new["kinds"], tuple(petgear.KINDS), "os tipos de peça"), "auto": bool(new["auto"])}


def _stored(con: sqlite3.Connection, user_id: int) -> tuple[dict, dict]:
    row = con.execute("SELECT prefs FROM users WHERE id = ?", (user_id,)).fetchone()
    prefs = json.loads(row["prefs"]) if row and row["prefs"] else {}
    return prefs, prefs.get(KEY) or {}


def rule(con: sqlite3.Connection, user_id: int) -> dict:
    """A regra da conta (a de começo, enquanto ela não mexeu)."""
    return DEFAULT | {k: v for k, v in _stored(con, user_id)[1].items() if k in DEFAULT}


def save(con: sqlite3.Connection, user_id: int, new: dict) -> None:
    """Grava a regra conferida (`merge`). Ligado ou mudado, o automático conta do zero: só mexe no que cair daqui para a frente."""
    prefs, old = _stored(con, user_id)
    if new == {k: old.get(k) for k in DEFAULT}:
        return
    since = con.execute("SELECT COALESCE(MAX(id), 0) FROM pet_gear").fetchone()[0]
    con.execute("UPDATE users SET prefs = ? WHERE id = ?", (json.dumps(prefs | {KEY: new | {"since": since}}), user_id))


def _rank(item) -> float:
    """O nível da peça e, no mesmo nível, a raridade: a de nível igual ao da equipada não eleva nada, mas a mais rara ainda serve."""
    return item["level"] + petgear.ORDER.index(item["rarity"]) / 10


def limits(con: sqlite3.Connection, user_id: int, level: str | int) -> dict[str, float]:
    """De cada tipo, o que a peça tem de não passar (`_rank`) para entrar na regra. Com o lugar do ativo vazio, nenhuma entra:
    qualquer uma serviria nele. Quem não veste nada no lugar, no rancho, não conta."""
    if level not in ("equipado", "rancho"):
        return dict.fromkeys(petgear.KINDS, math.inf if level == "qualquer" else level)
    worn = con.execute("SELECT g.kind, g.level, g.rarity, p.stash IS NULL AS lead FROM pet_gear g JOIN pets p ON p.id = g.pet_id"
                       " WHERE g.user_id = ? AND p.user_id = g.user_id AND p.retired_at IS NULL", (user_id,)).fetchall()
    out = {g["kind"]: _rank(g) for g in worn if g["lead"]}
    if level == "rancho":
        out = {k: min(n, *(_rank(g) for g in worn if g["kind"] == k)) for k, n in out.items()}
    return {k: out[k] + .05 if k in out else 0 for k in petgear.KINDS}  # o meio passo inclui a igual à equipada


def _spared(con: sqlite3.Connection, user_id: int) -> set[int]:
    """As peças dos equipamentos salvos, do ativo e de todos os outros da conta."""
    rows = con.execute("SELECT json_extract(state, '$.loadouts') AS saved FROM pets WHERE user_id = ? AND retired_at IS NULL", (user_id,))
    return {i for r in rows if r["saved"] for x in json.loads(r["saved"]) for i in x["items"]}


def _loose(con: sqlite3.Connection, user_id: int, kind: str | None = None) -> list[dict]:
    """As peças comuns, incomuns e raras fora de uso (de um tipo, com `kind`)."""
    rows = con.execute(f"SELECT * FROM pet_gear WHERE user_id = ? AND pet_id IS NULL AND rarity IN ({','.join('?' * len(petgear.FUEL))})",
                       (user_id, *petgear.FUEL)).fetchall()
    return [dict(i) for i in rows if i["kind"] in petgear.KINDS and kind in (None, i["kind"])]


def covers(a: dict, b: dict, by_set: bool = False) -> bool:
    """A peça `a` vale a `b`: as duas do mesmo tipo, e `a` igual ou melhor na raridade e no nível. Com `by_set`, só dentro do
    mesmo conjunto."""
    return (a["kind"] == b["kind"] and a["level"] >= b["level"] and petgear.FUEL.index(a["rarity"]) >= petgear.FUEL.index(b["rarity"])
            and (not by_set or petgear.set_of(a) == petgear.set_of(b)))


def marks(r: dict, loose: list[dict], limit: dict[str, float], spared: set[int]) -> list[dict]:
    """A conta da regra, a mesma para o lote e para o automático: das peças soltas, as que ela não guarda. Vai da melhor à pior (no
    empate, o refinado, o que tem elemento e o mais antigo primeiro), e uma peça só entra se já ficaram `keep` que valem ela."""
    kept: list[dict] = []
    out = []
    for i in sorted(loose, key=lambda i: (-petgear.FUEL.index(i["rarity"]), -i["level"], -petgear.refine_of(i), i["element"] is None,
                                          i.get("id") or math.inf)):
        unwanted = (i["rarity"] in r["rarities"] and i["kind"] in r["kinds"] and _rank(i) < limit[i["kind"]]
                    and not petgear.refine_of(i) and i.get("id") not in spared)
        if unwanted and sum(covers(k, i, r["by_set"]) for k in kept) >= r["keep"]:
            out.append(i)
        else:
            kept.append(i)
    return out


def marked(con: sqlite3.Connection, user_id: int, r: dict | None = None) -> list[dict]:
    """O que a regra (a da conta, ou a de `r`) marca no baú de agora."""
    r = r or rule(con, user_id)
    return marks(r, _loose(con, user_id), limits(con, user_id, r["level"]), _spared(con, user_id))


def arrival(con: sqlite3.Connection, user_id: int, item: dict, source: str) -> tuple[bool, list[dict]]:
    """O desmanche automático na chegada de um item: se ele sai na hora e, quando fica, quais das que o automático já tinha
    deixado entrar saem por ele. Desligado, ou com o item de outra origem, nada muda."""
    if source.partition(":")[0] not in FROM or item["rarity"] not in petgear.FUEL or item["kind"] not in petgear.KINDS:
        return False, []
    saved = _stored(con, user_id)[1]
    if not saved.get("auto"):
        return False, []
    r, new = DEFAULT | saved, dict(item) | {"id": None, "source": source}
    out = marks(r, [*_loose(con, user_id, item["kind"]), new], limits(con, user_id, r["level"]), _spared(con, user_id))
    if any(i is new for i in out):
        return True, []
    return False, [i for i in out if i["id"] > r["since"] and (i["source"] or "").partition(":")[0] in FROM]


def say(r: dict) -> str:
    """A regra em palavras: "comum e incomum, de nível menor que a equipada nele, guardando a melhor de cada tipo"."""
    def join(words: list[str]) -> str:
        return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " e " + words[-1]
    each = "de cada tipo em cada conjunto" if r["by_set"] else "de cada tipo"
    return ", ".join(filter(None, (
        join([petgear.RARITIES[k]["label"].lower() for k in r["rarities"]]),
        LEVELS.get(r["level"]) or f"abaixo do nível {r['level']}",
        "só " + join([petgear.KINDS[k]["label"].lower() for k in r["kinds"]]) if len(r["kinds"]) < len(petgear.KINDS) else "",
        f"guardando {'a melhor' if r['keep'] == 1 else 'as %d melhores' % r['keep']} {each}" if r["keep"] else "sem guardar nenhuma")))


def change(con: sqlite3.Connection, user_id: int, changes: dict, keep: bool) -> dict:
    """A prévia da regra com as mudanças (o que ela marca no baú de agora, e quanto isso rende) e, com `keep`, ela gravada."""
    new = merge(rule(con, user_id), changes)
    if keep:
        with con:
            save(con, user_id, new)
    found = marked(con, user_id, new)
    n = len(found)
    now = f"No baú de agora, ela marca {n} {'peça' if n == 1 else 'peças'}."
    if keep and new["auto"]:
        text = (f"Desmanche automático ligado. Do que a defesa e o covil trouxerem daqui para a frente, vira moedas e pó: {say(new)}. "
                "O que já está no baú fica.")
    else:
        text = f"{'Regra salva' if keep else 'A regra'}: {say(new)}. {now}"
    return {"rule": new, "saved": keep, "marked": [i["id"] for i in found], "coins": sum(petgear.scrap_value(i) for i in found),
            "po": sum(petgear.scrap_po(i) for i in found), "text": text}
