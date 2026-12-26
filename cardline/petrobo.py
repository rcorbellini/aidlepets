"""O desenho dos Tampinhas, os robôs reservas do Torneio dos Trios (`pettrios`, 25/12/2026): o mesmo chassi de lata, um por build.

O desenho é código, como o do bichinho: formas simples com a luz de cima e da esquerda, rampas de cinco tons com o tom
girando, o contorno escuro embaixo e da cor da peça em cima, e o pixel inteiro na grade nativa de 48×48 (a sola na linha
45, o contorno na 46), a mesma dos personagens novos. `sprite(build)` devolve o formato da página (a paleta e os quadros
por pose, com o índice de `petcuia.INDEX`), que a cena desenha a meia escala (`petFrameScale`).

O chassi é igual nos quatro: a cabeça de lata com o visor, a tampinha de garrafa em cima, o corpo azul com a faixa branca e
o mostrador da corda (o ponteiro sempre no meio), a chave de corda nas costas e as botas brancas. O que muda a silhueta é
a ferramenta, que sai do jeito de lutar: a tampa de panela do Tanque, a luva no braço de mola do Golpe, a Estrela na antena do
Arcano e a sombrinha do Suporte, com a maleta. A lore: docs/bichinho-lore/personagens/tampinhas.md.
"""

from __future__ import annotations

import functools
import math

from .petcuia import INDEX

SIZE = 48
BUILDS = {"tanque": "Tanque", "golpe": "Golpe", "arcano": "Arcano", "suporte": "Suporte"}  # as de petpower.BUILDS

INK = "#231f36"  # o contorno de fora, do lado da sombra
RAMPS = {  # do contorno ao brilho; a sombra puxa para o azul e o roxo, e a luz para o amarelo
    "lata": ("#454a68", "#6f7d9a", "#a3b4c4", "#d3dedc", "#fbf8e8"),
    "azul": ("#1d2a5e", "#2a4796", "#3b70c8", "#66a6ea", "#b4dff8"),    # o agasalho do Professor
    "verm": ("#5c1a34", "#96283c", "#cf4540", "#ee7a5c", "#ffc09a"),    # o boné dele: a tampinha e as luvas
    "ouro": ("#683a22", "#a4642a", "#db983a", "#f6ca62", "#fff1b4"),    # a chave, a Estrela, o aro e a tampa de panela
    "borr": (INK, "#343852", "#454a68", "#6f7d9a", "#a3b4c4"),          # a borracha das juntas, com os tons da lata
    "creme": ("#6f7d9a", "#a3b4c4", "#dcd6c8", "#f4eddc", "#fbf8e8"),   # as botas, a faixa, a maleta
    "menta": ("#1c4a4c", "#2c7a70", "#4db898", "#8ae4bc", "#d8fbe4"),   # a cura
}
GLASS = ("#1b2340", "#2a3a62")  # o visor e o reflexo
GLOW = (RAMPS["lata"][4], RAMPS["ouro"][4], RAMPS["ouro"][4], RAMPS["ouro"][3])  # a luz dos olhos, de cima para baixo


def _unit(*v):
    k = math.sqrt(sum(a * a for a in v)) or 1
    return tuple(a / k for a in v)


LIGHT = _unit(-.50, -.66, .60)
SIDE = _unit(-.55, 0, .80)
BANDS = (.10, .42, .78, .955)


def _tone(light: float, bands=BANDS) -> int:
    return sum(light > b for b in bands)


def _ball(cx, cy, rx, ry, p=2.0, bands=BANDS) -> dict:
    """Uma bola (com `p` maior, uma caixa de cantos redondos): o tom sai da inclinação de cada ponto."""
    out = {}
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            u, v = (x + .5 - cx) / rx, (y + .5 - cy) / ry
            r = abs(u) ** p + abs(v) ** p
            if r <= 1:
                n = _unit(math.copysign(abs(u) ** (p - 1), u), math.copysign(abs(v) ** (p - 1), v), (1 - r) ** ((p - 1) / p))
                out[x, y] = _tone(sum(a * b for a, b in zip(n, LIGHT)), bands)
    return out


def _tube(pts, r=1.4) -> dict:
    out = {}
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) * 3))
        for i in range(n + 1):
            for k, v in _ball(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, r, r).items():
                out[k] = max(out.get(k, -1), v)
    return out


