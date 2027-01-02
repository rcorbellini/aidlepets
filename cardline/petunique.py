"""Os itens únicos (17/11/2026, o dono: "os épicos precisam ser retrabalhados para cada um ser algo único mesmo, como no
Diablo, até visualmente; pense em como eles ajudariam cada elemento, cada build, em contextos diferentes: PvE, PvM e
PvP").

O dono esclareceu no mesmo dia: o único é o item da raridade mais alta, o **lendário** (0,15% de chance). Desde então,
o lendário que cai é um **único**: um item com nome, desenho e cores próprios, sempre do mesmo tipo, com o efeito dele,
na força de lendário (`STRENGTH`, sobre os números do catálogo). O épico segue com os efeitos gerais
(`petgear.EFFECTS`), e os lendários de antes guardam o efeito de antes.

Cada único tem:
- **o elemento** a que pertence e **o jeito de lutar** (tanque, golpe, arcano) que ele puxa;
- **o efeito de sempre** (`mod`);
- **o efeito de cada contexto** (`ctx`): na defesa dos lugares, contra as levas (`pve`); contra os chefões, o de evento
  e o do covil (`pvm`); e na arena (`pvp`). Um único bom para a defesa pode ser fraco na arena, e é isso que faz o
  equipamento salvo valer: um para cada lugar;
- **a ressonância** (`res`): o a mais quando o elemento do bichinho é o do item;
- **as cores** (a escura, a cor, a clara e a pedra) e o **desenho** (um dos três do tipo), com a marca do elemento no
  ícone.

Começaram doze: dois de cada elemento, dois de cada lugar do corpo, quatro de cada jeito. Em 02/12/2026 entraram oito
(`NEW`), para cada tipo ter os três jeitos (os óculos e as botas ficam com quatro), e cada um com uma regra que muda o jeito
de lutar (o dono: "itens que mudem a forma de jogar"; `petpower.ITEM_RULES`, mais o revide e a cura do poder, que vêm da
árvore de talentos). A lista cresce com o tempo (as temporadas, os sets novos). Um único lançado não muda, porque o
efeito fica gravado no item de quem já tem; a exceção é só para fortalecer, a pedido do dono (em 02/12/2026, o Monóculo do
Fundo do Mar e o Olho da Tempestade, que venciam menos que o mesmo bichinho sem eles na arena).

Em 29/12/2026 entraram dez (`TRADES`), e cada um **vira a balança num lugar e paga nos outros** (o dono: "os itens tão aí pra
mudar essa balança natural, um tank que naturalmente perderia pra um mage, com uma combinação de item pode ganhar dele, mas não
ficar tão efetivo na defesa dos mapa ou nos boss, ou em pvp contra golpe, sempre precisa ter uma troca"). A regra de cada um
está em `petpower.GEAR_RULES`, igual nos três campos de luta; a que só vale na arena fica no contexto dela (`pvp`). O segundo
elemento entra numa regra só, usada por duas peças: "quem é de um dos seus dois elementos" (`petpower.kin`). A proposta, os
números e o que foi medido e saiu: docs/bichinho-sugestoes/unicos-novos.md.

As réguas: `scripts/bichinho_unicos.py` (o espelho, o triângulo dos jeitos, o muro e o arcano de longe) e
`scripts/bichinho_unicos_situacao.py` (onde cada um ganha e onde perde).
"""

from __future__ import annotations

from .petpower import GEAR_RULES

STRENGTH = 1.5  # a força de lendário: a parte de cada efeito do catálogo que passa do neutro, vezes isto. Os de 29/12/2026 já trazem o
# número final (`"k": 1`): o que se lê aqui é o que o item faz
CONTEXTS = {"pve": "Na defesa", "pvm": "Contra os chefões", "pvp": "Na arena"}
MULT = ("reach", "rate", "slow", "splash", "fx", "dmg", "hp", "radius", "haste", "dmg_id", "hp_id", "steps")  # os que multiplicam (como petpower.MULT)
WHOLE = ("every", "chain", "lives", "taunt")  # os inteiros

