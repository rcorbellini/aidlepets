"""Monta as pinturas, as luzes e os contatos no ambiente do Asset Factory."""

import argparse
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from import_scene import compile_scene
from PIL import Image, ImageDraw

# Coordenadas lógicas de 188 × 300. Os pés vão até o contato, sem entrar na parede.
# Cada receita traz a cor da luz, os focos, os destinos e o contorno do passeio.
MAPS = {
    "forte": (
        "ffbf55",
        [(55, 73), (132, 73), (16, 107), (66, 255), (122, 255)],
        [
            ("rack", 36, 99),
            ("shieldwall", 150, 98),
            ("dummy", 42, 215),
            ("bench", 135, 212),
        ],
        [
            (79, 46),
            (110, 46),
            (114, 83),
            (147, 105),
            (164, 141),
            (147, 190),
            (113, 216),
            (105, 258),
            (83, 258),
            (74, 212),
            (35, 190),
            (23, 141),
            (43, 105),
            (76, 85),
        ],
    ),
    "arena": (
        "ffd186",
        [(35, 57), (151, 58), (77, 28), (111, 28)],
        [("rack", 149, 222), ("dummy", 127, 219), ("barrel", 49, 224)],
        [
            (78, 62),
            (110, 62),
            (160, 90),
            (178, 139),
            (163, 185),
            (116, 214),
            (100, 263),
            (80, 263),
            (65, 214),
            (24, 186),
            (10, 141),
            (24, 90),
        ],
    ),
    "pico": (
        "c0f6ff",
        [(50, 96), (111, 111), (66, 188), (128, 219), (155, 131)],
        [
            ("cabin", 39, 114),
            ("frozenpond", 99, 182),
            ("snowman", 159, 213),
            ("pine", 42, 206),
        ],
        [
            (86, 46),
            (114, 46),
            (123, 79),
            (157, 112),
            (148, 189),
            (121, 216),
            (111, 244),
            (70, 244),
            (35, 194),
            (26, 137),
            (55, 96),
        ],
    ),
    "gruta": (
        "61ffff",
        [(13, 111), (17, 153), (147, 42), (165, 115), (31, 250), (138, 248)],
        [
            ("cavepool", 33, 141),
            ("crystal", 125, 70),
            ("glowshroom", 159, 205),
            ("torch", 75, 231),
        ],
        [
            (36, 44),
            (55, 44),
            (80, 72),
            (141, 76),
            (163, 114),
            (147, 197),
            (103, 236),
            (94, 266),
            (71, 266),
            (57, 212),
            (30, 167),
            (36, 105),
            (52, 75),
        ],
    ),
    "vulcao": (
        "ff7a23",
        [(25, 39), (99, 34), (170, 87), (9, 157), (158, 220), (49, 238), (134, 238)],
        [
            ("minecart", 75, 58),
            ("lava", 159, 127),
            ("torch", 54, 226),
            ("rock", 35, 173),
        ],
        [
            (49, 50),
            (69, 53),
            (58, 74),
            (124, 73),
            (156, 94),
            (167, 147),
            (148, 200),
            (112, 232),
            (109, 263),
            (75, 263),
            (74, 227),
            (24, 185),
            (19, 128),
        ],
    ),
    "pedreira": (
        "ffc474",
        [(57, 48), (136, 61), (13, 191), (159, 244)],
        [
            ("blocks", 139, 77),
            ("minecart", 96, 51),
            ("pile", 38, 210),
            ("rock", 148, 216),
        ],
        [
            (42, 65),
            (80, 48),
            (139, 69),
            (164, 109),
            (157, 204),
            (110, 245),
            (80, 263),
            (39, 215),
            (26, 129),
        ],
    ),
    "pantano": (
        "dcff64",
        [(24, 92), (42, 57), (156, 76), (167, 155), (130, 228), (29, 204), (69, 251)],
        [
            ("pond", 21, 137),
            ("mushroom", 153, 187),
            ("boat", 149, 84),
            ("tree", 55, 55),
            ("fern", 50, 229),
        ],
        [
            (87, 44),
            (110, 44),
            (140, 70),
            (166, 124),
            (158, 185),
            (139, 222),
            (101, 243),
            (92, 268),
            (72, 268),
            (67, 230),
            (30, 201),
            (18, 135),
            (40, 74),
        ],
    ),
    "geleira": (
        "b3fcff",
        [(75, 46), (121, 61), (165, 129), (31, 179), (91, 230)],
        [("frozenpond", 56, 143), ("icecrystal", 148, 95), ("pine", 131, 228)],
        [
            (85, 45),
            (114, 45),
            (159, 76),
            (159, 117),
            (146, 153),
            (166, 187),
            (114, 234),
            (89, 261),
            (44, 217),
            (25, 161),
            (44, 138),
            (19, 102),
        ],
    ),
    "abismo": (
        "bb78ff",
        [(16, 88), (129, 52), (153, 65), (167, 191), (16, 221), (72, 27)],
        [
            ("crystal", 137, 77),
            ("glowshroom", 150, 190),
            ("rock", 36, 127),
            ("ribs", 80, 58),
        ],
        [
            (84, 44),
            (107, 44),
            (124, 68),
            (154, 97),
            (165, 147),
            (149, 194),
            (109, 239),
            (72, 239),
            (34, 191),
            (23, 136),
            (42, 86),
        ],
    ),
    "dunas": (
        "ffdb83",
        [(64, 70), (143, 48), (169, 168), (134, 271)],
        [
            ("pillar", 45, 90),
            ("rock", 34, 183),
            ("pond", 130, 244),
            ("boulder", 157, 177),
        ],
        [
            (69, 46),
            (124, 70),
            (153, 94),
            (162, 161),
            (144, 221),
            (99, 259),
            (47, 222),
            (22, 132),
        ],
    ),
    "cidadela": (
        "ffdd8a",
        [(27, 60), (156, 64), (29, 204), (137, 220), (93, 127)],
        [("pillar", 42, 78), ("statue", 94, 61), ("flower", 145, 203)],
        [
            (54, 64),
            (134, 64),
            (171, 102),
            (170, 162),
            (132, 204),
            (107, 213),
            (105, 262),
            (81, 262),
            (79, 213),
            (45, 203),
            (17, 164),
            (18, 101),
        ],
    ),
    "campo": (
        "ffda80",
        [(39, 36), (133, 39), (164, 226), (156, 236)],
        [
            ("smash", 26, 116),
            ("dummy", 34, 68),
            ("fruittree", 151, 81),
            ("tiles", 24, 150),
            ("shieldwall", 164, 126),
            ("hurdle", 35, 206),
            ("pond", 139, 221),
        ],
        [
            (47, 64),
            (96, 46),
            (141, 68),
            (160, 131),
            (143, 214),
            (109, 247),
            (78, 265),
            (31, 218),
            (22, 131),
        ],
    ),
    "rancho": (
        "ffcf76",
        [(33, 62), (65, 57), (152, 83), (153, 231), (133, 222)],
        [
            ("hut", 55, 78),
            ("well", 147, 92),
            ("pethouse", 99, 50),
            ("haystack", 116, 55),
            ("garden", 52, 211),
            ("pond", 127, 222),
            ("tree", 30, 118),
        ],
        [
            (43, 78),
            (91, 47),
            (140, 66),
            (161, 109),
            (147, 198),
            (116, 222),
            (106, 262),
            (80, 262),
            (65, 218),
            (32, 191),
            (23, 114),
        ],
    ),
    "feira": (
        "ffbf58",
        [(14, 39), (172, 47), (13, 110), (175, 95), (69, 267), (117, 267)],
        [("flower", 25, 69), ("crate", 153, 70), ("tree", 33, 213)],
        [
            (24, 56),
            (161, 56),
            (168, 192),
            (145, 226),
            (107, 242),
            (103, 265),
            (81, 265),
            (77, 242),
            (34, 224),
            (21, 180),
        ],
    ),
}


