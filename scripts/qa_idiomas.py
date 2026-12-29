"""Confere os dois idiomas no qa_server local, sem conta de produção.

uv run -q --with playwright python scripts/qa_idiomas.py /tmp/qa --port 8765
"""

import argparse
import json
import re
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def check(page, folder, name):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), name
    page.screenshot(path=folder / f"{name}.png")


def check_coach(page, column, root, tag):
    build = column.locator('[data-pet-fold^="build-"]')
    build.locator("summary").click()
    for text in ("Damage per second", "Critical chance", "Power interval", "Strike damage blocked", "HP"):
        expect(build).to_contain_text(text)
    build.evaluate("el => el.scrollIntoView({block: 'center'})")
    check(page, root, "build-en-" + tag)
    page.locator("#app .language").click()
    expect(build).to_have_attribute("open", "")
    expect(build).to_contain_text("O crítico multiplica por")
    page.locator("#app .language").click()
    build.locator("summary").click()
    dialog = page.locator("#dlg .petfight")
    meter = dialog.locator("#pet-meter")
    # Com movimento reduzido, a rodada já abre no fim. Confira também a narração e a ida ao placar.
    page.emulate_media(reduced_motion="no-preference")
    for mode, title, stat in (("ataque", "Attack practice", "Damage per hit"), ("defesa", "Defense practice", "Strikes guarded")):
        with page.expect_request("**/api/pet/spar") as req:
            column.locator(f'[data-pet-spar="{mode}"]').click()
        assert req.value.post_data_json == {"mode": mode}
        expect(dialog.locator("h2")).to_contain_text(title)
        expect(dialog.locator("#pet-fightskip")).to_have_text("Skip")
        expect(dialog).to_contain_text("Sparring costs nothing")
        expect(meter).to_contain_text(stat)
        expect(meter).not_to_contain_text("Golpe")
        dialog.locator("#pet-fightskip").click()
        expect(dialog.locator("#pet-fightskip")).to_have_text("Watch again")
        expect(dialog.locator("#pet-fightagain")).to_have_text("Another round")
        expect(dialog.locator("#pet-fightline")).to_contain_text(re.compile(r"Round over|lasted all|fell after"))
        assert page.locator("#dlg").evaluate("d => d.scrollWidth <= d.clientWidth"), tag
        assert meter.locator(".petmeterparts small, .petmetertile > small").evaluate_all(
            "labels => labels.every(el => el.scrollWidth <= el.clientWidth)"), tag
        meter.evaluate("el => el.scrollIntoView({block: 'center'})")
        check(page, root, "professor-" + mode + "-en-" + tag)
        dialog.locator("#pet-fightskip").click()
        expect(dialog.locator("#pet-fightskip")).to_have_text("Skip")
        dialog.locator("[data-close]").click()
    page.emulate_media(reduced_motion="reduce")
    page.locator("#app .language").click()
    column.locator('[data-pet-spar="ataque"]').click()
    expect(meter).to_contain_text("Dano por golpe")
    expect(dialog.locator("#pet-fightskip")).to_have_text("Ver de novo")
    dialog.locator("[data-close]").click()
    page.locator("#app .language").click()


def check_market(page, root, tag):
    # A feira de uma conta nova só vende comida comum. Mostre no ensaio também a cota esgotada de nível 9.
    from cardline import pet

    foods = {
        "pimenta_dragao": ("Dragon pepper", 31, "gosta"),
        "alga_lunar": ("Moon seaweed", 55, "adora"),
        "fruta_estrela": ("Star fruit", 59, "adora"),
        "mel_trovao": ("Thunder honey", 4, "gosta"),
    }

    def with_rare_food(route):
        response = route.fetch()
        market = response.json()
        grocer = next(st for st in market["stalls"] if st["key"] == "quitanda")
        grocer["items"] = [x for x in grocer["items"] if x["key"] not in foods]
        for key, (_, n, taste) in foods.items():
            item = pet.ITEMS[key]
            grocer["items"].append(dict(key=key, label=item["label"], text=item["text"], rarity=item["rarity"],
                                        n=n, daily=4, left=0, taste=taste, sold=True))
        route.fulfill(response=response, json=market)

    page.route("**/api/pet/feira", with_rare_food)
    dlg = page.locator("#dlg")
    for english in (True, False):
        page.locator("[data-pet-shop]:visible").first.click()
        dlg.locator('[data-stall="quitanda"]').click()
        rows = dlg.locator(".petshoplist").first.locator("li")
        for key, (name, n, taste) in foods.items():
            food = rows.filter(has_text=name if english else pet.ITEMS[key]["label"])
            expect(food).to_have_count(1)
            preference = "likes it" if taste == "gosta" else "loves it"
            expect(food).to_contain_text(f"Owned: {n} · {preference}" if english else f"tem {n} · ele {taste}")
            expect(food).to_contain_text("0 of 4 left today" if english else "0 de 4 hoje")
            expect(food).to_contain_text("Back tomorrow" if english else "amanhã tem")
            expect(food.locator("[data-buy]")).to_have_count(0)
        pepper = rows.filter(has_text="Dragon pepper" if english else "Pimenta-dragão")
        expect(pepper).to_contain_text("Boosts Ember affinity" if english else "Muita afinidade com a Brasa")
        pepper.evaluate("el => el.scrollIntoView({block: 'start'})")
        check(page, root, ("feira-en-" if english else "feira-pt-") + tag)
        for key, en, pt in (("boticario", "Elixirs", "Elixires"), ("atelie", "Larger chest", "Baú maior"),
                            ("ferreiro", "Bond horn", "Berrante de laço")):
            dlg.locator(f'[data-stall="{key}"]').click()
            expect(dlg).to_contain_text(en if english else pt)
            assert dlg.evaluate("d => d.scrollWidth <= d.clientWidth + 1"), (key, tag)
        dlg.locator("[data-close]").click()
        page.locator("#app .language").click()
    page.unroute("**/api/pet/feira", with_rare_food)


