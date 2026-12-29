"""Tudo o que o bichinho faz na página, quadro a quadro: os cuidados, os treinos, as atividades à toa, os encontros de dois e os
toques. Sem mais nada, varre a lista inteira e aponta o que quebra (a página engole o erro de um quadro e a cena para). Precisa do
servidor de teste no ar (`scripts/qa_server.py`), com um bichinho acordado.

    uv run -q --with playwright python scripts/qa_vida.py /tmp/qa                                     # só confere
    uv run -q --with playwright python scripts/qa_vida.py /tmp/qa folha.png --so par:danca,cuidado:brincar:bola
    uv run -q --with playwright python scripts/qa_vida.py /tmp/qa filme.gif --so par --especies ave-brasa,golem-mare

Cada linha do PNG é uma coisa que ele faz, com `--quadros` momentos dela; o GIF passa todos os quadros, uma coisa depois da outra. `--so` aceita o grupo (`cuidado`, `treino`, `ato`, `par`,
`toque`) ou a coisa inteira. O segundo bichinho dos encontros é uma cópia, só na página do ensaio.
"""

from __future__ import annotations

import argparse
import base64
import io
import sys
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
from qa_shots import COOKIE, session

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from cardline import pet  # noqa: E402  (precisa da raiz no caminho)

FOODS = ("racao", "fruta", "remedio", "bolo")
CARES = ([f"cuidado:comer:{k}" for k in FOODS] + [f"cuidado:carinho:{k}" for k in pet.PETTING] + [f"cuidado:brincar:{k}" for k in pet.PLAYS]
         + [f"cuidado:bronca:{k}" for k in pet.SCOLDS] + [f"cuidado:{k}" for k in ("acordar", "visita", "vestir", "teima", "talento")] + [f"treino:{k}" for k in pet.STATS])

SETUP = """species => {  // a página na mão do ensaio: o relógio parado, sem luta, e o segundo bichinho para os encontros
  clearInterval(PET.timer); PET.timer = 1; PET.def = null; PET.fx = null; loadDefense = async () => {}; loadPet = async () => {}; petPlan = () => {}; petLive = () => false;
  const me = PET.actors.get('me'), dress = (a, name) => { const [model, stage] = name.split(':'); a.sprite = { ...a.sprite, rig: { ...a.sprite.rig, model, stage: stage || 'adulto' } }; };
  for (const id of [...PET.actors.keys()]) if (id !== 'me') PET.actors.delete(id);
  if (species[0]) dress(me, species[0]);
  const other = { ...me, id: 9001, me: false, plan: null };
  dress(other, species[1] || (me.sprite.rig.model === 'golem-mare' ? 'ave-brasa' : 'golem-mare'));
  window.qaPair = [me, other];
  return { acts: Object.keys(PET_ACTS), pairs: [...Object.keys(PET_PAIRS), 'pegapega'], touches: Object.keys(PET_TOUCH), len: PET_FX_LEN, act: PET_ACT_LEN };
}"""

START = """([group, kind, arg, len]) => {
  const [a, b] = window.qaPair, W = PET.layout?.W || 188;
  PET.tick += 400; PET.fx = null; PET.until = 0; PET.actors.delete('ensaio');
  for (const o of [a, b]) { o.plan = null; o.touch = null; o.act = null; o.wait = 1e9; o.asleep = false; o.moving = false; o.y = 150; }
  a.x = 82; a.flip = false;
  if (group === 'cuidado' || group === 'treino') PET.fx = { kind: group === 'treino' ? 'treino' : kind, arg: group === 'treino' ? kind : arg, stat: kind, done: true, ok: true, great: true, liked: 1, taste: 'adora', t0: PET.tick };
  if (group === 'ato') {
    const spots = PET_ACT_SPOTS[kind], prop = spots && ((PET.layout?.props || []).find(p => spots.includes(p.kind)) || { kind: spots[0] });
    a.plan = { act: kind, dur: len, phase: 'do', t0: PET.tick, x: a.x, y: a.y, prop: prop && { ...prop, x: a.x + 24, y: a.y + 22 } };
  }
  if (group === 'toque') a.touch = { how: kind, t0: PET.tick, len };
  if (group === 'par') {
    PET.actors.set('ensaio', b); b.x = 98; a.x = 40; petMeet(a, b, W, kind);
    a.x = a.plan.x; for (const o of [a, b]) { o.plan.phase = 'do'; o.plan.t0 = PET.tick; }
  }
}"""

