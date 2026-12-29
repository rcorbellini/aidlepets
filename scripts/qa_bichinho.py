"""O bichinho desenhado pelo compositor da própria página (`petRig`), quadro a quadro ou em movimento, para conferir a pintura, o
esqueleto e as ações de uma espécie. Precisa do servidor de teste no ar (`scripts/qa_server.py`).

    uv run -q --with playwright python scripts/qa_bichinho.py /tmp/qa folha.png --especies bolota-raio --acoes walk,attack
    uv run -q --with playwright python scripts/qa_bichinho.py /tmp/qa leva.png --idades filhote,adulto          # todas, paradas
    uv run -q --with playwright python scripts/qa_bichinho.py /tmp/qa taku.gif --especies bolota-raio --acoes idle,attack,hug
    uv run -q --with playwright python scripts/qa_bichinho.py /tmp/qa ouro.png --especies ave --ficha '{"rarity": "lendario"}'

O PNG com `--acoes` traz uma linha por ação e uma coluna por quadro. Com `--resumo`, uma linha por espécie e uma coluna por ação, cada
uma no quadro mais forte (o do golpe, ou o do meio): é a folha para conferir a família inteira. Sem ações, uma casa por espécie e
idade. O GIF anima as mesmas casas. `--especies` aceita o corpo inteiro (`ave`) ou a espécie (`ave-raio`), e `--ficha` é o que é só dele, como em `sprite.rig`.
"""

from __future__ import annotations

import argparse
import base64
import io
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
from qa_shots import COOKIE, session

STAGES = ("filhote", "jovem", "adulto", "veterano")

READY = """async rigs => {
  for (const rig of rigs) for (let i = 0; i < 200 && !petRig.frame({ rig }, 'idle', 0); i++) await new Promise(r => setTimeout(r, 25));
  for (const rig of rigs) for (let i = 0; i < 400 && !petRig.painted({ rig }); i++) await new Promise(r => setTimeout(r, 25));  // a pintura da cena, uma por vez
  await new Promise(r => setTimeout(r, 200));  // o emblema do lendário chega à parte
  return rigs.filter(rig => !petRig.frame({ rig }, 'idle', 0)).map(rig => rig.model);
}"""

DRAW = """({ cells, cols, w, h, zoom, ground }) => {
  const cv = document.createElement('canvas'), c = cv.getContext('2d'), k = 2 * zoom;  // o chão tem dois pixels por unidade; com `--zoom` 2 ou mais, o bichinho tem quatro, como na cena
  cv.width = cols * w * k; cv.height = Math.ceil(cells.length / cols) * h * k;
  c.fillStyle = ground; c.fillRect(0, 0, cv.width, cv.height); c.imageSmoothingEnabled = false; c.scale(k, k); PET_SCENE_CANVASES.set(cv, k);
  cells.forEach(([rig, act, ms, flip, note], i) => {
    const sprite = { rig }, x = i % cols * w + w / 2 - 12, y = Math.floor(i / cols) * h + h - 28, s = petRig.shadow(sprite, act, ms, flip);
    if (s) { c.save(); c.globalAlpha = .24 * s.alpha; c.fillStyle = '#140e28'; c.beginPath(); c.ellipse(x + 12 + s.dx, y + 24, s.r, s.r * .36, 0, 0, 7); c.fill(); c.restore(); }
    petRig.draw(c, sprite, act, ms, x, y, flip);
    if (note) { c.save(); c.scale(1 / k, 1 / k); c.fillStyle = '#1a1420'; c.font = '11px sans-serif'; c.fillText(note, i % cols * w * k + 4, Math.floor(i / cols) * h * k + 12); c.restore(); }
  });
  return cv.toDataURL();
}"""


