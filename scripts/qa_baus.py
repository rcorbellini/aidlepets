"""Confere a ficha de dois baús com o qa_server no ar.

uv run --with playwright python scripts/qa_baus.py PASTA_DO_QA
"""

import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8765"
SHEET = """() => {
  const g = {name:'Cachecol de cobre do Raio', kind:'amuleto', kind_label:'Amuleto', shape:1,
    colors:['#dd8844','#ffffff','#884422'], rarity:'incomum', rarity_label:'Incomum', level:190, part:'Pescoço', upgrade:true};
  const ch = {kind:'defesa', at:Date.now()/1000-700, until:Date.now()/1000, row:[{icon:'moeda', n:4867, label:'moedas'}],
    gear:[], looks:[], relics:[], levels:157, from:717, to:873};
  const gear = ['comum','incomum','raro','epico','lendario'].map((rarity,i) => ({...g, id:i+1, pet_id:i===4 ? 5 : null, rarity}));
  const dusted = Array.from({length:12}, (_,i) => ({...g, new:i%2===0}));
  petLootSheet('praca', [{...ch, kind:'ladrao', n:8}, {...ch, gear, gone:16, dusted}]);
}"""


def check(browser, folder, width, theme):
    page = browser.new_page(viewport={"width": width, "height": 850}, color_scheme=theme, has_touch=width < 500)
    token = json.loads((folder / "tokens.json").read_text())["boss"]
    page.context.add_cookies([{"name": "cardline_sessao", "value": token, "url": URL}])
    page.goto(URL)
    page.evaluate(SHEET)
    losses = page.locator(".petlootlosses li")
    assert losses.count() == 12 and not losses.first.is_visible()
    assert page.locator(".petloot + p").inner_text().startswith("Já está")
    assert page.locator(".petloot .petchesttile").count() == 5
    assert page.locator("[data-pet-loot-pick]:checked").count() == 4  # a quinta peça está vestida
    page.locator("[data-pet-loot-gear]").scroll_into_view_if_needed()
    page.screenshot(path=folder / f"baus-{width}-{theme}.png", animations="disabled")
    for tile in page.locator("label.petchesttile").all():
        tile.click()
    assert page.locator("[data-pet-loot-scrap]").is_disabled()
    info = page.locator(".petlootlosses .infobtn")
    info.tap() if width < 500 else info.click()
    assert losses.last.is_visible()
    assert page.locator("#dlg").evaluate("e => e.scrollWidth <= e.clientWidth")
    page.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        chrome = pw.chromium.launch(channel="chrome")
        for size in (320, 390, 1200):
            for mode in ("dark", "light"):
                check(chrome, Path(sys.argv[1]), size, mode)
        chrome.close()
