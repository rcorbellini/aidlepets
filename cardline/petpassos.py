"""Os primeiros passos (30/12/2026, o pedido do dono): "coisas que queria no onboard do aidlepets, explicações macro das
mecânicas: lore, farm em defesa, farm de covil, expedição com bicho secundários, eventos pvp e eventos vs boss, feira /
rancho, itens e builds. Fazer uma forma de ter como recompensa pra cada etapa que fizer do onboard".

- **As etapas** (`STEPS`): sete, na ordem do dono, cada uma com as páginas do texto (o macro de cada sistema, sem os números
  que mudam toda semana: esses ficam no manual) e, quando dá para fazer no começo do jogo, uma prática (`needs`). O covil
  (o grau I pede a defesa no nível `petlair.FIRST`) e a expedição (pede um morador no rancho) só se leem.
- **Em qualquer ordem:** a etapa que ainda está fechada para quem começa não trava as outras.
- **Uma vez por conta**, para quem chega e para quem já jogava (o dono aprovou, 30/12/2026): os passos são da conta, não do
  bichinho, e não voltam quando ele vai embora. A marca de cada coisa mora em `pet_mats`, com o prefixo `PREFIX` (como a arma
  do Natal), sem tabela nova.
- **A prática conta do que a pessoa faz depois de hoje:** os mesmos ganchos dos objetivos (`petgoals.tick` chama `note`). A
  defesa é a exceção: lê o recorde de cada lugar (`pet_defense.best`), e quem já defendia fecha a etapa na hora.
- **O prêmio** (`PRIZES`) sai na ação `primeiros_passos` com a etapa: ela marca a leitura e, com a prática feita, paga. Juntas,
  as sete dão mais ou menos um dia de objetivos (1.750 moedas com os três de hoje fechados), e nenhuma mexe no dano ou na vida:
  moedas, duas cápsulas da máquina do rancho, um bolo de festa, o pó de uma meta da semana e um rastro do ateliê (só aparência).
"""

from __future__ import annotations

import sqlite3

PREFIX = "passos:"
TRAIL = "folhas"  # o rastro da etapa da lore (o ateliê vende a 140 moedas)
TRAIL_COINS = 140  # quem já tem o rastro leva o preço dele em moedas
DEFENSE_LEVELS = 5  # os níveis da defesa que a prática da defesa pede, num lugar
# o que cada etapa paga: as moedas, as cápsulas da máquina do rancho, a comida (a chave e quantas), o pó e o visual
PRIZES = {
    "lore": {"look": TRAIL},
    "defesa": {"coins": 500},
    "covil": {"items": {"bolo": 1}},
    "expedicao": {"capsules": 1},
    "eventos": {"coins": 500, "capsules": 1},
    "feira": {"coins": 500},
    "itens": {"po": 30},
}
# a ação do jogo (a chave de `petgoals.tick`) e a prática que ela conta
TICKS = {"luta": "desafio", "chefao": "chefao", "quitanda": "compra", "boticario": "compra", "ferreiro": "compra",
         "girar": "girar", "elevar": "elevar", "expedicao": "expedicao"}
NEEDS = {  # a prática: o texto de cada uma
    "defesa": f"Passar {DEFENSE_LEVELS} níveis da defesa num lugar",
    "desafio": "Desafiar um bichinho",
    "chefao": "Lutar contra um chefão",
    "compra": "Comprar numa barraca da feira",
    "girar": "Girar a máquina do rancho",
    "elevar": "Elevar o nível de um item",
}


