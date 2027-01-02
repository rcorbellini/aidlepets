"""Cada lugar é a pintura e, por cima dela, o que se usa: as peças, os contatos e as camadas que ninguém vê."""

import hashlib
import importlib.util
import json
import math
import re
import shutil
import subprocess
from functools import lru_cache
from itertools import combinations
from pathlib import Path

import numpy as np
import pytest
from PIL import Image, ImageDraw

from cardline import pet, petagenda, petarms, petpower, petranch, petrupture, petsessions, petshop, petskills
from cardline.pet import ELEMENTS, PLACES, STALLS, TRIP_FIND_ROOMS, TRIP_ROOMS, TRIPS, WHEEL
from cardline.petdefense import BOSSES, FORTS, LANES, MONSTERS, REGIONS, SURV_LANES, SURVIVAL, species
from cardline.petgear import CHEST, KINDS, MATERIALS, RELICS
from cardline.petshop import TOP
from cardline.petunique import UNIQUES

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
    "rancho": {"hut", "well", "haystack", "garden", "pond", "tree"},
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


def logical(place):
    """O pacote na grade de 376 × 600, mesmo quando a pintura tem o dobro dos pixels."""
    plan = scene(place)[0]
    k = plan["size"][0] // 376
    if k == 1:
        return plan

    def down(v):
        return [down(x) for x in v] if isinstance(v, list) else {n: down(x) for n, x in v.items()} if isinstance(v, dict) else v // k if type(v) is int else v

    keep = {key: plan[key] for key in ("rects", "narrow") if key in plan}
    return {**down({key: v for key, v in plan.items() if key not in keep}), **keep}


def floor(place):
    return cut(place, scene(place)[0]["collision"]).convert("L").resize((376, 600), Image.NEAREST)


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
        plan = scene(place)[0]
        assert sorted(p.name for p in folder.iterdir()) == sorted([manifest, plan["atlas"], *plan.get("skies", {}).values()]), place
        for path in folder.iterdir():
            assert hashlib.sha256(path.read_bytes()).hexdigest()[:16] in path.name


@every_place
def test_scene_bundle(place):
    plan, atlas = scene(place)
    assert plan["size"] in ([376, 600], [752, 1200]) and plan["rects"]["terrain"][2:] == plan["size"]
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
    plan = logical(place)
    assert KEEP[place] <= roles(plan)
    # O bichinho anda do meio do campo até cada um deles, sem atravessar pedra, água nem mato.
    ground = floor(place)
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
    plan = logical(place)
    lanes = SURV_LANES if place in SURVIVAL else LANES if place in FORTS else ()
    ground = floor(place)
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
    for name, x, y in plan["instances"]:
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
    recipe, plan = script("cena_pintada"), scene(place)[0]
    skies = recipe.lights(place)
    assert set(plan.get("skies", {})) == set(skies)
    for sky, art in {None: None, **skies}.items():
        recipe.build(place, tmp_path, art)
        made = json.loads((tmp_path / "bundle.json").read_text())
        with Image.open(WEB / "scenes" / place / (plan["skies"][sky] if sky else plan["atlas"])) as im:
            atlas = im.convert("RGBA")
        for name in made.pop("files"):
            x, y, w, h = plan["rects"][name]
            with Image.open(tmp_path / f"{name}.png") as im:
                assert seen(im.convert("RGBA")) == seen(atlas.crop((x, y, x + w, y + h))), (sky, name)
        assert made == {key: plan[key] for key in made}


# -- as bancas da Feira. O dono (25/12/2026): "na feira cada lvl dos feirante tinha um visual diferente, menos lvl mais
#    simples, mais lvl mais composto, e tinha animação de construção quando estava mudando de lvl, precisa retomar"


def packs(web=WEB):
    return json.loads((web / "petpacks.js").read_text().split(" = ", 1)[1].rstrip(";\n"))


@lru_cache(None)
def pack_sheet(path):
    with Image.open(WEB / path.lstrip("/")) as im:
        return im.convert("RGBA")


def stall(name):
    pack = packs()["bancas"]
    x, y, w, h, *_ = pack["rects"][name]
    return pack_sheet(pack["atlas"]).crop((x, y, x + w, y + h))


def test_each_stall_has_a_look_per_level():
    pack = packs()["bancas"]
    for key in STALLS:
        looks = [stall(f"{key}-{level}") for level in range(1, TOP + 1)]
        assert len({im.tobytes() for im in looks}) == TOP, key
        painted = [sum(a > 0 for a in im.getchannel("A").tobytes()) for im in looks]
        assert painted[0] == min(painted) and painted[-1] > 1.6 * painted[0], f"{key}: o nível 1 é o mais simples"
        assert all(f"{key}-{level}-f" in pack["rects"] for level in range(1, TOP + 1)), f"{key}: falta o balcão"
        assert len({stall(f"{key}-{pose}").tobytes() for pose in ("parado", "pisca", "braco", "festa")}) == 4, key
        assert any(first == 6 for first, *_ in pack["luzes"][key]), f"{key}: as lanternas chegam no nível 6"
    for name in ("andaime", "cavalete", "martelo-0", "martelo-1"):  # a obra
        assert stall(name).getbbox(), name
    for name, frames in pack["fogo"].items():
        assert name.startswith("ferreiro") and all(len({stall(f).tobytes() for f in fire}) > 2 for fire in frames)


