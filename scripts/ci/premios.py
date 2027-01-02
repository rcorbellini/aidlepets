"""A fotografia dos prêmios: o que cada prêmio do bichinho paga, em pontos fixos, pela função do próprio jogo.

O buraco que o PR #10 mostrou (20/12/2026, o dono: "tenho certeza que esse PR altera a economia, e nenhum check da esteira tá
me avisando"): a fotografia das constantes só via a constante nova, e a régua da economia chama o covil sozinha, com todo o
dano, onde o prêmio não mudou. A mudança estava na fórmula: quem chama e bate pouco passou a levar metade. Esta fotografia
roda as funções que pagam (num banco de teste, com a sorte fixa) e guarda o resultado, então mudar a fórmula de um prêmio
muda a fotografia, e o PR pede a aprovação do dono (`tests/numeros/premios.json`).

Os pontos:

- o covil, para quem chama: o grau novo (a parte dele) e o melhor grau já vencido (o prêmio grande inteiro), em quatro
  graus, com 0%, 40% e 100% do dano (`petlair.settle`);
  o que entra na arca (as moedas, a experiência, o pó, os fragmentos, a pedra, o item, a relíquia, o ovo) e na bolsa;
- o covil, a tabela do grau (`petlair.prize`, com a parte do grau novo) e o pó de quem ajuda (`petlair.help_po`);
- a Rainha da Reunião, para cada parte do dano (`petreunion._queen_pay`, com a conta no recorde de três níveis de defesa);
- a Noite da Arena (`petnoite.prize`), o Torneio dos Trios (`pettrios.prize`, pela parte dos pontos e por lugar do pódio) e a liga (`petleague.prize`);
- o que a defesa daria nas horas da Noite (que soma `petnoite.DEFENSE_K` disso) e da Hora dos Chefes (que tem o piso de
  `petnoite.FLOOR` vezes), com `petnoite.defense_coins`, para uma conta com a semana de `DEFENSE_WEEK` no fluxo: a Noite conta o
  desmanche dos itens da defesa, a Hora só a moeda dos níveis;
- o chefão de evento, para quem bateu, pelo recorde da conta no lugar e pela parte do dano (`petdefense.event_prize`);
- a indicação: o presente de cada passo (a entrada, o vínculo e as fases), para quem entrou pelo link e para quem indicou,
  (`petreferral.GIFTS`; a entrada de quem indicou é vazia) e o teto da semana de quem indicou (`WEEK_CAP`).
"""

from __future__ import annotations

import json
import shutil
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

NOW = 1_796_612_400.0  # segunda, 07/12/2026, 00h no fuso do jogo
LAIR_TIERS = (1, 10, 60, 141)
SHARES = (0.0, 0.4, 1.0)
DEFENSE_BESTS = (300, 1000, 2000)
# as moedas de uma semana no fluxo, por origem: 84 mil dão mil em duas horas. O desmanche do covil não é da defesa
DEFENSE_WEEK = {"defesa": 84_000, "desmanche:chefao": 420_000, "desmanche:muro": 84_000, "desmanche:covil": 168_000}
FOLDERS: list[Path] = []  # os bancos de teste, apagados no fim


def _account(tag: str, best_defense: int = 0):
    """Uma conta nova num banco de teste, com o bichinho no nível 200 e o recorde da defesa dado."""
    from cardline import auth, db, pet
    from cardline.config import Settings

    tmp = Path(tempfile.mkdtemp(prefix=f"premios-{tag}-"))
    FOLDERS.append(tmp)
    settings = Settings(root=tmp, admin_email="dono@regua.local")
    con = db.connect(settings.db_path)
    user = auth.upsert_user(con, "conta@regua.local", "Conta Regua")
    pid = pet.hatch(con, user.id, None, "Regua", now=NOW)
    st = json.loads(con.execute("SELECT state FROM pets WHERE id = ?", (pid,)).fetchone()[0])
    with con:
        con.execute("UPDATE pets SET state = ? WHERE id = ?", (json.dumps(st | {"xp": pet.xp_for(200)}), pid))
    if best_defense:
        from cardline import petdefense
        d = petdefense.load(con, user.id, "praca", NOW)
        d.update(level=best_defense, best=best_defense, since=NOW)
        with con:
            petdefense.store(con, d, NOW)
    return con, user, pid


def _row_state(con, pid: int):
    row = con.execute("SELECT * FROM pets WHERE id = ?", (pid,)).fetchone()
    return row, json.loads(row["state"])


def lair_caller() -> dict:
    """O covil para quem chama, pela parte do dano: o grau novo e o melhor grau já vencido."""
    from ci_norm import norm

    from cardline import petlair

    out = {}
    for tier, share, kind in ((t, s, k) for t in LAIR_TIERS for s in SHARES for k in ("grau novo", "o melhor grau")):
        con, user, pid = _account(f"covil-{tier}-{share}-{kind[0]}")
        if kind == "o melhor grau":  # o grau já vencido antes, a primeira vitória da semana nele: o prêmio grande inteiro
            key = petlair.bosses()["praca"]["key"]
            r = petlair._row(con, user.id, key)
            r["best"] = tier
            with con:
                petlair._save(con, user.id, key, r)
        with con:
            row, st = _row_state(con, pid)
            coins0 = st["coins"]
            petlair.settle(con, row, st, "praca", tier, share, NOW)
            con.execute("UPDATE pets SET state = ? WHERE id = ?", (json.dumps(st), pid))
        chest = json.loads(con.execute("SELECT data FROM pet_chests WHERE user_id = ? AND kind = 'covil' ORDER BY id DESC",
                                       (user.id,)).fetchone()[0])
        out[f"covil · quem chama · {kind} {tier} · {round(share * 100)}% do dano"] = norm({
            "moedas": chest.get("coins", 0), "experiência": chest.get("xp", 0), "bolsa: moedas": st["coins"] - coins0,
            **{f"material {k}": v for k, v in sorted(chest.get("mats", {}).items())},
            "itens": len(chest.get("gear", [])), "relíquias": len(chest.get("relics", [])), "ovo": bool(chest.get("egg")),
            "parte do grau novo": chest.get("part", 1)})
        con.close()
    return out


