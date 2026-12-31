"""As armas (24/12/2026, o pedido do dono): o oitavo lugar do bichinho, só lendárias, cada uma com a habilidade de um chefão.

O dono: "a habilidade traz uma mecânica nova" e "não pode haver um item onde ele é soberano como um todo". A arma não
soma força nem Poder (como a relíquia): ela traz uma habilidade que sai sozinha, não gasta garra e tem a recarga
dela. Ela conta como uma peça do conjunto.

**O sorteio** (`roll`): o modelo (do chefão de onde caiu), um tempo bom, de um a quatro tempos ruins, o entalhe, a qualidade e o
conjunto. No tempo bom a habilidade rende mais; no ruim, menos (`SWING`: o tempo que aparece menos pesa mais).

**A melhoria:** o refino, com as regras dos outros itens (`petgear.refine_info`; cada + soma 5% da força de base); **apagar** um
tempo ruim com outra arma que tenha aquele tempo como bom (`donors`); e **desmanchar** armas para subir a qualidade (`RUNGS`).
A perfeita: nenhum tempo ruim e a qualidade no 100, perto de um ano de caça (docs/bichinho-armas.md).

**Na luta** o dano das que ferem sai no elemento da arma, o do chefão que a deixa (`element`), e não no do bichinho: na roda, na
resistência e no protegido, como um poder daquele elemento (o dono, 30/12/2026: "o dano ser do tipo da arma e não do personagem").
O tamanho do dano continua saindo do poder dele. Ela sai assim que a recarga zera, com alguém ao alcance, sem esperar o golpe nem
a garra (o dono, 30/12/2026: "zerou cooldown solta"); a hora certa de cada uma (`FIELDS`) só escolhe em quem ela vai. Os números
saem daqui para a ficha pelo lutador (`petfighter`, a regra do motor único); o campo de luta só executa.
"""

from __future__ import annotations

import json
import random
from datetime import datetime

KIND = "arma"
QUALITY = {0: .8, 25: .9, 50: 1.0, 75: 1.1, 100: 1.2}  # a mesma variação dos atributos do lendário (`petgear.QUALITY`)
RUNGS = {25: 1, 50: 2, 75: 3, 100: 4}  # quantas armas o degrau seguinte da qualidade pede
COST = 0.0  # a garra da habilidade, em vezes o preço do poder: zero, só a recarga a segura (29/12/2026)
HIT = 2.5  # o dano das que ferem: tantas vezes `v` do maior entre o dano por segundo da ficha e um poder dele
HIT_ARENA = .6  # o mesmo na Arena, onde o multiplicador dos chefões passava das metas (`scripts/bichinho_armas.py duelo`)
FIRST = 3.0  # os segundos até a primeira vez em cada vida
SEAL_MAX = 3  # as marcas do Sinete por bichinho e por alvo
BITE_CUT = .5  # a mordida do Garfo no chefão: a parte da cura dele que não entra
GROW = .7  # o refino, a qualidade e o entalhe juntos, elevados a isto: do +0 ao +50 com a qualidade no 100, a habilidade vai a quase três vezes
COVIL_CHANCE = .01  # a chance na primeira vitória da semana contra cada chefão do covil (o dono, 24/12/2026)

# --- o tempo ---------------------------------------------------------------------------------------------------------------
# o quanto cada tempo mexe na habilidade, para mais no bom e para menos no ruim: o que aparece menos pesa mais (a média dos
# lugares da defesa: o dia e a noite, a metade; o sol, o vento e a névoa, de 14% a 20%; a chuva e o calor, 10%; a tempestade e a
# neve, 7%). O nublado não entra em arma nenhuma: é o tempo neutro
SWING = {"dia": .2, "noite": .2, "sol": .3, "vento": .3, "nevoa": .3, "chuva": .45, "calor": .45, "tempestade": .6, "neve": .6}
SKY = {"dia": "Dia", "noite": "Noite", "sol": "Sol", "vento": "Vento", "nevoa": "Névoa", "chuva": "Chuva", "calor": "Calor",
       "tempestade": "Tempestade", "neve": "Neve"}