def test_the_stalls_stand_on_blocked_ground():
    """O pé da maior banca barra a passagem, e a praça entre elas fica livre."""
    ground = floor("feira")
    code = (WEB / "petstalls.js").read_text()
    spots = {key: (float(x) * 2, float(y) * 2) for key, x, y in re.findall(r"(\w+): \[([\d.]+), ([\d.]+)\]", code.split("PET_STALL_AT = ")[1].split("}")[0])}
    assert set(spots) == set(STALLS)
    for x, y in spots.values():
        assert ground.crop((int(x) - 50, int(y) - 20, int(x) + 50, int(y))).getextrema() == (0, 0)
    assert ground.crop((166, 120, 214, 460)).getextrema() == (255, 255)


def test_each_place_has_a_thumbnail_of_its_own():
    shots = packs()["miniaturas"]
    assert set(PLACES) <= set(shots)
    assert len({pack_sheet(path).tobytes() for path in shots.values()}) == len(shots)
    assert all(im.width == im.height >= 96 for im in map(pack_sheet, shots.values()))


def test_while_the_painting_loads_the_place_is_a_stain_of_its_colors():
    """A pintura demora um instante para chegar. Até lá a página mostra a mancha do lugar, nunca o desenho antigo."""
    stains = packs()["manchas"]
    lit = {f"{place}-{name}" for place in PLACES for name in scene(place)[0].get("skies", {})}
    assert set(stains) == set(PLACES) | lit
    for name in lit:
        assert re.fullmatch(r"[0-9a-f]{1008}", stains[name]) and stains[name] != stains[name.split("-")[0]], name
    for place in PLACES:
        code = stains[place]
        assert re.fullmatch(r"[0-9a-f]{1008}", code), place
        ink = np.array([int(code[i:i + 2], 16) for i in range(0, 96, 2)]).reshape(16, 3)
        with Image.open(ROOT / f"docs/cenas/{place}/pintura.png") as im:
            art = np.asarray(im.convert("RGB").resize((376, 600), Image.BOX)).astype(int)
        middle = ink[int(code[96 + 19 * 24 + 12], 16)]
        assert abs(middle - art[304:320, 192:208].mean((0, 1))).max() < 24, place  # a mancha está no lugar certo


def test_the_hiding_bush_covers_him_and_matches_the_place():
    """No esconde-esconde, a moita cobre o bichinho inteiro (24 x 24 unidades, 48 pixels da pintura) e tem a cor do lugar."""
    pack, code = packs()["moitas"], (WEB / "petscenery.js").read_text()
    (w, h), kinds = pack["tela"], pack["tipos"]
    chosen = dict(re.findall(r"(\w+): '(\w+)'", code.split("const BUSH = {")[1].split("}")[0]))
    assert set(chosen) <= set(PLACES) and set(chosen.values()) | {"verde"} == set(kinds)
    with Image.open(WEB / pack["atlas"].lstrip("/")) as im:
        assert im.size == (w * len(kinds), h)
        for i, kind in enumerate(kinds):
            x0, y0, x1, y1 = im.crop((i * w, 0, (i + 1) * w, h)).getbbox()
            assert x1 - x0 >= 48 and y1 - y0 >= 44 and y1 >= h - 2, kind
            assert abs((x0 + x1) / 2 - w / 2) <= 2, kind  # o pé fica no meio da célula


def test_the_floor_tone_is_the_one_he_steps_on():
    """A força da luz dele de noite e a cor atrás da cena saem da pintura: o tom é o do chão de andar, e não o da mata em volta."""
    tones, code = packs()["chao"], (WEB / "app.js").read_text()
    assert set(tones) == set(PLACES)
    light = {place: [sum(k * int(c[i:i + 2], 16) for k, i in ((.299, 1), (.587, 3), (.114, 5))) for c in three] for place, three in tones.items()}
    assert all(dark <= mid <= bright for mid, dark, bright in light.values())
    assert light["vulcao"][0] < light["abismo"][0] < light["forte"][0] < light["bosque"][0] < light["praia"][0]
    table = code.split("const PET_SCENES = ")[1].split("}]));")[0]
    named = set(re.findall(r"(\w+): \.\d+", table)) | set(re.findall(r"'(\w+)'", table))
    assert named <= set(PLACES)  # o escuro, o raio e a água são de lugares que existem


def test_every_place_stands_on_the_painted_map():
    """Cada lugar e cada expedição tem o chão dele numa das duas pinturas, sem um pino em cima do outro."""
    code, pack = (WEB / "petmap.js").read_text(), packs()["mapas"]
    spots = [{key: (int(x), int(y)) for key, x, y in re.findall(r"(\w+): \[(\d+), (\d+)\]", code.split(f"const {name} = petMapSpots({{")[1].split("});")[0])} for name in ("PET_MAP", "PET_MAP2")]
    assert set(spots[0]) == {key for key in PLACES if not PLACES[key].get("region")} | set(TRIPS)
    assert set(spots[1]) == {key for key in PLACES if PLACES[key].get("region")}
    for places, view in zip(spots, ("vale", "fronteira"), strict=True):
        assert pack[view]["size"] == [324, 288] and pack[view]["streams"], view
        assert all(20 <= x <= 304 and 40 <= y <= 270 for x, y in places.values())
        for a, b in combinations(places.values(), 2):  # a placa tem uns 60 x 20 pixels: ou um lugar fica ao lado do outro, ou embaixo
            assert abs(a[0] - b[0]) > 44 or abs(a[1] - b[1]) > 24, (view, a, b)
    fog = re.findall(r"(\w+): \[\d+, \d+, \d+, \d+\]", code.split("const PET_MAP_FOG = {")[1].split("};")[0])
    assert set(fog) == set(spots[1])  # só a fronteira abre com o nível