def check_lair(page, column, root, tag):
    # Mostre o covil do Vulcão sem mover o bichinho nem pagar um chamado.
    from cardline import petgear, petlair

    def at_volcano(route):
        response = route.fetch()
        data = response.json()
        for boss in data["bosses"]:
            boss["here"] = boss["place"] == "vulcao"
            if boss["here"]:
                boss["relic"].update(stars=3, need=petlair.star_cost(3), text=petgear.relic_text(boss["key"], 3))
        route.fulfill(response=response, json=data)

    page.route("**/api/pet/lair", at_volcano)
    column.locator('[data-petsub="chefao"]').first.click()
    lair = column.locator(".petlair")
    expect(lair.locator(".petlairhead")).to_contain_text("Ember Dragon")
    expect(lair).to_contain_text("This week’s mechanics")
    expect(lair).to_contain_text("Queen of the Twelve")
    expect(lair.locator(".petlairrelic").first.locator("[data-info]")).to_have_attribute("data-info", re.compile("At 3 stars"))
    lair.locator("[data-pet-aff]").first.click()
    expect(lair.locator(".petlairafftext")).to_be_visible()
    lair.locator('[data-pet-fold$=":lista"] summary').click()
    expect(lair.locator(".petlairlist")).to_contain_text("Slime Matriarch")
    tier = lair.locator("[data-pet-lair]:enabled").first
    if tier.count():
        tier.click()
        expect(page.locator("#petlair-confirm-title")).to_contain_text("Summon at tier")
        page.locator("[data-lair-cancel]").click()
    lair.evaluate("el => el.scrollIntoView({block: 'start'})")
    check(page, root, "covil-en-" + tag)
    page.locator("#app .language").click()
    expect(lair.locator(".petlairhead")).to_contain_text("Dragão de Brasa")
    expect(lair).to_contain_text("Mecânicas da semana")
    page.locator("#app .language").click()
    column.locator('[data-petsub="mapa"]').first.click()
    page.unroute("**/api/pet/lair", at_volcano)


def defense_example():
    # Uma rodada do servidor de verdade, em banco descartável e fora do horário de eventos na Praça.
    from tempfile import TemporaryDirectory

    from cardline import auth, db, pet, petcall, petdefense

    with TemporaryDirectory() as tmp:
        con = db.connect(Path(tmp) / "defesa.db")
        now = 1_800_000_000
        team = (("Corrente", "raio"), ("Brasa", "mare"), ("Miro", "rocha"), ("Lume", "neutro"))
        users = []
        for i, (name, element) in enumerate(team):
            user = auth.upsert_user(con, f"jogador{i}@teste.dev", f"Jogador{i}")
            users.append(user)
            pid = pet.hatch(con, user.id, None, name, now=now - 10)
            with con:
                con.execute("UPDATE pets SET element = ? WHERE id = ?", (element, pid))
                record = petdefense.load(con, user.id, "praca", now)
                petdefense.store(con, record | {"level": 5094, "best": 5093}, now)
            pet.act(con, user.id, "ir", "praca", now=now)
        # As contas que entraram durante a primeira rodada passam a contar na sala na rodada seguinte.
        at = now + petdefense.LEVEL_TIME + 1
        reply = petdefense.view(con, users[0], at)
        profile = pet.view(con, users[0].id, users[0], at)
        preview = petcall.reinforce_preview(con, users[0].id, at)
        con.close()
    data = reply["defense"]
    for member, mood in zip(data["team"], ("Calmo", "Calmo", "Calmo", "Frustrado"), strict=True):
        member["mood"] = mood
    return profile, reply, preview


