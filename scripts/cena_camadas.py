"""Desenha por cima da pintura as camadas que ninguém vê no jogo, para conferir e para mostrar num PR.

    uv run python scripts/cena_camadas.py /tmp/camadas              # os 17 lugares, um PNG de cada
    uv run python scripts/cena_camadas.py /tmp/camadas forte rancho

O desenho sai do pacote que a página carrega (cardline/web/scenes), não da receita: o que aparece aqui é o que o jogo usa.
"""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SCENES = ROOT / "cardline/web/scenes"
WIDE = 752  # a pintura de 376 dobra de tamanho, para o traço e a letra caberem
PIECES = ("#ff7a5c", "#ffd24a", "#7ee07a", "#58d6e0", "#b08cff", "#ff8ad0")
LEGEND = (
    ("#5ce07a", "onde os bichinhos andam"), ("#ff4040", "nascimento e rota de cada monstro"), ("#4a90ff", "onde os bichinhos aparecem"),
    ("#ffe14a", "onde ele para e usa"), ("#ffa03c", "o caixote e as arcas"), ("#ffffff", "contorno: tem frente e fundo"),
)


def draw(place):
    folder = SCENES / place
    plan = json.loads(next(folder.glob("scene-*.json")).read_text())
    with Image.open(folder / plan["atlas"]) as im:
        atlas = im.convert("RGBA")
    with Image.open(ROOT / f"docs/cenas/{place}/pintura.png") as im:
        art = im.convert("RGB")
    z = WIDE // art.width

    def cut(name):
        x, y, w, h = plan["rects"][name]
        return atlas.crop((x, y, x + w, y + h))

    walk = cut(plan["collision"]).convert("L").point(lambda v: 255 * (v > 128))
    dim = Image.eval(art, lambda v: round(v * 0.62))
    lit = Image.blend(art, Image.new("RGB", art.size, "#5ce07a"), 0.2)
    dim.paste(lit, (0, 0), walk)
    stands = [(n, *a["foot"]) for n, a in plan["assets"].items() if "counter" in a]
    tags = []
    for i, (name, x, y) in enumerate(plan["instances"] + stands):
        asset = plan["assets"][name]
        if asset["role"] == "glow":
            continue
        shape = Image.new("L", art.size)
        for part in asset["parts"]:
            alpha = cut(part["file"]).getchannel("A")
            at = tuple(a - b + c for a, b, c in zip((x, y), asset["anchor"], part["at"]))
            shape.paste(255, at, alpha)
        dim.paste(art, (0, 0), shape)
        edge = ImageChops.subtract(shape, shape.filter(ImageFilter.MinFilter(3)))
        dim.paste(PIECES[i % len(PIECES)], (0, 0), edge)
        if "approach" in asset:
            tags.append((asset["approach"], (x, y)))
    tags += [(c["approach"], c["point"]) for c in plan["contacts"] if "approach" in c]

    out = dim.resize((art.width * z, art.height * z), Image.NEAREST)
    pen = ImageDraw.Draw(out)
    at = lambda p: (p[0] * z, p[1] * z)

    def dot(p, colour, r):
        x, y = at(p)
        pen.ellipse((x - r, y - r, x + r, y + r), fill=colour, outline="#101020", width=2)

    for way in plan["routes"]:
        pen.line([at(p) for p in way], fill="#ff4040", width=3, joint="curve")
    for stop, piece in tags:
        pen.line([at(stop), at(piece)], fill="#ffe14a", width=2)
        dot(stop, "#ffe14a", 5)
    for key, size in (("crate", (20, 14)), ("pile", (28, 37) if plan.get("loot", {}).get("narrow") else (46, 38))):
        if "loot" in plan:  # o tamanho é o da página (PET_LOOT_SIZE), em unidades do campo: duas vezes a pintura
            x, y = plan["loot"][key]
            x, y = at((x, y))
            pen.rectangle((x - 2 * size[0], y - 4 * size[1], x + 2 * size[0], y), outline="#ffa03c", width=4)
    for spot in plan["spawns"]["pets"]:
        dot(spot, "#4a90ff", 9)
    font = ImageFont.load_default(17)
    for spot in plan["spawns"]["monsters"]:
        dot(spot["at"], "#ff4040", 9)
        x, y = at(spot["at"])
        w = pen.textlength(spot["kind"], font)
        x = min(max(4, x - w / 2), out.width - w - 4)
        pen.text((x, y + 9 if y < out.height - 40 else y - 30), spot["kind"], "#ffffff", font, stroke_width=3, stroke_fill="#101020")
    return out


def legend(width):
    font, bar = ImageFont.load_default(20), Image.new("RGB", (width, 44), "#101020")  # a letra do Pillow não tem cedilha
    pen, x = ImageDraw.Draw(bar), 16
    for colour, text in LEGEND:
        pen.ellipse((x, 15, x + 14, 29), fill=colour)
        pen.text((x + 22, 9), text, "#ffffff", font)
        x += 22 + pen.textlength(text, font) + 28
    return bar


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out", type=Path)
    parser.add_argument("places", nargs="*", default=sorted(p.name for p in SCENES.iterdir()))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for name in args.places:
        draw(name).save(args.out / f"{name}.png")
    legend(1640).save(args.out / "legenda.png")