FLAWS = {1: 1, 2: 3, 3: 3, 4: 1}  # quantos tempos ruins ela traz, e o peso de cada um no sorteio
FLOOR, CEIL = .25, 2.0  # os ruins e o bom somam; a soma nunca apaga nem dobra a habilidade além disto

# --- o entalhe ---------------------------------------------------------------------------------------------------------------
# a mesma troca para todas: o que ele dá e o que cobra, nas três alavancas do dono (a força, a recarga e a garra)
NOTCHES = {
    "ligeiro": {"label": "Ligeiro", "text": "Recarrega 15% mais depressa, com 12% menos força.", "cd": .85, "power": .88, "cost": 1.0},
    "fundo": {"label": "Fundo", "text": "12% mais força, e recarrega 15% mais devagar.", "cd": 1.15, "power": 1.12, "cost": 1.0},
    "leve": {"label": "Leve", "text": "Recarrega 8% mais depressa, com 8% menos força.", "cd": .92, "power": .92, "cost": 1.0},
}

# --- as armas -----------------------------------------------------------------------------------------------------------------
# `boss`: o chefão que a deixa. `v`: a força de base, no +0, na qualidade 50 e com o tempo neutro, na unidade de cada uma (`unit`:
# "dano", em segundos do dano dele; "segundos"; "parte", uma fração). A perfeita com um tempo raro vai a umas 4,7 vezes isto.
# `reach`: até onde ela alcança, em vezes o alcance dele (a arma vale igual na mão do que bate de perto e na do que bate de longe).
# `cd`: a recarga, em segundos. O resto é de cada uma. Mudou um número? Meça com `scripts/bichinho_armas.py`
ARMS = {
    "trovao": {"boss": "avetrovao", "label": "Cetro do Trovão", "skill": "Raio do céu", "build": "arcano", "unit": "dano", "v": 0.85,
               "cd": 15.0, "reach": 1.0, "delay": 1.2, "radius": 1.6, "colors": ("#1e2a5a", "#3f63c9", "#cfe0ff", "#ffe23a"),
               "lore": "O topo do poleiro da Ave-trovão, onde caíram todos os raios que ela não quis.",
               "text": "Chama um raio no ponto do alvo: cai um instante depois e pega quem estiver em volta. Quem anda rápido sai de baixo."},
    "vulto": {"boss": "sombra", "label": "Adaga do Breu", "skill": "Sumiço", "build": "golpe", "unit": "segundos", "v": 0.43,
              "cd": 15.0, "reach": 1.0, "colors": ("#12081f", "#3b1d5e", "#b79be0", "#c45aff"),
              "lore": "Cortada do escuro da Gruta; de dia, quase não se acha a lâmina.",
              "text": "Some no breu, e do escuro todo golpe dele é crítico. O golpe não o acha; os chefões o perdem de vista, até no poder."},
    "onda": {"boss": "kraken", "label": "Tridente da Maré", "skill": "Onda", "build": "arcano", "unit": "parte", "v": 0.13,
             "cd": 13.0, "reach": 0.95, "push": 12.0, "secs": 3.0, "colors": ("#0b2b3f", "#1478a0", "#9be7ff", "#3ab4ff"),
             "lore": "O Kraken tinha oito. Este é o que ele deixou cair.",
             "text": "Uma onda empurra quem está em volta e deixa todos com os passos pesados."},
    "sopro": {"boss": "dragao", "label": "Sopro Engarrafado", "skill": "Baforada", "build": "tanque", "unit": "segundos", "v": 0.36,
              "cd": 14.0, "reach": 0.95, "colors": ("#3a0f05", "#c2410c", "#ffd9a0", "#ff5a3a"),
              "lore": "Um suspiro do Dragão, bem arrolhado. Ainda está quente.",
              "text": "Uma baforada no rosto do alvo: por um instante, ele não consegue bater."},
    "raizes": {"boss": "ent", "label": "Cajado de Raízes", "skill": "Raízes", "build": "tanque", "unit": "segundos", "v": 0.55,
               "cd": 14.0, "reach": 1.1, "colors": ("#23170b", "#6b4a1f", "#c9e08a", "#5adc5a"),
               "lore": "O Ent Ancião o deu de bom grado. Os outros, não.",
               "text": "Raízes sobem do chão e prendem quem está em volta do alvo no lugar."},
    "gelo": {"boss": "mamute", "label": "Lança de Gelo", "skill": "Chão gelado", "build": "tanque", "unit": "parte", "v": 0.074,
             "cd": 14.0, "reach": 1.0, "secs": 4.0, "colors": ("#16324a", "#4a90b8", "#e6f9ff", "#9fe8ff"),
             "lore": "Uma ponta da presa do Mamute. Nunca derreteu, nem nas Dunas.",
             "text": "O chão congela em volta do alvo: quem está ali bate mais devagar."},
    "lingua": {"boss": "saporei", "label": "Chicote-Língua", "skill": "Puxão", "build": "golpe", "unit": "segundos", "v": 0.4,
               "cd": 13.0, "reach": 1.5, "colors": ("#143016", "#3f7d2c", "#ffb3c1", "#e0486b"),
               "lore": "O Sapo-rei tem outra. Esta é a de ir à feira.",
               "text": "Puxa para perto quem mais ameaça e o segura ali."},
    "vento": {"boss": "grifo", "label": "Catavento do Grifo", "skill": "Desvio", "build": "golpe", "unit": "parte", "v": 0.13,
              "cd": 14.0, "reach": 1.2, "secs": 4.0, "colors": ("#243447", "#5f7f9e", "#f4fbff", "#ffd45a"),
              "lore": "Gira sozinho, e o que vem na direção dele muda de ideia.",
              "text": "O vento gira em volta dele e desvia uma parte da força de todo poder que chega."},
    "veneno": {"boss": "escorpiao", "label": "Agulha das Dunas", "skill": "Ferroada", "build": "golpe", "unit": "dano", "v": 0.72,
               "cd": 14.0, "reach": 0.9, "secs": 4.0, "colors": ("#3a2408", "#a8691c", "#f6dc9a", "#9be04a"),
               "lore": "Fina como um fio de areia. O Escorpião-rei tem muitas.",
               "text": "Espinhos envenenados em quem está perto: o veneno pinga por alguns segundos."},
    "mordida": {"boss": "devoradorrei", "label": "Garfo do Abismo", "skill": "Mordida", "build": "golpe", "unit": "dano", "v": 0.34,
                "cd": 14.0, "reach": 1.0, "secs": 1.6, "colors": ("#0c0c1a", "#34305e", "#c3bdf0", "#c45aff"),
                "lore": "O Devorador come com ele em dia de visita.",
                "text": "Uma mordida no alvo, e por alguns segundos nada cura quem foi mordido."},
    "gosmas": {"boss": "reigosma", "label": "Frasco de Gosma", "skill": "Gosminhas", "build": "arcano", "unit": "parte", "v": 0.043,
               "cd": 15.0, "reach": 1.0, "secs": 6.0, "colors": ("#123a2a", "#2f9e6b", "#c4ffe0", "#7dffb0"),
               "lore": "Três filhotes da Gosmatriz, que ela não contou.",
               "text": "Três gosminhas pulam na frente dele e levam os golpes no lugar dele, até estourarem."},
    "pisao": {"boss": "golem", "label": "Marreta do Colosso", "skill": "Pisão", "build": "tanque", "unit": "segundos", "v": 0.26,
              "cd": 14.0, "reach": 0.8, "colors": ("#2a2622", "#6f6559", "#ded6c8", "#5ae2d2"),
              "lore": "O dedo mindinho do Golem Colossal, com cabo.",
              "text": "Uma pancada no chão que atordoa quem está em volta dele."},
    "sinete": {"boss": "golem", "label": "Sinete do Colosso", "skill": "Selo de pedra", "build": "tanque", "unit": "parte", "v": .02,
               "cd": 1.0, "reach": 1.1, "secs": .4, "colors": ("#2a1b19", "#b16e33", "#ffe5a3", "#5ae2d2"),
               "lore": "O Golem deixa a impressão do núcleo em cada pedra que aperta.",
               "text": f"Ele prefere marcar e atacar o mesmo alvo. Cada uso deixa uma marca, até {SEAL_MAX}. Cada marca reforça o próximo golpe ou poder "
                       "dele nesse alvo. Ao atacar, ele gasta as marcas mesmo se errar."},
}
# O primeiro modelo de cada chefão é o que já valia no Natal e nas edições antigas da Ruptura.
BY_BOSS: dict[str, list[str]] = {}
for _key, _spec in ARMS.items():
    BY_BOSS.setdefault(_spec["boss"], []).append(_key)