def check_defense(page, url, root, tag, example):
    profile, reply, preview = example
    # Primeiro, o painel limpo da rodada. Depois, a última derrota e a prévia sem gastar o berrante.
    normal = reply | {"defense": reply["defense"] | {"holding": False, "wall": None}}
    page.route("**/api/pet", lambda route: route.fulfill(json=profile))
    page.route("**/api/pet/defense", lambda route: route.fulfill(json=normal))
    page.goto(url + "/@dono#/inicio/bichinho?aba=lugares")
    page.locator('[data-pettab="lugares"]:visible').first.click()
    column = page.locator('[data-petcol="lugares"]')
    column.locator('[data-petsub="defesa"]').first.click()
    panel = column.locator("section").filter(has=page.locator(".petteam")).last
    expect(panel).to_contain_text("Defesa da Praça")
    expect(panel).to_contain_text("Nível 5.094 · 4 contas")
    expect(panel).to_contain_text("Horda numerosa + Investida rápida + Chefão regenerativo")
    panel.evaluate("el => el.scrollIntoView({block: 'start'})")
    check(page, root, "defesa-pt-" + tag)
    page.locator("#app .language").click()
    for text in ("Town Square Defense", "level 5,094", "Protect the First Egg", "Level 5,094 · 4 accounts",
                 "Tier II", "550 levels higher", "Tier III unlocks at level 6,000", "Level 5,100",
                 "Large horde + Fast charge + Regenerating boss", "Heavy hits interrupt healing", "Level 5,093"):
        expect(panel).to_contain_text(text)
    for text in ("Corrente Chain Lightning · calm", "Brasa Wave · calm · by @", "Tremor · calm", "Star · frustrated"):
        expect(panel.locator(".petteam")).to_contain_text(text)
    panel.evaluate("el => el.scrollIntoView({block: 'start'})")
    check(page, root, "defesa-en-" + tag)
    panel.get_by_role("button", name="About the room", exact=True).click()
    expect(page.locator(".infopop:visible")).to_contain_text("All awake pets here")
    panel.get_by_role("button", name="About the room", exact=True).click()
    monsters = panel.locator('[data-pet-fold="defesa:praca:monstros"]')
    monsters.locator("summary").click()
    expect(monsters).to_contain_text("Slime Matriarch")
    expect(monsters).to_contain_text("immune to their own element")
    expect(monsters).to_contain_text("Corrente’s strikes")
    page.locator("#app .language").click()
    expect(monsters).to_have_attribute("open", "")
    expect(monsters).to_contain_text("Os protegidos não sentem o próprio elemento")
    expect(panel.locator(".petteam")).to_contain_text("Corrente Corrente · calmo")
    page.unroute("**/api/pet/defense")
    page.route("**/api/pet/defense", lambda route: route.fulfill(json=reply))
    page.route("**/api/pet/chamado?defense=true", lambda route: route.fulfill(json=preview))
    page.reload()
    column.locator('[data-petsub="defesa"]').first.click()
    expect(panel).to_contain_text("Parou no nível 5.094")
    page.locator("#app .language").click()
    expect(panel).to_contain_text("Stuck at level 5,094")
    expect(panel).to_contain_text("The room tries again")
    panel.locator('[data-call-open="defense"]').click()
    dialog = page.locator(".petcall")
    expect(dialog).to_contain_text("Call reinforcements")
    expect(dialog).to_contain_text("None of your friends can come right now.")
    expect(dialog).to_contain_text("Buy a Reinforcement horn")
    expect(dialog.locator("[data-call-send]")).to_be_disabled()
    check(page, root, "reforcos-en-" + tag)
    dialog.locator("[data-close]").click()
    page.locator("#app .language").click()
    page.unroute("**/api/pet/defense")
    page.unroute("**/api/pet/chamado?defense=true")
    page.unroute("**/api/pet")


def mind_example():
    # Uma conta nova não tem lutas. Monte o mesmo rascunho, as reprises e as decisões que a API devolve.
    from cardline import petbehavior, petmind

    now = 1_800_000_000
    state = {"mind": {"habits": {"resultado": .4, "solto": .1, "ferido": .1, "parceiro": .1},
                      "night": {"why": "sono", "moved": {"calmo>defende": -.01, "foco>defende": -.02}}}}
    for _ in range(26):
        petmind.draft(state, {"calmo>defende": .001}, "chefoes", now)
    moves = [{"move": key, "t": 8 * i, "sit": sit, "trace": {"calmo>" + key: .1}}
             for i, (key, sit) in enumerate(zip(petmind.BOSS_LABELS, ("solto", "parceiro", "ferido", "solto"), strict=True))]
    for age in (8, 4, 1):
        petmind.remember(state, {"moves": moves}, "chefoes", now - age * 3600, "O chefão")
    petbehavior.note_fight(state, {"arena|defende|ataca|guarda_cansou|1": 2, "arena|hesita|ataca|jeito|0": 1}, now)
    petbehavior.note_learning(state, "reprise", {}, {"calmo>defende": .02}, 1, now, "Guardou distância")
    day = petmind.view(state) | {"teach": petmind.teach_view(state, now)}
    behavior = petbehavior.view(1, None, state, now)
    fid = day["teach"]["fights"][0]["id"]
    taught = petmind.teach(state, fid, 0, "elogio", now, "adulto")
    after = petmind.view(state) | {"teach": petmind.teach_view(state, now)}
    return day, behavior, taught, after


