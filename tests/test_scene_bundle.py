"""Cada lugar é a pintura e, por cima dela, o que se usa: as peças, os contatos e as camadas que ninguém vê."""

import hashlib
import importlib.util
import json
import math
from functools import lru_cache
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from cardline.pet import PLACES
from cardline.petdefense import FORTS, LANES, SURV_LANES, SURVIVAL

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "cardline/web"
CENTER = (188, 300)

# O que os bichinhos usavam em cada lugar antes da pintura nova (25/12/2026). O dono: "precisa respeitar os objetos e
# interações, pra continuar existindo, não pode ser uma imagem de background apenas".
KEEP = {
    "abismo": {"crystal", "glowshroom", "rock", "ribs"},
    "arena": {"rack", "dummy", "barrel"},
    "bosque": {"tree", "boulder", "rock", "berrybush", "pond", "fallenlog", "lamp", "bush", "fern"},
    "campo": {"smash", "dummy", "fruittree", "tiles", "shieldwall", "hurdle", "pond"},
    "cidadela": {"pillar", "statue", "flower"},
    "dunas": {"sign", "boulder", "palm", "pond", "statue", "flower"},
    "feira": {"flower", "crate", "tree"},
    "forte": {"rack", "shieldwall", "dummy", "bench"},
    "geleira": {"icecrystal", "boulder", "float", "frozenpond", "pine"},
    "gruta": {"crystal", "cavepool", "glowshroom", "torch"},
    "pantano": {"log", "bush", "float", "pond", "boat", "mushroom", "tree", "fern"},
    "pedreira": {"blocks", "pile", "hoist", "tool", "minecart", "pickaxe"},
    "pico": {"pine", "boulder", "railing", "cabin", "frozenpond", "snowman", "lamp"},
    "praca": {"kiosk", "tree", "pond", "fountain", "flower", "statue", "bench", "rock", "fruittree"},
    "praia": {"palm", "boat", "rock", "star", "shell", "pond"},
    "rancho": {"hut", "well", "pethouse", "haystack", "garden", "pond", "tree"},
    "vulcao": {"boulder", "obsidian", "bush", "minecart", "torch", "lava"},
}
# A pedra, a madeira e o ferro não balançam com o vento.
FIRM = {"rock", "boulder", "obsidian", "crystal", "icecrystal", "statue", "pillar", "fountain", "well", "hut", "cabin", "kiosk", "bench",
        "crate", "barrel", "rack", "dummy", "smash", "hurdle", "shieldwall", "blocks", "pile", "boat", "sign", "ribs", "fallenlog", "log"}
every_place = pytest.mark.parametrize("place", sorted(PLACES))


def script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"scripts/{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def catalog():
    return json.loads((WEB / "petbundles.js").read_text().split(" = ")[1].strip(";\n"))


@lru_cache(None)
def scene(place):
    folder = WEB / "scenes" / place
    plan = json.loads((folder / catalog()[place]).read_text())
    with Image.open(folder / plan["atlas"]) as im:
        return plan, im.convert("RGBA")


def cut(place, name):
    plan, atlas = scene(place)
    x, y, w, h = plan["rects"][name]
    return atlas.crop((x, y, x + w, y + h))


def seen(im):  # o WebP não guarda a cor do que é transparente
    return Image.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, 255)), im).tobytes(), im.getchannel("A").tobytes()


def roles(plan):
    return {plan["assets"][name]["role"] for name, _, _ in plan["instances"]} | {c["role"] for c in plan["contacts"]}


def points(plan):
    """Onde um bichinho para: o apoio de cada peça e de cada contato, onde ele aparece, o caixote e as arcas."""
    for name, asset in plan["assets"].items():
        for key in ("approach", "hide"):
            if key in asset:
                yield f"{name}.{key}", asset[key]
    for contact in plan["contacts"]:
        yield contact["role"], contact["approach"]
    for spot in plan["spawns"]["pets"]:
        yield "bichinho", spot
    for key in ("crate", "pile"):
        if key in plan.get("loot", {}):
            yield key, plan["loot"][key]