OF_BOSS = {boss: models[0] for boss, models in BY_BOSS.items()}
DAMAGE = tuple(k for k, s in ARMS.items() if s["unit"] == "dano")  # as que ferem: o dano é do elemento da arma (`element`)
SELF = ("vulto", "vento", "gosmas")  # as que saem nele mesmo: pedem só alguém ao alcance


def element(key: str) -> str | None:
    """O elemento da arma: o do chefão que a deixa (o Cetro do Trovão é de raio, a Agulha das Dunas é de brasa, o Garfo do Abismo é
    de sombra). O dano das que ferem sai nele (30/12/2026)."""
    from . import petdefense
    return next((b.get("element") for b in petdefense.BOSSES.values() if b["key"] == ARMS[key]["boss"]), None)


def source(f: dict) -> dict:
    """O lutador visto pela arma, para a roda e as resistências: o elemento dela no lugar do dele, sem o segundo elemento. O resto da
    ficha é o dele (a mesma referência por baixo, só para ler)."""
    return f | {"element": f["arm"].get("element"), "element2": None}

# em quem cada uma vai nos três campos (a página, o manual e a API leem daqui): ela sai assim que a recarga zera, com alguém ao
# alcance, e esta é a escolha do alvo; sem ninguém que sirva, vai no mais perto (30/12/2026)
FIELDS = {
    "trovao": {"arena": "No alvo dele, melhor quando está parado ou lento.", "defesa": "Onde pega mais monstrinhos juntos.", "chefoes": "No chefão ou nas crias ao alcance."},
    "vulto": {"arena": "Some assim que alguém está ao alcance.", "defesa": "Some assim que um monstrinho está ao alcance.", "chefoes": "Some assim que o chefão está ao alcance: ele some da mira, e nada o acerta."},
    "onda": {"arena": "Em quem está em volta dele.", "defesa": "Em quem está em volta dele: joga todos para trás.", "chefoes": "No chefão que está perto."},
    "sopro": {"arena": "Em quem o alcança; senão, no mais perto.", "defesa": "No que morde ele; em quem não morde, não faz nada.", "chefoes": "No chefão que vai nele ou num amigo: o golpe de sempre e a arrancada param, o da lore não."},
    "raizes": {"arena": "No alvo que foge ou vem chegando; senão, no mais perto.", "defesa": "Em volta do monstrinho ao alcance. Quem voa não sente.", "chefoes": "No chefão que corre atrás de alguém; senão, no mais perto."},
    "gelo": {"arena": "Em quem bate nele; senão, no mais perto.", "defesa": "Onde há mais monstrinhos juntos: andam e mordem mais devagar. Quem voa não sente.", "chefoes": "No chefão ao alcance."},
    "lingua": {"arena": "Em quem mais ameaça, de longe; senão, no mais perto.", "defesa": "Chama para ele quem morde um amigo. No Forte, puxa quem está mais perto do cristal. Quem voa, não.", "chefoes": "No chefão que vai num amigo: ele vem para cá, e depois volta para quem estava na mira."},
    "vento": {"arena": "Gira assim que alguém está ao alcance, melhor quando o alvo vai soltar o poder.", "defesa": "Gira assim que um monstrinho está ao alcance, mas lá não faz nada: os monstrinhos não soltam poder.", "chefoes": "Gira assim que o chefão está ao alcance, melhor quando o golpe da lore vai sair. O da Gosmatriz, o da Sombra e o do Sapo-rei o vento não desvia."},
    "veneno": {"arena": "Em quem está perto.", "defesa": "Nos monstrinhos perto.", "chefoes": "No chefão perto."},
    "mordida": {"arena": "No alvo que mais se cura.", "defesa": "Em quem se cura; o mordido não fecha a ferida.", "chefoes": "No chefão que se cura: corta metade da cura que vier enquanto dura."},
    "gosmas": {"arena": "Assim que alguém está ao alcance.", "defesa": "Assim que um monstrinho está ao alcance.", "chefoes": "Assim que o chefão está ao alcance."},
    "pisao": {"arena": "Em quem está perto.", "defesa": "Nos monstrinhos perto, melhor com dois ou mais.", "chefoes": "No chefão perto: atordoa por pouco tempo, e cada vez menos."},
    "sinete": {"arena": "Com o rival ao alcance.", "defesa": "Com um monstrinho ao alcance.", "chefoes": "Com o chefão ou as crias ao alcance."},
}