def check_mind(page, url, root, tag, profile, example):
    day, behavior, taught, after = example
    before = profile | {"pet": profile["pet"] | {"mind_day": day}}
    updated = profile | {"pet": profile["pet"] | {"mind_day": after}, "result": {"teach": taught}}
    page.route("**/api/pet", lambda route: route.fulfill(json=before))
    page.route("**/api/pet/comportamento", lambda route: route.fulfill(json=behavior))
    page.route("**/api/pet/ensinar", lambda route: route.fulfill(json=updated))
    page.goto(url + "/@dono#/inicio/bichinho?aba=treino")
    column = page.locator('[data-petcol="treino"]')
    panel = column.locator("section").filter(has=page.locator("[data-pet-brain]")).last
    expect(panel).to_contain_text("Ensinar pela reprise")
    page.locator("#app .language").click()
    for text in ("26 battle lessons", "Calm → Defend grew weaker", "Focused → Defend grew weaker",
                 "Outcome", "expects to win", "Fighting alone", "Badly hurt", "With a partner nearby",
                 "usually pays off", "Teach from replays", "You can teach 3 more lessons today."):
        expect(panel).to_contain_text(text)
    panel.evaluate("el => el.scrollIntoView({block: 'start'})")
    check(page, root, "mente-en-" + tag)
    panel.get_by_role("button", name="How to teach", exact=True).click()
    expect(page.locator(".infopop:visible")).to_contain_text("last 48 hours")
    panel.get_by_role("button", name="How to teach", exact=True).click()
    replays = panel.locator('[data-pet-fold^="reprise:"]')
    expect(replays.locator("summary").filter(has_text="Boss fight")).to_have_count(3)
    replay = replays.first
    replay.locator("summary").click()
    for text in ("Closed in on the boss", "Kept a distance", "badly hurt · 16 s", "Left the combo"):
        expect(replay).to_contain_text(text)
    replay.evaluate("el => el.scrollIntoView({block: 'center'})")
    check(page, root, "reprise-en-" + tag)
    page.locator("#app .language").click()
    expect(replay).to_have_attribute("open", "")
    expect(replay).to_contain_text("Colou no chefão")
    expect(replay).to_contain_text("Corrigir")
    expect(panel).to_contain_text("Calmo leva menos a defender")
    page.locator("#app .language").click()
    with page.expect_request("**/api/pet/ensinar") as request:
        replay.get_by_role("button", name="Praise", exact=True).first.click()
    assert request.value.post_data_json == {"fight": day["teach"]["fights"][0]["id"], "move": 0, "verdict": "elogio"}
    expect(replay).to_contain_text("taught")
    expect(panel).to_contain_text("You can teach 2 more lessons today.")
    expect(page.locator(".petsay.response").first).to_contain_text("You praised Corrente")
    panel.locator("[data-pet-brain]").click()
    expect(panel).to_contain_text("Guard and hold position")
    expect(panel).to_contain_text("1 due to personality")
    expect(panel).to_contain_text("Replay Kept a distance")
    influence = panel.locator('[data-pet-fold="mente-influencia"]')
    influence.locator("summary").click()
    expect(influence).to_contain_text("Every eight seconds")
    page.locator("#app .language").click()
    expect(page.locator(".petsay.response").first).to_contain_text("Você elogiou Corrente")
    expect(influence).to_have_attribute("open", "")
    expect(influence).to_contain_text("O jeito com o chefão")
    for route in ("**/api/pet", "**/api/pet/comportamento", "**/api/pet/ensinar"):
        page.unroute(route)


def talents_example(profile, draft=False):
    # Ficha de nível alto com os quatro atributos de Foco, as duas pedras e as seis escolhas únicas.
    from cardline import pet, petarms, petgear, petpower, pettalents

    state = pet._fresh(dict.fromkeys(pet.STATS, 60), 1_800_000_000, 1)
    tree = pettalents.new_tree()
    state.update(xp=pet.xp_for(557), talent_tree=tree, talents=[], paths={})
    for key in ("foco", "raiz_funda", "canalizar", "vastidao", "eco_arcano", "selo_arcano", "transbordo"):
        state["talents"].extend([key] * 5)
        tree["gates"][key] = dict.fromkeys(pettalents.GATES, "inteligencia")
        if draft:
            break
    if not draft:
        state["talents"].extend(["lancador", "sobrecarga"] + ["firme"] * 2 + ["casca"] * 4)
        tree["gates"].update(firme={"1": "forca"}, casca={"1": "vida", "2": "vida"})
        tree["variants"]["vastidao"] = "area"
        state["paths"] = {str(n): next(iter(g["options"])) for n, g in petpower.PATHS.items()}
    talents = pet._talents_view(state, "folha")
    p = profile["pet"]
    talents["respec"] = p["talents"]["respec"] | {"have": 1}
    state["element2"] = "brasa"
    flip = {"on": False, "lead": "Folha", "second": "Brasa", "have": 1, "level": 100,
            "next": {"element": "brasa", "label": "Brasa", "power": petpower.power("brasa")}}
    power = petpower.power("folha") | {"partners": petpower.partners("folha"),
                                       "done": {"brasa+folha": 2},
                                       "spice": pet._spice_view({"element": "folha"}, state)}
    pet_view = p | {"talents": talents, "element": "folha", "power": power, "avesso": flip, "level": p["level"] | {"n": 557}}
    if draft:
        pet_view["memory"] = {"from": "Foco", "options": [
            {"key": k, "label": petpower.TALENTS[k]["label"], "text": petpower.TALENTS[k]["text"]} for k in ("duplo", "aguia")]}
    else:
        weapon = petarms.roll("avetrovao", 1) | {"id": 3, "pet_id": p["id"], "source": "chefe", "refine": 2}
        pet_view["gear"] = [petgear.describe(weapon)]
    numbers = {t["key"]: {"now": {}, "next": {}} for b in talents["tree"]["branches"] for t in b["talents"]}
    numbers["foco"]["now"]["power"] = [99997, 76865]
    return profile | {"pet": pet_view}, {"pet": p["id"], "base": {}, "talents": numbers}