def _poly(pts, tone) -> dict:
    out = {}
    for y in range(-2, SIZE + 2):
        for x in range(-2, SIZE + 2):
            px, py, inside = x + .5, y + .5, False
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 > py) != (y1 > py) and px < (x1 - x0) * (py - y0) / (y1 - y0) + x0:
                    inside = not inside
            if inside:
                out[x, y] = tone
    return out


class _Sheet:
    """O quadro: cada peça pinta o próprio contorno e entra na frente das de antes."""

    def __init__(self):
        self.px = {}  # (x, y) -> (cor, é contorno)

    def put(self, shape: dict, ramp: str, line=True):
        R = RAMPS[ramp]
        if line:
            for x, y in shape:
                for k in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if k not in shape:
                        self.px[k] = (R[0] if line is True else line, True)
        for k, v in shape.items():
            self.px[k] = (R[v] if isinstance(v, int) else v, False)

    def stamp(self, rows, x, y, ramp, line=True):
        self.put({(x + i, y + j): int(ch) for j, row in enumerate(rows) for i, ch in enumerate(row) if ch != "."}, ramp, line)

    def dot(self, color, *pts):
        for p in pts:
            self.px[p] = (color, False)

    def hole(self, *pts):
        for p in pts:
            self.px.pop(p, None)

    def colors(self) -> dict:
        """O contorno de fora sai da cor da peça em cima e à esquerda, e escuro embaixo e à direita."""
        out = {}
        for x, y in {(x + 1, y) for x, y in self.px} - set(self.px):  # o furo de um pixel entre duas peças some no contorno
            if all(k in self.px for k in ((x + 1, y), (x, y + 1), (x, y - 1))):
                self.px[x, y] = (INK, False)
        for (x, y), (c, line) in self.px.items():
            if line:
                free = [(a, b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + a, y + b) not in self.px]
                if (1, 0) in free or (0, 1) in free and (-1, 0) not in free:
                    c = INK
            out[x, y] = c
        return out


# --- o chassi ---------------------------------------------------------------------------------------

KEY = ([".333..", "34432.", "34.32.", "33.32.", ".3322.", "..22..", ".3322.", "33.21.", "33.21.", "33221.", ".221.."],
       ["......", "..33..", ".3432.", ".3322.", ".3322.", "..22..", ".3322.", ".3221.", ".3221.", "..21..", "......"])  # girando, de lado
BOOT = ["..3333...", ".344332..", ".3443322.", "334433322", "333333221", "111111110"]
CAP = ["....4443333....", "..44433333322..", ".4433333333222.", "..22222222211..", ".44133133132211", "441.331.331.221", "44..33..33..22."]
DIAL = [".44333.", "4.....2", "3.....2", "3.....1", "2.....1", ".22111."]


def _key(q, x, y, turn=0):  # a chave de corda, nas costas; (x, y) é o canto de cima da asa
    q.put(_tube([(x + 5, y + 5.5), (x + 11, y + 5.5)], 1.0), "ouro")
    q.stamp(KEY[turn], x, y, "ouro")
    if not turn:
        q.hole((x + 2, y + 2), (x + 2, y + 3), (x + 2, y + 7), (x + 2, y + 8))


def _leg(q, x, y=40, top=36):  # (x, y) é o canto da bota; a perna de borracha sai do meio dela
    q.put(_tube([(x + 4, top), (x + 4, y + 1)]), "borr")
    q.stamp(BOOT, x, y, "creme")


def _body(q, dx=0, dy=0):  # a lata do corpo: o agasalho azul, a faixa branca e o mostrador da corda no lugar da fivela
    cx, r = 23 + dx, 6.6
    shape = {}
    for x in range(SIZE):
        u = (x + .5 - cx) / r
        if abs(u) <= 1:
            w = math.sqrt(1 - u * u)
            for y in range(28, SIZE):
                if 30 + dy + 1.2 * w <= y + .5 <= 37.6 + dy + 1.2 * w:
                    shape[x, y] = _tone(u * SIDE[0] + w * SIDE[2], (.05, .42, .82, .975))
    q.put(shape, "azul")
    for x in {x for x, _ in shape}:
        y = max(b for a, b in shape if a == x) - 1
        u = (x + .5 - cx) / r
        q.dot(RAMPS["creme"][3 if u < 0 else 2 if u < .6 else 1], (x, y))
    x, y = 21 + dx, 31 + dy
    q.stamp(DIAL, x, y, "ouro", RAMPS["azul"][0])
    for i in range(1, 6):
        for j in range(1, 5):
            q.dot(RAMPS["creme"][4 if i + j < 5 else 3 if i + j < 7 else 2], (x + i, y + j))
    q.dot(RAMPS["verm"][2], (x + 3, y + 1), (x + 3, y + 2))
    q.dot(RAMPS["lata"][0], (x + 3, y + 3))