def test_every_expedition_room_is_painted_and_playable():
    """Cada sala que o servidor sorteia tem a pintura, a travessia no app.js e o recorte do que passa na frente dele."""
    drawn = {kind for plan in TRIP_ROOMS.values() for kind in (plan["first"], *plan["rooms"], *plan.get("sea", ()), plan.get("land"))} - {None}
    drawn |= set(TRIP_FIND_ROOMS.values())
    pack, code = packs()["salas"], (WEB / "app.js").read_text()
    assert set(pack["rooms"]) == drawn
    assert set(re.findall(r"^  (\w+): \{ label:", code.split("const PET_TRIP_ROOMS = {")[1].split("\n};")[0], re.M)) == drawn
    spots = set(re.findall(r"'(\w+)'", code.split("const PET_ACT_SPOTS = {")[1].split("};")[0]))
    trail = 146  # a linha do pé dele, na pintura (dois pixels por unidade)
    for name, room in pack["rooms"].items():
        sheet = pack_sheet(room["atlas"])
        assert room["base"][2:] == [480, 216], name
        for sx, sy, w, h, x, y, foot, how in room["front"]:
            assert sx + w <= sheet.width and sy + h <= sheet.height and x + w <= 480 and y + h <= 216, name
            assert how in ("", "folha", "oco", "ripas") and (name == "rochedo" or foot > trail), f"{name}: a peça passa na frente dele"
        assert all(kind in spots and 0 < x < 480 and trail - 32 <= y <= trail + 18 for kind, x, y in room["things"]), f"{name}: a coisa fica ao alcance dele"
        assert all(0 <= x < 480 and 0 <= y < 216 for x, y in room["lights"]), name
        folder = ROOT / "docs/cenas/expedicao" / name
        loose = [n for piece in json.loads((folder / "receita.json").read_text()).get("front", []) if piece.get("loose") for n in piece["layers"]]
        if loose:  # a peça que se mexe deixa ver o que há atrás dela: o chão pintado, nunca um buraco
            with Image.open(folder / "camadas.png") as layers, Image.open(folder / "atras.png") as behind:
                assert (np.array(behind.convert("RGBA"))[..., 3][np.isin(np.array(layers), loose)] == 255).all(), name
    assert {name for name, room in pack["rooms"].items() if room["water"]} >= {*TRIP_ROOMS["ilha"]["sea"], "chegada", "pier"}  # o mar anda
    assert pack["rooms"]["riacho"]["streams"] and pack["rooms"]["fogueira"]["streams"]  # o riacho corre e o fogo queima
    ways = [how for *_, how in pack["rooms"]["ponte"]["front"]]
    assert "ripas" in ways and "oco" in [how for *_, how in pack["rooms"]["oco"]["front"]]  # as tábuas cedem, e o tronco o esconde
    assert set(re.findall(r"petRooms\.bit\(\w+, '([\w-]+)'", code)) <= set(pack["bits"]["rects"])
    assert "Object.assign(PET_FLOOR" not in code  # a faixa da sala entra por `zone`: o chão só tem leitura, e escrever nele parava a cena


def test_every_monster_is_a_painting_with_five_poses_and_a_blow():
    """Cada espécie que a defesa manda tem o desenho dela, o jeito de andar e o golpe. A cor do elemento acha a pintura."""
    pack, code = packs()["monstros"], (WEB / "petmonsters.js").read_text()
    beasts, blows, moves = pack["bichos"], pack["golpes"], code.split("const MOVES = {")[1].split("\n  };")[0]
    kinds = {place: [k for k, m in MONSTERS.items() if m.get("region") == (place if place in REGIONS else None)] for place in SURVIVAL}
    due = {species(place, kind) for place, own in kinds.items() for kind in own + ["cogumelinho"] * ("cogumelo" in own)}
    assert set(beasts) == due | {"mumiazinha"}  # a cria da Múmia só existe na página
    sheds = set(re.findall(r"^    (\w+)\(c, ", code.split("const SHED = {")[1].split("\n  };")[0], re.M))
    for key, beast in beasts.items():
        sheet = pack_sheet(pack["atlas"][beast["f"]])
        poses = [sheet.crop((x, y, x + w, y + h)) for x, y, w, h, *_ in beast["q"]]
        assert len({im.tobytes() for im in poses}) == 5, f"{key}: cada pose é um desenho"
        assert beast["anda"] in {"pulo", "patas", "pes", "rasteja", "flutua", "voa"} and beast["peca"] in blows, key
        assert re.search(rf"^    {beast['golpe']}: ", moves, re.M) and beast.get("solta", "brasa") in sheds, key
        assert bool(beast.get("tiro")) == (beast["golpe"] in ("cuspe", "magia")), f"{key}: quem ataca de longe solta o tiro"
        assert 11 <= beast["largo"] <= 31 and 13 <= beast["alto"] <= 26, key
        big = beast["g"][0][2] / beast["q"][0][2]
        assert 1.2 < big < 1.45, f"{key}: o gigante cresce 1,3"
        art = np.array(poses[0])
        inks = {bytes(ink).hex() for ink in np.unique(art[art[..., 3] > 0][:, :3], axis=0)}
        assert inks & set(beast["cor"]), f"{key}: a cor que troca com o elemento não está na pintura"
    for name, blow in blows.items():
        assert len(blow["q"]) == 4 and blow.get("el", "folha") in ELEMENTS, name


