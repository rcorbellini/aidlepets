"""Compara cenários em repouso usando os modelos e o compositor do jogo local."""

import argparse
import base64
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright
from cardline import petart

WEB = Path(__file__).resolve().parents[1] / "cardline/web"
MODELS = ("mino", "jougofix", "dante-veterano", "leiteiro")
POSITIONS = [[60, 116], [128, 126], [58, 187], [125, 197]]


def render(out, base=None, age="adulto"):
    out.mkdir(exist_ok=True, parents=True)
    keys = {model: pair for pair, model in petart.MODULAR_SPECIES.items()}
    actors = []
    for name in MODELS:
        body, element = keys[name]
        actors.append(
            {"modular": petart.sprite(42, element, age, body=body)["modular"]}
        )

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
            content="const PET_S=24, S={}, calmMotion=()=>false, petFrame=()=>{};"
        )
        for js in ("petnatal", "petbundles", "petlayers", "petscenery", "petsquare"):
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
            return petLayers.draw(c,sprite,'idle',0,x-12,y-24,i%2===1,0,false);
          }).every(Boolean);
          window.paint=async key=>{
            c.clearRect(0,0,188,300);
            if(key==='proposta'){
              const image=new Image(); image.src='/base.png'; await image.decode();
              if(image.width!==376||image.height!==600) throw Error('Use uma base de 376 × 600.');
              c.drawImage(image,0,0,188,300);
            }else if(key==='praca'){
              petSquare.ground(c,188,0,false);
              for(const o of petSquare.layout(188).sort((a,b)=>a.y-b.y)) petSquare.draw(c,o,188,0,false);
            }else{
              const scene=petScenery.get(key);
              scene.ground(c,0,false);
              for(const o of scene.props.filter(o=>o.obj).sort((a,b)=>a.y-b.y)) scene.draw(c,o,0,false);
            }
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
            else ["praca", *page.evaluate("Object.keys(PET_BUNDLES)")]
        )
        for key in places:
            if not base:
                page.wait_for_function(
                    "key=>key==='praca'?petSquare.ready():!!petScenery.get(key)",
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
