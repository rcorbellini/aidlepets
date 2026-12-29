"""Monta o pacote de um lugar a partir da pintura dele e das camadas invisíveis, sem GPU e sem outro repositório.

Cada lugar mora em docs/cenas/<lugar>/ com estes arquivos:

    pintura.png    a pintura aprovada, 376 × 600 ou o dobro (752 × 1200), já com a luz e a sombra
    sol.png        opcional: o mesmo lugar no dia de sol, na mesma medida, com cada coisa no mesmo lugar. O dia sem sol é a
                   mistura das duas, e a `pintura` fica para a noite
    camadas.png    sempre 376 × 600. O número de cada pixel diz o que ele é: 0 barra a passagem, 1 é o chão, e o resto está
                   na receita (o corpo de uma peça, um cacho que balança, a água, a chama)
    receita.json   sempre na grade de 376 × 600: as peças e os contatos, as luzes e os pontos de nascimento dos monstros e dos bichinhos

    uv run python scripts/cena_pintada.py vulcao /tmp/vulcao
    uv run python scripts/import_scene.py /tmp/vulcao --place vulcao

As rotas não se desenham à mão: saem dos pontos de nascimento, pelo chão livre, até o meio do campo.
"""

import argparse
import copy
import hashlib
import heapq
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1] / "docs/cenas"
W, H = 376, 600
FRAMES = 16
COLOURS = 240  # a paleta de cada luz: o atlas fica leve
CENTER = (188, 300)  # o meio do campo: a defesa inteira converge aqui
CELL = 4  # a rota é procurada em células de quatro pixels da pintura


def grow(mask, n=1):
    for _ in range(n):
        p = np.pad(mask, 1)
        mask = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return mask


def bounds(mask):
    ys, xs = np.nonzero(mask)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def spread(art, hole):
    """Preenche o buraco com a cor da beirada mais próxima: o que aparece quando a peça se mexe."""
    out, missing = art.copy(), hole.copy()
    while missing.any():
        for dy, dx in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            known = np.roll(~missing, (dy, dx), (0, 1))
            if dy == -1:
                known[-1] = False
            elif dy == 1:
                known[0] = False
            elif dx == -1:
                known[:, -1] = False
            else:
                known[:, 0] = False
            hit = missing & known
            out[hit] = np.roll(out, (dy, dx), (0, 1))[hit]
            missing = missing & ~hit
        if hole.all():
            break
    return out


def mix(pic, hit, colour, k):
    pic[hit] = (pic[hit].astype(int) * (10 - k) + np.array(colour) * k) // 10


def tones(art, zone):
    """O escuro, o meio e o claro que a própria pintura usou naquela água."""
    cells = art[zone].astype(int)
    order = np.argsort(cells.sum(1), kind="stable")
    return [cells[order[int(len(order) * at)]] for at in (0.06, 0.6, 0.97)]


# -- o que se mexe na pintura. Cada um devolve o quadro `f` de 16, e o laço fecha em todos. `k` é o dobro, ou não --------------------------------


