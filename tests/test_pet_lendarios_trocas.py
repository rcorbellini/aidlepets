"""Os dez lendários de 29/12/2026 (`petunique.TRADES`), os que viram a balança. O par de talentos fica em `test_pet_perto_e_longe.py`.

Cada lendário vira a balança num lugar e paga nos outros (docs/bichinho-sugestoes/unicos-novos.md): aqui se confere o
comportamento de cada regra (`petpower.GEAR_RULES`) nos campos em que ela vale, e não o número. O equilíbrio é das réguas
(`scripts/bichinho_unicos_situacao.py`, `scripts/bichinho_distancia.py`)."""
import sys
from pathlib import Path

import pytest

from cardline import pet, petarena, petdefense, petgear, petpower, petreunion, petunique
from test_pet import T0, WELL

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import arena_balance as AB  # noqa: E402

ROW = {"id": 1, "user_id": 1, "name": "A", "element": "folha", "seed": 7}
FOE = {"id": 2, "user_id": 2, "name": "B", "element": "folha", "seed": 8}
EVEN = dict.fromkeys(pet.STATS, 300)


def state(seed=1, talents=(), **stats):
    return pet._fresh(EVEN | stats, T0, seed) | WELL | {"talents": list(talents)}


def worn(key, effect=None):
    """O lendário `key` vestido; com `effect="nenhum"`, a mesma peça sem o efeito dele (a comparação justa: as forças são as mesmas)."""
    u = petunique.UNIQUES[key]
    return [{"id": 1, "kind": u["kind"], "shape": u["shape"], "rarity": "lendario", "level": 100, "element": None, "seed": 3, "pet_id": 1,
             "effect": effect or key}]


def duel(a: dict, b: dict, salt: int = 1, limit: float = 25.0) -> dict:
    """A reprise de uma luta de dois na Arena (curta: o que se confere aqui é a regra, e não quem vence)."""
    return petarena.brawl([dict(a), dict(b)], [0, 1], T0, salt, limit=limit)[1]


def hits(replay: dict, by: int, on: int, kinds: tuple) -> list[float]:
    """Os acertos de `by` em `on` nesses canais (0 o golpe, 1 o crítico, 2 o poder, 9 o que volta)."""
    return [s[3] for s in replay["shots"] if s[1] == by and s[2] == on and s[4] in kinds]


def mean(values: list[float]) -> float:
    return sum(values) / len(values)


def cured(replay: dict, i: int) -> float:
    """O quanto `i` se curou na luta (o canal 7, que vem como dano negativo)."""
    return -sum(s[3] for s in replay["shots"] if s[2] == i and s[4] == 7)


def arena(row, st, rule=None, items=()):
    return petarena.fighter(row, st, list(items), T0) | (rule or {})


def defense(st, rule=None, row=ROW, place="praca", level=60, items=()):
    """Uma rodada da defesa com ele sozinho: a luta inteira, gravada."""
    f = petdefense.fighter(row, st, list(items), T0, True, place) | (rule or {})
    return petdefense.simulate(place, level, [f], record=True)


def meet(place, team):
    """O time contra o chefão de evento de `place`."""
    spec = petdefense.BOSSES[place]
    bro = {"k": 0, "place": place, "key": spec["key"], "label": spec["label"], "element": spec.get("element"), "role": petreunion.ROLE_OF[place],
           "hp": petreunion.HP, "hp_max": petreunion.HP, "alive": True}
    return petreunion.fight(team, [0] * len(team), [False] * len(team), [bro], "teste", event=petreunion.solo_event(place, {"keys": []}, 1, False),
                            record=True)


def boss(place, rule=None, pets=1, element="mare", element2=None, items=()):
    """Uma luta no chefão de evento de `place`, com `rule` posto à mão em cada um."""
    team = []
    for i in range(pets):
        row, st, base = AB.make(5 + i, element=element, element2=element2, level=120)
        team.append(petreunion.brawler(row, st, base + list(items), AB.NOW, place) | {"awake": True, "pet": i + 1} | (rule or {}))
    return meet(place, team)


def pain(shots, by=0) -> float:
    """O que o fogo e as feridas tiraram, na conta de `by` (o canal 4 das reprises)."""
    return sum(s[3] for s in shots if s[1] == by and s[4] == 4)