def check_talents(page, url, root, tag, profile):
    # Reproduz a árvore avançada e uma segunda, com pontos por gastar e a primeira escolha em aberto.
    active, values = talents_example(profile)
    page.route("**/api/pet", lambda route: route.fulfill(json=active))
    page.route("**/api/pet/talentos/valor", lambda route: route.fulfill(json=values))
    page.goto(url + "/@dono#/inicio/bichinho?aba=talentos")
    page.locator('[data-pettab="ficha"]:visible').first.click()
    page.locator('[data-petsub="talentos"]:visible').first.click()
    tree = page.locator(".pettalentpane:visible").first
    detail = tree.locator("#pet-talent-detail")
    tree.locator("#pet-talent-branch-arcano").click()
    tree.locator("#pet-talent-card-foco").click()
    expect(detail).to_contain_text("Arcano · 9 de 9")
    expect(detail).to_contain_text("o poder sai 2 golpes antes")
    expect(detail).to_contain_text("99.997")
    page.locator("#app .language").click()
    for text in ("Focus", "Arcane · 9 of 9", "at ranks II and IV", "powers charge 2 strikes sooner and hit 10% harder",
                 "without", "with", "Power", "99,997", "76,865", "Each completed talent unlocks a one-time choice"):
        expect(detail).to_contain_text(text)
    expect(tree.locator(".ptal-branch")).to_have_text([re.compile(k) for k in ("Striker", "Tank", "Arcane", "Support")])
    # Engloba também descrições de botões e textos recolhidos que não aparecem na captura.
    for branch in active["pet"]["talents"]["tree"]["branches"]:
        for talent in branch["talents"]:
            node = tree.locator("#pet-talent-card-" + talent["key"])
            assert talent["text"] not in node.get_attribute("title"), talent["key"]
    expect(tree.locator(".ptal-ability")).to_contain_text("Arcane skill")
    expect(tree.locator(".ptal-trail")).to_have_attribute("aria-label", "Talent path")
    detail.evaluate("el => el.scrollIntoView({block:'center'})")
    check(page, root, "talentos-en-" + tag)
    for branch, card, name in (("golpe", "aguia", "Eagle Eye"), ("tanque", "gelo", "Icy Skin"),
                               ("suporte", "socorro", "Healing Strike"), ("arcano", "lancador", "Caster")):
        tree.locator("#pet-talent-branch-" + branch).click()
        node = tree.locator("#pet-talent-card-" + card)
        expect(node).to_have_attribute("aria-label", re.compile(name))
        node.click()
        expect(detail.locator("h4")).to_have_text(name)
    expect(detail).to_contain_text("Keystone active")
    tree.locator("#pet-ability-meteoro").click()
    expect(tree.locator(".ptal-ability")).to_contain_text("Use Meteor")
    history = tree.locator('[data-pet-fold="escolhas-unicas"]')
    history.locator("summary").click()
    expect(history).to_contain_text("Other options")
    expect(history.locator("li")).to_have_count(6)
    tree.locator('[data-pet-fold="regras-talentos"] summary').click()
    expect(tree).to_contain_text("All four branches share the same points")
    tree.locator("[data-pet-respec]").click()
    dialog = page.locator("dialog.ask")
    expect(dialog).to_contain_text("Reset Corrente’s talent tree")
    dialog.locator('[data-ask=""]').click()
    power = page.locator('[data-petcol="ficha"] .petpane:visible').filter(has_text="Matching elements double the effect")
    expect(power).to_contain_text("Leaf Resonance")
    expect(power).to_contain_text("2 times")
    expect(power).to_contain_text("Reversal elixir")
    page.locator("#app .language").click()
    expect(detail.locator("h4")).to_have_text("Lançador")
    expect(history).to_have_attribute("open", "")
    expect(tree).to_contain_text("Usar Meteoro")
    check(page, root, "talentos-pt-" + tag)
    active, values = talents_example(profile, draft=True)
    page.reload()
    page.locator('[data-petsub="talentos"]:visible').first.click()
    page.locator("#app .language").click()
    memory = page.locator("#pet-tip .petmemory")
    expect(memory).to_contain_text("A memory of Foco")
    expect(memory).to_contain_text("One in five strikes hits twice")
    memory.locator("[data-pet-memory]").first.click()
    expect(dialog).to_contain_text("Should Corrente remember Double Strike?")
    dialog.locator('[data-ask=""]').click()
    tree.locator("[data-pet-path]").first.click()
    expect(dialog).to_contain_text("for Corrente?")
    dialog.locator('[data-ask=""]').click()
    tree.locator("#pet-talent-branch-golpe").click()
    tree.locator("#pet-talent-card-firme").click()
    for _ in range(2):
        detail.locator("#ptal-go").click()
    expect(detail).to_contain_text("Choose an attribute")
    detail.locator("#ptal-opt-0").click()
    page.locator("#app .language").click()
    expect(tree).to_contain_text("Confirmar 3 pontos")
    page.locator("#app .language").click()
    tree.locator("[data-pet-talent-ok]:visible").last.click()
    expect(dialog).to_contain_text("Spend 3 points on talents?")
    expect(dialog).to_contain_text("Heavy Strike · Rank I, Rank II, +3 Strength")
    check(page, root, "talentos-confirmar-en-" + tag)
    dialog.locator('[data-ask=""]').click()
    tree.locator("#pet-talent-branch-arcano").click()
    tree.locator("#pet-talent-card-vastidao").click()
    for step in ("go", "go", "opt-0", "go", "opt-0", "go"):
        detail.locator("#ptal-" + step).click()
    expect(detail).to_contain_text("Choose a rank V variant")
    expect(detail).to_contain_text("Focused Power")
    page.unroute("**/api/pet")
    page.unroute("**/api/pet/talentos/valor")
    page.locator("#app .language").click()