def lair_tables() -> dict:
    from ci_norm import norm

    from cardline import petlair

    out = {}
    for tier in LAIR_TIERS:
        out[f"covil · tabela do grau {tier}"] = norm(petlair.prize(tier))
        out[f"covil · tabela do grau {tier} · grau novo"] = norm(petlair.prize(tier, petlair.NEW_PART, True))
        for share in SHARES:
            out[f"covil · quem ajuda · grau {tier} · {round(share * 100)}% do dano · pó"] = petlair.help_po(tier, share)
    return out


def reunion_queen() -> dict:
    """A Rainha da Reunião, para cada parte do dano, com a conta em três recordes de defesa."""
    from ci_norm import norm

    from cardline import petreunion

    out = {}
    for best in DEFENSE_BESTS:
        for share in SHARES:
            con, _user, pid = _account(f"rainha-{best}-{share}", best)
            with con:
                row, st = _row_state(con, pid)
                got, _names = petreunion._queen_pay(con, row, st, share)
            out[f"Reunião · Rainha · recorde {best} · {round(share * 100)}% do dano"] = norm(got)
            con.close()
    return out


def stopped_defense() -> dict:
    """O que a defesa daria à conta nas horas da Noite e da Hora dos Chefes."""
    from cardline import petnoite

    con, user, _pid = _account("parada")
    day = datetime.fromtimestamp(NOW, timezone(timedelta(hours=petnoite.TZ))).date() - timedelta(days=2)
    with con:
        for src, n in DEFENSE_WEEK.items():
            con.execute("INSERT INTO pet_flow(day, user_id, res, src, gain, spend) VALUES (?, ?, 'moedas', ?, ?, 0)",
                        (day.isoformat(), user.id, src, n))
    out = {f"{label} · a defesa de {hours} h da conta": round(petnoite.defense_coins(
               con, user.id, {"start": NOW, "end": NOW + hours * 3600.0}, **kw))
           for label, hours, kw in (("Noite", 2, {}), ("Hora dos Chefes", 3, {"scrap": False}))}
    con.close()
    return out


def night_and_league() -> dict:
    from ci_norm import norm

    from cardline import petleague, petnoite, pettrios

    out = {}
    for grade in (1, 60, 141):
        for share in SHARES:
            for defense in (0.0, 5_000.0):
                out[f"Noite · grau {grade} · {round(share * 100)}% · defesa {int(defense)}"] = norm(petnoite.prize(share, grade, defense))
            out[f"Torneio dos Trios · grau {grade} · {round(share * 100)}%"] = norm(pettrios.prize(share, grade))
        for place in range(1, len(pettrios.PODIUM) + 1):
            out[f"Torneio dos Trios · grau {grade} · {place}º lugar"] = norm(pettrios.prize(1.0, grade, place))
        out[f"Hora dos Chefes · grau {grade} · 0% · 5000 dos níveis da defesa"] = norm(petnoite.prize(0.0, grade, floor=5_000.0))
    for n in (0, 3, petleague.CAP):
        for arena in (0, 5):
            out[f"liga · {n} pontos · {arena} da Arena"] = norm(petleague.prize(n, arena))
    return out


def event_boss() -> dict:
    """O chefão de evento, para quem bateu: as moedas e a experiência, pelo recorde da conta no lugar, pelo tempo em que ele
    segurou o lugar (40 minutos, a mediana medida em 21/12/2026) e pela parte do dano numa sala de quatro contas."""
    from ci_norm import norm

    from cardline import petdefense

    return {f"chefão de evento · recorde {worth} · {round(share * 100)}% do dano": norm(petdefense.event_prize(worth, share, 2400, 4))
            for worth in (0, 50, 100, 300, 1000) for share in (0.0, 0.12, 0.4, 1.0)}


def referral() -> dict:
    """A indicação: o que cada passo dá a cada lado e quantas contas por semana pagam quem indicou."""
    from ci_norm import norm

    from cardline import petreferral

    out = {f"indicação · {step} · {side}": norm(petreferral.GIFTS[step][side]) for step in petreferral.STEPS for side in petreferral.SIDES}
    out["indicação · contas por semana que pagam quem indicou"] = petreferral.WEEK_CAP
    return out


def prizes() -> dict:
    try:
        return {**lair_caller(), **lair_tables(), **reunion_queen(), **night_and_league(), **stopped_defense(), **event_boss(),
                **referral()}
    finally:
        while FOLDERS:
            shutil.rmtree(FOLDERS.pop(), ignore_errors=True)