def build(guides, output, name):
    from bundle import export

    color, lights, contacts, polygon = MAPS[name]
    folder = output / name
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(guides / f"{name}.png", folder / "terrain.png")
    width, height = 1024, 1536

    def point(x, y):
        return [round(x * width / 188), round(y * height / 300)]

    floor = Image.new("L", (width, height))
    draw = ImageDraw.Draw(floor)
    draw.polygon([tuple(point(*p)) for p in polygon], fill=255)
    if name == "feira":
        for x, y in [(47, 112), (141, 112), (47, 200), (141, 200)]:
            draw.rectangle((*point(x - 25, y - 34), *point(x + 25, y)), fill=0)
    floor.save(folder / "walkable.png")
    # A luz é uma peça independente. A pulsação usa o relógio do jogo.
    y, x = np.mgrid[-48:49, -48:49]
    glow = np.zeros((97, 97, 4), dtype=np.uint8)
    glow[:, :, :3] = list(bytes.fromhex(color))
    glow[:, :, 3] = np.round(220 * np.maximum(0, 1 - np.hypot(x, y) / 48) ** 3)
    Image.fromarray(glow).save(folder / "glow.png")
    scene = {
        "size": [width, height],
        "layers": ["terrain"],
        "collision": "walkable",
        "assets": {"glow": {"anchor": [48, 48], "radius": [0, 0]}},
        "instances": [["glow", *point(*p)] for p in lights],
    }
    if name == "feira":
        # Cada célula tem o balcão na mesma linha. A fábrica apara a transparência
        # e mantém o deslocamento local em parts.at.
        with Image.open(guides / "bancas.png") as sheet:
            for i, key in enumerate(("quitanda", "boticario", "ferreiro", "atelie")):
                u, v = i % 2 * 627, i // 2 * 627
                tile = sheet.crop((u, v, u + 627, v + 627))
                tile.resize((320, 320), Image.Resampling.LANCZOS).save(
                    folder / f"{key}.png"
                )
                scene["assets"][key] = {"anchor": [160, 300], "radius": [120, 70]}
    recipe = {
        "contacts": [{"role": role, "point": point(x, y)} for role, x, y in contacts]
    }
    (folder / "scene.json").write_text(json.dumps(scene))
    source = export(folder, recipe)
    print(compile_scene(source, name))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("factory", type=Path)
    parser.add_argument("guides", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.factory.resolve()))
    for place in MAPS:
        build(args.guides, args.output, place)