def _head(q, dx=0, dy=0, eyes="normal", mouth="sorri", cap=0):  # a lata da cabeça, o visor e a tampinha (que pula com `cap`)
    cx, r, top, bot, ry = 23.5 + dx, 9.6, 18.2 + dy, 29.0 + dy, 2.5
    L = RAMPS["lata"]
    level = (2, 3, 4, 4, 3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1)
    can, lid = {}, {}
    for i, x in enumerate(x for x in range(SIZE) if abs(x + .5 - cx) <= r):
        u = (x + .5 - cx) / r
        w = math.sqrt(max(0, 1 - u * u))
        lv = level[min(i, len(level) - 1)]
        ys = [y for y in range(SIZE) if top + ry * w - .6 <= y + .5 <= bot + 1.4 * w]
        for j, y in enumerate(ys):  # o aro de cima, claro, e o de baixo, na sombra
            can[x, y] = min(4, lv + 1) if j == 0 else max(1, lv - 1) if j >= len(ys) - 2 else lv
        lid.update({(x, y): 3 if u < .3 else 2 for y in range(SIZE) if abs(y + .5 - top) <= ry * w})
    q.put({**can, **lid}, "lata")
    q.dot(L[1], *[(x, y) for x, y in lid if ((x + .5 - cx) / (r - 1.7)) ** 2 + ((y + .5 - top) / (ry - .9)) ** 2 <= 1])
    _face(q, 20 + dx, 20 + dy, eyes, mouth)
    q.stamp(CAP, 15 + dx, 12 + dy + cap, "verm")


EYES = {  # os olhos acesos: o de cá tem três colunas e o de lá, duas
    "normal": (["###", "###", "###", "###"], ["##", "##", "##", "##"]),
    "firme": (["...", "###", "###", "###"], ["..", "##", "##", "##"]),        # a pálpebra reta: aguenta
    "bravo": (["#..", "###", "###", "###"], [".#", "##", "##", "##"]),        # inclinado para o meio
    "calmo": (["...", ".#.", "#.#", "..."], ["...", ".#.", "#.#", "..."]),    # fechado, de contente
    "fecha": (["...", "...", "###", "..."], ["..", "..", "##", ".."]),
    "aperta": (["#..", ".#.", ".#.", "#.."], [".#", "#.", "#.", ".#"]),       # > <
    "triste": (["...", "..#", "###", "##."], ["..", "#.", "##", ".#"]),
}
MOUTHS = {"sorri": ("#..#", ".##."), "reta": ("....", "####"), "aberta": ("####", ".##."), "triste": (".##.", "#..#")}


def _face(q, x, y, eyes, mouth, w=12, h=9):
    q.put({(i, j): GLASS[0] for i in range(x, x + w) for j in range(y, y + h) if not (i in (x, x + w - 1) and j in (y, y + h - 1))},
          "lata")
    q.dot(GLASS[1], (x + 1, y), (x + 2, y), (x + 3, y), (x, y + 1), (x, y + 2), (x + 1, y + 1))  # o reflexo, no canto da luz
    for rows, x0 in zip(EYES[eyes], (x + 2, x + 8)):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == "#":
                    q.dot(GLOW[j], (x0 + i, y + 1 + j))
    for j, row in enumerate(MOUTHS[mouth]):
        for i, ch in enumerate(row):
            if ch == "#":
                q.dot(GLOW[3], (x + 4 + i, y + 6 + j))


def _arm(q, *pts):
    q.put(_tube(list(pts)), "borr")


def _hand(q, x, y, r=3.0):
    q.put(_ball(x, y, r, r), "lata")


# --- a ferramenta de cada build ---------------------------------------------------------------------

def _lid(q, cx, cy, rx=8.5, ry=9.4):  # a tampa de panela: a beira, o degrau e o pegador
    shape = _ball(cx, cy, rx, ry, bands=(.02, .36, .74, .95))
    for x, y in list(shape):
        u, v = (x + .5 - cx) / rx, (y + .5 - cy) / ry
        d, lit = math.hypot(u, v), -u * .6 - v * .8
        if d > .87:
            shape[x, y] = 4 if lit > .55 else 3 if lit > 0 else 2 if lit > -.55 else 1
        elif d > .75:
            shape[x, y] = 1 if lit > -.2 else 0
    q.put(shape, "ouro")
    q.put(_ball(cx, cy, 2.7, 2.9), "borr")