def picture(url: str) -> Image.Image:
    return Image.open(io.BytesIO(base64.b64decode(url.split(",", 1)[1]))).convert("RGB")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pasta", type=Path, help="a pasta do servidor de teste")
    p.add_argument("saida", type=Path, help="um .png ou um .gif")
    p.add_argument("--especies", default="", help="corpos ou espécies, com vírgula (padrão: todas)")
    p.add_argument("--idades", default="adulto")
    p.add_argument("--acoes", default="", help="as ações do petmoves.js, com vírgula")
    p.add_argument("--ficha", type=json.loads, default={}, help="o que é só dele, em JSON")
    p.add_argument("--zoom", type=int, default=2)
    p.add_argument("--casa", default="56x46", help="o tamanho de cada casa, em unidades da cena")
    p.add_argument("--colunas", type=int, default=7)
    p.add_argument("--chao", default="#a9b07c")
    p.add_argument("--resumo", action="store_true", help="uma linha por espécie, uma coluna por ação")
    p.add_argument("--espelho", action="store_true", help="virado para a esquerda")
    a = p.parse_args()
    token, url = session(a.pasta, "boss")
    w, h = (int(v) for v in a.casa.split("x"))
    acts = [x for x in a.acoes.split(",") if x]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        ctx.add_cookies([{"name": COOKIE, "value": token, "url": url}])
        page = ctx.new_page()
        page.goto(f"{url}/#/inicio/bichinho")
        page.wait_for_function("() => typeof petRig !== 'undefined'")
        known = page.evaluate("Object.fromEntries(Object.entries(PET_MODELS).map(([k, m]) => [k, Object.keys(m.idades)]))")
        want = [x for x in a.especies.split(",") if x]
        species = [k for k in known if not want or k in want or k.split("-")[0] in want]
        rigs = [{"model": k, "stage": s} | a.ficha for k in species for s in a.idades.split(",") if s in known[k]]
        if missing := page.evaluate(READY, rigs):
            raise SystemExit(f"A pintura não chegou: {', '.join(missing)}")
        length = {act: page.evaluate("([k, act]) => { const m = petMoves.find(k, act); return [m.n, m.ms]; }", [species[0].split("-")[0], act]) for act in acts}
        spec = {"w": w, "h": h, "zoom": a.zoom, "ground": a.chao}
        if a.saida.suffix == ".gif":
            step, frames = 80, []
            show = acts or ["idle"]
            total = sum(max(n * ms, 900) for n, ms in (length.get(x) or page.evaluate("() => { const m = petMoves.find('', 'idle'); return [m.n, m.ms]; }") for x in show))
            clock = [(x, t) for x in show for n, ms in [length.get(x, [1, 1200])] for t in range(0, max(n * ms, 900), step)]
            for act, t in clock:
                cells = [[rig, act, t, a.espelho, None] for rig in rigs]
                frames.append(picture(page.evaluate(DRAW, spec | {"cells": cells, "cols": min(a.colunas, len(cells))})))
            frames[0].save(a.saida, save_all=True, append_images=frames[1:], duration=step, loop=0, optimize=True)
            print(f"{a.saida}: {len(frames)} quadros, {total / 1000:.1f} s")
        else:
            if acts and a.resumo:
                cols, cells = len(acts), []
                for rig in rigs:
                    for act in acts:
                        k, ms = page.evaluate("([k, act]) => { const m = petMoves.find(k, act); return [m.hit ?? m.n >> 1, m.ms]; }", [rig["model"].split("-")[0], act])
                        cells.append([rig, act, k * ms + 1, a.espelho, f"{rig['model']} {act}"])
            elif acts:
                cols = max(n for n, _ in length.values())
                cells = []
                for rig in rigs:
                    for act in acts:
                        n, ms = page.evaluate("([k, act]) => { const m = petMoves.find(k, act); return [m.n, m.ms]; }", [rig["model"].split("-")[0], act])
                        cells += [[rig, act, k * ms + 1, a.espelho, f"{rig['model']} {act}" if not k else None] if k < n else [rig, "idle", 0, a.espelho, None] for k in range(cols)]
            else:
                cols, cells = a.colunas, [[rig, "idle", 0, a.espelho, f"{rig['model']} {rig['stage']}"] for rig in rigs]
            picture(page.evaluate(DRAW, spec | {"cells": cells, "cols": cols})).save(a.saida)
            print(f"{a.saida}: {len(cells)} casas")
        browser.close()


if __name__ == "__main__":
    main()