def _steps() -> list[dict]:
    from . import petdefense, petlair
    rounds, first = round(petdefense.LEVEL_TIME), f"{petlair.FIRST:,}".replace(",", ".")
    return [
        {"key": "lore", "label": "A Rainha e o Primeiro Ovo", "summary": "De onde vêm os bichinhos e os chefões.", "needs": (),
         "pages": [
             ("A mãe", "No fundo do vale dorme a Rainha das Doze. Dos ovos dela nasceram doze filhos, os chefões: o Dragão de "
                       "Brasa, o Kraken, o Ent Ancião, a Gosmatriz e os outros. Cada um tomou um lugar do vale e levou um pedaço "
                       "dela. Sem os pedaços, ela dormiu."),
             ("O ovo que caiu", "Antes dos doze, ela pôs um ovo que não virou chefão. Ele caiu longe dela, e o herói de bronze, "
                                "a estátua da Praça, o trouxe para o vale. Dele nasceram os bichinhos. A cidade guardou a casca em "
                                "pedaços, um no relicário de cada lugar com defesa, para a mãe nunca juntar todos."),
             ("As levas", "A Rainha dorme, mas sonha com o ovo, e os filhos ouvem. Por isso vêm as levas de monstrinhos atrás da "
                          "casca, e de dez em dez níveis sobe um chefão. Não é ódio: é a mãe querendo o ovo de volta. Proteger o "
                          "Ovo é a defesa."),
             ("Acordar a mãe", "As relíquias que caem dos chefões são os pedaços dela. Quem junta as doze e as oferece na Reunião "
                               "dos Filhos, na terça, acorda a Rainha. Ela testa o time cabeça por cabeça e, quando cai, deixa um "
                               "ovo lendário."),
         ]},
        {"key": "defesa", "label": "O farm na defesa", "summary": "O que ele ganha sozinho enquanto você está fora.",
         "needs": ("defesa",),
         "pages": [
             ("A defesa anda sozinha", f"Todo lugar com monstrinhos tem a sua defesa: uma leva a cada {rounds} segundos, por até "
                                       "12 horas sem ninguém olhar. Cada nível passado rende experiência, moedas e comida, e de "
                                       "10 em 10 níveis vem o chefão da defesa, que dá item. Deixe ele num lugar com defesa "
                                       "quando sair."),
             ("Defender junto", "Todo bichinho acordado no lugar luta na mesma rodada, de todas as contas. A sala luta no nível "
                                "mais alto entre as contas dela, então um amigo forte leva você além do seu muro. No começo, o "
                                "lugar onde outros bichinhos fortes defendem rende muito mais."),
         ]},
        {"key": "covil", "label": "O farm no covil", "summary": "Os chefões em graus, com o prêmio que não cai em outro lugar.",
         "needs": (),
         "pages": [
             ("Chamar o chefão", "No covil, você chama o chefão do lugar onde ele está, num grau: I, II, III, sem fim. O chamado "
                                 "custa comida (a comum do lugar e a rara do elemento dele), e quem está no lugar bate junto. "
                                 "Vencer abre o grau seguinte."),
             ("Subir paga mais que repetir", "O grau novo paga o prêmio grande: o item do grau, o pó de forja e a chance de "
                                             "pedra, relíquia e ovo. Repetir paga a metade. O grau I pede uma defesa forte "
                                             f"(o nível {first}), então o covil é a meta do meio do jogo."),
         ]},
        {"key": "expedicao", "label": "As expedições", "summary": "Os outros bichinhos da conta trabalhando junto.", "needs": (),
         "pages": [
             ("Os moradores", "Os bichinhos da reserva podem morar no rancho. Cada um rende pelo ofício do elemento e pode viajar "
                              "enquanto o ativo defende: um por destino, até três juntos."),
             ("Os destinos", "A Trilha da mata é perto e traz comida rara. As Ruínas antigas trazem pó de forja. A Ilha distante "
                             "leva a noite toda e tem a chance de um cristal de memória e, com sorte, de um ovo selvagem. O "
                             "guardião de cada destino mede a força do morador."),
         ]},
        {"key": "eventos", "label": "Os eventos", "summary": "Contra outros bichinhos e contra os chefões.",
         "needs": ("desafio", "chefao"),
         "pages": [
             ("Contra outros bichinhos", "Toque num bichinho e desafie, um contra um: quem é desafiado nunca perde nada. Na "
                                         "Arena, ele luta sozinho e soma pontos na liga do dia. No sábado à noite tem a Noite "
                                         "da Arena, e na quinta, o Torneio dos Trios."),
             ("Contra os chefões", "De tempos em tempos um chefão aparece num lugar do mapa, e quem está lá bate junto: o prêmio "
                                   "sai pela participação. Na terça, três filhos se juntam na Reunião; no domingo à noite, na "
                                   "Hora dos Chefes, vêm todos de uma vez. A agenda fica em Lugares, na aba Eventos."),
         ]},
        {"key": "feira", "label": "A feira e o rancho", "summary": "Onde se compra e onde ele mora.", "needs": ("compra", "girar"),
         "pages": [
             ("A feira", "Quatro barracas: a quitanda (as comidas), o boticário (os remédios e o pique), o ferreiro (o "
                         "equipamento) e o ateliê (os baús e o visual). Para comprar, ele precisa estar na Feira. Com a Casinha "
                         "de cachorro, um lendário da máquina do rancho, o cachorrinho busca de longe. As barracas sobem de "
                         "nível e ficam com a conta, para os próximos bichinhos também."),
             ("O rancho", "A casa dele: lá ele descansa e sara mais depressa. A máquina de cápsulas sorteia os itens do rancho, que "
                          "dão descanso, comida, alegria e colheita em casa. Na chocadeira, você abre os ovos que ganhar."),
         ]},
        {"key": "itens", "label": "Os itens e as builds", "summary": "O triângulo das builds e o que cada peça faz.",
         "needs": ("elevar",),
         "pages": [
             ("As builds", "Três builds formam um triângulo: o golpe vence o arcano, o arcano vence o tanque e o tanque vence o "
                           "golpe. O suporte troca a força por ajuda aos outros. Treine as forças da sua build e escolha os "
                           "talentos dela."),
             ("Os itens", "Seis peças, uma em cada parte do corpo, e os seis tipos pesam igual: suba todos. Cada item é de um "
                          "conjunto, e vestir 2, 4 e 6 peças do mesmo dá bônus. O pó de forja eleva e refina o item, e a pedra de "
                          "proteção o segura na forja alta."),
         ]},
    ]


