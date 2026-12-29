"""Compara a entrada e o fim do Natal nos cenários na mesma página de QA."""

import argparse
import base64
import json
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright
from qa_scene import CHECK
from qa_shots import COOKIE, session

SCENES = Path(__file__).resolve().parents[1] / "cardline/web/scenes"

# Altera só a cópia da resposta na página. A expiração usa o mesmo relógio do evento.
SHOW = """async ([key, mode]) => {
  const p=S.pet;
  p.pet.scene.place=key;
  p.natal = mode==='off' ? null : { ...window.originalChristmas,
      ends_at:new Date(Date.now()+(mode==='on'?600000:-1000)).toISOString() };
  petDraw();
  const start=performance.now();
  while(true) {
    await new Promise(resolve=>requestAnimationFrame(resolve));
    petDraw();
    if (PET.layout.key===key && PET.layout.scene) break;
    if (performance.now()-start>10000) throw Error('Falha na troca de '+key+' '+mode);
  }
  const {scene}=PET.layout;
  const cv=document.createElement('canvas');
  const k=window.fine[key]; cv.width=188*k; cv.height=300*k;  // um para um com a pintura
  const c=cv.getContext('2d'); c.scale(k,k); c.imageSmoothingEnabled=false;
  scene.still(c);
  return {image:cv.toDataURL().split(',')[1], active:petXmas(), errors:[...PET_DRAW_ERR],
    geometry:scene.props.map(o=>[o.kind,o.x,o.y,o.contact,o.approach,o.mask && Array.from(petMask(o.mask))]),
    path:scene.path({x:75,y:125},{x:15,y:105})};
}"""


def dry(place, base, image):
    """A parte da água, da lava e das chamas que a neve cobriu. As folhas do lago e o barco, por cima, podem ficar brancos."""
    folder = SCENES / place
    plan = json.loads(next(folder.glob("scene-*.json")).read_text())
    wet = Image.new("L", tuple(plan["size"]))
    with Image.open(folder / plan["atlas"]) as im:
        alpha = im.convert("RGBA").getchannel("A")
    for stream in plan["streams"]:
        x, y, w, h = plan["rects"][stream["frames"][0]]
        wet.paste(255, tuple(stream["at"]), alpha.crop((x, y, x + w, y + h)))
    with Image.open(BytesIO(base)) as plain, Image.open(BytesIO(image)) as snow:
        gone = ImageChops.difference(plain.convert("RGB"), snow.convert("RGB")).convert("L").point(lambda v: 255 * (v > 0))
    total = wet.histogram()[255]
    return ImageChops.multiply(gone, wet).histogram()[255] / total if total else 0


def run(root, out, width=390, theme="light"):
    token, url = session(root, "boss")
    out.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page(
            color_scheme=theme,
            viewport={"width": width, "height": 970},
            reduced_motion="reduce" if width == 320 else "no-preference",
        )
        page.context.add_cookies([{"name": COOKIE, "value": token, "url": url}])
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url + "/#/inicio/bichinho")
        page.wait_for_function("()=>S.pet?.pet && PET.layout?.scene")
        keys = page.evaluate("""()=>{window.originalChristmas=S.pet.natal;
            // Uma atualização de rede não deve trocar o lugar no meio da medição.
            const snapshot=S.pet;
            Object.defineProperty(S,"pet",{configurable:true,get:()=>snapshot,set:()=>{}});
            return Object.keys(PET_BUNDLES)}""")
        fine = {p.parent.name: json.loads(p.read_text())["size"][0] // 188 for p in SCENES.glob("*/scene-*.json")}
        page.evaluate("fine=>{window.fine=fine}", fine)
        for key in keys:
            checks = {}
            try:
                for mode in ("off", "on", "expired"):
                    r = page.evaluate(SHOW, [key, mode])
                    image = base64.b64decode(r.pop("image"))
                    (out / f"{key}-{mode}.png").write_bytes(image)
                    checks[mode] = r.pop("active") == (mode == "on") and not r["errors"]
                    if mode == "off":
                        base = image
                        geometry = r
                    else:
                        checks["pixels-" + mode] = (image != base) == (mode == "on")
                        checks["geometry-" + mode] = r == geometry
                    if mode == "on":
                        checks["agua"] = dry(key, base, image) < 0.1
                        checks.update(page.evaluate(CHECK))
                failed = [k for k, v in checks.items() if not v]
                print(key, failed or "ok", flush=True)
                if failed:
                    errors.append((key, failed))
            except PlaywrightError as e:
                errors.append((key, str(e)[:320]))
                print(key, str(e)[:320], flush=True)
        browser.close()
        assert not errors, errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--width", type=int, default=390)
    parser.add_argument("--theme", choices=["light", "dark"], default="light")
    args = parser.parse_args()
    run(args.root, args.out, args.width, args.theme)
