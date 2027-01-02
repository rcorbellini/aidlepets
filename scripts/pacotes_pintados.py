"""Monta os pacotes pintados que não são um lugar inteiro, sem GPU: as bancas da Feira, os dois mapas, as miniaturas e as
salas da expedição, os monstrinhos, os chefões e os bichinhos. Os lugares seguem em scripts/cena_pintada.py e scripts/import_scene.py.

    docs/cenas/bancas/       uma folha por feirante, com os dez níveis lado a lado: em cima a banca inteira, embaixo o que
                             fica na frente de quem atende. Mais quem atende (quatro poses), a obra e a receita
    docs/cenas/mapas/        o vale e a fronteira, 324 × 288, com as camadas do que se mexe e a receita das luzes
    docs/cenas/miniaturas.json   o canto de cada pintura que vira a miniatura do lugar
    docs/cenas/<lugar>/pintura.png   a mancha que a página mostra enquanto a pintura do lugar não chega
    docs/cenas/moitas.png    as moitas do esconde-esconde, de 64 × 48: a verde, a com neve, a de fogo e a seca
    docs/cenas/monstros/     os monstrinhos das fases: uma folha por lugar, com uma linha por espécie e cinco poses (parado,
                             andando, preparando, atacando e apanhando), a mesma em tamanho gigante, os golpes e a receita
    docs/cenas/bichinhos/    uma pasta por espécie, com uma imagem por idade (as camadas empilhadas) e o esqueleto
    docs/cenas/raros/        as peças das formas raras (as asas, as barbatanas, a casca, o manto), com a raiz de cada uma
    docs/cenas/mimos/        o que se usa para brincar com ele (a mão, a pena, a bola, a corda, a nuvem)
    docs/cenas/itens/        os itens: uma folha por família, com cada coisa em 48 e em 24 pixels, e a receita com a ordem delas
    docs/cenas/magias/       os poderes: uma folha por elemento em três tamanhos, com uma linha por segundo elemento e quatro
                             quadros (nasce, cheia, quebra e resto), e a receita
    docs/cenas/eventos/      o ladrilho de cada evento e a cara de cada chefão, em 48, 38 e 24 pixels, com as marcas de quem chamou
                             (feitos por scripts/icones_eventos.py), e a receita
    docs/cenas/emblemas.png  o elemento que flutua atrás do lendário, desenhado por scripts/bichinho_emblemas.py
    docs/cenas/expedicao/    as salas de cada viagem, 480 × 216: a pintura, as camadas do que passa na frente dele e do que se
                             mexe, e a receita. Mais as peças soltas (o barco, a ilha no horizonte, a carta do guardião)

    uv run python scripts/pacotes_pintados.py            # todos
    uv run python scripts/pacotes_pintados.py bancas     # só um

O script grava os atlas em cardline/web/scenes/ e o catálogo em cardline/web/petpacks.js (o dos
bichinhos, em cardline/web/petmodels.js).
"""

import argparse
import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cena_pintada as pintada

ROOT = Path(__file__).resolve().parents[1]
CENAS = ROOT / "docs/cenas"
WEB = ROOT / "cardline/web"
STAGES = ("filhote", "jovem", "adulto", "veterano")
FRAMES = 8  # metade dos quadros das cenas: o laço é o mesmo, com um quadro sim e outro não


def open_rgba(path):
    with Image.open(path) as im:
        return im.convert("RGBA")


def shelf(images, width=1024):
    """As peças em prateleiras, da mais alta para a mais baixa. Devolve o atlas e o canto de cada uma."""
    rects, x, y, height = {}, 0, 0, 0
    for name, im in sorted(images.items(), key=lambda item: (-item[1].height, item[0])):
        if x + im.width > width:
            x, y, height = 0, y + height + 1, 0
        rects[name] = [x, y, im.width, im.height]
        x += im.width + 1
        height = max(height, im.height)
    sheet = Image.new("RGBA", (width, y + height))
    for name, im in images.items():
        sheet.paste(im, tuple(rects[name][:2]))
    return sheet, rects


def save(im, folder, name, web):
    """Grava em WebP sem perda. O nome leva o começo do hash: mudou o desenho, mudou o endereço."""
    buf = io.BytesIO()
    im.save(buf, "WEBP", lossless=True, quality=91, method=4)
    return keep(buf.getvalue(), folder, name, web)


def keep(raw, folder, name, web):
    file = f"{name}-{hashlib.sha256(raw).hexdigest()[:16]}.webp"
    dest = web / "scenes" / folder
    dest.mkdir(parents=True, exist_ok=True)
    (dest / file).write_bytes(raw)
    return f"/scenes/{folder}/{file}"


# -- as bancas da Feira ------------------------------------------------------------------------------------------------


def embers(cell, box, foot):
    """O fogo pintado dentro da caixa: o miolo claro e quente, sem o clarão da parede."""
    x0, u0, x1, u1 = box
    zone = np.zeros(cell.shape[:2], bool)
    zone[foot[1] - u1:foot[1] - u0 + 1, foot[0] + x0:foot[0] + x1 + 1] = True
    r, g, b, a = (cell[..., i].astype(int) for i in range(4))
    return zone & (a > 0) & (r > 150) & (r - b > 55) & (g > 70)


