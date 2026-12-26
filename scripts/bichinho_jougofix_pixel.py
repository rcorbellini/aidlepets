"""O viajante de Folha. As peças saem da pintura aprovada, na grade de 104 pixels."""

from functools import lru_cache
from math import cos, radians, sin, tau
from pathlib import Path

from PIL import Image, ImageDraw

MASTER = Path(__file__).resolve().parents[1] / "docs/cenas/jougofix/adulto.png"
INK = "#151830"
MASK = "#1a264e"
# Cada parte tem o próprio eixo. Os pés se movem em relação ao chão, as mãos ao ombro.
CUTS = {
    "tail": [(0, 63), (15, 64), (18, 73), (15, 79), (0, 79)],
    "back": [(14, 98), (15, 79), (23, 75), (32, 75), (35, 80), (31, 90), (31, 98)],
    "front": [(78, 74), (96, 74), (100, 98), (80, 98), (81, 86), (77, 80)],
    "middle": [(46, 98), (46, 80), (51, 75), (59, 75), (62, 81), (62, 98)],
    "far": [(86, 67), (91, 59), (103, 59), (103, 73), (86, 73)],
    "near": [(54, 68), (58, 64), (66, 66), (77, 71), (77, 78), (64, 77), (54, 73)],
    "left": [(55, 5), (72, 6), (73, 24), (67, 23), (63, 17), (55, 13)],
    "right": [(80, 2), (99, 2), (99, 17), (86, 24), (81, 21)],
    "head": [
        (52, 35),
        (60, 21),
        (67, 18),
        (96, 19),
        (103, 37),
        (94, 54),
        (86, 58),
        (75, 57),
        (61, 52),
        (54, 46),
    ],
    "gem": [(36, 0), (53, 0), (53, 22), (49, 39), (42, 40), (37, 25)],
    "leaves": [(13, 11), (62, 11), (62, 26), (54, 39), (42, 41), (29, 52), (13, 54)],
}
# Contorno, tom médio, face clara, brilho e sombra do detalhe de cada afinidade.
PALETTES = {
    "brasa": ("#521e32", "#e34922", "#ff9727", "#fff39a", "#802a2c"),
    "mare": ("#173864", "#1979cd", "#37cbea", "#dbffff", "#2452a4"),
    "rocha": ("#392742", "#976348", "#db9660", "#ffe0a1", "#674250"),
    "raio": ("#563354", "#f09124", "#ffda34", "#fff9bc", "#a9522b"),
    "sombra": ("#201537", "#6535ae", "#ae65ef", "#ffd7ff", "#3a246e"),
}


@lru_cache
def pieces():
    rest = Image.open(MASTER).convert("RGBA")
    result = {}
    for name, polygon in CUTS.items():
        stencil = Image.new("L", rest.size)
        ImageDraw.Draw(stencil).polygon(polygon, 255)
        part = Image.new("RGBA", rest.size)
        part.paste(rest, mask=stencil)
        rest.paste((0, 0, 0, 0), mask=stencil)
        result[name] = part
    # A junta acompanha o peso do corpo enquanto o pé fica no chão.
    for name, edge in (("back", 82), ("middle", 84), ("front", 81)):
        knee = result[name].copy()
        knee.paste((0, 0, 0, 0), (0, edge, *knee.size))
        result[name].paste((0, 0, 0, 0), (0, 0, knee.width, edge))
        result[name + "_knee"] = knee
    result["body"] = rest
    return result


