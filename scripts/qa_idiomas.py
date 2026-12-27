"""Confere os dois idiomas no qa_server local, sem conta de produção.

uv run -q --with playwright python scripts/qa_idiomas.py /tmp/qa --port 8765
"""

import argparse
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def check(page, folder, name):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), name
    page.screenshot(path=folder / f"{name}.png")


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
                    if mode == "ficha":
                        expect(column.locator(".petaxes")).to_contain_text("Courage")
                        expect(column.locator(".petbond")).to_contain_text("Trust")
                    if mode == "treino":
                        expect(column).to_contain_text("Defense right now")
                    column.scroll_into_view_if_needed()
                    check(page, root, mode + "-en-" + tag)
                    page.locator("#app .language").click()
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