def coals(cell, zone, f):
    """A brasa miúda da fornalha não tem para onde dançar: ela acende e apaga, com uma língua de fogo no alto da vez."""
    out = np.zeros_like(cell)
    heat = (0.0, 0.3, 0.55, 0.9, 1.0, 0.65, 0.35, 0.15)[f]
    out[zone] = cell[zone]
    out[zone, :3] = (cell[zone][:, :3] * (1 - 0.6 * heat) + np.array([255, 226, 130]) * 0.6 * heat).astype("uint8")
    x0, y0, x1, _ = pintada.bounds(zone)
    for x in range(x0, x1):
        tall = round(3 * heat - (x + f) % 2)
        for k in range(1, max(0, tall) + 1):
            out[y0 - k, x] = [255, 150, 60, 255] if k < tall else [214, 84, 44, 255]
    return out


def flicker(cell, zone, f):
    """Um quadro da chama, só ela: o alto anda de lado e encolhe, com o pé parado, como o fogo das cenas."""
    x0, y0, x1, y1 = pintada.bounds(zone)
    if zone.sum() < 16:
        return coals(cell, zone, f)
    turn, seed = 2 * np.pi * f / FRAMES, x0 * 0.7
    squash = 1 + 0.2 * (np.sin(2 * turn + seed) - np.sin(seed)) / 2
    out = np.zeros_like(cell)
    for y in range(max(0, y0 - 3), y1):
        up, row = (y1 - 1 - y) / max(1, y1 - y0), y1 - 1 - int(round((y1 - 1 - y) / squash))
        if not y0 <= row < y1:
            continue
        lean = int(round(1.5 * up * (np.sin(3 * turn + up * 4 + seed) - np.sin(up * 4 + seed))))
        for x in np.nonzero(zone[row])[0]:
            if 0 <= x + lean < cell.shape[1]:
                out[y, x + lean] = cell[row, x]
    return out