def check_ranch(page, url, root, tag):
    # A sugestão fica só no navegador. Trocar de idioma precisa preservar o que a pessoa digitou.
    page.goto(url + "/@dono#/inicio/bichinho?aba=cuidar")
    page.locator('[data-pettab="lugares"]:visible').first.click()
    page.locator('[data-petsub="mapa"]:visible').first.click()
    places = page.locator('[data-petcol="lugares"]')
    places.locator('[data-pet-pin="rancho"]').first.click()
    for panel, pt, en in (("bichos", "Descansando na reserva", "Resting in reserve"),
                          ("itens", "Itens do rancho", "Ranch items"),
                          ("ideias", "Caixa de sugestões", "Suggestion box")):
        button = places.locator(f'[data-pet-ranch-panel="{panel}"]')
        if button.get_attribute("aria-expanded") != "true":
            button.click()
        expect(places).to_contain_text(pt)
        if panel == "ideias":
            places.locator("#idea-text").fill("Rancho e Folha")
        page.locator("#app .language").click()
        expect(places).to_contain_text(en)
        expect(places).not_to_contain_text(pt)
        if panel == "bichos":
            expect(places).to_contain_text("Time stands still in reserve")
        elif panel == "itens":
            expect(places).to_contain_text("Capsule machine")
        else:
            expect(places.locator("#idea-text")).to_have_value("Rancho e Folha")
            expect(places.locator("#idea-text")).to_have_attribute("placeholder", "What would make aidlepets better?")
        # O atalho aberto precisa continuar legível, inclusive no tema escuro automático.
        contrast = button.evaluate("""el => {
          const style = getComputedStyle(el);
          const light = rgb => rgb.match(/[0-9]+/g).slice(0, 3).reduce((sum, v, i) => {
            const c = Number(v) / 255;
            const value = c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4;
            return sum + value * [.2126, .7152, .0722][i];
          }, 0);
          const a = light(style.backgroundColor), b = light(style.color);
          return (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
        }""")
        assert contrast >= 4.5, (panel, tag, contrast)
        button.scroll_into_view_if_needed()
        check(page, root, f"rancho-{panel}-en-{tag}")
        page.locator("#app .language").click()
        expect(places).to_contain_text(pt)
    expect(places.locator("#idea-text")).to_have_value("Rancho e Folha")
    places.locator("#idea-text").fill("")


