"""Os lugares mantêm peças fixas e móveis depois de empacotados."""

import hashlib
import importlib.util
import json
from pathlib import Path

import pytest
from PIL import Image

from cardline.pet import PLACES

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "cardline/web"


@pytest.mark.parametrize("place", sorted(set(PLACES) - {"praca"}))
def test_scene_bundle(place):
    folder = WEB / "scenes" / place
    registry = json.loads(
        (WEB / "petbundles.js").read_text().split(" = ")[1].strip(";\n")
    )
    manifest = folder / registry[place]
    plan = json.loads(manifest.read_text())
    atlas = folder / plan["atlas"]
    for path in (atlas, manifest):
        assert hashlib.sha256(path.read_bytes()).hexdigest()[:16] in path.name
    assert "praca" not in registry
    if place in {"praia", "bosque"}:
        assert plan["size"] == [376, 600]
        assert len(plan["stream"]["frames"]) == 16
    else:
        assert plan["instances"]
        assert plan["size"] == ([376, 600] if place == "dunas" else [1024, 1536])
        assert plan["rects"]["terrain"][2:] == plan["size"]
        objects = {
            name
            for name, _, _ in plan["instances"]
            if plan["assets"][name]["role"] != "glow"
        }
        if place == "dunas":
            assert objects == {"column", "obelisk", "palm"}
            assert {plan["assets"][key]["role"] for key in objects} == {"sign", "palm", "boulder"}
            assert {c["role"] for c in plan["contacts"]} == {"pond", "statue", "flower"}
            assert [p["role"] for p in plan["assets"]["palm"]["parts"]] == ["fixed"] + ["leaf"] * 5
        elif place == "pico":
            assert objects == {
                "rail",
                "granite",
                "frostpine",
                "drift",
                "floe",
                "spring",
            }
            assert {c["role"] for c in plan["contacts"]} == {
                "cabin",
                "snowman",
                "lamp",
                "frozenpond",
            }
            assert all("approach" in c for c in plan["contacts"])
            assert plan["assets"]["spring"]["role"] == "ground"
            assert (
                sum(p["role"] == "leaf" for p in plan["assets"]["frostpine"]["parts"])
                == 5
            )
        elif place == "geleira":
            assert objects == {"granite", "prism", "northfloe", "southfloe"}
            assert plan["assets"]["prism"]["role"] == "icecrystal"
            assert plan["assets"]["granite"]["role"] == "boulder"
            for name in ("northfloe", "southfloe"):
                assert plan["assets"][name]["role"] == "float"
            assert {c["role"] for c in plan["contacts"]} == {"pine", "frozenpond"}
            assert all("approach" in c for c in plan["contacts"])
        elif place == "pantano":
            assert objects == {"root", "reeds", "skiff"}
            assert plan["assets"]["skiff"]["role"] == "float"
            assert plan["assets"]["root"]["role"] == "log"
            assert [p["role"] for p in plan["assets"]["reeds"]["parts"]] == [
                "fixed",
            ] + ["leaf"] * 4
            assert {c["role"] for c in plan["contacts"]} == {
                "pond", "tree", "fern", "mushroom", "boat",
            }
            assert all("approach" in c for c in plan["contacts"])
        elif place == "pedreira":
            assert objects == {"benchstone", "cargo", "sling", "iron"}
            assert {plan["assets"][key]["role"] for key in objects} == {
                "blocks", "pile", "hoist", "tool",
            }
            assert {c["role"] for c in plan["contacts"]} == {"minecart", "pickaxe"}
            assert all("approach" in c for c in plan["contacts"])
        elif place == "gruta":
            assert objects == {"amethyst", "aquamarine"}
            assert all(plan["assets"][key]["role"] == "crystal" for key in objects)
            assert {c["role"] for c in plan["contacts"]} == {
                "cavepool", "torch", "glowshroom",
            }
            assert all("approach" in c for c in plan["contacts"])
        elif place == "vulcao":
            assert objects == {"basalt", "spires", "firebush"}
            assert len({y for name, _, y in plan["instances"] if name in objects}) == 3
            assert (
                sum(p["amplitude"] > 0 for p in plan["assets"]["firebush"]["parts"])
                == 5
            )
            assert {p["role"] for p in plan["contacts"]} == {
                "torch",
                "lava",
                "minecart",
            }
        else:
            assert not objects
        roles = {c["role"] for c in plan["contacts"]}
        assert roles
        if place == "feira":
            assert {"quitanda", "boticario", "atelie", "ferreiro"} <= set(
                plan["assets"]
            )
            for key in ("quitanda", "boticario", "atelie", "ferreiro"):
                assert plan["assets"][key]["parts"][0]["file"] in plan["rects"]
        if place == "campo":
            assert {
                "smash",
                "fruittree",
                "tiles",
                "shieldwall",
                "hurdle",
                "pond",
            } <= roles
        if place == "rancho":
            assert {"hut", "well", "garden", "pond"} <= roles
    if place == "praia":
        assert set(plan["assets"]) == {"palm", "boat", "shell", "star", "rock"}
        ponds = [p["point"] for p in plan["contacts"] if p["role"] == "pond"]
        assert ponds == [[140, 120], [242, 126]]
        assert plan["stream"]["fps"] == 8
        assert len(plan["assets"]["palm"]["parts"]) == 6
        with Image.open(atlas) as sheet:
            u, v, _, _ = plan["rects"][plan["collision"]]
            x, y, _, _ = plan["rects"][plan["stream"]["frames"][0]]
            for px, py in ponds:
                assert sheet.getpixel((x + px, y + py))[:3] == (243, 223, 163)
                assert sheet.getpixel((u + px, v + py))[0] == 0
                assert sheet.getpixel((u + px, v + py + 10))[0] == 255
    elif place == "bosque":
        assert plan["shaded"]  # a sombra e a luz já estão na pintura
        kinds = [plan["assets"][name]["role"] for name, _, _ in plan["instances"]]
        assert kinds.count("lamp") == 2 and kinds.count("glow") == 2 and kinds.count("tree") == 2
        assert {"fallenlog", "berrybush", "boulder", "rock", "bush", "fern"} <= set(kinds)
        for asset in plan["assets"].values():
            if "approach" in asset:
                with Image.open(atlas) as sheet:
                    x, y, _, _ = plan["rects"][plan["collision"]]
                    u, v = asset["approach"]
                    assert sheet.getpixel((x + u, y + v))[0] > 128
        pond = next(c for c in plan["contacts"] if c["role"] == "pond")
        assert pond["point"] != pond["approach"]
        with Image.open(atlas) as sheet:
            x, y, _, _ = plan["rects"][plan["collision"]]
            for key, dry in [("approach", True), ("point", False)]:
                u, v = pond[key]
                assert (sheet.getpixel((x + u, y + v))[0] > 128) == dry
    with Image.open(atlas) as im:
        for x, y, w, h in plan["rects"].values():
            assert 0 <= x < x + w <= im.width and 0 <= y < y + h <= im.height
        for name, _, _ in plan["instances"]:
            obj = plan["assets"][name]
            assert all(p["file"] in plan["rects"] for p in obj["parts"])
            roles = [p["role"] for p in obj["parts"]]
            if obj["role"] in ("tree", "pine", "palm"):
                assert roles.count("leaf") >= 3 and "fixed" in roles
            if obj["role"] == "berrybush":
                assert roles.count("fruit") == 4
        if place == "bosque":
            assert sum(p["role"] == "grass" for p in plan["layers"]) >= 4
        x, y, w, h = plan["rects"][plan["collision"]]
        assert im.getpixel((x + w // 2, y + h // 2))[0] == 255


@pytest.mark.parametrize("key", ["../fora", "terrain"])
def test_bad_bundle_does_not_touch_registry(tmp_path, key):
    spec = importlib.util.spec_from_file_location(
        "bundle", ROOT / "scripts/import_scene.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    (tmp_path / "bundle.json").write_text(json.dumps({"files": {key: "errado"}}))
    (tmp_path / "terrain.png").write_bytes(b"incompleto")
    with pytest.raises(ValueError):
        module.compile_scene(tmp_path, "bosque", tmp_path)
    assert not (tmp_path / "petbundles.js").exists()


def test_art_checklist_matches_catalog():
    spec = importlib.util.spec_from_file_location(
        "checklist", ROOT / "scripts/arte_checklist.py"
    )
    report = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(report)
    items = list(report.rows())
    assert len({(group, key) for group, key, *_ in items}) == len(items)
    assert report.REPORT.read_text() == report.render()


def test_bosque_rest_matches_the_approved_painting(tmp_path):
    """O pacote sai da pintura aprovada, sem GPU. Parado, ele tem de ser a própria pintura, fora as quatro frutas
    e o brilho da água."""
    spec = importlib.util.spec_from_file_location("bosque", ROOT / "scripts/cena_bosque.py")
    scene = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scene)
    scene.build(tmp_path)
    doc = json.loads((tmp_path / "bundle.json").read_text())

    def piece(name):
        return Image.open(tmp_path / f"{name}.png").convert("RGBA")

    rest = piece("terrain")
    rest.alpha_composite(piece("stream-00"), tuple(doc["stream"]["at"]))
    for part in doc["layers"][1:]:
        rest.alpha_composite(piece(part["file"]), tuple(part["at"]))
    for name, x, y in doc["instances"]:
        asset = doc["assets"][name]
        if asset["role"] == "glow":
            continue
        for part in asset["parts"]:
            if part["role"] != "fruit":
                rest.alpha_composite(piece(part["file"]), tuple(a - b + c for a, b, c in zip((x, y), asset["anchor"], part["at"])))
    painting = Image.open(scene.ART).convert("RGB")
    rest = rest.convert("RGB")
    for im in (rest, painting):
        im.paste((0, 0, 0), tuple(doc["stream"]["at"]), piece("stream-00").getchannel("A"))
    assert rest.tobytes() == painting.tobytes()
    frames = {(tmp_path / f"{name}.png").read_bytes() for name in doc["stream"]["frames"]}
    assert len(frames) == 16