# --- o que chega na ficha -------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("key", petunique.TRADES)
def test_the_legendary_rule_reaches_the_sheet_only_where_it_counts(key):
    """A regra do lendário entra na ficha dos campos em que ela vale (a de sempre, nos três; a do contexto, só na Arena), e quem não
    veste nenhum não leva campo nenhum: as lutas de antes não mudam."""
    u, st = petunique.UNIQUES[key], state(talents=("sangria",))
    bare = {"arena": arena(ROW, st), "defesa": petdefense.fighter(ROW, st, [], T0, True, "praca"),
            "chefoes": petreunion.brawler(ROW, st, [], T0, "praca")}
    for f in bare.values():
        assert not {k for k in petpower.GEAR_RULES + ("turned", "mend") if k in f}
    with_it = {"arena": arena(ROW, st, items=worn(key)), "defesa": petdefense.fighter(ROW, st, worn(key), T0, True, "praca"),
               "chefoes": petreunion.brawler(ROW, st, worn(key), T0, "praca")}
    always = {k for k in u["mod"] if k in petpower.GEAR_RULES}
    there = {k for k in u["ctx"].get("pvp", {}) if k in petpower.GEAR_RULES}
    assert always | there  # todo lendário novo traz uma regra, e não só um número
    for where, f in with_it.items():
        assert {k for k in petpower.GEAR_RULES if f.get(k)} == always | (there if where == "arena" else set())


def test_every_new_legendary_reads_as_a_rule_with_its_price():
    """O texto diz a regra com o número do lugar: sem nome de campo, sem "+0%", e com o preço à vista. O Dente diz o total da Arena."""
    for key in petunique.TRADES:
        view = petunique.describe(key, petgear.mod_text)
        texts = [view["always"], view["res"]] + [c["text"] for c in view["contexts"]]
        assert view["always"] or view["contexts"]
        for text in filter(None, texts):
            assert "_" not in text and "{" not in text and "+0%" not in text and "-" not in text.replace("Escorpião-rei", "")
    tooth = petunique.describe("dente_devorador", petgear.mod_text)
    assert "15%" in tooth["always"] and "50%" in tooth["contexts"][0]["text"] and tooth["contexts"][0]["key"] == "pvp"
    assert "nada cura" in petunique.describe("coleira_fome", petgear.mod_text)["always"]


# --- a ferida que soma, a dor que cresce, a cura cortada ------------------------------------------------------------------


def test_the_scorpion_claws_open_wounds_that_add_up_in_the_three_fields():
    """As Pinças do Escorpião-rei: cada golpe abre a própria ferida, e elas somam. Sem a regra, vale só a mais forte."""
    st, target = state(velocidade=900), arena(FOE, state(2, vida=6000))
    one, many = ({"bleed": .2, "wounds": w} for w in (0, 1))
    alone, summed = (pain(duel(arena(ROW, st, rule), target)["shots"]) for rule in (one, many))
    assert summed > 1.5 * alone > 0
    alone, summed = (defense(st, rule)["post_stats"][0]["sangria"] for rule in (one, many))
    assert summed > 1.2 * alone > 0
    log = boss("praca", many)["log"]
    assert log["feridas que somam"] > 0 and not boss("praca", one)["log"]["feridas que somam"]


def test_the_mushroom_hat_makes_the_pain_grow_while_it_does_not_stop():
    """O Chapéu de Cogumelo: o fogo, o veneno e a ferida que ele causa crescem até o máximo, e voltam ao começo quando param."""
    f = {"agony": 2.0}
    assert petpower.agony(f, 0) == 1 < petpower.agony(f, petpower.AGONY_TIME / 2) < petpower.agony(f, petpower.AGONY_TIME) == 3.0
    assert petpower.agony(f, 10 * petpower.AGONY_TIME) == 3.0 and petpower.agony({}, 5) == petpower.agony(None, 5) == 1.0
    st, target = state(velocidade=900), arena(FOE, state(2, vida=9000))
    for base in ({"bleed": .2}, {"bleed": .2, "wounds": 1}):
        plain, grown = (pain(duel(arena(ROW, st, rule), target)["shots"]) for rule in (base, base | f))
        assert grown > 1.3 * plain > 0
    plain, grown = (defense(st, rule, level=90)["post_stats"][0]["sangria"] for rule in ({"bleed": .2}, {"bleed": .2} | f))
    assert grown > plain > 0


def test_the_devourer_tooth_cuts_the_cure_of_who_it_bites():
    """O Dente do Devorador nos três campos: o rival, o monstrinho e o chefão que ele fere se curam menos."""
    st, healer = state(), arena(FOE, state(2, vida=6000), {"regen": .003})
    whole, cut = (cured(duel(arena(ROW, st, rule), healer), 1) for rule in ({}, {"scar": .5}))
    assert 0 < cut < .8 * whole
    # o iéti da Geleira fecha as feridas: com o Dente, o mesmo bichinho derruba mais
    fallen = [sum(defense(st, rule, place="geleira", level=n)["kills"] for n in (150, 200, 250)) for rule in ({}, {"scar": 1.0})]
    assert fallen[1] > fallen[0]
    log = boss("praia", {"scar": .5}, pets=3)["log"]
    assert log["cura cortada pelo Dente"] > 0 and not boss("praia", {}, pets=3)["log"]["cura cortada pelo Dente"]