def stalls(web=WEB):
    folder = CENAS / "bancas"
    plan = json.loads((folder / "receita.json").read_text())
    (w, h), (fx, fy) = plan["celula"], plan["pe"]
    images, at = {}, {}

    def put(name, cell, foot=(fx, fy)):  # a peça aparada, e o canto dela a partir do pé
        im = Image.fromarray(cell) if isinstance(cell, np.ndarray) else cell
        box = im.getbbox()
        images[name] = im.crop(box)
        at[name] = [box[0] - foot[0], box[1] - foot[1]]

    fires = {}
    for key in plan["vida"]:
        sheet = np.array(open_rgba(folder / f"{key}.png"))
        if sheet.shape != (2 * h, 10 * w, 4):
            raise ValueError(f"A folha de {key} tem dez níveis de {w} × {h}, em duas fileiras.")
        for level in range(1, 11):
            cut = slice((level - 1) * w, level * w)
            back, front = sheet[:h, cut].copy(), sheet[h:, cut].copy()
            for i, (first, last, box) in enumerate(plan["fogo"].get(key, [])):
                if not first <= level <= last:
                    continue
                zone = embers(back, box, (fx, fy))
                frames = [flicker(back, zone, f) for f in range(FRAMES)]
                x0, y0, x1, y1 = pintada.bounds(np.logical_or.reduce([f[..., 3] > 0 for f in frames]))
                names = [f"fogo-{key}-{level}-{i}-{f}" for f in range(FRAMES)]
                for name, frame in zip(names, frames):
                    images[name] = Image.fromarray(frame[y0:y1, x0:x1])
                    at[name] = [x0 - fx, y0 - fy]
                fires.setdefault(f"{key}-{level}", []).append(names)
                back = pintada.spread(back, zone)  # sem a chama: os quadros a trazem
                front[zone] = 0
            put(f"{key}-{level}", back)
            put(f"{key}-{level}-f", front)
    who = open_rgba(folder / "gente.png")
    (gw, gh), foot = plan["gente"]["tela"], plan["gente"]["pe"]
    for j, key in enumerate(plan["vida"]):
        for i, pose in enumerate(plan["gente"]["poses"]):
            put(f"{key}-{pose}", who.crop((i * gw, j * gh, (i + 1) * gw, (j + 1) * gh)), (foot[0], gh - 2 + 14))
    work = open_rgba(folder / "obra.png")
    for name, (x, y, pw, ph) in plan["obra"].items():
        im = work.crop((x, y, x + pw, y + ph))
        put(name, im, (pw // 2, ph))
    x, y, fw, fh = plan["piso"]  # um canto da praça, para o fundo da banca no diálogo
    square = open_rgba(CENAS / "feira/pintura.png")
    k = square.width // pintada.W  # a pintura pode ter o dobro dos pixels, e as bancas não
    images["piso"], at["piso"] = square.crop((k * x, k * y, k * (x + fw), k * (y + fh))).resize((fw, fh), Image.BOX), [-(fw // 2), 16 - fh]
    sheet, rects = shelf(images)
    return {"atlas": save(sheet, "bancas", "atlas", web), "rects": {name: rects[name] + at[name] for name in images}, "fogo": fires,
            "luzes": plan["luzes"], "clarao": plan["clarao"], "vida": plan["vida"], "soft": plan["neve"]}


# -- os mapas ----------------------------------------------------------------------------------------------------------


def swirl(art, zone, f, spec):
    """O portal gira no lugar, uma volta por laço."""
    x0, y0, x1, y1 = pintada.bounds(zone)
    cx, cy = (x0 + x1 - 1) / 2, (y0 + y1 - 1) / 2
    turn = 2 * np.pi * f / pintada.FRAMES
    pic = art.copy()
    for y, x in zip(*np.nonzero(zone)):
        dx, dy = x - cx, y - cy
        sx, sy = cx + dx * np.cos(turn) + dy * np.sin(turn), cy + dy * np.cos(turn) - dx * np.sin(turn)
        sx, sy = min(x1 - 1, max(x0, int(round(sx)))), min(y1 - 1, max(y0, int(round(sy))))
        if zone[sy, sx]:
            pic[y, x] = art[sy, sx]
    return pic


def streams(art, layer, moves, images, name):
    """Os quadros do que se mexe numa pintura, cada um aparado na caixa dele."""
    out = []
    for i, move in enumerate(moves):
        zone = np.isin(layer, move["layers"])
        draw = swirl if move["move"] == "swirl" else pintada.MOVES[move["move"]]
        reach = pintada.REACH.get(move["move"], 0)
        shown = pintada.grow(zone, reach)
        x0, y0, x1, y1 = pintada.bounds(shown)
        frames = []
        for f in range(FRAMES):
            pic = draw(art, zone, f * pintada.FRAMES // FRAMES, move)
            seen = zone | (shown & (pic != art).any(2)) if reach else zone
            frames.append(f"{name}-{i}-{f}")
            images[frames[-1]] = Image.fromarray(np.dstack([pic, seen * 255]).astype("uint8")[y0:y1, x0:x1])
        out.append({"at": [x0, y0], "every": move.get("every", 2), "frames": frames})
    return out


def painting(folder):
    with Image.open(folder / "pintura.png") as im:
        art = np.array(im.convert("RGB"))
    with Image.open(folder / "camadas.png") as im:
        layer = np.array(im)
    if art.shape[:2] != layer.shape:
        raise ValueError(f"A pintura e as camadas de {folder.name} têm tamanhos diferentes.")
    return art, layer, json.loads((folder / "receita.json").read_text())


def maps(web=WEB):
    out = {}
    for name in ("vale", "fronteira"):
        art, layer, plan = painting(CENAS / "mapas" / name)
        images = {"base": Image.fromarray(art).convert("RGBA")}
        moving = streams(art, layer, plan["moves"], images, "m")
        sheet, rects = shelf(images)
        out[name] = {"atlas": save(sheet, "mapas", name, web), "size": [art.shape[1], art.shape[0]], "rects": rects, "streams": moving,
                     "lights": [[x, y, *plan["glows"][kind]] for x, y, kind in plan["lights"]], "marks": plan["marks"]}
    return out


# -- as miniaturas -----------------------------------------------------------------------------------------------------


def thumbs(web=WEB):
    out = {}
    for key, spec in json.loads((CENAS / "miniaturas.json").read_text()).items():
        im = open_rgba(CENAS / spec["de"])
        k = im.width // pintada.W  # o canto é sempre na grade de 376 × 600, mesmo na pintura com o dobro dos pixels
        for sheet, cell, x, y in spec.get("com", []):  # a banca por cima do chão vazio da Feira, e a carta no nicho do guardião
            if isinstance(cell, str):  # uma peça pelo nome
                left, top, w, h = json.loads((CENAS / sheet).with_suffix(".json").read_text())[cell][:4]
                cell = left, top, left + w, top + h
            piece = open_rgba(CENAS / sheet).crop(tuple(cell))
            im.alpha_composite(piece.resize((k * piece.width, k * piece.height), Image.NEAREST), (k * x, k * y))
        x, y, side = spec["canto"]
        out[key] = save(im.crop((k * x, k * y, k * (x + side), k * (y + side))).convert("RGB"), "miniaturas", key, web)
    return out


def stains(web=WEB):
    """A mancha de cada lugar: a pintura em 24 × 38 quadros de 16 cores (as cores primeiro, depois um dígito por quadro).
    É o que a página mostra enquanto a pintura não chega. O lugar com a pintura do sol tem uma mancha por luz."""
    out, skies = {}, {}
    for path in sorted(CENAS.glob("*/pintura.png")):
        place = path.parent.name
        skies[place] = pintada.load(place)[0]
        skies |= {f"{place}-{name}": art for name, art in pintada.lights(place).items()}
    for name, art in skies.items():
        cell = 16 * art.shape[1] // pintada.W
        art = np.pad(art.astype(int), ((0, cell // 2), (0, cell // 2), (0, 0)), "edge")
        small = (art.reshape(38, cell, 24, cell, 3).sum((1, 3)) + cell * cell // 2) // (cell * cell)
        im = Image.fromarray(small.astype("uint8")).quantize(16, dither=Image.Dither.NONE)
        out[name] = "".join(f"{v:02x}" for v in im.getpalette()[:48]) + "".join(f"{v:x}" for v in np.asarray(im).ravel())
    return out


def floors(web=WEB):
    """O tom do chão de cada lugar, medido onde os pés pisam: o meio, a sombra e a luz. A força da luz de cada bichinho de noite
    sai dele, e também a cor atrás da cena."""
    out = {}
    for path in sorted(CENAS.glob("*/pintura.png")):
        art, layer, plan = pintada.load(path.parent.name)
        k = art.shape[1] // pintada.W
        soil = art[pintada.walkable(layer, plan).repeat(k, 0).repeat(k, 1)].astype(int)
        light = soil @ np.array([299, 587, 114])
        tones = []
        for lo, hi in ((35, 65), (8, 25), (78, 95)):
            a, b = np.percentile(light, [lo, hi], method="nearest")
            tones.append(hexa(np.median(soil[(light >= a) & (light <= b)], 0)))
        out[path.parent.name] = tones
    return out


def bushes(web=WEB):
    """As moitas do esconde-esconde, lado a lado, com o pé no meio da última fileira. A página escolhe a que combina com o lugar."""
    return {"atlas": save(open_rgba(CENAS / "moitas.png"), "moitas", "moitas", web), "tela": [64, 48], "tipos": ["verde", "neve", "fogo", "seca"]}


# -- as salas da expedição ---------------------------------------------------------------------------------------------


def cutout(art, zone):
    """O recorte de uma camada, aparado, e o canto dele na pintura."""
    x0, y0, x1, y1 = pintada.bounds(zone)
    return Image.fromarray(np.dstack([art, zone * 255]).astype("uint8")[y0:y1, x0:x1]), [x0, y0]


def rooms(web=WEB):
    out, folder = {}, CENAS / "expedicao"
    for path in sorted(folder.glob("*/receita.json")):
        name = path.parent.name
        art, layer, plan = painting(path.parent)
        images, at = {}, {}
        moving = streams(art, layer, plan.get("moves", []), images, "m")
        for kind in ("water", "front"):
            for i, piece in enumerate(plan.get(kind, [])):
                zone = np.isin(layer, piece["layers"])
                images[f"{kind}-{i}"], at[f"{kind}-{i}"] = cutout(art, zone)
        images["base"] = Image.fromarray(art).convert("RGBA")
        if any(piece.get("loose") for piece in plan.get("front", [])):  # a peça que se mexe sai de baixo, e o chão de trás dela aparece
            images["base"].alpha_composite(open_rgba(path.parent / "atras.png"))
        sheet, rects = shelf(images, 1024)
        road, soil = (np.median(art[y0:y1].reshape(-1, 3), 0) for y0, y1 in ((138, 154), (170, 200)))
        out[name] = {"atlas": save(sheet, "salas", name, web), "base": rects["base"], "ground": [hexa(soil), hexa(road)],
                     "water": [rects[f"water-{i}"] + at[f"water-{i}"] for i in range(len(plan.get("water", [])))],
                     "front": [rects[f"front-{i}"] + at[f"front-{i}"] + [p["foot"], p.get("as", "")] for i, p in enumerate(plan.get("front", []))],
                     "streams": [{**m, "frames": [rects[f] for f in m["frames"]]} for m in moving], "things": plan.get("things", []),
                     "lights": plan.get("lights", [])}
    images, at = {}, {}
    plan, sheet = json.loads((folder / "pecas.json").read_text()), open_rgba(folder / "pecas.png")
    for name, (x, y, w, h, ax, ay) in plan.items():  # o canto, o tamanho e o ponto de apoio de cada peça solta
        images[name], at[name] = sheet.crop((x, y, x + w, y + h)), [-ax, -ay]
    sheet, rects = shelf(images, 256)
    return {"rooms": out, "bits": {"atlas": save(sheet, "salas", "pecas", web), "rects": {name: rects[name] + at[name] for name in images}}}


# -- os monstrinhos das fases --------------------------------------------------------------------------------------------

POSES = 5  # parado, andando, preparando, atacando e apanhando
BEATS, SOLE, STRIKES = 4, 6, 12  # os quadros de uma magia, e quantos pixels sobram embaixo do pé dela


def cells(sheet, size, foot, columns, names, blank=False):
    """Cada célula da folha, aparada, e o canto dela a partir do pé. `blank` deixa passar a célula vazia (ela só não entra)."""
    (w, h), images, at = size, {}, {}
    if sheet.size != (w * columns, h * len(names)):
        raise ValueError(f"A folha tem {len(names)} linhas de {columns} células de {w} × {h}, e veio com {sheet.size}.")
    for row, name in enumerate(names):
        for i in range(columns):
            cell = sheet.crop((i * w, row * h, (i + 1) * w, (row + 1) * h))
            box = cell.getbbox()
            if not box and blank:
                continue
            if not box:
                raise ValueError(f"A célula {i + 1} de {name} está vazia.")
            images[f"{name}:{i}"], at[f"{name}:{i}"] = cell.crop(box), [box[0] - foot[0], box[1] - foot[1]]
    return images, at


def mobs(web=WEB):
    folder = CENAS / "monstros"
    plan = json.loads((folder / "receita.json").read_text())
    atlas, beasts = {}, {}
    for name, keys in plan["folhas"].items():
        for big, tail in ((False, ""), (True, "-gigante")):
            size, foot = (plan["celula-g"], plan["pe-g"]) if big else (plan["celula"], plan["pe"])
            images, at = cells(open_rgba(folder / f"{name}{tail}.png"), size, foot, POSES, keys)
            sheet, rects = shelf(images, 512)
            atlas[name + ("-g" if big else "")] = save(sheet, "monstros", name + tail, web)
            for key in keys:
                frames = [rects[f"{key}:{i}"] + at[f"{key}:{i}"] for i in range(POSES)]
                if big:
                    beasts[key]["g"] = frames
                else:
                    beasts[key] = {**plan["bichos"][key], "f": name, "q": frames, "largo": frames[0][2] / 2, "alto": -frames[0][5] / 2}
    hits = plan.get("golpes")
    if hits:
        images, at = cells(open_rgba(folder / "golpes.png"), hits["celula"], hits["meio"], hits["quadros"], list(hits["nomes"]))
        sheet, rects = shelf(images, 512)
        atlas["golpes"] = save(sheet, "monstros", "golpes", web)
        hits = {name: {"q": [rects[f"{name}:{i}"] + at[f"{name}:{i}"] for i in range(hits["quadros"])], **extra} for name, extra in hits["nomes"].items()}
    return {"atlas": atlas, "bichos": beasts, "golpes": hits or {}}


# -- os chefões ------------------------------------------------------------------------------------------------------------

CHIEF = "aebcd"  # parado, passo, prepara, golpeia e cansado; a linha de baixo da folha repete as cinco com ele ferido
SHEET = [["a", "e", "b", "c", "d", "r"], ["fa", "fe", "fb", "fc", "fd", ""]]  # `r` é o que sobra dele. A Gosmatriz tem mais uma linha para cada jeito das bolsas (`bolsas`)


def grid(sheet, size, foot, names):
    """As células de uma folha de várias linhas, aparadas, com o canto a partir do pé. A célula vazia fica de fora."""
    (w, h), images, at = size, {}, {}
    if sheet.size != (w * len(names[0]), h * len(names)):
        raise ValueError(f"A folha devia ter {w * len(names[0])} × {h * len(names)}, e veio com {sheet.size}.")
    for row, line in enumerate(names):
        for i, name in enumerate(line):
            cell = sheet.crop((i * w, row * h, (i + 1) * w, (row + 1) * h))
            if box := cell.getbbox():
                images[name], at[name] = cell.crop(box), [box[0] - foot[0], box[1] - foot[1]]
    return images, at


def points(plan, poses):
    """Cada ponto em cada pose. Quem não diz o da pose usa o da parada; a ferida usa o da mesma pose sem o ferimento."""
    out = {}
    for name, spots in plan.items():
        out[name] = [spots.get(pose) or spots.get(pose[-1]) or spots.get("a") if pose != "r" else spots.get("r") for pose in poses]
    return out


def queen(folder, plan, atlas, web):
    """A Rainha das Doze em camadas: a roda, a cauda, o corpo de cada humor (atrás e na frente dos pescoços) e os quatro pescoços de cada filho."""
    body, out = plan["corpo"], {k: v for k, v in plan.items() if k not in ("corpo", "filhos")}
    rows = [[f"{mood}:{i}" for i in range(2)] + [f"roda:{mood}"] for mood in body["humores"]] + [["resto:0", "cauda:0", "cauda:1"]]
    images, at = grid(open_rgba(folder / "corpo.png"), body["celula"], body["pe"], rows)
    sheet, rects = shelf(images, 512)
    atlas["rainha"] = save(sheet, "chefes", "rainha", web)
    out["corpo"], out["filhos"] = {name: rects[name] + at[name] for name in images}, {}
    necks = ["calmo", "bote", "tras", "caido"]  # os dois da frente, a partir do pé dela; os dois de trás, a partir da base do pescoço
    for key, son in plan["filhos"].items():
        images, at = grid(open_rgba(folder / f"{key}.png"), son["celula"], son["pe"], [necks])
        sheet, rects = shelf(images, 512)
        atlas[f"rainha-{key}"] = save(sheet, "chefes", f"rainha-{key}", web)
        out["filhos"][key] = {"q": [rects[n] + at[n] for n in necks], **{k: v for k, v in son.items() if k not in ("celula", "pe")}}
    return out


def chiefs(web=WEB):
    folder = CENAS / "chefes"
    plan = json.loads((folder / "receita.json").read_text())
    atlas, beasts, faces = {}, {}, {}
    for key, chief in plan["bichos"].items():
        bags = [[f"{bag}{p}" for p in CHIEF] for bag in chief.get("bolsas", "")]
        poses = [*CHIEF, *(f"f{p}" for p in CHIEF), "r", *(p for line in bags for p in line)]
        images, at = grid(open_rgba(folder / f"{key}.png"), chief["celula"], chief["pe"], SHEET + [[*line, ""] for line in bags])
        if missing := [p for p in poses if p not in images]:
            raise ValueError(f"Faltam poses na folha de {key}: {', '.join(missing)}.")
        sheet, rects = shelf(images, 1024)
        atlas[key] = save(sheet, "chefes", key, web)
        frames = [rects[p] + at[p] for p in poses]
        beasts[key] = {**{k: v for k, v in chief.items() if k not in ("celula", "pe", "pontos")}, "q": frames, "largo": frames[0][2] / 2,
                       "alto": -frames[0][5] / 2, "pontos": points(chief["pontos"], poses)}
    for path in sorted((folder / "retratos").glob("*.png")):
        faces[path.stem] = save(open_rgba(path), "chefes", f"retrato-{path.stem}", web)
    out = {"atlas": atlas, "bichos": beasts, "retratos": faces}
    if chests := plan.get("baus"):
        (w, h), foot, names = chests["celula"], chests["pe"], list(chests["donos"])
        art = open_rgba(folder / "baus.png")
        images, at = grid(art, (w, h), foot, [[f"{key}:{i}" for i in range(3)] for key in [*names, "tesouro"]])
        sheet, rects = shelf(images, 512)
        atlas["baus"] = save(sheet, "chefes", "baus", web)
        out["baus"] = {key: {"q": [rects[f"{key}:{i}"] + at[f"{key}:{i}"] for i in range(3)], **chests["donos"][key]} for key in names}
        out["tesouro"] = {kind: rects[f"tesouro:{i}"] + at[f"tesouro:{i}"] for i, kind in enumerate(chests["tesouro"])}
        out["caixas"] = {key: [save(images[f"{key}:0"], "chefes", f"bau-{key}", web), *(v / 2 for v in images[f"{key}:0"].size)] for key in names}
    if "rainha" in plan:
        out["rainha"] = queen(folder / "rainha", plan["rainha"], atlas, web)
    if bits := plan.get("pecas"):  # o que anda em volta deles nos momentos (a casca de pedra, a tinta, a areia): uma folha só para todos
        images, at = {}, {}
        for name, bit in bits.items():
            cells = [[f"{name}:{i}" for i in range(bit["quadros"])]]
            got = grid(open_rgba(folder / "pecas" / f"{name}.png"), bit["celula"], bit["pe"], cells)
            images.update(got[0])
            at.update(got[1])
        sheet, rects = shelf(images, 512)
        atlas["pecas"] = save(sheet, "chefes", "pecas", web)
        out["pecas"] = {name: {"q": [rects[f"{name}:{i}"] + at[f"{name}:{i}"] for i in range(bit["quadros"])]} for name, bit in bits.items()}
    return out


def companions(web=WEB):
    """Os bichinhos: uma folha por espécie, com as idades lado a lado. Em cada idade, de cima para baixo, a pele, os ossos de
    cada pixel, a pele escondida atrás das peças da frente e os ossos dela (docs/pets-producao.md). A `pintura` é o desenho inteiro,
    para onde o bichinho aparece grande: uma por idade, com os olhos embaixo, e as `partes`, o osso de cada pixel."""
    out = {}
    for folder in sorted(p for p in (CENAS / "bichinhos").iterdir() if p.is_dir()):
        plan, x, ages = json.loads((folder / "boneco.json").read_text()), 0, {}
        arts = {age: open_rgba(folder / f"{age}.png") for age in STAGES if age in plan["idades"]}
        sheet = Image.new("RGBA", (sum(im.width + 1 for im in arts.values()) - 1, max(im.height for im in arts.values())))
        for age, im in arts.items():
            sheet.paste(im, (x, 0))
            whole, parts = folder / f"{age}-pintura.webp", Image.open(folder / f"{age}-partes.png").convert("L")
            if parts.size != (im.width * 8, im.height * 2) or Image.open(whole).size != (im.width * 8, im.height * 4):
                raise ValueError(f"{folder.name}/{age}-pintura.webp e -partes.png precisam de 8 pixels por pixel da pele: {im.width * 8} × {im.height * 2}.")
            ages[age] = {"q": [x, 0]} | plan["idades"][age] | {"pintura": keep(whole.read_bytes(), "bichinhos", f"{folder.name}-{age}", web), "partes": save(parts.convert("RGB"), "bichinhos", f"{folder.name}-{age}-partes", web)}
            x += im.width + 1
        body, element = folder.name.split("-")
        out[folder.name] = {"src": save(sheet, "bichinhos", folder.name, web), "corpo": body, "elemento": element, "idades": ages}
    return out


def emblems(web=WEB):
    """O emblema do lendário: uma coluna por elemento e uma linha por fase (scripts/bichinho_emblemas.py)."""
    import bichinho_emblemas as emblemas
    return {"src": save(open_rgba(CENAS / "emblemas.png"), "emblemas", "emblemas", web), "ordem": list(emblemas.RAMPS), "lados": list(emblemas.GRID)}


def pieces(folder, web, roots=None):
    """As peças soltas de uma pasta, numa folha só, com o lugar de cada uma."""
    art = {p.stem: open_rgba(p) for p in sorted((CENAS / folder).glob("*.png"))}
    x, sheet, out = 0, Image.new("RGBA", (sum(im.width + 1 for im in art.values()) - 1, max(im.height for im in art.values()))), {}
    for name, im in art.items():
        sheet.paste(im, (x, 0))
        out[name] = {"q": [x, 0, im.width, im.height]} | ({"raiz": roots[name]} if roots else {})
        x += im.width + 1
    return {"src": save(sheet, folder, folder, web), "pecas": out}


def rares(web=WEB):
    """As peças das formas raras. `raiz` é o ponto de cada uma que encosta no corpo (petrares.js), e `pintura`, a mesma peça com oito
    pixels por pixel da cena, para a ficha (petwhole.js)."""
    pack = pieces("raros", web, json.loads((CENAS / "raros/raiz.json").read_text()))
    for name, piece in pack["pecas"].items():
        whole = CENAS / f"raros/{name}-pintura.webp"
        if Image.open(whole).size != (piece["q"][2] * 8, piece["q"][3] * 8):
            raise ValueError(f"{name}-pintura.webp precisa de 8 pixels por pixel da peça: {piece['q'][2] * 8} × {piece['q'][3] * 8}.")
        piece["pintura"] = keep(whole.read_bytes(), "raros", f"{name}-pintura", web)
    return pack


def treats(web=WEB):
    """As coisas dos cuidados: a mão do cafuné, o braço do abraço, a bola, a corda (petcares.js)."""
    return pieces("mimos", web)


def items(web=WEB):
    """Os itens: uma folha por família, com os desenhos grandes em cima e os pequenos embaixo, na mesma ordem (`lados` diz a medida
    dos dois). `materiais` diz qual é o desenho de cada material pela cor do meio dele (`petgear.MATERIALS`), que já vai em cada peça.
    `pecas` são os pedaços que a página monta na hora, cada um da sua medida: o ovo, a chocadeira, a redoma e a máquina. `pontos` diz
    onde fica, na pintura, o que se mexe nela (a boca do forno, a corda do balanço, a manivela), e quem anima é o `petranch.js`. `palcos` são os fundos das duas aberturas, a do ovo e a da cápsula."""
    folder = CENAS / "itens"
    plan, sheets = json.loads((folder / "receita.json").read_text()), {}
    for name, spec in plan["folhas"].items():
        cols, rows = spec["colunas"], -(-len(spec["chaves"]) // spec["colunas"])
        parts = [open_rgba(folder / f"{name}{tail}.png") for tail in ("", "-p")]
        if [p.size for p in parts] != [(cols * n, rows * n) for n in spec["lados"]]:
            raise ValueError(f"A folha de {name} tem {cols} colunas e {rows} fileiras, de {spec['lados']} pixels.")
        sheet = Image.new("RGBA", (parts[0].width, parts[0].height + parts[1].height))
        sheet.paste(parts[0], (0, 0))
        sheet.paste(parts[1], (0, parts[0].height))
        sheets[name] = {"src": save(sheet, "itens", name, web), "lados": spec["lados"], "colunas": cols, "y": parts[0].height, "chaves": spec["chaves"]}
    bits = open_rgba(folder / "pecas.png")
    if any(x < 0 or y < 0 or x + w > bits.width or y + h > bits.height for x, y, w, h in plan["pecas"].values()):
        raise ValueError("Uma peça da receita sai da folha pecas.png.")
    stages = {name: save(open_rgba(folder / f"palco-{name}.png"), "itens", f"palco-{name}", web) for name in ("ovo", "capsula")}
    return {"folhas": sheets, "materiais": plan["materiais"], "pecas": {"src": save(bits, "itens", "pecas", web), "rects": plan["pecas"]},
            "palcos": stages, "pontos": plan["pontos"]}


def spells(web=WEB):
    """As magias. Um poder é uma folha por elemento: uma linha por segundo elemento (a primeira é o elemento puro) e quatro quadros, em
    três tamanhos (inteiro, `-m` e `-p`), com o pé no meio de baixo da célula. `jeito` diz como aquela forma se mexe (petmagic.js).
    Um combo é uma folha própria, uma tira de quatro quadros (nasce, cheia, a cheia do outro jeito e o fim), nos mesmos três tamanhos.
    As miudezas (a fumaça, a labareda, a gota, a pedra) são quatro tons de cinza, e a página tinge cada uma com a rampa do efeito.
    Os golpes são uma linha por elemento: a cabeça que voa (dois quadros), a do crítico, o acerto (quatro quadros) e o do crítico.
    As peças das habilidades e os sinais já vêm num atlas, com o canto de cada quadro a partir da âncora, e as das armas em outro, que só
    baixa quando alguém usa uma (`rumos` é a direção de cada espinho e de cada pena).
    Os ícones são ladrilhos inteiros, na mesma ordem em três medidas (`lados`), uma embaixo da outra; os glifos são o desenho solto, com
    contorno, do que sobe em cima da cabeça na luta."""
    folder = CENAS / "magias"
    plan, atlas, powers, combos = json.loads((folder / "receita.json").read_text()), {}, {}, {}
    for el, spec in plan["poderes"].items():
        out = powers[el] = {"jeito": spec["jeito"]}
        for tail, (w, h) in spec["celulas"].items():
            images, at = cells(open_rgba(folder / f"poder-{el}{tail}.png"), (w, h), (w // 2, h - SOLE), BEATS, spec["linhas"])
            sheet, rects = shelf(images, 512)
            atlas[el + tail] = save(sheet, "magias", f"poder-{el}{tail}", web)
            out["q" + tail] = {line: [rects[f"{line}:{i}"] + at[f"{line}:{i}"] for i in range(BEATS)] for line in spec["linhas"]}
    for pair, spec in plan.get("combos", {}).items():
        out = combos[pair] = {"folha": spec["folha"], "jeito": spec["jeito"]}
        for tail, (w, h) in spec["celulas"].items():
            images, at = cells(open_rgba(folder / f"{spec['folha']}{tail}.png"), (w, h), (w // 2, h - SOLE), BEATS, ["c"])
            sheet, rects = shelf(images, 512)
            atlas[spec["folha"] + tail] = save(sheet, "magias", spec["folha"] + tail, web)
            out["q" + tail] = [rects[f"c:{i}"] + at[f"c:{i}"] for i in range(BEATS)]
    atlas["miudezas"] = save(open_rgba(folder / "miudezas.png"), "magias", "miudezas", web)
    size, lines = plan["golpes"]["celula"], plan["golpes"]["linhas"]
    images, at = cells(open_rgba(folder / "golpes.png"), (size, size), (size // 2, size // 2), STRIKES, lines, blank=True)
    sheet, rects = shelf(images, 512)
    atlas["golpes"] = save(sheet, "magias", "golpes", web)
    got = lambda line, i, n: [rects[f"{line}:{j}"] + at[f"{line}:{j}"] for j in range(i, i + n) if f"{line}:{j}" in rects]
    strikes = {line: {"tiro": [got(line, 0, 2), got(line, 2, 2)], "acerto": [got(line, 4, 4), got(line, 8, 4)]} for line in lines}
    atlas["habilidades"] = save(open_rgba(folder / "habilidades.png"), "magias", "habilidades", web)
    atlas["armas"] = save(open_rgba(folder / "armas.png"), "magias", "armas", web)
    icons, glyphs = plan["icones"], plan["glifos"]
    tiles, signs = open_rgba(folder / "icones.png"), open_rgba(folder / "glifos.png")
    rows = lambda spec: -(-len(spec["chaves"]) // spec["colunas"])
    if tiles.size != (icons["colunas"] * max(icons["lados"]), rows(icons) * sum(icons["lados"])):
        raise ValueError(f"A folha dos ícones pede {icons['colunas']} colunas e {rows(icons)} fileiras de cada lado: {icons['lados']}.")
    if signs.size != (glyphs["colunas"] * glyphs["lado"], rows(glyphs) * glyphs["lado"]):
        raise ValueError(f"A folha dos glifos pede {glyphs['colunas']} colunas e {rows(glyphs)} fileiras de {glyphs['lado']} pixels.")
    atlas["icones"], atlas["glifos"] = save(tiles, "magias", "icones", web), save(signs, "magias", "glifos", web)
    return {"atlas": atlas, "poderes": powers, "miudezas": plan["miudezas"], "golpes": strikes, "habilidades": plan["habilidades"], "armas": plan["armas"], "rumos": plan["rumos"], "combos": combos, "icones": icons, "glifos": glyphs}


def events(web=WEB):
    """Os ícones dos eventos: ladrilhos inteiros, na mesma ordem em três medidas (`lados`), uma embaixo da outra, e embaixo de tudo as
    marcas do canto (a trombeta e a boca do covil), que são transparentes."""
    folder = CENAS / "eventos"
    plan, sheet = json.loads((folder / "receita.json").read_text()), open_rgba(folder / "icones.png")
    keys, columns, sides = list(plan["icones"]), plan["colunas"], plan["lados"]
    marks = {"lado": plan["marcas"]["lado"], "chaves": list(plan["marcas"]["desenhos"]), "topo": -(-len(keys) // columns) * sum(sides) + 2}  # o vão de dois pixels é do cortador
    size = columns * max(sides), marks["topo"] + marks["lado"]
    if sheet.size != size:
        raise ValueError(f"A folha dos eventos pede {size[0]} × {size[1]} pixels. Rode scripts/icones_eventos.py.")
    return {"src": save(sheet, "eventos", "icones", web), "chaves": keys, "colunas": columns, "lados": sides, "marcas": marks}


def hexa(rgb):
    return "#" + "".join(f"{int(v):02x}" for v in rgb)


PACKS = {"bancas": stalls, "bichinhos": companions, "chao": floors, "chefes": chiefs, "emblemas": emblems, "eventos": events, "itens": items, "magias": spells, "manchas": stains, "mapas": maps, "mimos": treats, "miniaturas": thumbs,
         "moitas": bushes, "monstros": mobs, "raros": rares, "salas": rooms}


def catalog(web=WEB):
    path = web / "petpacks.js"
    return json.loads(path.read_text().split(" = ", 1)[1].rstrip(";\n")) if path.exists() else {}


def build(names, web=WEB):
    packs, texts = catalog(web), {}
    dump = lambda data: json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    for name in names:
        if name == "bichinhos":  # os ossos deles pesam: ficam num arquivo próprio
            texts[name] = dump(companions(web))
            (web / "petmodels.js").write_text(f"const PET_MODELS = {texts[name]};\n")
        else:
            packs[name] = PACKS[name](web)
    text = dump(packs)
    (web / "petpacks.js").write_text(f"const PET_PACKS = {text};\n")
    for folder in names:  # sai o atlas que ninguém mais aponta
        for path in (web / "scenes" / folder).glob("*.webp"):
            if f"/scenes/{folder}/{path.name}" not in texts.get(folder, text):
                path.unlink()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pacotes", nargs="*", metavar="pacote", help=f"um ou mais de {', '.join(PACKS)}; sem nenhum, todos")
    args = p.parse_args()
    if unknown := set(args.pacotes) - set(PACKS):
        p.error(f"Não conheço {', '.join(sorted(unknown))}. Os pacotes são {', '.join(PACKS)}.")
    build(args.pacotes or list(PACKS))