# --- o item ------------------------------------------------------------------------------------------------------------------


def of(item) -> dict:
    """O que a arma sorteou: o modelo, o tempo bom, os ruins, o entalhe, a qualidade e o conjunto."""
    raw = item["arm"] if "arm" in item.keys() else None
    got = json.loads(raw) if isinstance(raw, str) else dict(raw or {})
    return {"good": got.get("good", "sol"), "bad": list(got.get("bad") or []), "notch": got.get("notch", "fundo"),
            "q": int(got.get("q", 50)), "set": got.get("set")}


def weekly(boss: str, now: float) -> str:
    """O covil e a Ruptura alternam os modelos a cada segunda, inclusive da semana 53 para a 1."""
    models = BY_BOSS[boss]
    weeks = (datetime.fromtimestamp(now).toordinal() - 1) // 7  # a data de número 1 foi uma segunda
    return models[weeks % len(models)]


def roll(boss: str, seed: int, level: int = 1) -> dict:
    """O modelo original do chefão, com os detalhes sorteados pela semente."""
    return roll_model(OF_BOSS[boss], seed, level)


def roll_model(key: str, seed: int, level: int = 1) -> dict:
    """Sorteia os detalhes do modelo escolhido, mesmo quando o chefão tem mais de uma arma."""
    from . import petgear
    if key not in ARMS:
        raise KeyError(key)
    rng = random.Random(f"arma:{key}:{seed}")
    good = rng.choice(list(SWING))
    n = rng.choices(list(FLAWS), list(FLAWS.values()))[0]
    pool = [w for w in SWING if w != good]
    rng.shuffle(pool)
    bad: list[str] = []
    for w in pool:  # o dia e a noite nunca saem juntos como ruins: a arma perderia o tempo todo
        if len(bad) < n and not ({"dia", "noite"} <= {*bad, w}):
            bad.append(w)
    return {"kind": KIND, "shape": 0, "rarity": "lendario", "level": max(1, int(level)), "element": None, "seed": seed, "effect": key,
            "arm": {"good": good, "bad": sorted(bad, key=list(SWING).index), "notch": rng.choice(list(NOTCHES)),
                    "q": rng.choice(list(QUALITY)), "set": rng.choice(petgear.SMITH_SETS)}}