def test_the_price_of_the_tooth_and_of_the_collar_is_in_the_cure_of_who_wears_them():
    """O preço: com a Coleira da Fome nada cura quem a veste, nos três campos; o Dente do Devorador corta parte da cura dele também, e
    mais na Arena."""
    st, heal = state(vida=2000), {"regen": .002, "lifesteal": .02, "spell_heal": .02}
    foe = arena(FOE, state(2, vida=4000, forca=1500))

    def heals(key):
        return [[cured(duel(arena(ROW, st, heal, items), foe), 0), defense(st, heal, items=items)["post_stats"][0].get("cura", 0.0),
                 boss("praca", heal, items=items)["pets"][0]["healed"]] for items in (worn(key, "nenhum"), worn(key))]

    whole, none = heals("coleira_fome")
    assert all(whole) and none == [0, 0, 0]
    whole, part = heals("dente_devorador")
    assert 0 < part[0] < .8 * whole[0] and 0 < part[2] < whole[2]
    here, there = arena(ROW, st, items=worn("dente_devorador")), petdefense.fighter(ROW, st, worn("dente_devorador"), T0, True, "praca")
    assert here["mend"] < there["mend"] < 1 and here["mend"] == 1 - here["hollow"]


def test_the_hungry_collar_hits_harder_with_less_health():
    """A Coleira da Fome: com a vida cheia, o golpe de sempre; quanto menos vida, mais forte."""
    f = {"pact": 1.0}
    assert petpower.fierce(f, 100, 100) == 1 < petpower.fierce(f, 50, 100) < petpower.fierce(f, 0, 100) == 2
    assert petpower.fierce({}, 1, 100) == 1 and petpower.fierce(f, 5, 0) == 1
    # na luta: os últimos golpes, já com pouca vida, saem mais fortes que os primeiros
    late = {}
    for rule in ("sem", "com"):
        blows = hits(duel(arena(ROW, state(vida=900), f if rule == "com" else {}), arena(FOE, state(2, forca=900, vida=9000)), limit=60), 0, 1, (0,))
        late[rule] = mean(blows[-4:]) / mean(blows[:4])
    assert late["com"] > 1.3 * late["sem"]


# --- os dois elementos ----------------------------------------------------------------------------------------------------


def test_the_slime_gloves_go_through_the_shell_of_the_kin_and_only_of_the_kin():
    """As Luvas de Gosma: contra quem é de um dos dois elementos dele, a defesa, a guarda e os espinhos não seguram o golpe. Contra os
    outros, a luta é a mesma."""
    mine = state() | {"element2": "rocha"}
    rule = {"kin_pierce": .75}

    def blow(element, rule):
        foe = arena(FOE | {"element": element}, state(2, vida=9000, defesa=3000), {"guard": .4})
        return mean(hits(duel(arena(ROW, mine, rule), foe), 0, 1, (0,)))

    assert blow("folha", rule) > 1.3 * blow("folha", {})  # o primeiro elemento
    assert blow("rocha", rule) > 1.3 * blow("rocha", {})  # e o segundo
    assert blow("mare", rule) == blow("mare", {})  # os outros não mudam

    def pricked(rule):
        fight = duel(arena(ROW, mine, rule), arena(FOE, state(2, vida=9000), {"thorns": .5}))
        return sum(hits(fight, 1, 0, (9,))) / sum(hits(fight, 0, 1, (0, 1, 8)))

    assert pricked(rule) < .5 * pricked({})
    assert petpower.kin({"element": "mare", "element2": None}, None) is False  # quem não tem elemento não é parente de ninguém


def test_the_slime_gloves_go_through_the_shell_of_the_kin_in_the_defense_and_with_the_bosses():
    st = state() | {"element2": "rocha"}
    row = ROW | {"element": "mare"}

    def shot(rule):  # o Golem da Pedreira é de rocha, o segundo elemento dele, e tem a defesa mais alta dos doze
        shots = [s[4] for s in boss("pedreira", rule, element="mare", element2="rocha")["replay"]["shots"] if s[3] == 0]
        return sum(shots) / len(shots)

    assert shot({"kin_pierce": 1.0}) > 1.1 * shot({})
    beetle = [petdefense.simulate("pedreira", 60, [petdefense.fighter(row, st, [], T0, True, "pedreira") | rule], record=True)["post_stats"][0]["golpe"]
              for rule in ({}, {"kin_pierce": 1.0})]
    assert beetle[1] != beetle[0]