def _glove(q, x, y, r=4.7, up=False):  # a luva de boxe: o punho fechado e o polegar por fora, em cima (ou do lado, armada no alto)
    if up:
        q.put(_ball(x + .5, y, r * .95, r * 1.08, 2.4), "verm")
        px = math.floor(x - r * .72) + .5
        q.put(_tube([(px, math.floor(y) + 2.5), (px, math.floor(y) - .5)], 1.5), "verm")
    else:
        q.put(_ball(x, y, r, r * .92, 2.4), "verm")
        q.put(_tube([(x - r * .5, y - r * .62), (x + .4, y - r * .78)], r * .34), "verm")


def _cuff(q, x, y, side=False):  # o punho da luva; (x, y) é o canto de cima. De lado, no soco para a frente
    q.stamp(["43", "43", "33", "33", "32", "32", "21"] if side else ["4433322", "3332221"], x, y, "creme")


def _spring(q, x0, y0, x1, y1, pitch=4.7, amp=3.8, wire=.9):  # o braço de mola: as voltas da frente claras, as de trás escuras
    dx, dy = x1 - x0, y1 - y0
    k = math.hypot(dx, dy)
    nx, ny = -dy / k, dx / k
    n = int(k * 24)
    for front in (False, True):
        shape = {}
        for i in range(n + 1):
            t = i / n
            a = 2 * math.pi * t * k / pitch
            if (math.cos(a) > -.05) != front:
                continue
            x, y = x0 + dx * t + nx * math.sin(a) * amp, y0 + dy * t + ny * math.sin(a) * amp
            for py in range(int(y) - 2, int(y) + 3):
                for px in range(int(x) - 2, int(x) + 3):
                    if math.hypot(px + .5 - x, py + .5 - y) <= wire:
                        lit = (x - px - .5) * .55 + (y - py - .5) * .75
                        shape[px, py] = max(shape.get((px, py), 0), (4 if lit > .1 else 3 if lit > -.45 else 2) if front else 1)
        q.put(shape, "lata")


def _star(q, cx, cy, R=6.5, r=2.2):  # a Estrela de quatro pontas: cada ponta com a metade clara e a escura
    shape = {}
    for a in range(4):
        t = (a - 1) * math.pi / 2
        for side, tone in ((-1, 4), (1, 2)):
            b = t + side * math.pi / 4
            shape.update(_poly([(cx, cy), (cx + R * math.cos(t), cy + R * math.sin(t)),
                                (cx + r * 1.41 * math.cos(b), cy + r * 1.41 * math.sin(b))], tone))
    q.put(shape, "ouro")


def _parasol(q, cx, base, rx=17.6, ry=9.6):  # a sombrinha aberta: cinco gomos, a barra em ondas e a ponteira
    shape = {}
    for x in range(SIZE):
        u = (x + .5 - cx) / rx
        if abs(u) > 1:
            continue
        g = (math.asin(u) / math.pi + .5) * 5
        for y in range(SIZE):
            v = (y + .5 - base) / ry
            if u * u + v * v <= 1 and y + .5 < base - 1.8 * math.sin(math.pi * (g % 1)) + .4:
                tone = min(4, (3 if u < -.1 else 2 if u < .6 else 1) + (v < -.72 and u < .2))
                shape[x, y] = RAMPS["creme" if int(g) % 2 else "menta"][tone]
    q.put(shape, "menta")
    top = min(y for _, y in shape)
    q.put({(int(cx), top - 1): 2, (int(cx), top - 2): 4}, "ouro")


def _kit(q, x, y):  # a maleta de socorro: a alça, a tampa e a cruz
    q.stamp([".222222.", ".2....2."], x, y, "borr", INK)
    q.stamp(["4433333332", "4333333322", "3333333322", "3333333321", "3333333221", "2222222111"], x - 1, y + 2, "creme")
    q.dot(RAMPS["menta"][1], *[(x + i, y + 3 + j) for i, j in ((3, 0), (4, 0), (2, 1), (3, 1), (4, 1), (5, 1), (2, 2), (3, 2), (4, 2), (5, 2), (3, 3), (4, 3))])