def test_every_boss_is_a_painting_in_both_moods():
    """Os doze têm as cinco poses, inteiros e feridos, e a relíquia. O ponto de onde sai o golpe cai em cima do desenho."""
    pack, code = packs()["chefes"], (WEB / "petchiefs.js").read_text()
    muzzle = dict(re.findall(r"(\w+): '(\w+)'", code.split("const MUZZLE = {")[1].split("}")[0]))
    assert set(pack["bichos"]) == {boss["key"] for boss in BOSSES.values()} <= set(pack["retratos"])
    for key, chief in pack["bichos"].items():
        sheet = np.array(pack_sheet(pack["atlas"][key]))
        poses = [sheet[y:y + h, x:x + w] for x, y, w, h, *_ in chief["q"]]
        bags = chief.get("bolsas", "")  # as cinco poses de novo para cada jeito das bolsas dela: a pequena aberta e as duas
        assert bags == ("mv" if key == "reigosma" else "") and len(poses) == 11 + 5 * len(bags), key
        assert len({p.tobytes() for p in poses}) == len(poses), f"{key}: cada pose é um desenho"
        assert chief["anda"] in {"anda", "voa", "ondula"} and 64 <= chief["largo"] <= 84 and 54 <= chief["alto"] <= 76, key
        inks = {bytes(ink).hex() for art in poses[:10] for ink in np.unique(art[art[..., 3] > 0][:, :3], axis=0)}
        assert chief["furia"] and set(chief["furia"]) <= inks, f"{key}: a cor que troca na fúria não está na pintura"
        assert set(chief["pontos"]) >= {"reliquia", muzzle.get(key, "dorso")}, key
        for name, spots in chief["pontos"].items():
            for art, (_, _, _, _, dx, dy), spot in zip(poses, chief["q"], spots, strict=False):
                for x, y, *_ in (spot if spot and isinstance(spot[0], list) else [spot] if spot else []):
                    ys, xs = np.nonzero(art[..., 3])
                    away = np.hypot(xs + dx - x, ys + dy - y).min()
                    assert away <= 9, f"{key}: o ponto {name} ({x}, {y}) está a {away:.0f} px do corpo"


def test_every_boss_has_a_chest_of_its_own():
    """O dono (25/12/2026): "os chefões podem ter seus próprios baús hoje todos tem um baú especial mas ele é genérico"."""
    pack = packs()["chefes"]
    assert set(pack["baus"]) == set(pack["caixas"]) == {boss["key"] for boss in BOSSES.values()} | {"rainha", "reuniao", "hora", "ruptura"}
    sheet, looks = np.array(pack_sheet(pack["atlas"]["baus"])), set()
    for key, chest in pack["baus"].items():
        states = [sheet[y:y + h, x:x + w] for x, y, w, h, *_ in chest["q"]]
        assert len({art.tobytes() for art in states}) == 3, f"{key}: fechado, abrindo e aberto são três desenhos"
        assert states[2].shape[0] > states[0].shape[0], f"{key}: a tampa sobe"
        looks.add(states[0].tobytes())
        lone, width, height = pack["caixas"][key]
        assert pack_sheet(lone).size == (width * 2, height * 2) and 20 <= width <= 36, key
    assert len(looks) == len(pack["baus"])


def test_the_queen_has_the_neck_and_the_jewel_of_each_brother():
    pack = packs()["chefes"]
    queen, sheet = pack["rainha"], np.array(pack_sheet(pack["atlas"]["rainha"]))
    assert set(queen["filhos"]) == {boss["key"] for boss in BOSSES.values()}, "filho sem pescoço aparece na Rainha com a cabeça de outro"
    assert set(queen["joias"]) == set(queen["trono"]["cores"]) == {boss["key"] for boss in BOSSES.values()}
    for mood in ("calma", "furia", "ferida", "cansada", "cansada-ferida"):
        assert f"{mood}:0" in queen["corpo"] and f"{mood}:1" in queen["corpo"], mood
    for mood in ("calma", "furia", "ferida"):  # a joia fica em cima da roda, em todo humor
        sx, sy, w, h, dx, dy = queen["corpo"][f"roda:{mood}"]
        for key, (x, y) in queen["joias"].items():
            assert 0 <= x - dx < w and 0 <= y - dy < h and sheet[sy + y - dy, sx + x - dx, 3], f"{key}: a joia caiu fora da roda {mood}"
    for key, son in queen["filhos"].items():
        art = np.array(pack_sheet(pack["atlas"][f"rainha-{key}"]))
        assert len({art[y:y + h, x:x + w].tobytes() for x, y, w, h, *_ in son["q"]}) == 4, f"{key}: calmo, no bote, de trás e caído"
        assert all(len(son[name]) == 4 for name in ("boca", "cabeca", "gola")) and f"rainha-{key}" in pack["retratos"], key


def test_the_boss_moments_use_painted_pieces():
    used = set(re.findall(r"petChiefs\.piece\('(\w+)'", (WEB / "app.js").read_text()))
    assert used == set(packs()["chefes"]["pecas"])


