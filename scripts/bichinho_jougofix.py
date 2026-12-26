"""Monta os atlas do Jougofix. Rode na raiz com uv run python -m scripts.bichinho_jougofix."""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw

from scripts.bichinho_jougofix_pixel import PALETTES, render

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "cardline/web/pets/jougofix"
ELEMENTS = ("folha", *PALETTES)
STAGES = ("child", "young", "adult", "veteran")
CLIPS = {
    "idle": (8, 150),
    "walk": (8, 100),
    "run": (8, 72),
    "attack": (12, 95),
    "critical": (12, 85),
    "power": (12, 104),
    "hurt": (5, 82),
    "dodge": (8, 78),
    "eat": (8, 115),
    "drink": (8, 125),
    "pick": (8, 125),
    "sleep": (6, 240),
    "blink": (4, 72),
    "victory": (10, 110),
    "defeat": (8, 130),
    "guard": (6, 132),
    "watch": (6, 142),
    "happy": (8, 110),
    "angry": (6, 110),
    "sad": (6, 145),
}
LOOPS = {
    "idle",
    "walk",
    "run",
    "eat",
    "sleep",
    "guard",
    "watch",
    "happy",
    "angry",
    "sad",
}


def rare_layers(folder):
    """A casca do guardião e as asas de pétala da fada brotam sobre o casco adulto."""
    result = []
    for name in ("casca", "asas_petala"):
        im = Image.new("RGBA", (105, 83))
        draw = ImageDraw.Draw(im)
        if name == "asas_petala":
            # A asa maior aponta para trás; a curta cobre sua raiz por cima.
            for contour, midrib in (
                (
                    [
                        (92, 69),
                        (67, 56),
                        (30, 36),
                        (11, 16),
                        (9, 5),
                        (33, 7),
                        (59, 21),
                        (81, 41),
                    ],
                    [(14, 9), (45, 28), (83, 58)],
                ),
                (
                    [
                        (94, 69),
                        (72, 72),
                        (46, 68),
                        (23, 59),
                        (17, 49),
                        (32, 44),
                        (59, 48),
                        (84, 58),
                    ],
                    [(21, 51), (51, 58), (87, 65)],
                ),
            ):
                draw.polygon(contour, fill="#cb6894", outline="#402b48", width=3)
                draw.line(midrib, fill="#ffd5c8", width=3)
        else:
            draw.polygon(
                [(15, 52), (33, 40), (63, 42), (95, 59), (81, 72), (49, 77), (20, 67)],
                fill="#795438",
                outline="#382c30",
                width=3,
            )
            draw.line([(22, 59), (46, 51), (58, 55), (82, 58)], fill="#be965c", width=4)
            for x, y in ((22, 50), (43, 44), (67, 46)):
                draw.polygon(
                    [
                        (x + 6, y + 4),
                        (x - 4, y - 6),
                        (x - 7, y - 23),
                        (x + 3, y - 19),
                        (x + 12, y - 7),
                    ],
                    fill="#71a847",
                    outline="#324339",
                    width=3,
                )
                draw.line([(x - 4, y - 18), (x + 5, y - 4)], fill="#c7dc70", width=2)
        path = f"{name}.png"
        im.save(folder / path)
        result.append(
            {
                "id": name,
                "src": path,
                "op": "ADD",
                "anchor": "mantle",
                "x": -78,
                "y": -62,
                "z": 45,
                "when": {"rare": name},
            }
        )
    return result


def source(pose):
    return {
        "src": f"{pose}-folha.webp",
        "elementSources": {e: f"{pose}-{e}.webp" for e in PALETTES},
    }


def atlas(folder, row, pose, element, count):
    sheet = Image.new("RGBA", (1536, 384 * ((count + 3) // 4)))
    frames = []
    for i in range(count):
        image, points = render(row, element, pose, i, count)
        left, top, right, bottom = image.getbbox()
        if left == 0 or right == 128 or top == 0 or bottom > 127:
            raise ValueError((row, pose, element, i, image.getbbox()))
        # A grade de 128 vira a de 384. Duas linhas alinham a sola em 365.
        sheet.paste(
            image.resize((384, 384), Image.Resampling.NEAREST),
            (384 * (i % 4), 384 * (i // 4) + 2),
        )
        anchors = {name: [u * 3, v * 3 + 2] for name, (u, v) in points.items()}
        anchors["root"] = [192, 365]
        frames.append({"anchors": anchors})
    sheet.save(folder / f"{pose}-{element}.webp", lossless=True, method=3)
    return frames


def build(target):
    for row, stage in enumerate(STAGES):
        folder = target if stage == "adult" else target / stage
        folder.mkdir(parents=True, exist_ok=True)
        suffix = ("-child", "-young", "", "")[row]
        layers = [
            dict(
                id="base",
                op="RECOLOR",
                region="skin",
                z=40,
                anchor="root",
                x=-192,
                y=-365,
                atlas=True,
                **source("idle"),
            ),
            dict(
                id="card",
                src=("../" if stage == "adult" else "../../")
                + f"emblemas/folha{suffix}.png",
                z=60,
                op="ADD",
                anchor="card",
                x=(-65, -78, -89, -89)[row],
                y=(-55, -55, -47, -47)[row],
                when={"card": True},
            ),
        ]
        if row >= 2:
            layers.extend(rare_layers(folder))
        animations = {}
        for pose, (count, ms) in CLIPS.items():
            frames = atlas(folder, row, pose, "folha", count)
            for element in PALETTES:
                atlas(folder, row, pose, element, count)
            seq = dict(
                frames=list(range(count)),
                loop=pose in LOOPS,
                frameDurationMs=ms,
                frameData=frames,
            )
            if pose != "idle":
                seq["overrides"] = {"base": source(pose)}
            if pose in ("attack", "critical", "power"):
                seq["releaseFrame"] = 6
            if pose in ("pick", "drink"):
                seq["contactFrame"] = 4
            animations[pose] = seq
        plan = dict(
            version=1,
            species="jougofix",
            stage=stage,
            frameSize=384,
            origin=[192, 365],
            frameCount=8,
            atlasColumns=4,
            frameDurationMs=150,
            showEquipment=False,
            sceneScale=4 / 3,
            smoothReduction=True,
            skinColors=[
                ["#03495a", "#075461"],
                ["#086b6c", "#088382"],
                ["#23b7a1"],
                ["#40d085"],
                ["#7ef9ce"],
            ],
            layers=layers,
            animations=animations,
            frames=animations["idle"]["frameData"],
        )
        (folder / "manifest.json").write_text(
            json.dumps(plan, separators=(",", ":")) + "\n"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", nargs="?", type=Path, default=TARGET)
    build(parser.parse_args().destino)