def plume(draw, element, x, y, scale, phase):
    """O leque cresce para trás. A ponta muda de inclinação sem sair do encaixe."""
    colors = PALETTES[element]

    def plate(points, tone, outline=None):
        coords = [
            (round(x + scale * (u + v * phase)), round(y + scale * v))
            for u, v in points
        ]
        draw.polygon(
            coords,
            colors[tone],
            outline=colors[outline] if outline is not None else None,
        )

    if element == "mare":
        plate(
            [
                (0, 0),
                (-12, -29),
                (-13, -17),
                (-27, -24),
                (-22, -11),
                (-34, -14),
                (-25, -2),
                (-12, 4),
            ],
            4,
            0,
        )
        for u, v in [(-12, -25), (-25, -21), (-31, -12)]:
            plate([(-3, 0), (u, v), (u + 5, v + 10), (-11, 1)], 1)
            plate([(-3, 0), (u, v), (u + 4, v + 4)], 2)
    elif element == "rocha":
        for u, v in [(-11, -16), (-23, -10), (-12, -5)]:
            plate(
                [
                    (u - 8, v),
                    (u - 4, v - 8),
                    (u + 4, v - 9),
                    (u + 9, v),
                    (u + 6, v + 9),
                    (u - 5, v + 8),
                ],
                4,
                0,
            )
            plate(
                [
                    (u - 7, v),
                    (u - 4, v - 7),
                    (u + 4, v - 8),
                    (u + 1, v),
                    (u - 4, v + 3),
                ],
                2,
            )
            plate([(u + 1, v), (u + 4, v - 7), (u + 7, v), (u + 5, v + 6)], 1)
            plate([(u - 5, v - 4), (u - 4, v - 7), (u + 3, v - 8)], 3)
    elif element == "raio":
        for u, v in [(-4, -7), (-14, 2)]:
            plate(
                [
                    (u, v + 6),
                    (u - 15, v - 10),
                    (u - 9, v - 11),
                    (u - 19, v - 27),
                    (u + 1, v - 12),
                    (u - 5, v - 10),
                    (u + 4, v + 5),
                ],
                2,
                0,
            )
            plate([(u, v + 4), (u - 13, v - 9), (u - 7, v - 10)], 1)
            plate([(u - 8, v - 12), (u - 15, v - 22), (u - 4, v - 13)], 3)
    elif element == "sombra":
        for u, v in [(-3, -7), (-10, 2)]:
            plate(
                [
                    (u + 3, v + 5),
                    (u - 10, v + 2),
                    (u - 21, v - 8),
                    (u - 23, v - 19),
                    (u - 17, v - 28),
                    (u - 16, v - 18),
                    (u - 9, v - 10),
                    (u + 3, v - 5),
                ],
                4,
                0,
            )
            plate(
                [
                    (u - 18, v - 24),
                    (u - 19, v - 15),
                    (u - 10, v - 5),
                    (u + 1, v),
                    (u - 10, v - 9),
                ],
                2,
            )
            plate([(u - 20, v - 12), (u - 11, v - 5), (u, v + 1), (u - 12, v - 1)], 1)
    else:
        for u, v in [(-8, -7), (-21, 0), (-11, 3)]:
            plate(
                [
                    (u + 8, v + 2),
                    (u - 4, v + 1),
                    (u - 10, v - 10),
                    (u - 8, v - 24),
                    (u - 1, v - 14),
                    (u + 3, v - 18),
                    (u + 8, v - 5),
                ],
                4,
                0,
            )
            plate(
                [
                    (u + 5, v),
                    (u - 3, v - 2),
                    (u - 8, v - 16),
                    (u + 1, v - 10),
                    (u + 3, v - 13),
                ],
                1,
            )
            plate([(u + 2, v - 1), (u - 4, v - 10), (u + 3, v - 6)], 3)