def test_the_griffin_paws_hold_the_power_of_the_kin_and_open_to_the_others():
    """As Patas do Grifo e os Óculos de Obsidiana: o poder de quem é de um dos dois elementos pega menos; o dos outros, mais."""
    paws, glasses = {"element": "folha", "element2": "rocha", "kin_ward": .5, "spell_open": .2}, {"element": "folha", "element2": None, "spell_open": .15}
    assert petpower.warded(paws, "folha") == petpower.warded(paws, "rocha") == .5 and petpower.warded(paws, "brasa") == 1.2
    assert petpower.warded(glasses, "folha") == petpower.warded(glasses, "brasa") == 1.15 and petpower.warded({"element": "folha", "element2": None}, "folha") == 1
    mine = state(vida=9000) | {"element2": "rocha"}

    def power(element, rule):
        caster = arena(FOE | {"element": element}, state(2, inteligencia=3000, vida=9000))
        return mean(hits(duel(arena(ROW, mine, rule), caster), 1, 0, (2,)))

    rule = {"kin_ward": .5, "spell_open": .2}
    assert power("folha", rule) < .7 * power("folha", {}) and power("rocha", rule) < .7 * power("rocha", {})
    assert power("sombra", rule) > 1.1 * power("sombra", {})


def test_the_obsidian_glasses_turn_part_of_the_crits_into_plain_blows():
    st, sharp = state(vida=9000), state(2, destreza=5000, vida=9000)

    def crits(rule):
        fights = [duel(arena(ROW, st, rule), arena(FOE, sharp), k) for k in range(3)]
        return sum(len(hits(f, 1, 0, (1,))) for f in fights) / sum(len(hits(f, 1, 0, (0, 1))) for f in fights)

    assert crits({"no_crit": 1.0}) == 0 < crits({"no_crit": .5}) < .75 * crits({})


# --- o tanque: a guarda do avesso e a casca que cura ----------------------------------------------------------------------


def test_the_mammoth_blanket_holds_the_power_and_lets_the_blow_in():
    """A Manta do Mamute vira a guarda do avesso, na ficha e na luta: segura o poder e deixa o golpe entrar."""
    st = state(talents=("casca",) * 5 + ("espinhos",) * 3, vida=9000)
    plain, inside = arena(ROW, st), arena(ROW, st, items=worn("manta_mamute"))
    assert inside["guard"] == 0 < plain["guard"] and inside["turned"] > plain["guard"] and inside["thorns"] < plain["thorns"]
    assert petarena.power_guard(inside) > petarena.power_guard(plain)
    assert petdefense.fighter(ROW, st, worn("manta_mamute"), T0, True, "praca")["guard"] == 0
    assert petreunion.brawler(ROW, st, worn("manta_mamute"), T0, "praca")["turned"] == pytest.approx(inside["turned"])

    def taken(f, kinds, **stats):
        return mean(hits(duel(f, arena(FOE, state(2, vida=9000, **stats)), limit=60), 1, 0, kinds))

    rule = {k: inside.get(k, 0.0) for k in ("guard", "turned", "thorns")}  # só a guarda, sem as forças da peça
    turned = plain | rule | {"hp_max": plain["hp_max"]}
    assert taken(turned, (2,), inteligencia=3000) < .9 * taken(plain, (2,), inteligencia=3000)
    assert taken(turned, (0, 1), forca=2000, velocidade=900) > 1.1 * taken(plain, (0, 1), forca=2000, velocidade=900)


def test_the_turtle_shell_heals_part_of_what_the_carapace_held(monkeypatch):
    """A Casca de Tartaruga: a habilidade Carapaça cura parte do que segurou, nos três campos. Sem a habilidade, não faz nada."""
    monkeypatch.setitem(petpower.V2, "decide", "sempre")  # a habilidade sai assim que volta
    skin = [k for k in ("casca", "vigor", "espinhos", "provocar", "gelo", "guarda_arcana") for _ in range(5)]
    shell, other = (state(talents=skin, vida=1200) | {"ability": key} for key in ("carapaca", "investida"))
    still = {"regen": 0.0, "lifesteal": 0.0, "recover_control": 0.0}  # sem as outras curas dele: a única é a da casca

    def in_the_arena(st, rule):
        replay = duel(arena(ROW, st, still | rule), arena(FOE, state(2, forca=1500, vida=3000)))
        return cured(replay, 0), sum(s[4] for s in replay["skills"] if s[1] == 0 and s[2] == "carapaca" and len(s) > 4)

    healed, held = in_the_arena(shell, {"shell_heal": .5})
    assert 0 < healed <= .5 * held + 1 and in_the_arena(shell, {})[0] == 0 == in_the_arena(other, {"shell_heal": .5})[0]
    none, some = (defense(shell, still | rule, level=90)["post_stats"][0].get("cura", 0.0) for rule in ({}, {"shell_heal": .5}))
    assert none == 0 < some

    def with_the_boss(rule):  # o Dragão: ele bate forte em quem está sozinho
        p = petreunion.brawler(ROW, shell, [], T0, "vulcao") | {"awake": True, "pet": 1} | still | rule
        return meet("vulcao", [p])["pets"][0]["healed"]

    assert with_the_boss({"shell_heal": .5}) > with_the_boss({}) == 0