def dumps(arm: dict) -> str:
    return json.dumps(arm, sort_keys=True)


def perfect(item) -> bool:
    a = of(item)
    return not a["bad"] and a["q"] == 100


# --- o que ela vale agora ----------------------------------------------------------------------------------------------------


def skies(place: str, now: float) -> set[str]:
    """Os tempos que valem neste lugar agora: o do céu dele e o dia ou a noite."""
    from . import pet, petlean
    return {pet.weather(place, now), "noite" if petlean.is_night(now) else "dia"}


def sky_k(arm: dict, now_on: set[str]) -> float:
    """O quanto o tempo de agora multiplica a habilidade: o bom soma, cada ruim tira."""
    k = 1.0 + (SWING[arm["good"]] if arm["good"] in now_on else 0.0) - sum(SWING[w] for w in arm["bad"] if w in now_on)
    return min(CEIL, max(FLOOR, k))


def strength(item, sky: float = 1.0, refine: int | None = None, q: int | None = None) -> float:
    """A força da habilidade, na unidade dela: a de base com o refino (as regras de todo item, 5% a cada +), a qualidade e o entalhe,
    e o tempo por cima. A soma dos três rende cada vez um pouco menos (`GROW`), sem teto: o +50 ainda vale, e o tempo bom
    também, sem a arma do fim passar das metas da régua (`scripts/bichinho_armas.py`)."""
    from . import petgear
    spec, a = ARMS[item["effect"]], of(item)
    n = petgear.refine_of(item) if refine is None else refine
    grown = (1 + petgear.REFINE_STAT * n) * QUALITY[a["q"] if q is None else q] * NOTCHES[a["notch"]]["power"]
    return spec["v"] * grown ** GROW * sky