def run(root, port):
    url = f"http://127.0.0.1:{port}"
    tokens = json.loads((root / "tokens.json").read_text())
    errors = []
    example = defense_example()
    mind = mind_example()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        # Com o armazenamento bloqueado ou um idioma desconhecido, comece em inglês e aceite a troca.
        for setup in ("localStorage.setItem('cardline:language', JSON.stringify('es'))",
                      "Object.defineProperty(window, 'localStorage', {get() { throw Error('blocked'); }})"):
            page = browser.new_page(locale="pt-BR")
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.add_init_script(setup)
            page.goto(url)
            expect(page.locator("#ld-command")).to_have_text("Play aidlepets.com")
            page.locator("#login .language").click()
            expect(page.locator("#ld-command")).to_have_text("Jogue aidlepets.com")
            page.close()
        for width in (320, 390, 1200):
            for theme in ("light", "dark"):
                tag = f"{width}-{theme}"
                context = browser.new_context(viewport={"width": width, "height": 900}, color_scheme=theme,
                                              reduced_motion="reduce", locale="pt-BR")
                page = context.new_page()
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.goto(url)
                expect(page.locator("#ld-command")).to_have_text("Play aidlepets.com")
                expect(page.locator("#ld-week li")).to_have_count(4)
                check(page, root, "entrada-en-" + tag)
                page.locator("#login .language").click()
                expect(page.locator("#ld-command")).to_have_text("Jogue aidlepets.com")
                expect(page.locator("#ld-week")).to_contain_text("Noite da Arena")
                page.reload()
                expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
                check(page, root, "entrada-pt-" + tag)
                page.locator("#ld-browser").click()
                page.fill("#agent-name", "Rancho")
                page.locator("#notice .language").click()
                expect(page.locator("#agent-name")).to_have_value("Rancho")
                expect(page.locator("#notice-body form button")).to_have_text("Hatch and pet")
                page.goto(url + "/retomar#" + "z" * 43)
                expect(page.locator("#claim-ranch")).to_have_text("Claim my pet")
                page.locator("#notice .language").click()
                expect(page.locator("#claim-ranch")).to_have_text("Assumir meu bichinho")
                assert page.url == url + "/retomar"
                page.goto(url + "/privacidade")
                expect(page.locator("article:visible h1")).to_have_text("Política de privacidade")
                page.locator(".language").click()
                expect(page.locator("article:visible h1")).to_have_text("Privacy policy")
                check(page, root, "privacidade-en-" + tag)
                page.goto(url + "/nao-existe")
                expect(page.locator("h1")).to_have_text("No pets here")
                page.locator(".language").click()
                expect(page.locator("h1")).to_have_text("Aqui não tem nenhum bichinho")
                context.add_cookies([{"name": "cardline_sessao", "value": tokens["boss"], "url": url}])
                page.goto(url + "/@dono#/inicio/bichinho?aba=cuidar")
                expect(page.locator("#account")).to_be_visible()
                page.locator("#account").click()
                expect(page.locator(".prefs")).to_contain_text("Idioma")
                expect(page.locator('#dlg [data-i18n-data-info="token.info"]')).to_have_attribute(
                    "aria-label", "O que um token de acesso faz")
                page.fill("#token-name", "Rascunho")
                page.locator('.prefs [data-language="en"]').click()
                expect(page.locator("#token-name")).to_have_value("Rascunho")
                expect(page.locator('#dlg [data-i18n-data-info="token.info"]')).to_have_attribute(
                    "aria-label", "How access tokens work")
                expect(page.locator("#token-days-menu")).to_have_text("90 days")
                expect(page.locator(".prefs")).to_contain_text("Language")
                expect(page.locator(".prefs [lang=en]")).to_have_attribute("aria-pressed", "true")
                assert page.locator("#dlg").evaluate("d => d.scrollWidth <= d.clientWidth"), tag
                page.locator(".prefs").scroll_into_view_if_needed()
                check(page, root, "preferencias-en-" + tag)
                page.locator("#dlg button[data-close]").click()
                page.reload()
                expect(page.locator("html")).to_have_attribute("lang", "en")
                expect(page.locator("#pet-scene")).to_be_attached()
                if page.locator("#pet-name").count():
                    page.fill("#pet-name", "Rancho")
                    page.locator("#pet-hatch button").click()
                expect(page.locator(".petcarepane")).to_contain_text("Pet care")
                page.locator('[data-pet-menu="carinho"]').click()
                expect(page.locator(".petcarepane")).to_contain_text("Head rub")
                check(page, root, "jogo-en-" + tag)
                check_market(page, root, tag)
                page.locator("[data-chat-toggle]:visible").first.click()
                expect(page.get_by_role("dialog", name="Pet chat")).to_be_visible()
                page.fill("#pet-chat-text", "Rancho")
                page.locator("[data-chat-close]").click()
                page.locator("#app .language").click()
                expect(page.locator(".petcarepane")).to_contain_text("Cafuné")
                page.locator("[data-chat-toggle]:visible").first.click()
                expect(page.get_by_role("dialog", name="Chat do Bichinho")).to_be_visible()
                expect(page.locator("#pet-chat-text")).to_have_value("Rancho")
                expect(page.locator("#pet-chat-text")).to_have_attribute("placeholder", "Mensagem")
                page.locator("[data-chat-close]").click()
                page.evaluate("window.scrollTo(0, 0)")
                check(page, root, "jogo-pt-" + tag)
                for mode, text in (("treino", "Treino"), ("lugares", "Mapa"), ("ficha", "Ficha")):
                    page.locator(f'[data-pettab="{mode}"]:visible').first.click()
                    column = page.locator(f'[data-petcol="{mode}"]')
                    expect(column).to_contain_text(text)
                    page.locator("#app .language").click()
                    expect(column).to_contain_text({"treino": "Training", "lugares": "Frontier", "ficha": "Stats"}[mode])
                    if mode == "lugares":
                        column.locator('[data-pet-mapview="vale"]').click()
                        column.locator('[data-pet-pin="vulcao"]').click()
                        card = column.locator(".petmapcard")
                        expect(card).to_contain_text("Volcano")
                        expect(card).to_contain_text("Defense rewards")
                        expect(card.locator('[data-pet-mapchip="set"]')).to_contain_text("Striker set")
                        expect(card.locator('[data-pet-mapchip="cai"]')).to_contain_text("Gloves")
                        expect(card.locator('[data-pet-mapchip="defesa"]')).to_have_attribute(
                            "aria-label", re.compile("Defense record|No defense levels"))
                        card.locator('[data-pet-mapchip="set"]').click()
                        expect(card.locator(".petlairafftext")).to_contain_text("pieces")
                        card.locator('[data-pet-mapchip="set"]').click()
                        card.evaluate("el => el.scrollIntoView({block: 'start'})")
                        check(page, root, "vulcao-en-" + tag)
                        page.locator("#app .language").click()
                        expect(card).to_contain_text("Set Golpe")
                        expect(card).to_contain_text("Luvas")
                        page.locator("#app .language").click()
                        # O selo aparece em lugares diferentes nas 48 h antes da Reunião.
                        pin = column.locator("[data-pet-pin]:has(.petpinreu)").first
                        if pin.count():
                            pin.click()
                            reunion = card.locator(".petreunion")
                            expect(reunion).to_contain_text("Reunion of the Children")
                            expect(reunion.locator(".petreubros")).to_contain_text("Healer")
                            expect(reunion).to_contain_text("memory crystal")
                            expect(reunion.locator('[data-pet-reufocus="auto"]')).to_have_attribute(
                                "title", re.compile("Personality"))
                            card.evaluate("el => el.scrollIntoView({block: 'start'})")
                            check(page, root, "reuniao-en-" + tag)
                            page.locator("#app .language").click()
                            expect(reunion).to_contain_text("Reunião dos Filhos")
                            expect(reunion).to_contain_text("Curandeiro")
                            card.evaluate("el => el.scrollIntoView({block: 'start'})")
                            check(page, root, "reuniao-pt-" + tag)
                            page.locator("#app .language").click()
                        check_lair(page, column, root, tag)
                    if mode == "ficha":
                        expect(column.locator(".petaxes")).to_contain_text("Courage")
                        expect(column.locator(".petbond")).to_contain_text("Trust")
                    if mode == "treino":
                        expect(column).to_contain_text("Defense right now")
                        check_coach(page, column, root, tag)
                    column.scroll_into_view_if_needed()
                    check(page, root, mode + "-en-" + tag)
                    page.locator("#app .language").click()
                page.locator('[data-pettab="mais"]:visible').first.click()
                page.locator('[data-petsub="diario"]:visible').first.click()
                diary = page.locator('[data-petcol="mais"] .petdiary')
                if "Rancho nasceu de um ovo do rancho" in diary.inner_text():
                    page.locator("#app .language").click()
                    expect(diary).to_contain_text("Rancho hatched from a ranch egg")
                    expect(diary).not_to_contain_text("ganhou o primeiro equipamento")
                    expect(diary).not_to_contain_text("O Monstrodex chegou")
                    page.locator("#app .language").click()
                    expect(diary).to_contain_text("Rancho nasceu de um ovo do rancho")
                page.locator('[data-petsub="album"]:visible').first.click()
                album = page.locator('[data-petcol="mais"]')
                expect(album).to_contain_text("Formas raras")
                page.locator("#app .language").click()
                expect(album).to_contain_text("Rare forms")
                expect(album.locator("[data-dex-search]")).to_be_visible()
                expect(album.locator(".petalbumgroup")).to_have_count(6)
                expect(album.locator('[data-pet-fold="album-folha"] > summary')).to_contain_text("Leaf")
                expect(album.get_by_role("button", name="About species research")).to_be_visible()
                album.evaluate("el => el.scrollIntoView({block: 'center'})")
                check(page, root, "album-en-" + tag)
                for section in ("dex-marcos", "album-raio", "album-ajuda"):
                    album.locator(f'[data-pet-fold="{section}"] > summary').click()
                expect(album.locator(".petdexcell")).to_have_count(63)
                expect(album.locator(".petdexcell.made").first).to_have_attribute("aria-label", re.compile("Research"))
                expect(album.locator('[data-pet-fold="dex-marcos"]')).to_contain_text("Shiny Charm")
                expect(album.locator('[data-pet-fold="album-ajuda"]')).to_contain_text("An adult pet")
                check(page, root, "album-aberto-en-" + tag)
                page.locator("#app .language").click()
                expect(album.locator('[data-pet-fold="dex-marcos"]')).to_have_attribute("open", "")
                expect(album.locator("[data-dex-filter=made]")).to_have_text("Criadas")
                expect(album.locator('[data-pet-fold="album-ajuda"] p')).to_be_visible()
                expect(album).to_contain_text("Cada forma rara")
                album.locator('[data-pet-fold="album-raio"]').scroll_into_view_if_needed()
                check(page, root, "album-pt-" + tag)
                album.locator(".petdexcell.made").first.click()
                expect(album.locator(".petdexmatrix")).to_contain_text("Brilhante")
                expect(album.locator(".petdexstage canvas")).to_be_visible()
                album.locator('[data-dex-pose="dance"]').click()
                album.locator('[data-dex-age="filhote"]').click()
                expect(album.locator('[data-dex-age="filhote"]')).to_have_attribute("aria-pressed", "true")
                album.locator("[data-dex-back]").click()
                check_defense(page, url, root, tag, example)
                check_mind(page, url, root, tag, example[0], mind)
                check_talents(page, url, root, tag, example[0])
                check_ranch(page, url, root, tag)
                context.add_cookies([{"name": "cardline_sessao", "value": tokens["friend"], "url": url}])
                page.goto(url + "/@dono")
                expect(page.locator("#viewbanner")).to_be_visible()
                page.locator("#app .language").click()
                expect(page.locator("#viewbanner")).to_contain_text("Read only")
                check(page, root, "visita-en-" + tag)
                context.close()
                print(tag, "ok", flush=True)
        browser.close()
    assert not errors, errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    run(args.root, args.port)