def test_every_place_has_a_painted_scene():
    assert set(catalog()) == set(PLACES) == set(KEEP)
    for place, manifest in catalog().items():
        folder = WEB / "scenes" / place
        assert sorted(p.name for p in folder.iterdir()) == sorted([manifest, scene(place)[0]["atlas"]]), place
        for path in folder.iterdir():
            assert hashlib.sha256(path.read_bytes()).hexdigest()[:16] in path.name


@every_place
def test_scene_bundle(place):
    plan, atlas = scene(place)
    assert plan["size"] == [376, 600] and plan["rects"]["terrain"][2:] == plan["size"]
    assert 0 < plan["light"] < 1  # a neve do Natal começa na luz do chão
    for x, y, w, h in plan["rects"].values():
        assert 0 <= x < x + w <= atlas.width and 0 <= y < y + h <= atlas.height
    for stream in plan["streams"]:
        assert len(stream["frames"]) == 16 and len({cut(place, f).tobytes() for f in stream["frames"]}) > 4
    for name, asset in plan["assets"].items():
        kinds = [p["role"] for p in asset["parts"]]
        assert all(p["file"] in plan["rects"] for p in asset["parts"])
        if asset["role"] in ("tree", "pine", "palm", "fruittree"):
            assert kinds.count("leaf") >= 3 and "fixed" in kinds, f"{name}: a copa mexe em cachos"
        if asset["role"] == "berrybush" or place == "praca" and asset["role"] == "fruittree":
            assert kinds.count("fruit") >= 3, name
        if asset["role"] in FIRM:
            assert not any(p["amplitude"] for p in asset["parts"] if p["role"] == "fixed"), name


@every_place
def test_the_interactions_of_the_place_are_still_there(place):
    plan, _ = scene(place)
    assert KEEP[place] <= roles(plan)
    # O bichinho anda do meio do campo até cada um deles, sem atravessar pedra, água nem mato.
    ground = cut(place, plan["collision"]).convert("L")
    pen = ImageDraw.Draw(ground)
    for name, x, y in plan["instances"]:
        if plan["assets"][name]["role"] not in ("glow", "ground", "hoist", "tool", "float"):
            rx, ry = plan["assets"][name]["radius"]
            pen.ellipse((x - rx, y - ry, x + rx, y + ry), fill=0)
    ImageDraw.floodfill(ground, CENTER, 128)
    for name, spot in points(plan):
        near = ground.crop((spot[0] - 4, spot[1] - 4, spot[0] + 5, spot[1] + 5))
        assert near.getextrema()[0] <= 128 and 128 in near.tobytes(), f"{name}: ninguém chega em {spot}"


@every_place
def test_the_invisible_layers_agree_with_the_defense(place):
    """As rotas e os nascimentos são desenho: o lado de cada monstro continua sendo o que o servidor sorteou."""
    plan, _ = scene(place)
    lanes = SURV_LANES if place in SURVIVAL else LANES if place in FORTS else ()
    ground = cut(place, plan["collision"]).convert("L")
    monsters, ways = plan["spawns"]["monsters"], plan["routes"]
    assert len(monsters) == len(ways) == len(lanes)
    for (dx, dy), spot, way in zip(lanes, monsters, ways):
        assert way[0] == spot["at"] and tuple(way[-1]) == CENTER
        x, y = (way[0][0] - CENTER[0]) / 170, (way[0][1] - CENTER[1]) / 250
        assert (x * dx + y * dy) / math.hypot(x, y) / math.hypot(dx, dy) > 0.8, f"{spot}: nasce do lado errado"
        assert math.dist(way[0], CENTER) > 90
        for (x0, y0), (x1, y1) in zip(way[1:], way[2:]):  # só a primeira perna sai de trás da moldura
            steps = int(math.dist((x0, y0), (x1, y1)) / 4) + 1
            for k in range(1, steps + 1):
                at = round(x0 + (x1 - x0) * k / steps), round(y0 + (y1 - y0) * k / steps)
                assert ground.crop((at[0] - 3, at[1] - 3, at[0] + 4, at[1] + 4)).getextrema()[1] > 128, f"a rota atravessa em {at}"
    pets = plan["spawns"]["pets"]
    assert len(pets) >= 6 and len({tuple(p) for p in pets}) == len(pets)
    assert ("loot" in plan) == (place in SURVIVAL or place in FORTS)