def test_every_boss_painting_says_where_it_came_from():
    """O pedido e a semente de cada desenho, para quem for refazer. Quem saiu de outro diz o que mudou."""
    told = json.loads((ROOT / "docs/cenas/chefes/pedidos.json").read_text())
    plan = json.loads((ROOT / "docs/cenas/chefes/receita.json").read_text())
    assert set(told["bichos"]) == set(plan["bichos"]) and set(plan["baus"]["donos"]) <= set(told["baus"]) and set(told["pecas"]) == set(plan["pecas"])
    assert set(told["rainha"]["cabecas"]) == set(plan["rainha"]["filhos"])
    paints = [paint for part in (*told["bichos"].values(), *told["baus"].values(), told["rainha"]["corpo"], *told["rainha"]["cabecas"].values()) for paint in part.values()]
    for paint in [*paints, *(paint for bits in told["pecas"].values() for paint in bits)]:
        assert paint.get("depois") or (paint["pedido"] and paint["semente"] and paint["partiu"])


def test_every_companion_painting_says_where_it_came_from():
    """Quem é cada bichinho, o pedido e a semente da pintura dele. O nome e o "quem é" também abrem a lore da família."""
    folder = ROOT / "docs/cenas/bichinhos"
    told = json.loads((folder / "pedidos.json").read_text())
    assert set(told["bichos"]) | set(told["ajudantes"]) == {p.name for p in folder.iterdir() if p.is_dir()}  # o cachorrinho das compras não é espécie
    assert set(told["raros"]) == {p.stem for p in (ROOT / "docs/cenas/raros").glob("*.png")}
    assert set(told["mimos"]) == {p.stem for p in (ROOT / "docs/cenas/mimos").glob("*.png")}
    for paint in [*told["bichos"].values(), *told["ajudantes"].values(), *told["raros"].values(), *told["mimos"].values()]:
        assert paint["pedido"] and paint["semente"] and paint["partiu"]
    assert all(b["nome"] and b["quem"] for b in told["bichos"].values()) and len({b["nome"] for b in told["bichos"].values()}) == 63


# -- os itens. O dono (28/12/2026): "Nossa próxima prioridade, refactory visual dos itens"


def gear_keys():
    pack = packs()["itens"]
    return [f"{kind}-{shape}-{made}" for kind, spec in KINDS.items() for shape in range(len(spec["shapes"])) for made in pack["materiais"].values()]


def item_art(key, small=False):  # o desenho de um item, como a página o recorta (`petItems`)
    sheet, i = next((f, f["chaves"].index(key)) for f in packs()["itens"]["folhas"].values() if key in f["chaves"])
    n = sheet["lados"][small]
    x, y = i % sheet["colunas"] * n, i // sheet["colunas"] * n + (sheet["y"] if small else 0)
    return np.array(pack_sheet(sheet["src"]).crop((x, y, x + n, y + n)))


def gem(art):  # a pedra: o verde puro da folha, que a página troca pela cor do elemento
    r, g, b, a = (art[..., i].astype(int) for i in range(4))
    return (a > 0) & (r == b) & (g > r + 20)


def test_every_item_of_the_game_has_its_own_painting():
    """Item novo no servidor sem desenho quebra aqui. As chaves são as que a página pede (`petItems.look`)."""
    sheets = packs()["itens"]["folhas"]
    keys = [key for sheet in sheets.values() for key in sheet["chaves"]]
    need = {*gear_keys(), *(f"unico-{k}" for k in UNIQUES), *(f"marca-{k}" for k in WHEEL), *(f"reliquia-{k}" for k in RELICS), *(f"arma-{k}" for k in petarms.ARMS), "arma-vazia",
            *(f"comida-{k}" for k in (*pet.ITEMS, petshop.ELIXIR, petshop.MOLDE, petshop.ESQUECER)), *(f"rancho-{k}" for k in petranch.ITEMS), "rancho-bau", "rancho-maquina",
            "berrante", "berrante_rancho", *petshop.HORNS, *petsessions.HORN_FORMS, *(f"bau-{n}" for n in (CHEST, *petshop.CHESTS)),
            *(f"achado-{k}" for k in ("capsula", "cristal", "po", "pedra", "frag", "moeda", "ovo", "explorador", "pegadas")), *(f"caixote-{i}" for i in range(3)), "trouxa", "taca", "medalha", "papel", "ovo",
            "bau-ladrao", "bau-ladrao-aberto"}
    assert set(keys) == need and len(keys) == len(need), sorted(set(keys) ^ need)
    for small in (False, True):
        arts = {key: item_art(key, small) for key in keys}
        assert len({art.tobytes() for art in arts.values()}) == len(arts), "dois itens com o mesmo desenho"
        for key, art in arts.items():
            assert (art[..., 3] > 0).mean() > .1 or key.startswith("marca-"), f"{key}: quase vazio"
            assert set(np.unique(art[..., 3])) <= {0, 255}, f"{key}: a beira é de pixel inteiro"


def test_the_material_of_the_piece_is_the_one_of_the_rarity():
    """A página acha o desenho pela cor do meio do material, que vem em cada peça."""
    pack = packs()["itens"]
    assert set(pack["materiais"]) == {mid for made in MATERIALS.values() for _, _, mid, _ in made}
    for rarity, made in MATERIALS.items():
        assert all(f"elmo-0-{pack['materiais'][mid]}" in pack["folhas"][rarity]["chaves"] for _, _, mid, _ in made), rarity


