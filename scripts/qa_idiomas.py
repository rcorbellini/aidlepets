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


def run(root, port):
    url = f"http://127.0.0.1:{port}"
    tokens = json.loads((root / "tokens.json").read_text())
    errors = []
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
                expect(album).to_contain_text("All milestones")
                expect(album.locator(".petalbumgroup")).to_have_count(6)
                expect(album.locator('[data-pet-fold="album-folha"] > summary')).to_contain_text("Leaf")
                expect(album.get_by_role("button", name="About species research")).to_be_visible()
                album.evaluate("el => el.scrollIntoView({block: 'center'})")
                check(page, root, "album-en-" + tag)
                for section in ("dex-especies", "dex-marcos", "album-raio", "album-ajuda"):
                    album.locator(f'[data-pet-fold="{section}"] > summary').click()
                expect(album.locator(".petdexcell")).to_have_count(63)
                expect(album.locator(".petdexcell.made").first).to_have_attribute("aria-label", re.compile("Research"))
                expect(album.locator('[data-pet-fold="dex-marcos"]')).to_contain_text("Shiny Charm")
                expect(album.locator('[data-pet-fold="album-ajuda"]')).to_contain_text("An adult pet")
                check(page, root, "album-aberto-en-" + tag)
                page.locator("#app .language").click()
                expect(album.locator('[data-pet-fold="dex-marcos"]')).to_have_attribute("open", "")
                expect(album).to_contain_text("Todos os marcos")
                expect(album.locator('[data-pet-fold="album-ajuda"] p')).to_be_visible()
                expect(album).to_contain_text("Cada forma rara")
                album.locator('[data-pet-fold="album-raio"]').scroll_into_view_if_needed()
                check(page, root, "album-pt-" + tag)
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
