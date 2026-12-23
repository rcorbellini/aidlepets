"""Desenho do besouro na grade da cena. As juntas e os reflexos ocupam células inteiras."""

from PIL import Image, ImageDraw

LINE = "#282432"
DEEP, SHADE, TEAL, SKIN, LIGHT = ("#073f45", "#087575", "#119995", "#21c4ac", "#6de5c5")
GOLD, OCHRE, SUN = "#e8aa42", "#9c642f", "#ffe293"


# Luz refletida nas facetas e na costura do élitro, da meia-luz ao clarão.
RAMPS = {
    "folha": ("#256b4b", "#78b344", "#cfea65", "#fff6aa"),
    "mare": ("#174e96", "#198fda", "#5be5fb", "#edfffe"),
    "brasa": ("#983234", "#ec502d", "#ffac38", "#fff3a9"),
    "rocha": ("#59435a", "#967674", "#d7ae8a", "#fdf0ba"),
    "sombra": ("#562175", "#903cc4", "#dc84f4", "#f8c6ff"),
    "raio": ("#9c5723", "#ffba32", "#ffe579", "#ffffe4"),
}


def crystal(draw, row, element, charge):
    # O lapidado recebe a luz da afinidade na lateral. O centro segue turquesa.
    top = (12, 8, 3, 3)[row]
    left = (15, 14, 13, 13)[row]
    right = (24, 25, 26, 26)[row]
    dark, mid, light, shine = RAMPS[element]
    draw.polygon(
        [
            (left - 2, 23),
            (left - 2, top + 6),
            (left + 2, top + 1),
            (right - 4, top),
            (right, top + 4),
            (right, 16),
            (right - 2, 22),
        ],
        fill=OCHRE,
        outline=LINE,
    )
    draw.polygon(
        [
            (left, 20),
            (left, top + 5),
            (left + 2, top + 2),
            (right - 4, top + 1),
            (right - 1, top + 4),
            (right - 1, 18),
            (right - 3, 21),
        ],
        fill=GOLD,
    )
    draw.line([(left, top + 5), (left + 3, top + 2), (right - 4, top + 1)], fill=SUN)
    draw.polygon(
        [
            (left + 1, 21),
            (left + 1, top + 6),
            (left + 4, top + 3),
            (right - 4, top + 3),
            (right - 2, top + 5),
            (right - 2, 18),
            (right - 4, 21),
        ],
        fill=SHADE,
    )
    draw.polygon(
        [
            (left + 1, top + 6),
            (left + 4, top + 3),
            (right - 4, top + 3),
            (right - 2, top + 5),
            (left + 5, top + 8),
        ],
        fill=shine if charge else "#91e9d8",
    )
    if row:
        draw.polygon(
            [
                (left + 5, top + 8),
                (right - 2, top + 5),
                (right - 3, 16),
                (left + 5, 19),
            ],
            fill=light if charge else SKIN,
        )
        draw.polygon(
            [(left + 1, top + 7), (left + 4, top + 9), (left + 4, 19), (left + 1, 20)],
            fill=dark,
        )
        draw.polygon([(right - 3, top + 8), (right - 3, 16), (right - 7, 18)], fill=mid)
        draw.line([(left + 4, top + 8), (right - 3, top + 5)], fill=shine)
    draw.line([(left + 3, top + 5), (left + 5, top + 4)], fill="#f5fff7")
    if charge:
        cx, cy = left + 6, top + 6
        radius = charge + 1
        draw.polygon(
            [
                (cx - radius, cy),
                (cx - 1, cy - 1),
                (cx, cy - radius - 1),
                (cx + 1, cy - 1),
                (cx + radius, cy),
                (cx + 1, cy + 1),
                (cx, cy + radius + 1),
                (cx - 1, cy + 1),
            ],
            fill=shine,
        )
        draw.point((cx, cy), fill="white")