@every_place
def test_at_rest_the_scene_is_the_painting(place):
    """O recorte não muda a arte: com tudo parado, a cena montada é a pintura aprovada, fora a água e as frutas que se mexem."""
    plan, _ = scene(place)
    rest = cut(place, "terrain")
    for part in plan["layers"][1:]:
        rest.alpha_composite(cut(place, part["file"]), tuple(part["at"]))
    loose = Image.new("L", rest.size)
    for stream in plan["streams"]:
        loose.paste(255, tuple(stream["at"]), cut(place, stream["frames"][0]).getchannel("A"))
    stands = [(name, *asset["foot"]) for name, asset in plan["assets"].items() if "counter" in asset]
    for name, x, y in plan["instances"] + stands:
        asset = plan["assets"][name]
        if asset["role"] == "glow":
            continue
        for part in asset["parts"]:
            at, piece = tuple(a - b + c for a, b, c in zip((x, y), asset["anchor"], part["at"])), cut(place, part["file"])
            if part["file"] == "berry" or "frames" in part:
                loose.paste(255, at, piece.getchannel("A"))
            else:
                rest.alpha_composite(piece, at)
    with Image.open(ROOT / f"docs/cenas/{place}/pintura.png") as im:
        painting = im.convert("RGB")
    rest = rest.convert("RGB")
    for im in (rest, painting):
        im.paste((0, 0, 0), (0, 0), loose)
    assert rest.tobytes() == painting.tobytes()


@every_place
def test_the_pack_comes_from_the_recipe(place, tmp_path):
    """Mudou a pintura, a camada ou a receita? Monte o pacote de novo (docs/cenas-modulares.md)."""
    script("cena_pintada").build(place, tmp_path)
    made, plan = json.loads((tmp_path / "bundle.json").read_text()), scene(place)[0]
    for name in made.pop("files"):
        with Image.open(tmp_path / f"{name}.png") as im:
            assert seen(im.convert("RGBA")) == seen(cut(place, name)), name
    assert made == {key: plan[key] for key in made}


def test_the_fair_keeps_its_four_stands():
    assets = scene("feira")[0]["assets"]
    assert {name for name, asset in assets.items() if "counter" in asset} == {"quitanda", "boticario", "atelie", "ferreiro"}


@pytest.mark.parametrize("key", ["../fora", "terrain"])
def test_bad_bundle_does_not_touch_registry(tmp_path, key):
    (tmp_path / "bundle.json").write_text(json.dumps({"files": {key: "errado"}}))
    (tmp_path / "terrain.png").write_bytes(b"incompleto")
    with pytest.raises(ValueError):
        script("import_scene").compile_scene(tmp_path, "bosque", tmp_path)
    assert not (tmp_path / "petbundles.js").exists()


def test_a_route_through_the_wall_is_refused(tmp_path):
    script("cena_pintada").build("bosque", tmp_path)
    doc = json.loads((tmp_path / "bundle.json").read_text())
    doc["routes"][0].insert(2, [10, 10])
    (tmp_path / "bundle.json").write_text(json.dumps(doc))
    with pytest.raises(ValueError, match="A rota atravessa"):
        script("import_scene").compile_scene(tmp_path, "bosque", tmp_path)


def test_art_checklist_matches_catalog():
    report = script("arte_checklist")
    items = list(report.rows())
    assert len({(group, key) for group, key, *_ in items}) == len(items)
    assert report.REPORT.read_text() == report.render()