SLIP, SLIP_LATE = .1, 3.0  # a chance de ele se atrapalhar na hora de usar, e quantos segundos perde


def slip(seed: int, state: dict) -> float:
    """A chance de ele se atrapalhar com a arma, pela personalidade: o teimoso, o dorminhoco e o arisco erram mais; o disciplinado
    e o sereno, menos. No meio, `SLIP`; a fase não pesa (o filhote ainda não tem mania, e erra o de sempre)."""
    from . import pet
    p, will = pet.personality(seed, state), pet.will(state)
    lean = .06 * p["teimoso"] + .05 * p["dorminhoco"] + .05 * p["arisco"] - .06 * p["disciplinado"] - .04 * p["sereno"]
    return round(min(.25, max(.03, SLIP + will * lean)), 3)


def sheet(items, state: dict, seed: int, place: str, now: float, every: int) -> dict | None:
    """A arma na ficha (o lutador): os números da luta com o tempo do lugar, ou None sem arma. A garra sai em pontos."""
    from . import petgear
    item = next(iter(petgear.arms(items)), None)
    if item is None or item["effect"] not in ARMS:
        return None
    spec, a = ARMS[item["effect"]], of(item)
    notch = NOTCHES[a["notch"]]
    out = {k: spec[k] for k in ("reach", "delay", "radius", "push", "secs") if k in spec}
    return out | {"key": item["effect"], "element": element(item["effect"]), "v": round(strength(item, sky_k(a, skies(place, now))), 4), "cd": round(spec["cd"] * notch["cd"], 2),
                  "garra": round(COST * notch["cost"] * every, 3), "slip": slip(seed, state)}


# --- a luta: o que os três campos dividem ------------------------------------------------------------------------------------


def goo_takes(goo: list, t: float, dmg: float) -> float:
    """As gosminhas (`[até quando, a vida que resta]`) levam o golpe no lugar dele, até estourarem. Devolve o que passa."""
    if t >= goo[0] or goo[1] <= 0:
        return dmg
    held = min(dmg, goo[1])
    goo[1] -= held
    return dmg - held


# --- a melhoria --------------------------------------------------------------------------------------------------------------


def _free(con, user_id: int, item) -> list:
    return con.execute("SELECT * FROM pet_gear WHERE user_id = ? AND id != ? AND kind = ? AND pet_id IS NULL ORDER BY id",
                       (user_id, item["id"], KIND)).fetchall()


def donors(con, user_id: int, item, flaw: str) -> list:
    """As armas que apagam o tempo ruim `flaw`: de qualquer modelo, com aquele tempo como bom, fora de uso."""
    return [d for d in _free(con, user_id, item) if of(d)["good"] == flaw]


def rung(item) -> tuple[int, int] | None:
    """O degrau seguinte da qualidade e quantas armas ele pede (None no 100)."""
    q = of(item)["q"]
    return next(((to, n) for to, n in RUNGS.items() if to > q), None)


# --- a troca rápida ----------------------------------------------------------------------------------------------------------


def upgraded(item) -> float:
    """O quanto a arma já subiu: o refino e a qualidade juntos, como na força dela. O entalhe e os tempos são sorte, não melhoria."""
    from . import petgear
    return (1 + petgear.REFINE_STAT * petgear.refine_of(item)) * QUALITY[of(item)["q"]]