def _cross(q, x, y):  # a cruz da cura, que sai da mão do Suporte
    q.stamp(["..44..", "..43..", "444332", "433322", "..32..", "..22.."], x, y, "menta")


# --- as poses ---------------------------------------------------------------------------------------

# Por quadro: `lean` inclina (a cabeça anda isso, e o corpo a metade), `body` e `head` descem (o joelho dobra), `feet`
# sobe cada bota, `hop` tira tudo do chão, `turn` gira a chave, `cap` faz a tampinha pular, e o rosto de cada momento.
# Sem o rosto, vale o de cada build (`FACES`).
RIG = {
    "idle": [{}, {"head": 1, "turn": 1}],
    "blink": [{"eyes": "fecha"}],
    "walk": [{"feet": (-2, 0)}, {"feet": (0, -2), "head": 1, "turn": 1}],
    "attack": [{"lean": 2, "eyes": "bravo", "mouth": "aberta"}],
    "guard": [{"body": 1, "head": 2, "eyes": "firme", "mouth": "reta"}],
    "hurt": [{"lean": -2, "eyes": "aperta", "mouth": "triste", "cap": -2}],
    "happy": [{"eyes": "calmo", "mouth": "aberta"}, {"hop": -3, "eyes": "calmo", "mouth": "aberta", "cap": -1, "turn": 1}],
    "sad": [{"body": 1, "head": 3, "eyes": "triste", "mouth": "triste"}],
}
POSES = tuple(RIG)
FACES = {"tanque": ("firme", "reta"), "golpe": ("bravo", "sorri"), "arcano": ("calmo", "sorri"), "suporte": ("normal", "sorri")}


def _draw(build: str, pose: str, i: int) -> _Sheet:
    q, rig = _Sheet(), RIG[pose][i]
    lean, hop, turn = rig.get("lean", 0), rig.get("hop", 0), rig.get("turn", 0)
    bx, by, hx, hy = lean // 2, rig.get("body", 0) + hop, lean, rig.get("head", 0) + hop
    near, far = (y + hop for y in rig.get("feet", (0, 0)))
    eyes, mouth = (rig.get(k, own) for k, own in zip(("eyes", "mouth"), FACES[build]))
    P = lambda *pts: [(x + bx, y + by) for x, y in pts]  # o que anda com o corpo

    def arm(*pts):
        _arm(q, *P(*pts))

    def hand(x, y, r=3.0):
        _hand(q, x + bx, y + by, r)

    if build == "tanque":
        at = {"attack": (37.4, 31), "guard": (33, 34.6), "hurt": (37.4, 36), "happy": (37.4, 32 + hop)}.get(pose, (37.4, 36))
        _key(q, max(2, 2 + bx), 28 + by, turn)
        _leg(q, 23, 40 + far); _leg(q, 10, 40 + near)
        arm((25, 34), (31, 35))
        _body(q, bx - 3, by)
        if pose == "happy":
            arm((14, 33), (8, 31), (6.5, 27)); hand(6, 24, 3.2)
        elif pose == "hurt":
            arm((14, 33), (9, 32)); hand(8, 30, 3.2)
        else:
            arm((15, 33), (12.5, 34)); hand(11.6, 36, 3.2)
        _head(q, hx - 3, hy, eyes, mouth, rig.get("cap", 0))
        _lid(q, *at)
    elif build == "golpe":
        _key(q, max(2, 2 + bx), 27 + by, turn)
        _leg(q, 22, 40 + far); _leg(q, 8, 40 + near)
        up = pose not in ("attack", "guard", "sad")
        if up:  # a luva no alto, armada
            arm((25, 34), (38, 34.5)); _spring(q, *P((39.5, 34))[0], *P((39.5, 22))[0]); _cuff(q, 36 + bx, 20 + by); _glove(q, 40 + bx, 14.8 + by, up=True)
        elif pose == "sad":  # a corda acabou: a mola cai, e a luva descansa no chão
            arm((25, 34), (30, 35)); _spring(q, 31, 36, 37, 39, 4.2, 3.2); _glove(q, 40.6, 40.4)
        _body(q, bx - 3, by)
        if pose == "happy":
            arm((14, 33), (8, 31), (6.5, 27)); _glove(q, 7.6 + bx, 22 + by, 3.9, up=True)
        elif pose == "guard":
            _glove(q, 13, 32, 3.9)
        else:
            _glove(q, 12.4 + bx, 34.6 + by, 3.9)
        _head(q, hx - 3, hy, eyes, mouth, rig.get("cap", 0))
        if pose == "attack":  # o soco: a mola estica para a frente
            _spring(q, 28, 33, 36, 32); _cuff(q, 35, 28, True); _glove(q, 41.2, 31.6)
        elif pose == "guard":
            arm((26, 34), (33, 34)); _spring(q, 34.5, 35, 34.5, 30, 4.0); _cuff(q, 31, 28); _glove(q, 35, 22.8, up=True)
    elif build == "arcano":
        down, near_hand, far_hand = pose == "sad", (8, 24), (40, 24)
        if pose == "attack":
            far_hand = (41, 29)
        elif pose == "hurt":
            near_hand, far_hand = (8, 29), (40, 29)
        _key(q, 4 + bx, 30 + by, turn)
        if down:
            arm((29, 33), (33, 35)); hand(34, 37)
        elif pose != "guard":
            arm((29, 33.5), (36, 32), (far_hand[0] - 1, far_hand[1] + 4)); hand(*far_hand)
        _leg(q, 24, 40 + far); _leg(q, 15, 40 + near)
        _body(q, bx, by)
        _head(q, hx, hy, eyes, mouth, rig.get("cap", 0))
        if down:
            arm((16.5, 33), (13, 35)); hand(12, 37)
        elif pose == "guard":  # as mãos juntas na frente, com a Estrela baixa
            arm((29, 34), (31, 36)); hand(29, 36); arm((16.5, 34), (15, 36)); hand(18, 36)
        else:
            arm((16.5, 33.5), (10.5, 32), (near_hand[0], near_hand[1] + 4)); hand(*near_hand)
        _star(q, 23.5 + hx, 8.5 + max(0, hy))
        if pose == "attack":  # a Estrela solta faíscas
            for x, y in ((15, 4), (36, 4), (13, 12), (38, 12)):
                q.put({(x, y): 4}, "ouro")
    else:
        _key(q, 4 + bx, 26 + by, turn)
        if pose in ("attack", "happy"):  # a mão no alto, com a cura
            arm((29, 33.5), (36, 33), (38, 31)); hand(39, 28)
        else:
            arm((29, 33), (34, 34.5)); hand(37, 35)
        _leg(q, 24, 40 + far); _leg(q, 15, 40 + near)
        _body(q, bx, by)
        _kit(q, 5, 38 + hop); arm((16.5, 33), (11, 35)); _hand(q, 9.5, 36.5 + hop, 2.7)
        _head(q, hx, hy, eyes, mouth)
        _parasol(q, 23.5 + hx, 13.8 + max(0, hy) + (2 if pose == "guard" else 0))
        if pose == "attack":
            _cross(q, 38, 17)
    return q