UNIQUES = {
    # a Brasa: o golpe que queima e o poder que espalha
    "punhos_magma": {
        "label": "Punhos de Magma", "kind": "luvas", "shape": 2, "element": "brasa", "build": "golpe",
        "colors": ("#3a0a00", "#c2410c", "#fdba74", "#ff5a3a"), "lore": "Forjados no fundo do Vulcão; ainda queimam quem toca.",
        "mod": {"dmg": 1.12, "bleed": .1}, "ctx": {"pvm": {"dmg": 1.15}, "pvp": {"critdmg": .25}}, "res": {"fx": 1.3}},
    "coroa_cinzas": {
        "label": "Coroa das Cinzas", "kind": "elmo", "shape": 2, "element": "brasa", "build": "arcano",
        "colors": ("#2b1a12", "#7c4a2d", "#f59e0b", "#ff7849"), "lore": "A coroa de um rei que virou fumaça.",
        "mod": {"splash": 1.15, "radius": 1.1}, "ctx": {"pve": {"echo": .12}, "pvm": {"splash": 1.1}}, "res": {"splash": 1.1}},
    # a Maré: o poder que vem antes e a casca que segura
    "monoculo_fundo": {
        "label": "Monóculo do Fundo do Mar", "kind": "oculos", "shape": 2, "element": "mare", "build": "arcano",
        "colors": ("#0b1f3a", "#1d4ed8", "#93c5fd", "#3ab4ff"), "lore": "Quem olha por ele vê a próxima onda antes dela.",
        "mod": {"every": -1, "fx": 1.15, "splash": 1.15}, "ctx": {"pve": {"slow": 1.2}, "pvp": {"chill": .12}}, "res": {"fx": 1.15}},
    "capa_kraken": {
        "label": "Capa do Kraken", "kind": "lenco", "shape": 2, "element": "mare", "build": "tanque",
        "colors": ("#0f2a2e", "#0e7490", "#67e8f9", "#3ab4ff"), "lore": "Oito pontas, e cada uma segura alguma coisa.",
        "mod": {"guard": .06, "slow": 1.2}, "ctx": {"pve": {"lives": 2}, "pvp": {"chill": .15}}, "res": {"hp": 1.1}},
    # a Folha: a vida que volta e a pressa
    "raiz_antiga": {
        "label": "Coração da Raiz Antiga", "kind": "amuleto", "shape": 1, "element": "folha", "build": "tanque",
        "colors": ("#1a2e05", "#4d7c0f", "#bef264", "#5adc5a"), "lore": "Uma semente do primeiro Ent, que ainda bate.",
        "mod": {"regen": .004, "hp": 1.1}, "ctx": {"pvm": {"guard": .08}, "pvp": {"thorns": .1}}, "res": {"regen": .002}},
    "sandalias_vento": {
        "label": "Sandálias do Vento Verde", "kind": "botas", "shape": 1, "element": "folha", "build": "golpe",
        "colors": ("#14301a", "#15803d", "#86efac", "#5adc5a"), "lore": "Quem calça não pisa: flutua um dedo acima da grama.",
        "mod": {"rate": 1.1, "reach": 1.1}, "ctx": {"pve": {"radius": 1.1}, "pvp": {"double": .1}}, "res": {"rate": 1.05}},
    # o Raio: a corrente e o eco
    "grevas_trovao": {
        "label": "Grevas do Trovão", "kind": "botas", "shape": 2, "element": "raio", "build": "golpe",
        "colors": ("#2e2a05", "#a16207", "#fde047", "#ffe23a"), "lore": "Cada passo é um estalo, e o eco chega depois.",
        "mod": {"rate": 1.15}, "ctx": {"pve": {"chain": 1}, "pvp": {"crit": .06, "double": .06}}, "res": {"chain": 1}},
    "olho_tempestade": {
        "label": "Olho da Tempestade", "kind": "oculos", "shape": 1, "element": "raio", "build": "arcano",
        "colors": ("#1e1b4b", "#4338ca", "#fde68a", "#ffe23a"), "lore": "No meio da tormenta, o silêncio que vê tudo.",
        "mod": {"echo": .12, "radius": 1.1}, "ctx": {"pvm": {"splash": 1.2}, "pvp": {"every": -1, "splash": 1.2}}, "res": {"echo": .05}},
    # a Sombra: o crítico e o roubo de vida
    "veu_lua": {
        "label": "Véu da Lua sem Nome", "kind": "lenco", "shape": 0, "element": "sombra", "build": "golpe",
        "colors": ("#1a0b2e", "#5b21b6", "#c4b5fd", "#c45aff"), "lore": "Tecido com a sombra de uma lua que ninguém viu nascer.",
        "mod": {"crit": .06, "critdmg": .25}, "ctx": {"pvm": {"bleed": .15}, "pvp": {"disrupt": .2}}, "res": {"crit": .04}},
    "medalha_eclipse": {
        "label": "Medalha do Eclipse", "kind": "amuleto", "shape": 2, "element": "sombra", "build": "arcano",
        "colors": ("#0f0a1a", "#3b0764", "#e9d5ff", "#c45aff"), "lore": "Quando o sol some, ela brilha.",
        "mod": {"lifesteal": .04, "splash": 1.1}, "ctx": {"pve": {"echo": .1}, "pvp": {"lifesteal": .04}}, "res": {"lifesteal": .02}},
    # a Rocha: a guarda e o golpe devolvido
    "elmo_montanha": {
        "label": "Elmo da Montanha", "kind": "elmo", "shape": 1, "element": "rocha", "build": "tanque",
        "colors": ("#1c1917", "#57534e", "#d6d3d1", "#5ae2d2"), "lore": "Talhado de um pico inteiro; pesa como ele.",
        "mod": {"guard": .08, "hp": 1.1}, "ctx": {"pve": {"taunt": 1, "lives": 2}, "pvm": {"guard": .05}, "pvp": {"thorns": .12}},
        "res": {"guard": .04}},
    "bracadeiras_golem": {
        "label": "Braçadeiras do Golem", "kind": "luvas", "shape": 1, "element": "rocha", "build": "tanque",
        "colors": ("#1f2933", "#475569", "#94a3b8", "#5ae2d2"), "lore": "Arrancadas do Golem Colossal; devolvem cada pancada.",
        "mod": {"thorns": .12, "dmg": 1.06}, "ctx": {"pvm": {"thorns": .1}, "pvp": {"guard": .05}}, "res": {"thorns": .05}},
    # os de 02/12/2026: um de cada jeito em cada tipo (os óculos ganham o golpe e o tanque; as botas, o tanque e o arcano),
    # e cada um com uma regra que muda o jeito de lutar (petpower.ITEM_RULES; o revide e a cura do poder vêm da árvore)
    "oculos_grifo": {
        "label": "Óculos do Grifo", "kind": "oculos", "shape": 0, "element": "raio", "build": "golpe",
        "colors": ("#1e293b", "#0369a1", "#e0f2fe", "#ffe23a"), "lore": "Lentes do Grifo da tempestade: acham a fresta em qualquer casca.",
        "mod": {"pierce": .4, "crit": .06}, "ctx": {"pvm": {"critdmg": .15}, "pvp": {"double": .05}}, "res": {"crit": .03}},
    "viseira_abismo": {
        "label": "Viseira do Abismo", "kind": "oculos", "shape": 1, "element": "sombra", "build": "tanque",
        "colors": ("#0a0a12", "#312e81", "#a5b4fc", "#c45aff"), "lore": "Vidro do fundo do Abismo: parte de todo poder que o acerta volta para quem soltou.",
        "mod": {"reflect": .06, "hp": 1.06}, "ctx": {"pve": {"lives": 2}, "pvm": {"guard": .05}}, "res": {"lifesteal": .02}},
    "botas_carapaca": {
        "label": "Botas da Carapaça", "kind": "botas", "shape": 0, "element": "brasa", "build": "tanque",
        "colors": ("#2a0f05", "#9a3412", "#fdba74", "#ff5a3a"), "lore": "Da casca do Escorpião-rei: quanto mais corre, mais dura fica.",
        "mod": {"vel_armor": .5}, "ctx": {"pve": {"lives": 2}, "pvp": {"thorns": .06}}, "res": {"hp": 1.05}},
    "sandalias_mare": {
        "label": "Sandálias da Maré Cheia", "kind": "botas", "shape": 1, "element": "mare", "build": "arcano",
        "colors": ("#082f49", "#0284c7", "#bae6fd", "#3ab4ff"), "lore": "Onde pisam, a água sobe; e o poder sobe com ela.",
        "mod": {"vel_spell": .15}, "ctx": {"pve": {"slow": 1.15}, "pvm": {"fx": 1.15}}, "res": {"slow": 1.1}},
    "luvas_tremor": {
        "label": "Luvas do Tremor", "kind": "luvas", "shape": 0, "element": "rocha", "build": "arcano",
        "colors": ("#1c1917", "#78716c", "#e7e5e4", "#5ae2d2"), "lore": "O tremor acha a rachadura: o poder também acerta em cheio.",
        "mod": {"spell_crit": .3, "radius": 1.08}, "ctx": {"pvm": {"splash": 1.08}, "pvp": {"disrupt": .1}}, "res": {"radius": 1.05}},
    "gorro_geleira": {
        "label": "Gorro da Geleira", "kind": "elmo", "shape": 0, "element": "mare", "build": "golpe",
        "colors": ("#0c1a2b", "#0e7490", "#e0f7ff", "#3ab4ff"), "lore": "Do pelo do Mamute de gelo: quem aguenta o frio bate com ele.",
        "mod": {"def_dmg": .2}, "ctx": {"pvm": {"dmg": 1.06}, "pvp": {"chill": .08}}, "res": {"double": .03}},
    "cachecol_musgo": {
        "label": "Cachecol de Musgo", "kind": "lenco", "shape": 1, "element": "folha", "build": "arcano",
        "colors": ("#132a13", "#3f6212", "#d9f99d", "#5adc5a"), "lore": "Do Pântano do Sapo-rei: o musgo se espalha longe, e o poder que cai nele cura quem soltou.",
        "mod": {"spell_heal": .08, "reach": 1.15, "far_spell": .3}, "ctx": {"pve": {"slow": 1.15}, "pvm": {"splash": 1.08}}, "res": {"regen": .002}},
    "colar_lascas": {
        "label": "Colar de Lascas", "kind": "amuleto", "shape": 0, "element": "rocha", "build": "golpe",
        "colors": ("#171717", "#57534e", "#fafaf9", "#5ae2d2"), "lore": "Lascas da Pedreira: cada pancada que leva, devolve no golpe seguinte.",
        "mod": {"riposte": .3, "dmg": 1.08}, "ctx": {"pvm": {"bleed": .08}, "pvp": {"critdmg": .15}}, "res": {"dmg": 1.04}},
    # os de 29/12/2026 (`TRADES`): cada um vira a balança num lugar e paga nos outros. Os três da ferida somam (as Pinças, o
    # Cogumelo e o Dente): juntos, o golpe vence o tanque completo, e perde para os outros dois
    "pincas_escorpiao": {
        "label": "Pinças do Escorpião-rei", "kind": "luvas", "shape": 0, "element": "brasa", "build": "golpe", "k": 1,
        "colors": ("#3b1d0a", "#b45309", "#fbbf24", "#ff5a3a"), "lore": "Uma segura, a outra corta, e nenhuma solta.",
        "mod": {"wounds": 1, "bleed": .05, "dmg_id": .72}, "ctx": {}, "res": {"bleed": .05}},
    "chapeu_cogumelo": {
        "label": "Chapéu de Cogumelo", "kind": "elmo", "shape": 2, "element": "folha", "build": "golpe", "k": 1,
        "colors": ("#2a1020", "#9f1239", "#fecdd3", "#5adc5a"), "lore": "Começa como coceira. No Pântano, ninguém ri dessa parte.",
        "mod": {"agony": 2.0, "dmg_id": .85}, "ctx": {}, "res": {"agony": .2}},
    "dente_devorador": {
        "label": "Dente do Devorador", "kind": "amuleto", "shape": 2, "element": "sombra", "build": "golpe", "k": 1,
        "colors": ("#1f1b16", "#a8a29e", "#f5f5f4", "#c45aff"), "lore": "O que ele morde não fecha. Em quem o carrega, também não.",
        "mod": {"scar": .15, "hollow": .15}, "ctx": {"pvp": {"scar": .35, "hollow": .35}}, "res": {"critdmg": .1}},
    "luvas_gosma": {
        "label": "Luvas de Gosma", "kind": "luvas", "shape": 1, "element": "mare", "build": "golpe", "k": 1,
        "colors": ("#06262a", "#0d9488", "#99f6e4", "#3ab4ff"), "lore": "Gosma passa por dentro do que é igual a ela.",
        "mod": {"kin_pierce": .65}, "ctx": {"pvp": {"kin_pierce": .1}}, "res": {"double": .03}},
    "olhos_famintos": {
        "label": "Olhos da Sombra Faminta", "kind": "oculos", "shape": 1, "element": "sombra", "build": "golpe", "k": 1,
        "colors": ("#0b0716", "#2e1f5e", "#fde047", "#c45aff"), "lore": "Quem cai perto deles vira jantar.",
        "mod": {}, "ctx": {"pvp": {"hunger": .3}}, "res": {"crit": .04}},
    "coleira_fome": {
        "label": "Coleira da Fome", "kind": "lenco", "shape": 0, "element": "sombra", "build": "golpe", "k": 1,
        "colors": ("#1a0a0a", "#7f1d1d", "#fca5a5", "#c45aff"), "lore": "Quanto mais vazia a barriga, mais forte a mordida.",
        "mod": {"pact": 1.0, "hp_id": .7}, "ctx": {}, "res": {"critdmg": .05}},
    "manta_mamute": {
        "label": "Manta do Mamute", "kind": "lenco", "shape": 1, "element": "mare", "build": "tanque", "k": 1,
        "colors": ("#1e1b16", "#7c5a3a", "#e7d8c3", "#3ab4ff"), "lore": "Segura o frio que vem de longe. O soco, não.",
        "mod": {"turn": 1.0, "haste": .9}, "ctx": {}, "res": {"hp": 1.05}},
    "patas_grifo": {
        "label": "Patas do Grifo", "kind": "botas", "shape": 2, "element": "raio", "build": "tanque", "k": 1,
        "colors": ("#2b1a08", "#b7791f", "#fef3c7", "#ffe23a"), "lore": "Meio leão, meio águia: conhece os dois por dentro.",
        "mod": {}, "ctx": {"pvp": {"kin_ward": .5, "spell_open": .2}}, "res": {"haste": 1.05}},
    "casca_tartaruga": {
        "label": "Casca de Tartaruga", "kind": "luvas", "shape": 2, "element": "mare", "build": "tanque", "k": 1,
        "colors": ("#0f2417", "#3f7d4e", "#c9e8b8", "#3ab4ff"), "lore": "Guarda cada pancada, e descansa em cima delas.",
        "mod": {"shell_heal": .5}, "ctx": {}, "res": {"guard": .03}},
    "oculos_obsidiana": {
        "label": "Óculos de Obsidiana", "kind": "oculos", "shape": 0, "element": "brasa", "build": "arcano", "k": 1,
        "colors": ("#0a0a0f", "#27272a", "#a1a1aa", "#ff5a3a"), "lore": "No vidro negro, ninguém acha a fresta.",
        "mod": {}, "ctx": {"pvp": {"no_crit": .5, "spell_open": .15}}, "res": {"splash": 1.05}},
    # O Golpe pesado. O intervalo é o da luta, contado desde o último ataque do portador.
    "elmo_fortaleza": {
        "label": "Elmo da Fortaleza", "kind": "elmo", "shape": 2, "element": "rocha", "build": "tanque", "k": 1,
        "colors": ("#2b2524", "#8f6440", "#f9d38d", "#5ae2d2"), "lore": "Entre uma pancada e outra, as pedras da muralha voltam a se encaixar.",
        "mod": {"haste": .9, "wind_guard": .15}, "ctx": {}, "res": {"hp": 1.05}},
    "amuleto_retorno": {
        "label": "Amuleto do Retorno", "kind": "amuleto", "shape": 1, "element": "brasa", "build": "tanque", "k": 1,
        "colors": ("#461613", "#c4471a", "#ffe796", "#ff5a3a"), "lore": "As duas chamas dão a volta e queimam a mão de quem bateu.",
        "mod": {"thorns": .05, "wind_return": .2}, "ctx": {}, "res": {"thorns": .04}},
    "lenco_espreita": {
        "label": "Lenço da Espreita", "kind": "lenco", "shape": 0, "element": "sombra", "build": "tanque", "k": 1,
        "colors": ("#170f2f", "#57328f", "#dac7ff", "#c45aff"), "lore": "O olho do fecho espera a brecha na guarda.",
        "mod": {"wind_crit": .6}, "ctx": {}, "res": {"crit": .04}},
    "botas_arranque": {
        "label": "Botas de Arranque", "kind": "botas", "shape": 2, "element": "raio", "build": "tanque", "k": 1,
        "colors": ("#172039", "#3a5c8f", "#ffe293", "#ffe23a"), "lore": "A mola do salto leva o raio das mãos para os pés.",
        "mod": {"haste": .85, "steps": 1.25}, "ctx": {}, "res": {"steps": 1.05}},
}
TRADES = ("pincas_escorpiao", "chapeu_cogumelo", "dente_devorador", "luvas_gosma", "olhos_famintos", "coleira_fome", "manta_mamute", "patas_grifo",
          "casca_tartaruga", "oculos_obsidiana")