def affinity(draw, row, element, flare):
    # A base nasce à esquerda da gema e se abre em leque; o vão de cima separa as duas silhuetas.
    scale = (0.65, 0.83, 1.0, 1.0)[row]

    def face(coords, color, outline=None):
        points = [
            (
                round(16 + (x - 16) * scale - flare * max(0, 18 - y) / 15),
                round(24 + (y - 24) * scale) - (2 if row == 0 else 0),
            )
            for x, y in coords
        ]
        draw.polygon(points, fill=color, outline=outline)

    dark, mid, light, shine = RAMPS[element]
    if element == "mare":
        face(
            [
                (16, 24),
                (7, 20),
                (1, 20),
                (4, 16),
                (8, 14),
                (4, 14),
                (6, 11),
                (10, 9),
                (8, 7),
                (7, 5),
                (11, 5),
                (15, 8),
                (17, 14),
            ],
            "#278fc2",
            LINE,
        )
        face([(9, 7), (12, 8), (15, 12), (16, 16), (13, 13)], "#80dbe6")
        face([(5, 17), (9, 14), (13, 14), (15, 17), (10, 16)], "#60c4d9")
        face([(4, 18), (10, 15), (14, 16), (16, 20), (11, 18)], dark)
        face([(9, 6), (13, 9), (14, 12), (11, 9)], shine)
        face([(6, 12), (11, 10), (14, 14), (10, 12)], light)
    elif element == "folha":
        face(
            [(16, 24), (9, 21), (4, 15), (3, 9), (7, 10), (12, 13), (16, 20)],
            "#6f9e42",
            LINE,
        )
        face(
            [(15, 22), (10, 17), (11, 11), (14, 8), (16, 7), (17, 12), (16, 20)],
            "#a5c85c",
            LINE,
        )
        face([(5, 11), (11, 16), (14, 21), (9, 17)], dark)
        face([(5, 10), (10, 13), (12, 16), (8, 13)], light)
        face([(15, 9), (15, 14), (12, 18)], shine)
    elif element == "brasa":
        face(
            [
                (1, 20),
                (4, 15),
                (3, 8),
                (6, 6),
                (10, 12),
                (11, 8),
                (13, 6),
                (16, 11),
                (17, 23),
                (12, 25),
            ],
            "#544047",
            LINE,
        )
        face(
            [(5, 9), (9, 14), (9, 17), (13, 19), (15, 23), (10, 21), (7, 17)], "#ff9b39"
        )
        face([(5, 8), (10, 14), (11, 10), (14, 7), (15, 13), (11, 18), (7, 15)], mid)
        face([(6, 9), (9, 14), (12, 14), (14, 10), (13, 16), (11, 18), (8, 15)], light)
        face([(6, 11), (9, 14), (9, 16)], shine)
    elif element == "rocha":
        face(
            [
                (1, 18),
                (2, 15),
                (8, 13),
                (14, 15),
                (16, 19),
                (17, 23),
                (10, 24),
                (5, 22),
            ],
            "#62657b",
            LINE,
        )
        face([(3, 16), (8, 14), (13, 16), (12, 18), (7, 18)], "#aaacc0")
        face([(6, 11), (12, 9), (16, 13), (17, 17), (12, 16), (8, 15)], "#87899a", LINE)
        face([(7, 11), (12, 10), (15, 13), (11, 12)], light)
        face([(3, 18), (7, 19), (10, 19), (14, 18), (10, 22)], dark)
        face([(3, 16), (8, 14), (10, 15), (6, 16)], shine)
    elif element == "raio":
        face(
            [
                (3, 7),
                (6, 5),
                (6, 13),
                (10, 12),
                (8, 16),
                (16, 21),
                (17, 25),
                (4, 18),
                (5, 15),
                (2, 15),
            ],
            "#e5af42",
            LINE,
        )
        face(
            [
                (13, 3),
                (16, 2),
                (14, 10),
                (18, 9),
                (15, 17),
                (13, 21),
                (13, 14),
                (11, 14),
            ],
            "#ffd572",
            LINE,
        )
        face([(4, 8), (5, 7), (5, 14), (7, 14), (5, 16), (3, 14)], shine)
        face([(14, 5), (15, 4), (13, 12), (15, 11), (13, 15)], shine)
    else:
        face(
            [
                (13, 4),
                (9, 9),
                (7, 14),
                (9, 17),
                (14, 19),
                (16, 23),
                (11, 24),
                (5, 22),
                (2, 18),
                (2, 13),
                (6, 8),
            ],
            "#795199",
            LINE,
        )
        face([(12, 7), (8, 12), (7, 16), (5, 15), (6, 12), (9, 9)], "#be8cd4")
        face(
            [(16, 10), (17, 9), (16, 16), (17, 21), (13, 21), (11, 18), (12, 15)],
            "#a777ba",
            LINE,
        )

        face([(4, 13), (6, 17), (12, 20), (8, 21), (4, 18)], dark)
        face([(4, 11), (7, 8), (10, 7), (6, 11), (4, 15)], light)
        face([(14, 13), (15, 11), (15, 16), (13, 18)], light)