def test_every_piece_shows_its_stone():
    """A pedra troca de cor com o elemento, até no desenho pequeno. O que não tem pedra não pode ter o verde dela: no único,
    a pedra trocada muda a marca e a luz em volta, nunca o corpo."""
    for small, least in ((False, 6), (True, 2)):
        for key in [*gear_keys(), "achado-capsula", "ovo"]:
            assert gem(item_art(key, small)).sum() >= least, f"{key}: sem pedra no desenho {'pequeno' if small else 'grande'}"
        for name, sheet in packs()["itens"]["folhas"].items():
            if name in ("unicos", "reliquias", "armas", "comidas", "conta", "premios", "rancho", "bilhete", "ladrao"):
                assert not any(gem(item_art(key, small)).any() for key in sheet["chaves"] if not key.startswith("marca-")), name


def corners(spot):  # um ponto da receita: a altura, o lugar, a caixa (os dois cantos) ou uma lista de lugares
    if isinstance(spot, int):
        return [(spot, spot)]
    if isinstance(spot[0], list):
        return spot
    return [spot[:2], spot[2:]] if len(spot) == 4 else [spot]


def test_what_moves_in_the_ranch_knows_where():
    """Cada lugar que o `petranch.js` usa está na receita, em cima da pintura dele."""
    spots, code = packs()["itens"]["pontos"], (WEB / "petranch.js").read_text()
    live = code.split("const LIVE = {")[1].split("\n  };")[0]
    for key, body in re.findall(r"\n    (\w+)\(c, put.*?\{(.*?)(?=\n    \w+\(c, put|\Z)", live, re.S):
        assert key in petranch.ITEMS, key
        art = item_art(f"rancho-{key}")
        for name in set(re.findall(r"\bP\.(\w+)", body)) | ({"queda"} if "splash(" in body else set()):
            assert name in spots.get(key, {}), f"{key}: falta o ponto {name}"
        for name, spot in spots.get(key, {}).items():
            assert all(0 <= x <= art.shape[1] and 0 <= y <= art.shape[0] for x, y in corners(spot)), f"{key}: o ponto {name} cai fora"


def test_every_item_painting_says_where_it_came_from():
    """O pedido e a semente de cada desenho, para quem for refazer. Quem saiu de outro diz de qual."""
    told = json.loads((ROOT / "docs/cenas/itens/pedidos.json").read_text())
    keys = {key for name, sheet in packs()["itens"]["folhas"].items() for key in sheet["chaves"]}
    assert set(told["itens"]) == keys and set(told["pecas"]) == set(packs()["itens"]["pecas"]["rects"])
    assert all(paint.get("de") or (paint["pedido"] and paint["semente"]) for paint in [*told["itens"].values(), *told["pecas"].values()])


# -- as magias. O dono (28/12/2026): "as skill do elemento primário ditam a forma mas a secundária ainda deveria mudar visualmente em algo,
#    exemplo fogo + pedra diferente de fogo + agua"
SIZES = ("", "-m", "-p")


def spell_art(sheet, rect):  # um quadro de uma magia, como a página o recorta (`petMagic`)
    x, y, w, h = rect[:4]
    return np.array(pack_sheet(packs()["magias"]["atlas"][sheet]).crop((x, y, x + w, y + h)))


def test_the_second_element_changes_the_power_and_keeps_its_shape():
    """Cada elemento tem o poder puro e um com cada segundo. Os seis têm o tamanho parecido (a forma é a do primeiro), e nenhum é igual a outro."""
    powers = packs()["magias"]["poderes"]
    assert set(powers) == {*petpower.ELEMENTS, "neutro"}
    for size in SIZES:
        seen_arts = set()
        for el, power in powers.items():
            lines = power["q" + size]
            assert set(lines) == ({""} if el == "neutro" else {"", *petpower.ELEMENTS} - {el}), f"{el}{size}"
            for own, beats in lines.items():
                assert len(beats) == 4 and all(w > 4 and h > 4 for _, _, w, h, _, _ in beats), f"{el}+{own}{size}: nasce, cheia, quebra e o resto"
                assert all(-w <= dx <= 0 and -h - 4 <= dy <= 0 for _, _, w, h, dx, dy in beats), f"{el}+{own}{size}: o pé fica dentro do desenho"
                seen_arts.add(spell_art(el + size, beats[1]).tobytes())
                for i in (2, 3):
                    full, pure = beats[1][i], lines[""][1][i]
                    assert .7 < full / pure < 1.45, f"{el}+{own}{size}: a forma é a do {el}"
        assert len(seen_arts) == 37, f"dois poderes iguais no tamanho {size or 'inteiro'}"


def test_every_pair_of_elements_has_a_combo_of_its_own():
    """Os vinte e um pares e a Estrela cadente, que é um só com qualquer um (`petMagic.comboKey`)."""
    combos = packs()["magias"]["combos"]
    order = re.search(r"PET_COMBO_ORDER = \[(.*?)\]", (WEB / "app.js").read_text())[1].replace("'", "").split(", ")
    assert set(order) == {*petpower.ELEMENTS, "neutro"}
    assert {"+".join(sorted(key.split("+"))) for key in combos if "neutro" not in key} == {
        "+".join(sorted((a, b))) for i, a in enumerate(petpower.ELEMENTS) for b in petpower.ELEMENTS[i:]}
    assert sum("neutro" in key for key in combos) == 1
    for size in SIZES:
        arts = {key: spell_art(combo["folha"] + size, combo["q" + size][1]).tobytes() for key, combo in combos.items()}
        assert len(set(arts.values())) == len(arts), "dois combos com o mesmo desenho"