STEP = """show => {
  const cv = document.querySelector('#pet-scene'); PET.tick++;
  let error = null;
  try { petDraw(); } catch (e) { error = String(e.stack).split('\\n').slice(0, 3).join(' | '); }
  return { error, x: window.qaPair[0].x, y: window.qaPair[0].y, png: show && !error ? cv.toDataURL() : null };
}"""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("folder", type=Path)
    ap.add_argument("out", type=Path, nargs="?")
    ap.add_argument("--so", default="", help="o grupo ou a coisa inteira, separados por vírgula")
    ap.add_argument("--especies", default="", help="as duas espécies, como quadrupede-neutro:adulto,golem-mare")
    ap.add_argument("--quadros", type=int, default=7)
    ap.add_argument("--calmo", action="store_true", help="com 'reduzir movimento'")
    args = ap.parse_args()
    token, base = session(args.folder, "boss")
    only = [s for s in args.so.split(",") if s]
    film = args.out and args.out.suffix == ".gif"
    rows, broken = [], []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, reduced_motion="reduce" if args.calmo else "no-preference")
        ctx.add_cookies([{"name": COOKIE, "value": token, "url": base}])
        page = ctx.new_page()
        page.on("pageerror", lambda e: broken.append(("a página", str(e))))
        page.goto(f"{base}/#/inicio/bichinho")
        page.wait_for_function("() => PET.actors?.get('me') && petRig.frame(PET.actors.get('me').sprite, 'idle', 0)", timeout=30000)
        page.wait_for_timeout(1200)
        found = page.evaluate(SETUP, [s for s in args.especies.split(",") if s])
        page.wait_for_function("() => window.qaPair.every(a => petRig.frame(a.sprite, 'idle', 0) && petRig.painted(a.sprite))", timeout=30000)
        todo = CARES + [f"ato:{k}" for k in found["acts"]] + [f"par:{k}" for k in found["pairs"]] + [f"toque:{k}" for k in found["touches"]]
        for name in [t for t in todo if not only or any(t == s or t.startswith(s + ":") for s in only)]:
            group, kind, *rest = name.split(":")
            length = {"ato": found["act"].get(kind) or 30, "par": 44, "toque": 20, "treino": found["len"]["treino"]}.get(group) or found["len"].get(kind) or 24
            page.evaluate(START, [group, kind, rest[0] if rest else None, length])
            frames, every, most = [], 1 if film else max(1, length // args.quadros), length if film else args.quadros
            for k in range(length):
                got = page.evaluate(STEP, bool(args.out) and k % every == 0 and len(frames) < most)
                if got["error"]:
                    broken.append((name, f"quadro {k}: {got['error']}"))
                    break
                if got["png"]:
                    im = Image.open(io.BytesIO(base64.b64decode(got["png"].split(",")[1]))).convert("RGB")
                    u, x, y = im.width / 188, got["x"], got["y"]
                    frames.append(im.crop([int(u * v) for v in (x - 28, y - 22, x + 60, y + 32)]).resize((352, 216), 0))
            rows.append((name, frames))
        browser.close()
    if film:
        every_frame = [f for _, frames in rows for f in frames]
        every_frame[0].save(args.out, save_all=True, append_images=every_frame[1:], duration=125, loop=0)
        print(args.out, len(every_frame))
    elif args.out:
        sheet = Image.new("RGB", (args.quadros * 356, len(rows) * 232), "#101820")
        pen = ImageDraw.Draw(sheet)
        for j, (name, frames) in enumerate(rows):
            pen.text((4, j * 232 + 2), name, fill="white")
            for i, f in enumerate(frames):
                sheet.paste(f, (i * 356, j * 232 + 14))
        sheet.save(args.out)
        print(args.out, sheet.size)
    for name, error in broken:
        print("QUEBROU", name, error)
    print(f"{len(rows)} coisas conferidas, {len(broken)} com erro")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