def fall(art, zone, f, spec):
    """A queda desce em fios de luz, cada coluna no seu tempo. Rolar a queda inteira deixava uma emenda escura descendo."""
    H, W = zone.shape
    dark, middle, light = tones(art, zone)
    yy, xx = np.mgrid[0:H, 0:W] / spec.get("k", 1)
    dx, dy = spec.get("flow", [0, 1])
    along, across = yy * dy + xx * dx, xx * dy - yy * dx
    thread = (np.rint(along).astype(int) - 3 * f + (np.rint(across).astype(int) // 2 * 37) % 24) % 24
    pic = art.copy()
    for on, colour, k in ((thread < 6, light, 5), ((thread >= 6) & (thread < 9), middle, 4), ((thread >= 14) & (thread < 20), dark, 4)):
        mix(pic, zone & on, colour, k)
    return pic


def calm(art, zone, f, spec):
    """A água parada oscila um pixel, e a claridade vai e vem em riscos curtos."""
    H, W = zone.shape
    yy, xx = np.mgrid[0:H, 0:W]
    turn = 2 * np.pi * f / FRAMES
    k = spec.get("k", 1)
    shift = np.rint(1.4 * k * (np.sin(turn + yy / k * 0.55) - np.sin(yy / k * 0.55))).astype(int)
    src = np.clip(xx + shift, 0, W - 1)
    pic = art.copy()
    ok = zone & zone[yy, src]
    pic[ok] = art[yy, src][ok]
    light = tones(art, zone)[2]
    ys, xs = np.nonzero(zone)
    for i in range(max(2, len(ys) // (620 * k * k))):
        n = (i * 7919 + 131) % len(ys)
        y, x, w, age = ys[n], xs[n], 5 + i % 4, (f + i * 5) % 16
        if age < 6:
            cut = slice(x + k * (age // 2), min(W, x + k * (age // 2 + w - abs(age - 3))))
            row = zone[y, cut]
            pic[y, cut][row] = (pic[y, cut][row].astype(int) * 4 + light * 6) // 10
    return pic


def foam(art, zone, f, spec):
    """A espuma pulsa: cada gota some e volta na vez dela, sobre a água vizinha."""
    H, W = zone.shape
    yy, xx = np.mgrid[0:H, 0:W] // spec.get("k", 1)
    pic = art.copy()
    away = zone & (((xx * 7 + yy * 13) % 16 - f) % 16 < 5)
    mix(pic, away, spec["water"], 7)
    return pic


def lava(art, zone, f, spec):
    """A lava é grossa: a crosta oscila devagar, uma onda de calor corre por ela e uma bolha estoura de vez em quando."""
    H, W = zone.shape
    yy, xx = np.mgrid[0:H, 0:W]
    turn = 2 * np.pi * f / FRAMES
    dx, dy = spec.get("flow", [0.3, 1])
    n = spec.get("k", 1)
    along = (xx * dx + yy * dy) / n
    shift = np.rint(1.2 * n * (np.sin(turn + along * 0.22) - np.sin(along * 0.22))).astype(int)
    src = np.clip(xx + shift, 0, W - 1)
    pic = art.copy()
    ok = zone & zone[yy, src]
    pic[ok] = art[yy, src][ok]
    wave = np.sin(along * 0.16 + np.sin(xx / n * 0.31 - yy / n * 0.13) * 0.9 - turn) - np.sin(along * 0.16 + np.sin(xx / n * 0.31 - yy / n * 0.13) * 0.9)
    dark, middle, light = tones(art, zone)
    mix(pic, zone & (wave > 0.75), light, 4)
    mix(pic, zone & (wave > 1.4), light, 5)
    mix(pic, zone & (wave < -0.95), dark, 3)
    inner = np.argwhere(~grow(~zone, 3 * n))
    for i in range(min(9, len(inner) // (260 * n * n))):
        y, x = inner[(i * 6151 + 77) % len(inner)]
        k = (f + i * 7) % 16
        if k < 4:
            r = (1 + k // 2) * n
            ring = (abs(np.hypot(xx - x, (yy - y) * 1.6) - r) < 0.6 * n) & zone
            pic[ring] = light
        elif k == 4:
            pic[max(0, y - 3 * n):y - n, x:x + n] = light
    return pic


def flame(art, zone, f, spec):
    """A chama dança a partir do pé: o alto anda de lado e encolhe, com as cores da pintura."""
    H, W = zone.shape
    x0, y0, x1, y1 = bounds(zone)
    pic = spread(art, zone)
    out = pic.copy()
    turn = 2 * np.pi * f / FRAMES
    k = spec.get("k", 1)
    seed = x0 / k * 0.7
    squash = 1 + 0.16 * (np.sin(2 * turn + seed) - np.sin(seed)) / 2
    for y in range(max(0, y0 - 4 * k), y1):
        up = (y1 - 1 - y) / max(1, y1 - y0)
        row = y1 - 1 - int(round((y1 - 1 - y) / squash))
        if not y0 <= row < y1:
            continue
        lean = int(round(1.7 * k * up * (np.sin(3 * turn + up * 4 + seed) - np.sin(up * 4 + seed))))
        for x in np.nonzero(zone[row])[0]:
            if 0 <= x + lean < W:
                out[y, x + lean] = art[row, x]
    return out


def shine(art, zone, f, spec):
    """O brilho de cristal e de cogumelo: a peça clareia e volta, devagar."""
    k = (1 - np.cos(2 * np.pi * f / FRAMES)) / 2
    pic = art.copy()
    cells = pic[zone].astype(int)
    lit = np.minimum(255, cells + (np.array(spec.get("light", [70, 60, 80])) * (round(k * 4) / 4) * (cells.sum(1, keepdims=True) / 600)).astype(int))
    pic[zone] = lit
    return pic


def flag(art, zone, f, spec):
    """O pano preso na vara: a onda corre da vara para a ponta."""
    H, W = zone.shape
    x0, y0, x1, y1 = bounds(zone)
    left = spec.get("pole", "left") == "left"
    pic = spread(art, zone)
    out = pic.copy()
    turn = 2 * np.pi * f / FRAMES
    for x in range(x0, x1):
        far = (x - x0 if left else x1 - 1 - x) / max(1, x1 - x0)
        lift = int(round(1.6 * spec.get("k", 1) * far * (np.sin(turn - far * 5) + np.sin(far * 5))))
        for y in np.nonzero(zone[:, x])[0]:
            if 0 <= y + lift < H:
                out[y + lift, x] = art[y, x]
    return out


def cloth(art, zone, f, spec):
    """O pano pendurado: a barra vai e volta um pixel, e o alto fica preso."""
    H, W = zone.shape
    x0, y0, x1, y1 = bounds(zone)
    pic = spread(art, zone)
    out = pic.copy()
    turn, k = 2 * np.pi * f / FRAMES, spec.get("k", 1)
    for y in range(y0, y1):
        far = (y - y0) / max(1, y1 - y0)
        lean = int(round(1.5 * k * far * (np.sin(turn + far * 2.2 + x0 // k) - np.sin(far * 2.2 + x0 // k))))
        for x in np.nonzero(zone[y])[0]:
            if 0 <= x + lean < W:
                out[y, x + lean] = art[y, x]
    return out


def sea(art, zone, f, spec):
    """A onda sobe na areia e volta. A faixa da espuma estica e encolhe, e cada trecho da praia tem a sua vez."""
    H, W = zone.shape
    pic = calm(art, zone, f, spec)
    k = spec.get("k", 1)
    out, band = pic.copy(), 14 * k
    turn = 2 * np.pi * f / FRAMES
    for x in range(W):
        ys = np.nonzero(zone[:, x])[0]
        if not len(ys):
            continue
        edge, phase = ys[-1], x / k * 0.045 + np.sin(x / k * 0.11)
        far = int(round(2.6 * k * (np.cos(phase) - np.cos(turn + phase))))
        top = max(0, edge - band)
        for y in range(top, min(H, edge + max(far, 0) + 1)):
            if y > edge + far:  # a água recuou: aparece a areia molhada
                out[y, x] = art[min(H - 1, edge + 2 * k), x] * 0.93
            else:
                out[y, x] = art[top + round((y - top) * (edge - top) / max(1, edge + far - top)), x]
    return out


MOVES = {"sea": sea, "fall": fall, "calm": calm, "foam": foam, "lava": lava, "flame": flame, "shine": shine, "flag": flag, "cloth": cloth}
REACH = {"sea": 6, "flame": 4, "flag": 3, "cloth": 2}  # até onde o desenho sai do lugar dele


# -- as rotas: do ponto de nascimento ao meio do campo ------------------------------------------------------------------


def routes(walk, spawns):
    """Uma rota por ponto de nascimento. A primeira perna sai de trás da moldura; daí em diante, só chão livre."""
    rows, cols = H // CELL, W // CELL
    free = walk[: rows * CELL, : cols * CELL].reshape(rows, CELL, cols, CELL).mean((1, 3)) > 0.7
    tight = grow(~free, 2)  # rente à pedra custa mais: a rota prefere passar com folga
    goal = (CENTER[1] // CELL, CENTER[0] // CELL)
    cost = np.full((rows, cols), np.inf)
    prev = {}
    cost[goal] = 0
    queue = [(0.0, goal)]
    while queue:
        d, at = heapq.heappop(queue)
        if d > cost[at]:
            continue
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                y, x = at[0] + dy, at[1] + dx
                if (dy or dx) and 0 <= y < rows and 0 <= x < cols and free[y, x]:
                    step = d + np.hypot(dy, dx) * (3 if tight[y, x] else 1)
                    if step < cost[y, x]:
                        cost[y, x] = step
                        prev[y, x] = at
                        heapq.heappush(queue, (step, (y, x)))
    reached = np.argwhere(np.isfinite(cost))

    def open_line(a, b):
        n = max(2, int(np.hypot(b[0] - a[0], b[1] - a[1]) * 2))
        ys = np.rint(np.linspace(a[0], b[0], n)).astype(int)
        xs = np.rint(np.linspace(a[1], b[1], n)).astype(int)
        return free[ys, xs].all() and not tight[ys, xs][n // 5:].any()

    out = []
    for spot in spawns:
        x, y = spot["at"]
        near = reached[np.argmin((reached[:, 0] - y / CELL) ** 2 + (reached[:, 1] - x / CELL) ** 2)]
        trail = [tuple(int(v) for v in near)]
        while trail[-1] != goal:
            trail.append(prev[trail[-1]])
        # Estica o fio: do ponto de agora, vai direto ao mais distante que se vê sem atravessar nada.
        pts, i = [trail[0]], 0
        while i < len(trail) - 1:
            j = len(trail) - 1
            while j > i + 1 and not open_line(trail[i], trail[j]):
                j -= 1
            pts.append(trail[j])
            i = j
        line = [[int(px * CELL + CELL // 2), int(py * CELL + CELL // 2)] for py, px in pts[:-1]] + [list(CENTER)]
        if np.hypot(line[0][0] - x, line[0][1] - y) < 6:
            line = line[1:]
        out.append([[x, y], *line])
    return out


# -- a montagem -------------------------------------------------------------------------------------------------------


def halo(size, colour):
    w, h = size
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    for k, a in enumerate((16, 26, 38, 54)):
        x, y = round(k * w * 0.107), round(k * h * 0.117)
        d.ellipse((x, y, w - 1 - x, h - 1 - y), fill=(*colour, a))
    return im


def berry():
    skins = {"k": (58, 22, 44), "r": (186, 48, 58), "h": (240, 122, 96), "d": (132, 32, 58), "l": (118, 142, 62)}
    im = Image.new("RGBA", (6, 6))
    for j, row in enumerate(("..kl..", ".krrk.", "krhrrk", "krrrdk", ".kddk.", "..kk..")):
        for i, key in enumerate(row):
            if key in skins:
                im.putpixel((i, j), (*skins[key], 255))
    return im


def load(place):
    folder = ROOT / place
    art = np.array(Image.open(folder / "pintura.png").convert("RGB"))
    with Image.open(folder / "camadas.png") as im:
        layer = np.array(im)
    if art.shape not in ((H, W, 3), (2 * H, 2 * W, 3)) or layer.shape != (H, W):
        raise ValueError("A pintura tem de ter 376 × 600 ou 752 × 1200, e as camadas, 376 × 600.")
    return art, layer, json.loads((folder / "receita.json").read_text())


def lights(place):
    """As outras luzes do lugar: o dia de sol é pintado, e o dia sem sol é a mistura dele com a pintura de sempre."""
    path = ROOT / place / "sol.png"
    if not path.exists():
        return {}
    art, sun = load(place)[0], np.array(Image.open(path).convert("RGB"))
    if sun.shape != art.shape:
        raise ValueError("A pintura do sol tem de ter a medida da outra.")
    half = Image.fromarray(((art.astype(int) + sun + 1) // 2).astype("uint8"))
    # Sem pontilhado: ele viraria grão no chão liso.
    half = half.quantize(COLOURS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    return {"sol": sun, "dia": np.array(half)}


def enlarge(plan, k):
    """A receita é escrita na grade de 376 × 600. Na pintura com o dobro dos pixels, toda medida dobra junto."""
    if k == 1:
        return plan
    plan = copy.deepcopy(plan)

    def up(v):
        return [up(x) for x in v] if isinstance(v, list) else v * k if isinstance(v, (int, float)) else v

    for piece in plan["pieces"].values():
        for key in ("foot", "radius", "approach", "hide", "climb", "fruits"):
            if key in piece:
                piece[key] = up(piece[key])
        piece["sway"] = k * piece.get("sway", 1)
    for look in plan["glows"].values():
        look["size"] = up(look["size"])
    for contact in plan["contacts"]:
        for key in ("point", "approach"):
            if key in contact:
                contact[key] = up(contact[key])
    for spot in plan["spawns"].get("monsters", []):
        spot["at"] = up(spot["at"])
    plan["spawns"]["pets"] = up(plan["spawns"]["pets"])
    for key in ("crate", "pile"):
        if key in plan.get("loot", {}):
            plan["loot"][key] = up(plan["loot"][key])
    plan["lights"] = up(plan["lights"])
    plan["marks"] = {name: up(v) for name, v in plan.get("marks", {}).items()}
    return plan


def walkable(layer, plan):
    """Onde os pés pisam. Eles não encostam na folhagem: há três pixels de folga em volta do que é firme."""
    ground = layer == 1
    walk = ground & ~grow(~ground, plan.get("gap", 3))
    walk[: plan.get("walk_from", 0)] = False
    return walk


def build(place, out, art=None):
    painted, layer, plan = load(place)
    art = painted if art is None else art
    k = art.shape[1] // W  # quantos pixels a pintura tem para cada um da receita
    way = routes(walkable(layer, plan), plan["spawns"].get("monsters", []))
    walk = walkable(layer, plan).repeat(k, 0).repeat(k, 1)
    layer, plan = layer.repeat(k, 0).repeat(k, 1), enlarge(plan, k)
    ground = layer == 1
    terrain = art.copy()
    images, assets, instances = {}, {}, []

    def cut(name, mask, source=art):
        x0, y0, x1, y1 = bounds(mask)
        rgba = np.dstack([source, mask * 255]).astype("uint8")
        images[name] = Image.fromarray(rgba[y0:y1, x0:x1])
        return x0, y0, x1 - x0, y1 - y0

    # O que se mexe em 16 quadros. A chama de um braseiro vai junto da peça, para encobrir quem passa atrás.
    streams, moving = [], {}
    for i, zone in enumerate(plan.get("moves", [])):
        mask = np.isin(layer, zone["layers"])
        reach = REACH.get(zone["move"], 0) * k
        shown = grow(mask, reach)
        x0, y0, x1, y1 = bounds(shown)
        names = []
        for f in range(FRAMES):
            pic = MOVES[zone["move"]](art, mask, f, {**zone, "k": k})
            # A chama e o pano saem do contorno: leva só o que mudou, sem carregar o fundo junto.
            seen = mask | (shown & (pic != art).any(2)) if reach else mask
            names.append(f"stream-{i}-{f:02}")
            images[names[-1]] = Image.fromarray(np.dstack([pic, seen * 255]).astype("uint8")[y0:y1, x0:x1])
        if "piece" in zone:
            moving.setdefault(zone["piece"], []).append((names, x0, y0, x1 - x0, y1 - y0))
        else:
            streams.append({"at": [x0, y0], "fps": zone.get("fps", 8), "frames": names})

    for name, piece in plan["pieces"].items():
        # A fruta pintada sai do pé quando alguém a colhe: embaixo dela fica a folhagem em volta.
        picks = [layer == n for n in piece.get("picks", [])]
        plant = spread(art, np.logical_or.reduce(picks)) if picks else art
        tips = [layer == n for n in piece.get("leaves", [])]
        for fruit in picks:
            near = max(range(len(tips)), key=lambda i: (tips[i] & grow(fruit)).sum())
            tips[near] = tips[near] | fruit
        body = np.isin(layer, piece["body"])
        cuts = [(f"{name}-base", *cut(f"{name}-base", body), "fixed", 0, 42, 0)]
        for i, tip in enumerate(tips):
            if not tip.any():
                continue
            cuts.append((f"{name}-leaf-{i}", *cut(f"{name}-leaf-{i}", tip, plant), "leaf", piece.get("sway", 1), 37 + 5 * i, 7 * i))
        if piece["role"] in ("float", "hoist", "tool"):  # a peça que sai do lugar mostra o que está atrás dela
            terrain = spread(terrain, body)
        foot, live = piece["foot"], moving.get(name, [])
        left = min(foot[0], *(c[1] for c in cuts), *(m[1] for m in live))
        top = min(foot[1], *(c[2] for c in cuts), *(m[2] for m in live))
        parts = [{"file": key, "at": [x - left, y - top], "pivot": [w // 2, h - 1], "role": role, "amplitude": a, "period": p,
                  "phase": f} for key, x, y, w, h, role, a, p, f in cuts]
        parts += [{"file": names[0], "frames": names, "at": [x - left, y - top], "pivot": [w // 2, h - 1], "role": "fixed",
                   "amplitude": 0, "period": 42, "phase": 0} for names, x, y, w, h in live]
        for i, fruit in enumerate(picks):
            x, y, w, h = cut(f"{name}-fruit-{i}", fruit)
            parts.append({"file": f"{name}-fruit-{i}", "at": [x - left, y - top], "pivot": [w // 2, h - 1], "role": "fruit", "amplitude": k,
                          "period": 33, "phase": i})
        for i, (x, y) in enumerate(piece.get("fruits", [])):
            images["berry"] = berry().resize((6 * k, 6 * k), Image.NEAREST)
            parts.append({"file": "berry", "at": [x - left, y - top], "pivot": [3 * k, 6 * k - 1], "role": "fruit", "amplitude": k,
                          "period": 33, "phase": i})
        # O apoio conta do canto da peça. O formato não aceita apoio fora dela.
        assets[name] = {"anchor": [foot[0] - left, foot[1] - top], "radius": piece["radius"], "role": piece["role"], "parts": parts}
        for key in ("approach", "hide"):
            if key in piece:
                assets[name][key] = piece[key]
        if "climb" in piece:  # a receita mede em pixels da pintura; a página sobe em unidades do campo, que valem dois
            assets[name]["climb"] = piece["climb"] / (2 * k)
        instances.append([name, *foot])

    sizes = {}
    for x, y, kind in plan["lights"]:
        look = plan["glows"][kind]
        name = f"glow-{kind}"
        if name not in sizes:
            sizes[name] = w, h = look["size"]
            images[name] = halo((w, h), look["color"])
            assets[name] = {"anchor": [w // 2, h // 2], "radius": [1, 1], "role": "glow", "light": look["light"], "parts": [
                {"file": name, "at": [0, 0], "pivot": [w // 2, h - 1], "role": "fixed", "amplitude": 0, "period": 42, "phase": 0}]}
        instances.append([name, x, y])

    layers = [{"file": "terrain", "at": [0, 0], "pivot": [188 * k, 600 * k - 1], "role": "fixed", "amplitude": 0, "period": 42, "phase": 0}]
    # Embaixo de cada cacho a pintura continua inteira: escurecer ali riscava a copa quando o cacho saía um pixel do lugar.
    # A folhagem da moldura que ninguém alcança balança junto do chão.
    for i, n in enumerate(plan.get("edges", [])):
        zone = layer == n
        x, y, w, h = cut(f"edge-{i}", zone)
        layers.append({"file": f"edge-{i}", "at": [x, y], "pivot": [w // 2, h - 1], "role": "grass", "amplitude": k,
                       "period": 29 + i * 3, "phase": i * 6})

    images["terrain"] = Image.fromarray(terrain)
    images["walkable"] = Image.fromarray((walk * 255).astype("uint8")).convert("RGB")
    monsters = plan["spawns"].get("monsters", [])
    doc = {
        "format": 1, "size": [W * k, H * k], "collision": "walkable", "layers": layers, "assets": assets,
        "instances": instances, "contacts": plan["contacts"], "streams": streams,
        "routes": [[[x * k, y * k] for x, y in line] for line in way], "spawns": {"monsters": monsters, "pets": plan["spawns"]["pets"]},
        "marks": plan.get("marks", {}), "files": {},
        "light": round(float(np.median(painted[ground] @ [0.3, 0.59, 0.11])) / 255, 2),  # a neve do Natal pega a luz do chão
    }
    if "loot" in plan:  # onde o caixote da defesa e as arcas dos chefões esperam
        doc["loot"] = plan["loot"]
    out.mkdir(parents=True, exist_ok=True)
    for name, im in images.items():
        im.save(out / f"{name}.png")
        doc["files"][name] = hashlib.sha256((out / f"{name}.png").read_bytes()).hexdigest()
    (out / "bundle.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1))
    return walk


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("place")
    p.add_argument("out", type=Path)
    args = p.parse_args()
    build(args.place, args.out)
    for name, sky in lights(args.place).items():
        build(args.place, args.out / name, sky)