def test_every_strike_ability_and_weapon_in_use_is_painted():
    """O golpe de cada elemento, a habilidade de cada galho e a arma de cada chefão: o servidor cria uma, a página precisa desenhar."""
    pack, code = packs()["magias"], (WEB / "petmagic.js").read_text()
    assert {*petpower.ELEMENTS, "neutro"} <= set(pack["golpes"])
    for el in (*petpower.ELEMENTS, "neutro"):
        strike = pack["golpes"][el]
        assert all(len(row) == 4 for row in strike["acerto"]) and (el == "raio" or all(strike["tiro"])), el  # o raio é um risco de ponta a ponta
    body = lambda name: code.split(f"\n  const {name} = {{")[1].split("\n  };")[0]
    keys = lambda name: set(re.findall(r"^    (\w+)(?:: |\()", body(name), re.M))
    assert set(petskills.SKILLS) <= keys("skills"), set(petskills.SKILLS) - keys("skills")
    assert set(petarms.ARMS) == keys("arms"), set(petarms.ARMS) ^ keys("arms")
    named = re.findall(r"piece\(\w+, '([\w-]+)'", code)  # o nome que acaba em traço leva o elemento no fim
    used = {name + el for name in named for el in ((*petpower.ELEMENTS, "neutro") if name.endswith("-") else ("",))}
    assert used <= {*pack["habilidades"], *pack["armas"]}, used - {*pack["habilidades"], *pack["armas"]}


@pytest.mark.skipif(not shutil.which("node"), reason="sem o node")
def test_the_swaying_painting_is_drawn_to_the_last_row():
    """A ginga desenha as linhas iguais num pedaço só. O pé do cipó já saiu cortado quando a altura era ímpar (29/12/2026)."""
    code = (WEB / "petmagic.js").read_text()
    stamp = code[code.index("  function stamp("):code.index("  // O poder: a forma de quem é o elemento")]
    out = subprocess.run(["node", "-e", "const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));\n" + stamp + """
const bad = [];
for (let h = 3; h < 40; h++) for (const sink of [0, .3]) for (const way of [null, () => 0, v => v * 9, (v, t) => Math.sin(v * 7 - t) * 3]) {
  const rows = new Array(h).fill(0), c = { save() {}, restore() {}, translate() {}, scale() {}, drawImage: (im, sx, sy, w, n) => { for (let i = 0; i < n; i++) rows[sy + i]++; } };
  stamp(c, null, [0, 0, 10, h, -5, 1 - h], 0, 0, { way, sink, t: 1 });
  const left = h - Math.round(h * sink);
  if (rows.some((n, i) => n !== (i < left ? 1 : 0))) bad.push([h, sink, rows.join('')]);
}
console.log(JSON.stringify(bad.slice(0, 4)));"""], capture_output=True, text=True, check=True).stdout
    assert json.loads(out) == []


def test_the_small_pieces_come_in_four_tones():
    """A fumaça, a gota e a pedra são cinzas: a página tinge cada uma com a rampa do elemento, e uma cor aqui vazaria em todas."""
    art = np.array(pack_sheet(packs()["magias"]["atlas"]["miudezas"]))
    solid = art[art[..., 3] > 0]
    assert (solid[:, 0] == solid[:, 1]).all() and (solid[:, 1] == solid[:, 2]).all() and len(np.unique(solid[:, 0])) == 4


def test_every_spell_painting_says_where_it_came_from():
    """O pedido, a semente e o quadro de cada desenho, para quem for refazer."""
    told, pack = json.loads((ROOT / "docs/cenas/magias/pedidos.json").read_text()), packs()["magias"]
    assert {el: {own or "puro" for own in power["q"]} for el, power in pack["poderes"].items()} == {el: set(lines) for el, lines in told["poderes"].items()}
    for kind in ("combos", "golpes", "miudezas", "habilidades"):
        assert set(told[kind]) == set(pack[kind]), kind
    assert set(told["armas"]) == {*pack["armas"], *pack["rumos"]} and set(told["icones"]) == set(pack["icones"]["chaves"])

    def sheets(value):  # cada desenho é [a folha, o quadro], por dentro das listas e dos nomes
        if isinstance(value, dict):
            return set().union(*map(sheets, value.values()))
        if isinstance(value, list):
            return {value[0]} if value and isinstance(value[0], str) else set().union(set(), *map(sheets, value))
        return {value}

    used = set().union(*(sheets(told[kind]) for kind in ("poderes", "combos", "golpes", "miudezas", "habilidades", "armas", "icones")))
    assert used == set(told["folhas"])
    for name, sheet in told["folhas"].items():
        assert sheet["pedido"] and sheet["semente"] and all(ref in told["referencias"] for ref in sheet["partiu"]), name
        assert "texto" not in sheet or sheet["texto"] in told["textos"], name


# -- os ícones dos eventos. O dono (02/01/2027): "hoje a aba do evento e a cena fica feio de mais com aquele ícone branco"
DUELS = {"evento", "trombeta", "covil"}  # a luta de um chefão leva a cara dele


def event_kinds():
    return {*petagenda.KINDS, petrupture.KIND}


