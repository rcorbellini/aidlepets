"""Os emblemas dos lendários: o elemento flutuando atrás do bichinho, no traço dos personagens novos (a Bibi, o Dante, o
Jougofix). Cada um é feito de planos chapados (a sombra, o corpo, a luz e o brilho, com a luz de cima e da esquerda) dentro de
um contorno escuro, na rampa do próprio elemento. Sai um tamanho por fase, cada um desenhado na sua grade e ampliado por um
número inteiro.

    uv run python scripts/bichinho_emblemas.py            # grava em cardline/web/pets/emblemas/ e prende em cada modelo
    uv run python scripts/bichinho_emblemas.py --folha X.png   # a folha de conferência, ampliada
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw

DEST = Path(__file__).resolve().parent.parent / "cardline" / "web" / "pets" / "emblemas"
UNIT = 3  # cada ponto da grade vale 3 px do quadro de 384, perto do grão dos personagens
GRID = {"": 26, "-young": 22, "-child": 18}  # o adulto e o veterano, o jovem e o filhote
SUB = 8  # a amostragem de cada ponto

# o contorno e os tons, do mais escuro ao brilho
RAMPS = {
    "brasa": ("#3a0f14", "#9c2323", "#dc4a26", "#f6862f", "#ffc24f", "#fff1b8"),
    "mare": ("#0b2540", "#14598c", "#1f8fb8", "#3cc4cf", "#93ebe0", "#f0fffb"),
    "folha": ("#12302a", "#1f6b3f", "#3f9a45", "#7cc04a", "#c3e06a", "#f7ffd0"),
    "raio": ("#3b2208", "#b36a10", "#eda31a", "#ffd02e", "#ffec7d", "#fffbe0"),
    "rocha": ("#2b2430", "#6d6070", "#9c8f94", "#cbbcae", "#efe0c8", "#ffffff"),
    "sombra": ("#1c1030", "#4b2a80", "#7646b8", "#a472e0", "#d9b0ff", "#fff0ff"),
}

# Cada plano: o tom e os pontos, num quadro de 100 por 100. O primeiro é a silhueta; os outros só pintam dentro dela.
SHAPES = {
    "brasa": [  # a chama: três línguas, o miolo claro embaixo
        (2, [(50, 4), (60, 20), (70, 32), (74, 22), (86, 44), (88, 64), (80, 82), (64, 94), (40, 95), (22, 84), (13, 66),
             (16, 46), (25, 32), (31, 45), (40, 28), (46, 16)]),
        (1, [(74, 22), (86, 44), (88, 64), (80, 82), (64, 94), (50, 95), (68, 82), (76, 62), (74, 44)]),
        (3, [(48, 14), (54, 32), (64, 46), (68, 62), (62, 80), (46, 90), (30, 82), (22, 66), (24, 50), (33, 56), (42, 38)]),
        (4, [(48, 40), (52, 54), (60, 66), (57, 80), (46, 88), (34, 80), (32, 66), (40, 62)]),
        (5, [(46, 62), (52, 74), (47, 85), (39, 77)]),
    ],
    "mare": [  # a gota, com a onda dentro
        (2, [(50, 3), (60, 20), (72, 37), (82, 55), (84, 70), (76, 86), (60, 95), (40, 95), (24, 86), (16, 70), (18, 55),
             (28, 37), (40, 20)]),
        (3, [(50, 5), (56, 22), (64, 40), (68, 56), (50, 58), (34, 64), (18, 62), (20, 52), (30, 36), (41, 19)]),
        (1, [(82, 52), (84, 70), (76, 86), (60, 95), (40, 95), (26, 88), (44, 86), (62, 80), (74, 66)]),
        (4, [(17, 66), (30, 58), (42, 62), (54, 70), (68, 66), (82, 56), (83, 62), (70, 74), (54, 78), (40, 70), (28, 67),
             (18, 73)]),
        (5, [(40, 24), (44, 28), (36, 44), (30, 52), (27, 48), (32, 36)]),
    ],
    "folha": [  # a folha em diagonal, com a nervura e o cabo
        (2, [(92, 6), (94, 34), (86, 58), (68, 76), (46, 82), (32, 80), (16, 96), (7, 90), (21, 72), (18, 54), (26, 34),
             (44, 18), (66, 9)]),
        (3, [(92, 6), (66, 9), (44, 18), (26, 34), (18, 54), (21, 72), (28, 68), (60, 38)]),
        (4, [(80, 9), (62, 14), (44, 24), (31, 38), (26, 52), (34, 48), (46, 34), (62, 22)]),
        (1, [(94, 34), (86, 58), (68, 76), (46, 82), (34, 78), (56, 70), (76, 54)]),
        (5, [(86, 11), (90, 15), (62, 43), (26, 78), (12, 93), (9, 90), (22, 73), (58, 38)]),
        (1, [(56, 47), (78, 44), (78, 48), (52, 52)]),
        (1, [(40, 63), (62, 63), (60, 67), (36, 68)]),
    ],
    "raio": [  # o raio, grosso, com a quina no meio
        (3, [(56, 3), (86, 3), (66, 36), (88, 36), (30, 97), (42, 58), (16, 58), (34, 28)]),
        (4, [(56, 3), (72, 3), (52, 38), (40, 50), (20, 54), (36, 28)]),
        (5, [(57, 6), (64, 6), (46, 34), (32, 48), (26, 50), (38, 28)]),
        (2, [(86, 3), (66, 36), (58, 42), (74, 3)]),
        (2, [(88, 36), (30, 97), (36, 76), (72, 42)]),
        (1, [(88, 36), (30, 97), (32, 90), (78, 42)]),
    ],
    "rocha": [  # o cristal grande e os dois menores, em facetas
        (2, [(48, 2), (66, 20), (68, 46), (82, 34), (94, 50), (90, 78), (72, 95), (30, 95), (12, 82), (6, 60), (18, 46),
             (30, 56), (32, 18)]),
        (4, [(48, 2), (32, 18), (31, 80), (48, 90), (46, 28)]),
        (3, [(48, 2), (46, 28), (48, 90), (58, 86), (57, 26)]),
        (1, [(48, 2), (57, 26), (58, 90), (68, 84), (66, 20)]),
        (3, [(18, 46), (6, 60), (12, 82), (30, 95), (20, 64)]),
        (4, [(18, 46), (20, 64), (30, 80), (30, 56)]),
        (3, [(82, 34), (68, 48), (68, 88), (80, 60)]),
        (1, [(82, 34), (94, 50), (90, 78), (72, 95), (80, 60)]),
        (5, [(45, 8), (36, 19), (35, 42), (40, 38), (41, 22)]),
    ],
    "sombra": [  # a lua minguante, com a estrela na boca dela
        (2, [(60, 4), (40, 6), (22, 18), (10, 38), (9, 60), (20, 80), (38, 93), (60, 95), (80, 86), (92, 70), (74, 76),
             (56, 72), (44, 60), (40, 44), (45, 24)]),
        (3, [(58, 5), (40, 6), (22, 18), (10, 38), (9, 60), (18, 76), (30, 74), (28, 56), (30, 36), (40, 18)]),
        (4, [(48, 8), (34, 14), (20, 28), (13, 46), (15, 60), (22, 50), (26, 34), (36, 18)]),
        (1, [(92, 70), (80, 86), (60, 95), (38, 93), (28, 86), (48, 84), (72, 80)]),
        (5, [(30, 20), (34, 20), (22, 38), (19, 36)]),
    ],
}
EXTRA = {"sombra": (4, [(72, 24), (77, 38), (91, 43), (77, 48), (72, 62), (67, 48), (53, 43), (67, 38)], 5,
                    [(72, 34), (76, 43), (72, 52), (68, 43)])}


# O elemento de cada modelo da página, e o quanto o centro do emblema anda (em px do quadro de 384) a partir de onde ficava
# a carta, para ele flutuar perto da cabeça sem encostar no corpo: o adulto, o jovem e o filhote.
MODELS = {
    "bibi": ("mare", ((0, 0), (0, 0), (0, 0))),
    "dante": ("brasa", ((-14, -14), (-12, -12), (-10, -10))),
    "dante-veterano": ("brasa", ((-14, -14), (-12, -12), (-10, -10))),
    "dragao-rocha": ("rocha", ((0, 0), (0, 0), (0, 0))),
    "jougofix": ("folha", ((-50, -8), (-45, -22), (-38, -28))),
    "leiteiro": ("brasa", ((8, -8), (0, 0), (-6, -6))),
    "silvao": ("sombra", ((-48, -8), (-40, -8), (-32, -8))),
    "taku": ("raio", ((-24, -8), (-14, -8), (-14, -8))),
}
# o centro da carta antiga a partir da âncora: a do Dante tinha a âncora no canto; as outras, no meio
CENTER = {"dante-veterano": ((24, 36), (21, 31), (17, 26))}


def _mask(points: list, n: int) -> Image.Image:
    """O plano na grade: o ponto entra quando mais da metade dele está dentro."""
    big = Image.new("L", (n * SUB, n * SUB))
    room = n - 2  # a volta fica para o contorno
    k = room * SUB / 100
    ImageDraw.Draw(big).polygon([(SUB + x * k, SUB + y * k) for x, y in points], fill=255)
    return big.resize((n, n), Image.Resampling.BOX).point(lambda v: 255 if v >= 128 else 0)


def emblem(element: str, n: int) -> Image.Image:
    """O emblema na grade de `n` pontos, sem ampliar."""
    ramp = RAMPS[element]
    art = Image.new("RGBA", (n, n))
    shapes = SHAPES[element]
    body = _mask(shapes[0][1], n)
    art.paste(ramp[shapes[0][0]], (0, 0), body)
    clear = Image.new("L", (n, n))
    for tone, points in shapes[1:]:
        art.paste(ramp[tone], (0, 0), Image.composite(_mask(points, n), clear, body))
    if element in EXTRA:
        tone, points, core, inner = EXTRA[element]
        art.paste(ramp[tone], (0, 0), _mask(points, n))
        art.paste(ramp[core], (0, 0), _mask(inner, n))
    solid = art.copy()
    for y in range(n):
        for x in range(n):
            if not solid.getpixel((x, y))[3] and any(
                    0 <= x + dx < n and 0 <= y + dy < n and solid.getpixel((x + dx, y + dy))[3]
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                art.putpixel((x, y), (*bytes.fromhex(ramp[0][1:]), 255))
    return art


def attach() -> None:
    """Põe o emblema na camada da carta de cada modelo. Rode de novo depois de gerar o `manifest.json` de um deles."""
    root = DEST.parent
    for model, (element, moves) in MODELS.items():
        for i, age in enumerate(GRID):
            folders = [root / model / age.strip("-")] + ([root / model / "veteran"] if not age else [])
            for folder in folders:
                path = folder / "manifest.json"
                if not path.exists():
                    continue
                manifest = json.loads(path.read_text())
                layer = next(x for x in manifest["layers"] if (x.get("when") or {}).get("card"))
                cx, cy = CENTER.get(model, ((0, 0),) * 3)[i]
                half = GRID[age] * UNIT // 2
                layer["src"] = ("../" if folder.parent == root else "../../") + f"emblemas/{element}{age}.png"
                layer["x"], layer["y"] = cx + moves[i][0] - half, cy + moves[i][1] - half
                path.write_text(json.dumps(manifest, separators=(",", ":"), ensure_ascii=False) + "\n")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--folha", type=Path, help="só a folha de conferência, neste arquivo")
    a = p.parse_args()
    if a.folha:
        sheet = Image.new("RGB", (6 * 220, 3 * 220), "#0c1f27")
        for i, element in enumerate(RAMPS):
            for j, n in enumerate(GRID.values()):
                art = emblem(element, n).resize((n * 8, n * 8), Image.Resampling.NEAREST)
                sheet.paste(art, (i * 220 + 6, j * 220 + 6), art)
        sheet.save(a.folha)
        return
    DEST.mkdir(parents=True, exist_ok=True)
    for element in RAMPS:
        for age, n in GRID.items():
            emblem(element, n).resize((n * UNIT, n * UNIT), Image.Resampling.NEAREST).save(DEST / f"{element}{age}.png", optimize=True)
    attach()


if __name__ == "__main__":
    main()