def body(
    row,
    element,
    *,
    closed=False,
    stride=0,
    breath=0,
    charge=0,
    flare=0,
    reach=0,
    mood="",
):
    """Pinta as placas de trás para frente. Os pés apoiados não sobem com a respiração."""
    out = Image.new("RGBA", (46, 46))
    light = RAMPS[element][2]
    draw = ImageDraw.Draw(out)

    def plate(points, color, edge=LINE):
        draw.polygon(points, fill=color, outline=edge)

    def leg(x, y, side, far=False):
        dx = stride * side
        lean = -2 if x < 14 else 2
        # Os tripés se alternam. Há sempre um pé no chão.
        tip = y + 7 - max(0, dx)
        if x == 36:
            dx += reach
            tip -= max(0, reach)
        plate(
            [
                (x - 2, y + 1),
                (x - 1, y - 2),
                (x + 1, y - 3),
                (x + 3, y - 1),
                (x + 4, y + 2),
                (x + 3 + dx + lean, tip - 1),
                (x + 1 + dx + lean, tip + 1),
                (x - 1 + dx + lean, tip - 2),
                (x - 2 + dx, y + 3),
            ],
            SHADE if far else TEAL,
        )
        draw.polygon(
            [
                (x + dx + lean - 1, tip - 3),
                (x + dx + lean + 2, tip - 3),
                (x + dx + lean + 2, tip - 1),
                (x + dx + lean + 1, tip),
            ],
            fill=OCHRE if far else GOLD,
        )
        draw.line(
            [(x + dx + lean - 1, tip - 3), (x + dx + lean + 2, tip - 3)], fill=LINE
        )
        draw.line(
            [(x + 1 + dx + lean, tip), (x + 2 + dx + lean, tip - 2)],
            fill=OCHRE if far else SUN,
        )
        if not far:
            draw.line([(x - 1, y + 2), (x + 1, y + 3), (x + 3, y + 2)], fill=DEEP)
            draw.line([(x, y - 1), (x + 1, y - 1)], fill=LIGHT, width=1)

    # As duas patas do lado distante entram primeiro, por trás do ventre.
    leg(11, 34, 1, True)
    leg(36, 34, -1, True)
    if row > 1:
        leg(28, 35, -1, True)
    # O dorso tem apenas um brilho largo em cada material.
    shell = Image.new("RGBA", out.size)
    draw = ImageDraw.Draw(shell)
    crystal(draw, row, element, charge)
    affinity(draw, row, element, flare)
    if row:
        plate(
            [
                (25, 25),
                (26, 18),
                (29, 14),
                (31, 12),
                (34, 12),
                (33, 16),
                (31, 19),
                (30, 24),
            ],
            GOLD,
        )
        draw.polygon([(28, 22), (29, 18), (32, 15), (31, 18)], fill=OCHRE)
    plate(
        [
            (5, 27),
            (8, 24),
            (23, 23),
            (31, 28),
            (33, 32),
            (29, 37),
            (22, 39),
            (11, 38),
            (5, 34),
        ],
        "#a95731",
    )
    draw.polygon(
        [(8, 32), (16, 34), (26, 33), (24, 36), (16, 37), (9, 35)], fill="#cf7542"
    )
    # A face turquesa avança por baixo da carapaça, com espaço contínuo sob os olhos.
    plate(
        [
            (21, 25),
            (34, 24),
            (39, 27),
            (40, 32),
            (38, 35),
            (34, 37),
            (27, 37),
            (22, 35),
            (20, 31),
        ],
        SKIN,
    )
    draw.polygon(
        [(23, 33), (28, 35), (35, 35), (39, 32), (38, 35), (34, 36), (27, 36)],
        fill=TEAL,
    )
    # As antenas acompanham a preparação do golpe.
    for x, offset in ((31, 0), (35, 3)):
        end = (x + 4 + offset, min(24, 18 + offset + flare))
        draw.line([(x, 25), (x + 1, 21 + offset), end], fill=LINE, width=2)
        draw.rectangle(
            (end[0] - 1, end[1] - 1, end[0] + 1, end[1] + 1), fill=light, outline=DEEP
        )
        draw.point((end[0], end[1] - 1), fill=SUN)
    if closed:
        draw.line([(26, 30), (28, 31), (30, 30)], fill=DEEP, width=1)
        draw.line([(35, 30), (37, 30), (38, 29)], fill=DEEP, width=1)
    else:
        plate([(23, 26), (31, 27), (32, 31), (30, 34), (26, 34), (24, 32)], "#f5dca5")
        draw.rectangle((28, 28, 30, 32), fill="#ab7334")
        draw.line([(29, 29), (29, 31)], fill=LINE)
        draw.point((28, 29), fill=SUN)
        plate([(35, 28), (38, 27), (38, 30), (36, 32), (35, 31)], "#f5dca5")
        draw.line([(37, 28), (37, 30)], fill="#754a2d")
        draw.ellipse((27, 28, 31, 33), fill="#733520")
        draw.rectangle((28, 29, 30, 32), fill=LINE)
        draw.line([(28, 32), (29, 33), (30, 32)], fill=GOLD)
        draw.line([(28, 29), (29, 29)], fill="#fffdeb")
        draw.point((37, 29), fill="#fffdeb")
        if mood == "fierce":
            draw.line([(26, 28), (30, 29), (32, 30)], fill=DEEP, width=2)
    if mood == "bite":
        plate([(32, 33), (36, 33), (35, 36), (33, 36)], "#c66156")
    else:
        draw.line([(32, 33), (33, 34), (35, 34), (36, 33)], fill=DEEP)
    # A carapaça cobre metade da cabeça. O ouro faz uma única aba contínua.
    plate(
        [
            (3, 29),
            (5, 24),
            (10, 20),
            (15, 18),
            (21, 18),
            (26, 20),
            (29, 24),
            (32, 25),
            (38, 24),
            (39, 26),
            (34, 29),
            (30, 29),
            (24, 26),
            (18, 30),
            (10, 32),
            (5, 32),
        ],
        GOLD,
    )
    plate(
        [
            (5, 28),
            (7, 24),
            (12, 21),
            (16, 20),
            (21, 20),
            (25, 22),
            (28, 24),
            (23, 24),
            (18, 27),
            (12, 29),
            (7, 29),
        ],
        TEAL,
        None,
    )
    draw.polygon(
        [(7, 26), (10, 23), (16, 21), (20, 21), (16, 23), (12, 25)], fill=LIGHT
    )
    draw.line([(25, 24), (30, 26), (34, 26)], fill=SUN, width=1)
    draw.line([(7, 29), (12, 30), (15, 29)], fill=SUN, width=1)
    draw.polygon(
        [
            (6, 28),
            (10, 27),
            (16, 23),
            (23, 22),
            (26, 24),
            (23, 24),
            (18, 27),
            (11, 29),
            (7, 29),
        ],
        fill=SHADE,
    )
    draw.polygon([(7, 27), (12, 22), (18, 20), (22, 21), (15, 23), (10, 26)], fill=SKIN)
    draw.line([(9, 25), (13, 22), (17, 21)], fill=LIGHT)
    draw.line([(12, 23), (14, 22)], fill="#d4fff0")
    # Lâmina do élitro e friso. O traço liga a afinidade ao casco até no retrato.
    draw.line([(8, 28), (13, 27), (19, 24), (24, 23)], fill=DEEP)
    draw.line([(9, 27), (13, 26), (18, 24), (23, 23)], fill=light)
    draw.line([(5, 31), (11, 31), (17, 29)], fill=OCHRE)
    draw.line([(31, 28), (34, 28), (38, 26)], fill=OCHRE)
    draw.line([(31, 26), (34, 26), (37, 25)], fill=SUN)
    if row == 3:
        # Duas massas de marfim deixam o olho e a articulação das patas livres.
        plate(
            [(2, 30), (6, 33), (10, 33), (15, 31), (12, 35), (8, 37), (4, 36), (2, 34)],
            "#e6cda1",
        )
        plate(
            [(23, 33), (27, 35), (34, 35), (32, 38), (29, 40), (25, 39), (22, 37)],
            "#f1dfb8",
        )
        draw.line([(3, 33), (6, 35), (9, 35), (12, 33)], fill="#fff7d6")
        draw.polygon([(24, 36), (27, 38), (31, 38), (29, 39), (25, 38)], fill="#cf9964")
        draw.line([(26, 35), (29, 36), (32, 36)], fill="#fff7df")
    out.alpha_composite(shell, (0, -breath))
    draw = ImageDraw.Draw(out)
    leg(6, 34, -1)
    leg(19, 35, 1)
    return out