def test_every_event_and_every_boss_has_an_icon_of_its_own():
    """Evento novo sem pintura cai na coroa: o pedido da pintura vem no mesmo PR."""
    pack = packs()["eventos"]
    assert set(pack["chaves"]) == event_kinds() - DUELS | {"padrao"} | {f"chefe-{boss['key']}" for boss in BOSSES.values()}
    assert set(pack["marcas"]["chaves"]) == DUELS - {"evento"}
    sheet, rows, top = np.array(pack_sheet(pack["src"])), -(-len(pack["chaves"]) // pack["colunas"]), 0
    for side in pack["lados"]:
        tiles = [sheet[y:y + side, x:x + side] for x, y in ((i % pack["colunas"] * side, top + i // pack["colunas"] * side) for i in range(len(pack["chaves"])))]
        assert len({tile.tobytes() for tile in tiles}) == len(tiles), "dois eventos com o mesmo desenho"
        for key, tile in zip(pack["chaves"], tiles, strict=True):
            assert (tile[..., 3] == 255).all() and len(np.unique(tile.reshape(-1, 4), axis=0)) > 12, f"{key}: falta o ladrilho de {side}"
        top += rows * side


@pytest.mark.skipif(not shutil.which("node"), reason="sem o node")
def test_the_page_finds_the_icon_of_each_event():
    """A conta que a página faz na folha: cada evento no seu ladrilho, a cara do chefão na luta dele, a marca de quem chamou e a coroa no resto."""
    pack, code = packs()["eventos"], (WEB / "app.js").read_text()
    drawn = "function petEventIcon(" + code.split("function petEventIcon(")[1].split("\n}\n")[0] + "\n}\n"
    asks = [{"kind": kind, **({"bosses": [{"key": "kraken"}]} if kind in DUELS else {})} for kind in sorted(event_kinds())] + [{"kind": "novo"}, {"kind": "evento", "bosses": [{"key": "ninguem"}]}]
    run = f"const PET_PACKS = {{ eventos: {json.dumps(pack)} }};\n{drawn}console.log(JSON.stringify({json.dumps(asks)}.map(x => {json.dumps(pack['lados'])}.map(n => petEventIcon(x, n)))));"
    got = json.loads(subprocess.run(["node", "-e", run], capture_output=True, text=True, check=True).stdout)
    rows = -(-len(pack["chaves"]) // pack["colunas"])
    for ask, icons in zip(asks, got, strict=True):
        key = f"chefe-{ask['bosses'][0]['key']}" if "bosses" in ask else ask["kind"]
        i = pack["chaves"].index(key if key in pack["chaves"] else "padrao")
        for side, html in zip(pack["lados"], icons, strict=True):
            top = rows * sum(pack["lados"][:pack["lados"].index(side)])
            assert f'data-n="{side}" style="--x:{-(i % pack["colunas"]) * side}px;--y:{-(top + i // pack["colunas"] * side)}px"' in html, (ask, side)
            assert ("petevmark" in html) == (ask["kind"] in pack["marcas"]["chaves"] and side > 24), (ask, side)


def test_every_event_icon_says_where_it_came_from():
    """O pedido na fábrica e a semente de cada pintura. Quem saiu de uma pintura do jogo diz de qual, e ela é a da receita."""
    told, plan = (json.loads((ROOT / f"docs/cenas/eventos/{name}.json").read_text()) for name in ("pedidos", "receita"))
    for part, drawn in (("icones", plan["icones"]), ("marcas", plan["marcas"]["desenhos"])):
        assert set(told[part]) == set(drawn), part
        for key, paint in told[part].items():
            assert paint.get("de") == drawn[key].get("de") and (paint.get("de") or (paint["pedido"] and paint["issue"] and paint["semente"])), key


def test_the_packs_come_from_the_recipes(tmp_path):
    """Mudou uma folha, uma camada ou uma receita dos pacotes? Rode scripts/pacotes_pintados.py."""
    made = script("pacotes_pintados")
    made.build(list(made.PACKS), tmp_path)

    def art(value, web):  # no lugar do endereço, o desenho: o WebP muda de bytes de uma versão da biblioteca para outra
        if isinstance(value, dict):
            return {key: art(x, web) for key, x in value.items()}
        if isinstance(value, str) and value.startswith("/scenes/"):
            with Image.open(web / value.lstrip("/")) as im:
                return hashlib.sha256(b"".join(seen(im.convert("RGBA")))).hexdigest()
        return value

    assert art(packs(tmp_path), tmp_path) == art(packs(), WEB)


@pytest.mark.parametrize("key", ["../fora", "terrain"])
def test_bad_bundle_does_not_touch_registry(tmp_path, key):
    (tmp_path / "bundle.json").write_text(json.dumps({"files": {key: "errado"}}))
    (tmp_path / "terrain.png").write_bytes(b"incompleto")
    with pytest.raises(ValueError):
        script("import_scene").compile_scene(tmp_path, "bosque", tmp_path)
    assert not (tmp_path / "petbundles.js").exists()


def test_the_sun_only_shines_where_it_belongs():
    """O dono (29/12/2026): "a ideia não é aplicar a todos". No gelo, na névoa, na lava e debaixo da terra, a cor é a identidade do lugar."""
    sunny = {place for place in PLACES if "skies" in scene(place)[0]}
    assert sunny == {"rancho", "praca", "feira", "campo", "arena", "forte", "bosque", "praia", "dunas", "pedreira"}
    for place in sunny:
        assert set(scene(place)[0]["skies"]) == {"sol", "dia"} and scene(place)[0]["size"] == [752, 1200], place


def test_a_light_with_another_shape_is_refused(tmp_path):
    """O sol muda a cor. Uma peça de outro tamanho quebraria a troca da pintura com a cena aberta."""
    recipe = script("cena_pintada")
    recipe.build("praia", tmp_path)
    recipe.build("dunas", tmp_path / "sol")
    with pytest.raises(ValueError, match="mudam só a cor"):
        script("import_scene").compile_scene(tmp_path, "praia", tmp_path)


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
