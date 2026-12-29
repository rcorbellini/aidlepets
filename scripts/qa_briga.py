"""Monta uma briga no servidor de QA, para ver os monstrinhos atacando: eles cercam o primeiro bichinho e mordem de 1,5 em 1,5 s.

    uv run -q --with playwright python scripts/qa_briga.py PASTA_DO_QA bosque bosque.gosma,bosque.morcego:brasa:gigante
    uv run -q --with playwright python scripts/qa_briga.py PASTA_DO_QA vulcao vulcao.tatu --saida briga.gif --quadros 24
    uv run -q --with playwright python scripts/qa_briga.py PASTA_DO_QA forte tatu,lesma --recorte 20,60,148,130 --calmo

Cada bicho é `chave[:elemento[:jeito]]`, com a chave de docs/cenas/monstros/receita.json. A página é a de verdade: só a rodada da
defesa é trocada, e o relógio dela anda na mão. No Forte, quem apanha é o cristal. Sai de dia e sem a neve do Natal. Em .png é a
folha, com os quadros lado a lado; em .gif, a briga andando. A pasta do QA precisa de um bichinho nascido.
"""

import argparse
import base64
import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
from qa_scene import put
from qa_shots import COOKIE, session

# A rodada montada: todos vivos, sem tiro nem poder, cada um com a mordida no seu tempo.
SETUP = """beasts => {
  const D = PET.def, place = D.data.place, rp = structuredClone(D.data.replay), lanes = petRoad(PET.layout.W, place).lanes?.length || 1, fort = PET_FORTS.has(place);
  rp.tracks = beasts.map((beast, i) => {
    const [key, element, mod] = beast.split(':');
    return { id: i + 1, kind: key.split('.').at(-1), species: key, element: element || null, mod: mod || null, lane: Math.round(i * lanes / beasts.length) % lanes, hp: 10, keys: [[0, 20], [1.2, 88], [60, 88]], end: 60, fate: 'caiu', fx: [], lives: 1 };
  });
  const bites = rp.tracks.flatMap(m => Array.from({ length: 25 }, (_, k) => [+(2 + m.id * .37 % 1.4 + k * 1.5).toFixed(2), m.id, 0, 3])).sort((a, b) => a[0] - b[0]);
  Object.assign(rp, { shots: [], powers_log: [], combos_log: [], boss_log: [], skills: [], support: [], arms: null, charge: null, bites: fort ? [] : bites, core_log: fort ? bites.map(([t, id]) => [t, id, 1]) : [], hunter_paths: [[[0, 4, 46]]], post_downs: (rp.post_downs || []).map(() => null) });
  Object.assign(D, { hp: new Map(), shot: 0, last: 1e9 }); D.data.replay = rp;
}"""
# O relógio na mão, sem a rede e sem a camada que corre sozinha: o golpe sai na foto.
FREEZE = "() => { clearInterval(PET.timer); PET.timer = 1; window.qaTime = 0; petDefTime = () => window.qaTime; petLive = () => false; loadDefense = async () => {}; }"
CLOCK = "Date.prototype.getUTCHours = () => %d"
FRAME = "t => { window.qaTime = t; PET.tick++; petFrame(); return document.querySelector('#pet-scene').toDataURL(); }"


def no_snow(route) -> None:
    got = route.fetch()
    route.fulfill(response=got, json={**got.json(), "natal": None})


def run(a) -> None:
    token, url = session(a.root, "boss")
    put(a.root, a.lugar)
    errors, frames = [], []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        context = browser.new_context(viewport={"width": 390, "height": 970}, device_scale_factor=2, reduced_motion="reduce" if a.calmo else "no-preference")
        context.add_cookies([{"name": COOKIE, "value": token, "url": url}])
        context.add_init_script(CLOCK % (1 if a.noite else 13))
        page = context.new_page()
        page.route("**/api/pet", no_snow)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url + "/#/inicio/bichinho", wait_until="domcontentloaded")
        page.wait_for_function("k => PET.layout?.key === k && !!PET.layout.scene && PET.def?.place === k && !!PET.def.data.replay", arg=a.lugar, timeout=30000)
        page.evaluate(FREEZE)
        page.evaluate(SETUP, a.bichos.split(","))
        page.evaluate(FRAME, 1)  # pede as folhas dos bichos
        page.wait_for_function("keys => keys.every(k => petMobs.sheet(petMobs.bichos[k].f)) && petMobs.sheet('golpes')", arg=[b.split(":")[0] for b in a.bichos.split(",")], timeout=20000)
        page.wait_for_function("() => [...PET.actors.values()].every(a => petRig.painted(a.sprite))", timeout=30000)
        for i in range(a.quadros):
            raw = page.evaluate(FRAME, a.de + i * a.passo)
            frames.append(Image.open(io.BytesIO(base64.b64decode(raw.split(",")[1]))).convert("RGB"))
        errors += page.evaluate("[...PET_DRAW_ERR]")
        browser.close()
    if a.recorte:
        x, y, w, h = (v * frames[0].width / 188 for v in a.recorte)
        frames = [f.crop((round(x), round(y), round(x + w), round(y + h))) for f in frames]
    if a.saida.suffix == ".gif":
        frames[0].save(a.saida, save_all=True, append_images=frames[1:], duration=round(a.passo * 1000), loop=0)
    else:
        w, h = frames[0].size
        sheet = Image.new("RGB", (min(a.quadros, 6) * (w + 4), -(-a.quadros // 6) * (h + 4)))
        for i, frame in enumerate(frames):
            sheet.paste(frame, (i % 6 * (w + 4), i // 6 * (h + 4)))
        sheet.save(a.saida)
    print(a.saida)
    assert not errors, errors


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("root", type=Path, help="pasta do servidor de QA")
    p.add_argument("lugar")
    p.add_argument("bichos", help="chave[:elemento[:jeito]], separados por vírgula")
    p.add_argument("--de", type=float, default=2, help="o segundo da rodada em que a filmagem começa")
    p.add_argument("--passo", type=float, default=.125, help="os segundos entre um quadro e outro")
    p.add_argument("--quadros", type=int, default=12)
    p.add_argument("--recorte", type=lambda s: [float(v) for v in s.split(",")], default=[30, 150, 130, 110], help="x,y,largura,altura em unidades da cena")
    p.add_argument("--calmo", action="store_true", help='com "reduzir movimento"')
    p.add_argument("--noite", action="store_true")
    p.add_argument("--saida", type=Path, default=Path("briga.png"))
    run(p.parse_args())