def steps() -> list[dict]:
    """As etapas, com as páginas e o prêmio. O teste confere que cada uma tem prêmio e que toda prática é contada."""
    return _steps()


def prize_text(key: str) -> str:
    """O prêmio da etapa em palavras: "500 moedas e 1 cápsula"."""
    from . import pet, petlook
    p, parts = PRIZES[key], []
    if p.get("coins"):
        parts.append(f"{p['coins']} moedas")
    if p.get("capsules"):
        parts.append(f"{p['capsules']} cápsula" + ("s" if p["capsules"] > 1 else ""))
    for k, n in (p.get("items") or {}).items():
        parts.append(f"{n} {pet.ITEMS[k]['label'].lower()}")
    if p.get("po"):
        parts.append(f"{p['po']} de pó de forja")
    if p.get("look"):
        parts.append(f"o {petlook.LOOKS[p['look']]['label'].lower()}")
    return " e ".join([", ".join(parts[:-1]), parts[-1]] if len(parts) > 1 else parts)


def note(con: sqlite3.Connection, user_id: int, key: str) -> None:
    """Uma ação do jogo que conta numa prática (o gancho é `petgoals.tick`). Grava uma vez por conta."""
    did = TICKS.get(key)
    if did:
        con.execute("INSERT OR IGNORE INTO pet_mats(user_id, key, n) VALUES (?, ?, 1)", (user_id, f"{PREFIX}feito:{did}"))


def _marks(con: sqlite3.Connection, user_id: int) -> set[str]:
    return {r["key"][len(PREFIX):] for r in con.execute("SELECT key FROM pet_mats WHERE user_id = ? AND key LIKE ?",
                                                        (user_id, PREFIX + "%"))}