def face(head, row, mood, lid, glance):
    d = ImageDraw.Draw(head)
    if row == 3:
        for x, y in [(56, 42), (59, 46), (62, 49)]:
            d.polygon(
                [(x, y), (x + 6, y + 3), (x + 5, y + 7), (x - 4, y + 8)], "#a7c8b4", INK
            )
            d.line((x, y + 2, x + 3, y + 4), "#fff6da", 2)
    for x, y, width in [(67, 36, 12), (86, 36, 6)]:
        if glance:
            eye = head.crop((x, y, x + width, y + 13))
            d.rectangle((x, y, x + width - 1, y + 12), MASK)
            head.alpha_composite(eye, (x + glance, y))
        if lid == 1:
            d.rectangle((x, y, x + width - 1, y + 12), MASK)
            dy = -3 if mood == "happy" else 2
            d.line(
                [(x, y + 7), (x + width // 2, y + 7 + dy), (x + width - 1, y + 7)],
                "#ffe3a2",
                2,
            )
        elif lid:
            d.rectangle((x, y, x + width - 1, y + round(10 * lid)), MASK)
        elif mood in ("angry", "sad"):
            down = (mood == "angry") == (x == 67)
            a, b = (0, 6) if down else (6, 0)
            d.polygon([(x, y), (x + width, y), (x + width, y + b), (x, y + a)], MASK)
            d.line((x, y + a, x + width - 1, y + b), "#d59332", 2)


def render(row, element, pose, i, count):
    """Quadro e encaixes usam a mesma cinemática. As coordenadas internas medem um terço do atlas."""
    t = i * tau / count
    pulse = (1 - cos(t)) / 2
    wave = sin(t)
    x = y = hx = hy = leap = tilt = swing = lift = stride = reach = 0
    lid = glance = charge = 0
    mood = pose
    if pose in ("walk", "run"):
        stride = 8 if pose == "run" else 5
        y = -abs(wave) * (4 if stride == 8 else 2)
        hy = sin(t - 0.8) * 2
        swing = 24 * wave
        tilt = 8 if stride == 8 else 0
    elif pose in ("attack", "critical", "power"):
        force = (0, -0.2, -0.48, -0.75, -1, -0.55, 1, 0.8, 0.38, 0.15, 0.06, 0)[i]
        mood = "angry" if 2 <= i <= 8 else ""
        if pose == "power":
            charge = (0, 0.2, 0.35, 0.55, 0.72, 1, 1, 0.8, 0.5, 0.25, 0.1, 0)[i]
            lift, y, hy, swing = 7 * charge, -4 * force, -3 * charge, 46 * charge
            tilt = -8 * force
        else:
            x = force * (6 if pose == "critical" else 4)
            y, hx, tilt = -3 * force, force * 2, 10 * force
            reach, swing = 2 * force, (34 if pose == "critical" else 20) * force
            leap = 6 * max(0, force) if pose == "critical" else 0
    elif pose == "hurt":
        recoil = (0, 1, 0.7, 0.3, 0)[i]
        x, hy, tilt, lid = -8 * recoil, -4 * recoil, -12 * recoil, int(i in (1, 2))
    elif pose == "dodge":
        x, leap, tilt = -8 * pulse, 8 * pulse, -14 * pulse
    elif pose in ("pick", "drink", "eat"):
        beat = (0, 0.16, 0.44, 0.78, 1, 1, 0.54, 0.12)[i]
        if pose == "pick":
            swing, reach, hy = 67 * beat, 6 * beat, -3 * beat
        elif pose == "drink":
            hx, hy, y, tilt = 5 * beat, 9 * beat, 5 * beat, 19 * beat
            swing = -38 * beat
        else:
            swing, hy, tilt = 54 * beat, 4 * beat, 7 * beat
            lid = int(i in (4, 5))
    elif pose in ("sleep", "defeat", "sad"):
        slump = min(1, i / 5) if pose == "defeat" else 1
        y = (4 if pose == "sad" else 8) * slump
        hy, tilt, swing = (6 + pulse * 2) * slump, 12 * slump, -26 * slump
        lid = int(pose == "sleep" or (pose == "defeat" and i >= 3))
        if pose == "defeat":
            x, tilt = -6 * slump, 23 * slump
    elif pose in ("victory", "happy"):
        leap = max(0, -cos(t)) * (12 if pose == "victory" else 7)
        swing, hy, tilt = pulse * 78, -4 * pulse, -9 * pulse
        lid, mood = int(pulse > 0.6), "happy"
    elif pose == "guard":
        y, tilt, swing, hx = 4 + pulse * 2, 6, 65 + pulse * 9, -4
        mood = "angry"
    elif pose == "angry":
        x, hy, tilt, swing = wave * 2, 3, 6, 20 + wave * 8
    elif pose == "watch":
        glance = -2 if i in (2, 3) else 0
        hx, hy, tilt = -3 * pulse, -4 * pulse, -8 * pulse
    elif pose == "blink":
        lid = (0, 0.55, 1, 0)[i]
    else:
        y, hy = -2 * pulse, -pulse

    p = pieces()
    scale = (0.68, 0.84, 1, 1.035)[row]
    canvas = Image.new("RGBA", (128, 128))
    d = ImageDraw.Draw(canvas)
    x, y, leap = round(x), round(y), round(leap)
    root = (x, y - leap)
    head_pos = (x + round(hx), y - leap + round(hy))
    sway = round(6 * sin(t) - tilt * 0.5)
    gem_size = (0.48, 0.75, 1, 1.07)[row]
    head_size = (1.2, 1.09, 1, 1)[row]

    def point(u, v):
        return round(64 + (u - 52) * scale), round(121 + (v - 98) * scale)

    def put(part, pivot, move=root, angle=0, zoom=1):
        px, py = pivot
        cx, cy = point(px + move[0], py + move[1])
        a = radians(round(angle))
        c, s = cos(a) * scale * zoom, sin(a) * scale * zoom

        def follow(u, v, c=c, s=s):
            return (
                round(cx + c * (u - px) + s * (v - py)),
                round(cy - s * (u - px) + c * (v - py)),
            )

        c, s = cos(a) / (scale * zoom), sin(a) / (scale * zoom)
        canvas.alpha_composite(
            part.transform(
                canvas.size,
                Image.Transform.AFFINE,
                (c, -s, px - c * cx + s * cy, s, c, py - s * cx - c * cy),
            )
        )
        return follow

    def joint(a, b, width, color):
        d.line([a, b], INK, round(width * scale))
        d.line([a, b], color, max(1, round((width - 3) * scale)))

    # Por baixo dos recortes ficam as áreas que só aparecem quando a junta abre.
    if row != 2 or any((x, y, leap, hx, hy, swing, tilt, lift, stride, sway)):
        d.ellipse(
            [point(24 + x, 47 + y - leap), point(80 + x, 84 + y - leap)], "#552939"
        )
        d.ellipse(
            [point(29 + x, 38 + y - leap), point(60 + x, 69 + y - leap)], "#075461"
        )
        joint(
            point(69 + x, 60 + y - leap),
            point(72 + head_pos[0], 42 + head_pos[1]),
            32,
            "#18364a",
        )
    put(p["tail"], (17, 71), angle=2 * sway)
    put(p["body"], (52, 64))
    # As patas de trás e da frente apoiam juntas. A do meio sustenta o outro meio passo.
    for name, u, v, side in (
        ("back", 27, 79, 1),
        ("front", 85, 78, 1),
        ("middle", 54, 79, -1),
    ):
        dx = round(-side * stride * cos(t))
        dy = round(max(0, side * sin(t)) * stride * 0.8)
        move = (round(x * 0.45) + dx, -leap - dy)
        if move != root or row != 2:
            joint(
                point((76 if name == "front" else u) + x, v + y - leap - 5),
                point(u + move[0], v + move[1] + 5),
                11,
                "#075461",
            )
        knee = (round((move[0] + x) * 0.5), round((move[1] + root[1]) * 0.5))
        if move != knee:
            joint(
                point(u + knee[0], v + knee[1]),
                point(u + move[0], v + move[1] + 7),
                10,
                "#075461",
            )
        put(p[name + "_knee"], (u, v), knee)
        put(p[name], (u, v), move)
    gem = p["gem"].copy()
    if charge:
        gem = Image.blend(gem, Image.new("RGBA", gem.size, "#fffbc2"), charge * 0.85)
        gem.putalpha(p["gem"].getchannel("A"))
    if lift:
        joint(
            point(45 + x, 42 + y - leap),
            point(45 + x, 34 + y - leap - round(lift)),
            9,
            "#40d085",
        )
    tip = put(gem, (45, 38), (x, y - leap - round(lift)), sway * 0.5, gem_size)(45, 1)
    if row < 2 or sway:
        joint(point(46 + x, 44 + y - leap), point(52 + x, 32 + y - leap), 8, "#547e26")
    put(p["leaves"], (41, 43), angle=sway, zoom=(0.78, 0.94, 1, 1.06)[row])
    if element in PALETTES:
        plume(
            d,
            element,
            *point(39 + x, 38 + y - leap),
            scale * (0.76, 0.91, 1, 1)[row],
            sway / 70,
        )
    head = p["head"].copy()
    face(head, row, mood, lid, glance)
    follow = put(head, (72, 43), head_pos, -tilt, head_size)
    for name, u, v, side in (("left", 70, 23, 1), ("right", 84, 22, -1)):
        ax, ay = follow(u, v)
        # A haste acompanha o elmo. O botão oscila depois da mudança de direção.
        pos = ((ax - 64) / scale + 52 - u, (ay - 121) / scale + 98 - v)
        if tilt or row != 2 or sway:
            joint(follow(u, v + 5), (ax, ay - 1), 5, "#075461")
        put(p[name], (u, v), pos, -tilt + side * sway, (0.82, 0.94, 1, 1)[row])
    hands = []
    for name, u, v, tx, ty, side in (
        ("far", 88, 66, 101, 66, 1),
        ("near", 57, 69, 74, 74, -1),
    ):
        shift = reach if side == 1 else reach * 0.5
        angle = swing * side if stride else swing
        if pose in ("attack", "critical"):
            if name == "far":
                angle = -25
            else:
                # Leva o punho de perto até a frente da viseira, com o cotovelo sob o lenço.
                shift = reach * (11 if pose == "critical" else 9)
                if shift < 0:
                    shift *= 0.32
                elbow = point(u + x + shift * 0.52, v + y - leap + 5)
                joint(point(u + x, v + y - leap), elbow, 12, "#075461")
                joint(elbow, point(u + x + shift + 4, v + y - leap), 10, "#088382")
                angle = swing * 0.65
        if name == "near" and pose == "pick":
            angle = -swing * 0.4
        if (shift or angle or y) and abs(shift) < 8:
            joint(
                point(u - 2 + x, v + 1 + y - leap),
                point(u + x + shift + 2, v + y - leap),
                9,
                "#086b6c",
            )
        hand = put(p[name], (u, v), (x + round(shift), y - leap), angle)
        hands.append(hand(tx, ty))
    mouth = follow(86, 53)
    anchors = dict(
        head=follow(74, 39),
        eyes=follow(79, 42),
        mouth=mouth,
        handRight=hands[0],
        handLeft=hands[1],
        torso=point(52 + x, 64 + y - leap),
        mantle=point(33 + x, 57 + y - leap),
        card=point(21 + x, 16 + y - leap),
        contact=hands[0] if pose == "pick" else mouth,
        projectile=tip if pose == "power" else hands[1],
    )
    return canvas, anchors
