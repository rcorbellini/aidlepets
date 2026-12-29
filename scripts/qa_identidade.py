"""Compara cenários em repouso usando os modelos e o compositor do jogo local."""

import argparse
import base64
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright
from cardline import petart

WEB = Path(__file__).resolve().parents[1] / "cardline/web"
SPECIES = ("bolota-rocha", "inseto-folha", "bipede-brasa", "golem-brasa")
POSITIONS = [[60, 116], [128, 126], [58, 187], [125, 197]]


def render(out, base=None, age="adulto"):
    out.mkdir(exist_ok=True, parents=True)
    actors = [
        {"rig": petart.sprite(42, element, age, body=body)["rig"]}
        for body, element in (name.split("-") for name in SPECIES)
    ]

    def serve(route):
        path = urlparse(route.request.url).path
        if path == "/":
            return route.fulfill(
                content_type="text/html", body="<!doctype html><meta charset=utf-8>"
            )
        src = (WEB / path.lstrip("/")).resolve()
        if path == "/base.png" and base:
            return route.fulfill(path=base)
        if WEB in src.parents and src.is_file():
            return route.fulfill(path=src)
        route.abort()

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page()
        page.route("**/*", serve)
        page.goto("http://estudo.local/")
        page.add_script_tag(
            content="const PET_S=24, S={}, calmMotion=()=>false, petFrame=()=>{}, petDraw=()=>{}, petNight=()=>false, petSceneDensity=()=>2;"
        )
        for js in ("petnatal", "petbundles", "petpacks", "petbones", "petfaces", "petmoves", "petmodels", "petrares", "petwhole", "petrig", "petscenery", "petsquare"):
            page.add_script_tag(content=(WEB / (js + ".js")).read_text())
        page.evaluate(
            """([actors,points])=>{
          const canvas=document.createElement('canvas');
          canvas.width=376; canvas.height=600;
          const c=canvas.getContext('2d');
          c.scale(2,2); c.imageSmoothingEnabled=false;
          window.drawActors=()=>actors.map((sprite,i)=>{
            const [x,y]=points[i];
            c.fillStyle='rgba(0,0,0,.22)';
            for(let j=-1;j<=1;j++){
              const half=Math.round(7*Math.sqrt(1-(j/1.5)**2));
              c.fillRect(x-half,y-1+j,2*half+1,1);
            }
            return petRig.draw(c,sprite,'idle',0,x-12,y-24,i%2===1);
          }).every(Boolean);
          window.paint=async key=>{
            c.clearRect(0,0,188,300);
            if(key==='proposta'){
              const image=new Image(); image.src='/base.png'; await image.decode();
              if(![376,752].includes(image.width)||image.height*376!==image.width*600) throw Error('Use uma base de 376 × 600 ou o dobro.');
              c.drawImage(image,0,0,188,300);
            }else petScenery.get(key).still(c);
            if(!drawActors()) throw Error('Falta um personagem.');
            return canvas.toDataURL().split(',')[1];
          };
        }""",
            [actors, POSITIONS],
        )
        page.wait_for_function("()=>drawActors()")
        places = (
            ["proposta"]
            if base
            else page.evaluate("Object.keys(PET_BUNDLES)")
        )
        for key in places:
            if not base:
                page.wait_for_function(
                    "key=>!!petScenery.get(key)",
                    arg=key,
                    timeout=10000,
                )
            data = page.evaluate("key=>paint(key)", key)
            (out / f"{key}-{age}.png").write_bytes(base64.b64decode(data))
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--base", type=Path)
    parser.add_argument(
        "--idade", choices=["filhote", "jovem", "adulto", "veterano"], default="adulto"
    )
    args = parser.parse_args()
    render(args.out, args.base, args.idade)