@functools.lru_cache(maxsize=256)
def pixels(build: str, pose: str = "idle", i: int = 0) -> tuple:
    """O quadro em linhas de cores (None é vazio)."""
    c = _draw(build, pose, i).colors()
    return tuple(tuple(c.get((x, y)) for x in range(SIZE)) for y in range(SIZE))


def cut(build: str, pose: str = "idle", i: int = 0) -> list:
    """O que ficou para fora do quadro ou encostou na beira (a conferência cobra vazio)."""
    return sorted((x, y) for x, y in _draw(build, pose, i).px if not (0 < x < SIZE - 1 and 0 < y < SIZE - 1))


def image(build: str, scale: int = 1, pose: str = "idle", i: int = 0, black: bool = False):
    from PIL import Image
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    for y, row in enumerate(pixels(build, pose, i)):
        for x, c in enumerate(row):
            if c:
                im.putpixel((x, y), (0, 0, 0, 255) if black else (*bytes.fromhex(c[1:]), 255))
    return im.resize((SIZE * scale, SIZE * scale), Image.NEAREST)


def sprite(build: str, poses=POSES) -> dict:
    """O formato da página, o mesmo de `petcuia.sprite`: a paleta e os quadros por pose, com um índice por pixel."""
    palette, index = [], {None: "."}
    frames = {}
    for pose in poses:
        frames[pose] = []
        for i in range(len(RIG[pose])):
            rows = pixels(build, pose, i)
            for c in (c for row in rows for c in row):
                if c not in index:
                    index[c] = INDEX[len(palette)]
                    palette.append(c)
            frames[pose].append(["".join(index[c] for c in row) for row in rows])
    return {"body": "robo", "build": build, "palette": palette, "frames": frames, "shiny": False, "rarity": "comum",
            "trail": None, "aura": None}