def swaps(items, pet_id: int) -> list:
    """A troca rápida da barra de habilidades (24/12/2026, o dono: "vai pegar a arma mais upada da skill que selecionou"): de cada
    habilidade que a conta tem, a arma mais melhorada. A que um morador usa fica com ele; no empate, a que ele já veste."""
    best: dict = {}
    for item in items:
        if item["kind"] != KIND or item["effect"] not in ARMS or item["pet_id"] not in (None, pet_id):
            continue
        rank = (upgraded(item), item["pet_id"] == pet_id, strength(item), -item["id"])
        if item["effect"] not in best or rank > best[item["effect"]][0]:
            best[item["effect"]] = (rank, item)
    return [best[key][1] for key in ARMS if key in best]


# --- a página ----------------------------------------------------------------------------------------------------------------


def _num(key: str, v: float) -> str:
    unit = ARMS[key]["unit"]
    if key == "sinete":  # uma marca vale pouco, e o entalhe aparece na primeira casa decimal
        return f"{v * 100:.1f}%".replace(".0%", "%").replace(".", ",")
    if unit == "parte":
        return f"{v * 100:.0f}%"
    return f"{v:.1f}".replace(".", ",") + " s"


MAIN = {"trovao": "segundos do dano dele em cada um", "vulto": "sumido", "onda": "de passos mais pesados", "sopro": "sem bater", "raizes": "presos",
        "gelo": "do ritmo do golpe a menos", "lingua": "seguro", "vento": "da força do poder desviada", "veneno": "segundos do dano dele em cada um",
        "mordida": "segundos do dano dele", "gosmas": "da vida dele nas gosminhas", "pisao": "atordoados", "sinete": "de dano a mais por marca"}


def value_text(key: str, v: float) -> str:
    """O número da habilidade em palavras ("1,4 segundos do dano dele em cada um", "15% do ritmo do golpe a menos")."""
    if ARMS[key]["unit"] == "dano":
        return f"{v:.1f}".replace(".", ",") + f" {MAIN[key]}"
    return f"{_num(key, v)} {MAIN[key]}"


def describe(item) -> dict:
    """A arma para a página e a API: a habilidade, os tempos, o entalhe, a qualidade e o que falta para a perfeita."""
    from . import pet, petdefense
    key, a = item["effect"], of(item)
    spec, notch = ARMS[key], NOTCHES[a["notch"]]
    sky = lambda w, s: {"key": w, "label": SKY[w], "pct": round(s * SWING[w] * 100)}  # noqa: E731
    step = rung(item)
    boss = next(b for b in petdefense.BOSSES.values() if b["key"] == spec["boss"])
    return {"key": key, "label": spec["label"], "skill": spec["skill"], "text": spec["text"], "lore": spec["lore"], "boss": spec["boss"],
            "boss_label": boss["label"], "damage": key in DAMAGE, "element": (el := element(key) if key in DAMAGE else None),
            "element_label": pet.ELEMENTS[el]["label"] if el else None, "value": round(strength(item), 3), "value_text": value_text(key, strength(item)),
            "cd": round(spec["cd"] * notch["cd"], 1), "garra": round(COST * notch["cost"] * 100), "fields": FIELDS[key],
            "good": sky(a["good"], 1), "bad": [sky(w, -1) for w in a["bad"]], "notch": {"key": a["notch"], "label": notch["label"], "text": notch["text"]},
            "quality": a["q"], "rung": {"to": step[0], "arms": step[1]} if step else None, "perfect": perfect(item)}


def options(con, user_id: int, item) -> dict:
    """O que o baú tem para melhorar a arma agora: as doadoras de cada tempo ruim e as que se podem desmanchar."""
    from . import petgear
    a, step, free = of(item), rung(item), _free(con, user_id, item)
    card = lambda d: {"id": d["id"], "name": petgear.name(d), "quality": of(d)["q"], "good": of(d)["good"], "bad": of(d)["bad"]}  # noqa: E731
    return {"clean": [{"flaw": w, "label": SKY[w], "donors": [card(d) for d in free if of(d)["good"] == w]} for w in a["bad"]],
            "polish": {"to": step[0], "arms": step[1], "have": [card(d) for d in free]} if step else None}