NEW = ("oculos_grifo", "viseira_abismo", "botas_carapaca", "sandalias_mare", "luvas_tremor", "gorro_geleira", "cachecol_musgo", "colar_lascas")


def of_kind(kind: str) -> list[str]:
    return [k for k, u in UNIQUES.items() if u["kind"] == kind]


def pick(kind: str, seed: int, element: str | None = None) -> str | None:
    """O único que cai para um item desse tipo: com `element` (o do lugar), o daquele elemento sai mais vezes; senão,
    pela semente."""
    pool = of_kind(kind)
    if not pool:
        return None
    home = [k for k in pool if UNIQUES[k]["element"] == element]
    if home and seed % 5 < 3:  # três em cinco, o do elemento do lugar
        return home[seed % len(home)]
    return pool[seed % len(pool)]


def scale(mod: dict, k: float) -> dict:
    """O efeito vezes `k` (a força de lendário): a parte que passa do neutro."""
    if k == 1:
        return dict(mod)
    return {n: (1 + (v - 1) * k if n in MULT else round(v * k) if n in WHOLE else v * k) for n, v in mod.items()}


def mods(key: str, ctx: str | None, element: str | None, gem: str | None = None) -> list[dict]:
    """O que o único muda neste contexto: o de sempre, o do contexto e, no bichinho do elemento da pedra, a ressonância.
    Desde 05/12/2026 (a ideia do dono, docs/bichinho-pedra-lendario.md) é a pedra do item (`gem`, o `pet_gear.element`)
    que manda na ressonância, e ela se troca na forja; sem pedra, vale o elemento da lore."""
    u = UNIQUES[key]
    k = u.get("k", STRENGTH)
    out = [scale(u["mod"], k)]
    if ctx in u["ctx"]:
        out.append(scale(u["ctx"][ctx], k))
    if element and element == (gem or u["element"]):
        out.append(scale(u["res"], k))
    return out


def describe(key: str, mod_text) -> dict:
    """O único para a página: o nome, a história, o elemento, o jeito e, em palavras, o efeito de sempre, o de cada
    contexto e a ressonância (`mod_text` é o `petgear.mod_text`). O contexto que mexe numa regra de sempre (`GEAR_RULES`) diz o total
    dela ali ("na arena, 50% menos"), e não a diferença. Quem só age num lugar vem com `always` vazio."""
    u = UNIQUES[key]
    k = u.get("k", STRENGTH)
    there = {c: {n: v + (u["mod"].get(n, 0.0) if n in GEAR_RULES else 0.0) for n, v in scale(mod, k).items()} for c, mod in u["ctx"].items()}
    return {"key": key, "label": u["label"], "lore": u["lore"], "element": u["element"],
            "build": u["build"], "always": mod_text(scale(u["mod"], k)),
            "contexts": [{"key": c, "label": CONTEXTS[c], "text": mod_text(there[c], c)} for c in CONTEXTS if c in there],
            "res": mod_text(scale(u["res"], k))}
