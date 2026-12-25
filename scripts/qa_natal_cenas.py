"""Compara a entrada e o fim do Natal nos cenários na mesma página de QA."""

import argparse
import base64
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright
from qa_scene import BATH, CHECK, VISIT, VOLCANO, WOODLAND
from qa_shots import COOKIE, session

# Altera só a cópia da resposta na página. A expiração usa o mesmo relógio do evento.
SHOW = """async ([key, mode]) => {
  const p=S.pet;
  p.pet.scene.place=key;
  p.natal = mode==='off' ? null : { ...window.originalChristmas,
      ends_at:new Date(Date.now()+(mode==='on'?600000:-1000)).toISOString() };
  const before = key==='praca' && mode!=='off' && petSquare.layout(188)[0].square;
  petDraw();
  const start=performance.now();
  while(true) {
    await new Promise(resolve=>requestAnimationFrame(resolve));
    petDraw();
    if (PET.layout.key===key && (key==='praca' ?
        PET.layout.square && (!before || petSquare.layout(188)[0].square!==before)
        : !!PET.layout.scene)) break;
    if (performance.now()-start>10000) throw Error('Falha na troca de '+key+' '+mode);
  }
  const {scene,props,W}=PET.layout;
  const cv=document.createElement('canvas');
  cv.width=376; cv.height=600;
  const c=cv.getContext('2d'); c.scale(2,2); c.imageSmoothingEnabled=false;
  if(scene){
    scene.ground(c,0,false);
    for(const o of scene.props.filter(o=>o.obj).sort((a,b)=>a.y-b.y)) scene.draw(c,o,0,false);
  }else{
    petSquare.ground(c,W,0,false);
    for(const o of [...props].sort((a,b)=>a.y-b.y)) petSquare.draw(c,o,W,0,false);
  }
  return {image:cv.toDataURL().split(',')[1], active:petXmas(), errors:[...PET_DRAW_ERR],
    geometry:props.map(o=>[o.kind,o.x,o.y,o.contact,o.approach,o.mask && Array.from(petMask(o.mask))]),
    path:scene?.path({x:75,y:125},{x:15,y:105})};
}"""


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
        page.wait_for_function(
            "()=>S.pet?.pet && (PET.layout?.scene || PET.layout?.square)"
        )
        keys = page.evaluate("""()=>{window.originalChristmas=S.pet.natal;
            // Uma atualização de rede não deve trocar o lugar no meio da medição.
            const snapshot=S.pet;
            Object.defineProperty(S,"pet",{configurable:true,get:()=>snapshot,set:()=>{}});
            return Object.keys(PET_BUNDLES)}""")
        keys.remove("dunas")
        for key in ["dunas", *keys, "praca"]:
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
                        if key in ("dunas", "praia"):
                            # A neve deve preservar a água do oásis e da enseada.
                            with (
                                Image.open(BytesIO(base)) as plain,
                                Image.open(BytesIO(image)) as snow,
                            ):
                                points = (
                                    ((294, 550), (338, 506))
                                    if key == "dunas"
                                    else ((140, 120), (242, 126), (185, 68))
                                )
                                for x, y in points:
                                    checks[f"agua-{x}"] = plain.getpixel(
                                        (x, y)
                                    ) == snow.getpixel((x, y))
                        if key in (
                            "dunas",
                            "pico",
                            "gruta",
                            "geleira",
                            "pedreira",
                            "pantano",
                            "praia",
                            "bosque",
                            "vulcao",
                        ):
                            checks.update(page.evaluate(CHECK))
                            if key == "praia":
                                if width != 320:
                                    checks["bath"] = page.evaluate(BATH)
                            elif key == "vulcao":
                                checks.update(page.evaluate(VOLCANO))
                            elif key == "bosque":
                                checks.update(page.evaluate(WOODLAND))
                            else:
                                checks.update(page.evaluate(VISIT, key))
                        elif key == "praca":
                            checks["targets"] = page.evaluate(
                                "()=>petSquare.targets(PET.layout.props,188,0,false).length>=5"
                            )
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