def _done(con: sqlite3.Connection, user_id: int, marks: set[str], need: str) -> bool:
    if need == "defesa":
        best = con.execute("SELECT MAX(best) FROM pet_defense WHERE user_id = ?", (user_id,)).fetchone()[0]
        return (best or 0) >= DEFENSE_LEVELS
    return f"feito:{need}" in marks


def view(con: sqlite3.Connection, user_id: int) -> dict:
    """Os primeiros passos da conta, para a página e os programas: cada etapa com as páginas, a prática, se já foi lida, se o
    prêmio está pronto (`ready`) e se já saiu (`paid`)."""
    marks = _marks(con, user_id)
    out = []
    for s in _steps():
        needs = [{"key": n, "label": NEEDS[n], "done": _done(con, user_id, marks, n)} for n in s["needs"]]
        read, paid = f"lido:{s['key']}" in marks, f"pago:{s['key']}" in marks
        out.append({"key": s["key"], "label": s["label"], "summary": s["summary"],
                    "pages": [{"title": t, "text": x} for t, x in s["pages"]], "needs": needs, "read": read,
                    "ready": not paid and all(n["done"] for n in needs), "paid": paid, "prize": prize_text(s["key"])})
    paid = sum(s["paid"] for s in out)
    return {"steps": out, "paid": paid, "total": len(out), "finished": paid == len(out)}


def take(con: sqlite3.Connection, row: sqlite3.Row, state: dict, key: str | None, now: float) -> str:
    """A ação `primeiros_passos` com a etapa: marca a leitura e, com a prática feita, paga o prêmio uma vez. Devolve a frase.
    Chame numa transação, e grave o estado depois."""
    from . import pet, petgear, petlook
    step = next((s for s in _steps() if s["key"] == key), None)
    if step is None:
        raise ValueError("Escolha uma das etapas dos primeiros passos.")
    uid = row["user_id"]
    con.execute("INSERT OR IGNORE INTO pet_mats(user_id, key, n) VALUES (?, ?, 1)", (uid, f"{PREFIX}lido:{key}"))
    marks = _marks(con, uid)
    if f"pago:{key}" in marks:
        return f"O prêmio de “{step['label']}” já saiu."
    missing = [NEEDS[n] for n in step["needs"] if not _done(con, uid, marks, n)]
    if missing:
        return f"Lido. Para o prêmio de “{step['label']}”, falta: " + "; ".join(m[0].lower() + m[1:] for m in missing) + "."
    if not con.execute("INSERT OR IGNORE INTO pet_mats(user_id, key, n) VALUES (?, ?, 1)", (uid, f"{PREFIX}pago:{key}")).rowcount:
        return f"O prêmio de “{step['label']}” já saiu."  # duas chamadas ao mesmo tempo: só uma paga
    p = PRIZES[key]
    text = prize_text(key)
    if p.get("look") and not petlook.give(con, uid, p["look"], now):  # já tinha o rastro: leva o preço dele
        state["coins"] += TRAIL_COINS
        petgear.flow(con, uid, "moedas", TRAIL_COINS, "primeiros_passos")
        text = f"{TRAIL_COINS} moedas (você já tinha o {petlook.LOOKS[p['look']]['label'].lower()})"
    if p.get("coins"):
        state["coins"] += p["coins"]
        petgear.flow(con, uid, "moedas", p["coins"], "primeiros_passos")
    if p.get("capsules"):
        state["capsules"] = state.get("capsules", 0) + p["capsules"]
    for k, n in (p.get("items") or {}).items():
        state["items"][k] = state["items"].get(k, 0) + n
    if p.get("po"):
        petgear.give(con, uid, "po", p["po"], "primeiros_passos")
    line = f"Primeiros passos, “{step['label']}”: +{text}."
    pet._event(con, row, "goal", line, now)
    return line