def test_the_hungry_eyes_eat_the_fall_of_a_rival_in_reach():
    """Os Olhos da Sombra Faminta: quando um rival cai ao alcance dele, ele se cura e a garra enche. A queda longe não alimenta."""
    st = state(forca=2000, vida=2000)
    weak = [arena(FOE | {"id": 2 + k, "seed": 8 + k}, state(2 + k, vida=100)) for k in range(3)]

    def fed(rule):
        replay = petarena.brawl([arena(ROW, st, rule)] + [dict(w) for w in weak], [0, 1, 1, 1], T0, 1)[1]
        return cured(replay, 0), [d[1] for d in replay["downs"]]

    (none, _), (some, falls) = fed({}), fed({"hunger": .3})
    assert {1, 2, 3} & set(falls) and some > none == 0


# --- a conta da sala: o preço e o prêmio de uma peça são de quem a veste --------------------------------------------------


def test_the_reunion_sees_the_wounds_that_add_up():
    """A Reunião mede cada um pela ficha (`petreunion.tame`), e a ferida que soma é dano como outro: quem a abre entra pesando mais, e
    com a dor que cresce, mais ainda. Sem isto, três golpes com as Pinças e o Chapéu a encurtavam quase pela metade."""
    plain = petreunion.brawler(ROW, state(talents=("sangria",)), [], T0, "praca", False)
    wounds = plain | {"wounds": 1}
    assert petreunion.tame(wounds | {"agony": 2.0}) < petreunion.tame(wounds) < petreunion.tame(plain)


def test_who_fights_with_wounds_stays_in_the_sight_of_who_hunts_the_biggest_threat():
    """O Sapo-rei joga a língua em quem mais ameaça: o que a ferida tira conta para quem a abriu, como o golpe."""
    row, st, base = AB.make(5, element="mare", level=120)
    one = petreunion.brawler(row, st, base, AB.NOW, "pantano") | {"awake": True, "pet": 1}
    team = [one | {"wounds": 1, "bleed": 3.0}, one | {"pet": 2}]  # os dois iguais: só um luta de ferida, e ela tira mais que o golpe
    chosen = [h[3][0][0] for h in meet("pantano", team)["replay"]["hits"] if h[2] == "lingua"]
    assert len(chosen) >= 6 and chosen.count(0) > 3 * chosen.count(1)


def test_the_turned_guard_also_holds_the_sting():
    """O ferrão do Escorpião-rei é veneno, e não golpe: a guarda do avesso (a Manta do Mamute) o segura."""
    def venom(rule):
        return boss("dunas", {"guard": 0.0} | rule)["log"].get("dano:veneno", 0.0)

    assert venom({"turned": .6}) < .6 * venom({})


def test_the_price_of_the_hungry_collar_is_only_of_who_wears_it():
    """O chefão bate pela vida do bichinho do meio da sala: a que a Coleira da Fome tira não o deixa mais fraco. E, na Reunião, a raiva
    dela entra pela conta côncava, como o resto do dano de cada um."""
    st = state(talents=("vigor",) * 3)
    team = lambda effect: [petreunion.brawler(ROW, st, worn("coleira_fome", effect), T0, "praca") | {"awake": True, "pet": 1}]  # noqa: E731
    plain, hungry = team("nenhum"), team("coleira_fome")
    assert hungry[0]["hp_max"] < .75 * plain[0]["hp_max"]
    assert meet("praca", hungry)["mid"] == pytest.approx(meet("praca", plain)["mid"], rel=.02)

    def dealt(rule):
        return boss("vulcao", {"hp_max": 400.0} | rule)["pets"][0]["dealt"][0]

    assert dealt({"tame": 1.0}) == dealt({}) < dealt({"pact": 1.0, "tame": 1.0}) < dealt({"pact": 1.0})
