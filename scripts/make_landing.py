"""Gera o cenário da página de entrada (a Clareira do Ent de noite) e a imagem de compartilhar, com as peças do Bosque do jogo.

Nada é desenhado de novo: as árvores, as pedras e a relva saem do Bosque de 18/12/2026 (no histórico do git), só com a luz da noite por
cima. Um pixel do arquivo é um pixel do desenho; a página amplia um número inteiro de vezes (`image-rendering: pixelated`).

- `web/landing/bosque-noite.webp`: 1280 × 300, o céu transparente em cima e a relva embaixo.
- `web/landing/compartilhar.png`: 1200 × 630, o que aparece quando alguém manda o link.

    uv run python scripts/make_landing.py
"""

from __future__ import annotations

import io
import json
import random
import subprocess
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

import make_brand

WEB = make_brand.WEB
# As peças são as do Bosque de 18/12/2026. O lugar mudou de pintura em 25/12/2026 e a capa não: elas vêm do histórico.
BOSQUE = "3db4a943:cardline/web/scenes/bosque/"
W, H, FLOOR = 1280, 300, 176  # a relva começa em FLOOR


def pieces() -> tuple[dict[str, Image.Image], Image.Image]:
    def old(name: str) -> bytes:
        return subprocess.run(["git", "show", BOSQUE + name], cwd=WEB, check=True, capture_output=True).stdout

    plan = json.loads(old("scene-d55855a231d7f975.json"))
    atlas = Image.open(io.BytesIO(old(plan["atlas"]))).convert("RGBA")

    def cut(name: str) -> Image.Image:
        x, y, w, h = plan["rects"][name]
        return atlas.crop((x, y, x + w, y + h))

    out = {}
    for key, asset in plan["assets"].items():
        parts = [(cut(p["file"]), tuple(p["at"])) for p in asset["parts"]]
        im = Image.new("RGBA", (max(at[0] + p.width for p, at in parts), max(at[1] + p.height for p, at in parts)))
        for part, at in parts:
            im.alpha_composite(part, at)
        out[key] = im
    return out, cut("terrain")


def night(im: Image.Image, tint: tuple[int, int, int]) -> Image.Image:
    """A luz da noite: a cor multiplicada pelo petróleo, sem mexer na transparência."""
    rgb = ImageChops.multiply(im.convert("RGB"), Image.new("RGB", im.size, tint)).convert("RGBA")
    rgb.putalpha(im.getchannel("A"))
    return rgb


def forest() -> Image.Image:
    rng = random.Random(7)
    kit, terrain = pieces()
    out = Image.new("RGBA", (W, H))
    # três filas de árvores: quanto mais longe, mais escura e mais azul
    for base, step, tint, kinds in ((FLOOR - 14, 26, (44, 70, 88), ("fir", "pine", "spruce")),
                                    (FLOOR - 4, 40, (74, 112, 122), ("spruce", "pine", "fir")),
                                    (FLOOR + 8, 92, (124, 160, 158), ("pine", "fir", "berries", "spruce"))):
        x = -30
        while x < W:
            tree = night(kit[rng.choice(kinds)], tint)
            if rng.random() < .5:
                tree = tree.transpose(Image.FLIP_LEFT_RIGHT)
            foot = base + rng.randint(-5, 5)
            out.alpha_composite(tree, (max(0, x), foot - tree.height)) if x >= 0 else out.alpha_composite(tree.crop((-x, 0, tree.width, tree.height)), (0, foot - tree.height))
            x += step + rng.randint(-8, 14)
    ground = Image.new("RGBA", (W, H - FLOOR))
    patch = terrain.crop((0, 60, terrain.width, 60 + H - FLOOR))
    for i in range(0, W // patch.width + 1):  # espelhada uma vez sim, outra não: a emenda some
        ground.paste(patch if i % 2 == 0 else patch.transpose(Image.FLIP_LEFT_RIGHT), (i * patch.width, 0))
    ground = night(ground, (112, 150, 142))
    mask, draw = Image.new("L", ground.size, 255), None
    draw = ImageDraw.Draw(mask)
    for x in range(0, W, 2):  # a beira da relva em tufos, não numa linha reta
        draw.rectangle((x, 0, x + 1, rng.choice((0, 1, 1, 2, 3, 5))), fill=0)
    ground.putalpha(mask)
    out.alpha_composite(ground, (0, FLOOR))
    oak = night(kit["oak"], (176, 190, 160))  # o Ent: a árvore grande, à esquerda, com um resto de luz âmbar
    out.alpha_composite(oak, (196, FLOOR + 22 - oak.height))
    for key, x, y in (("boulder", 420, 30), ("stone", 880, 26), ("berries", 1010, 34), ("boulder", 1120, 60), ("stone", 160, 74)):
        p = night(kit[key], (150, 176, 160))
        out.alpha_composite(p, (x, FLOOR + y - p.height))
    return out


def share(scene: Image.Image) -> Image.Image:
    out = Image.new("RGBA", (600, 315), make_brand.NIGHT)
    draw, rng = ImageDraw.Draw(out), random.Random(3)
    for _ in range(46):
        x, y = rng.randrange(600), rng.randrange(150)
        draw.point((x, y), fill=rng.choice(("#5f8790", "#a9c4c0", "#ffd98a")))
    out.alpha_composite(scene.crop((150, 0, 750, 300)), (0, 60))
    out.alpha_composite(Image.new("RGBA", out.size, (12, 31, 39, 90)))
    out.alpha_composite(make_brand.symbol(96), (252, 176))
    name = make_brand.word()
    for y, row in enumerate(name):
        for x, ch in enumerate(row):
            if ch != ".":
                px = (600 - len(row) * 8) // 2 + x * 8
                draw.rectangle((px, 62 + y * 8, px + 7, 69 + y * 8), fill=make_brand.AMBER if ch == "A" else make_brand.CREAM)
    return out.resize((1200, 630), Image.NEAREST).convert("RGB")


def main() -> None:
    scene = forest()
    (WEB / "landing").mkdir(exist_ok=True)
    scene.save(WEB / "landing" / "bosque-noite.webp", lossless=True, method=6)
    share(scene).save(WEB / "landing" / "compartilhar.png", optimize=True)


if __name__ == "__main__":
    main()
