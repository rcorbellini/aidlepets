"""Corta e monta os ícones dos eventos: um ladrilho por evento e um por chefão, em 48, 38 e 24 pixels, e as marcas do canto.

    docs/cenas/eventos/receita.json   a ordem, a cor do fundo e de onde sai cada ícone
    docs/cenas/eventos/icones.png     a folha que este script grava

Dois jeitos de nascer, os dois na receita:

- `pintura`: uma pintura da fábrica de arte (o tipo "Ícone de talento", 512 × 512). O script acha o desenho em cima do fundo liso, o
  recorta e o põe no ladrilho, como os ícones dos talentos. As pinturas não ficam no git: `pedidos.json` diz o pedido e a semente, e o
  ZIP da entrega tem cada uma. Baixe, guarde como <chave>.png numa pasta e passe a pasta em --pinturas.
- `de` e `canto`: um quadrado da pintura que o jogo já tem (a cara do chefão), com o canto e o lado em pixels.

    uv run --extra arte python scripts/icones_eventos.py --pinturas PASTA     # a folha inteira
    uv run --extra arte python scripts/icones_eventos.py                      # só o que sai das pinturas do jogo; o resto fica como está
    uv run --extra arte python scripts/icones_eventos.py --pinturas PASTA --ver prova.png

Depois, `uv run python scripts/pacotes_pintados.py eventos` leva a folha para a página.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

CENAS = Path(__file__).resolve().parents[1] / "docs/cenas"
FOLDER = CENAS / "eventos"
CROSS, EIGHT = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]), np.ones((3, 3))
GAP = 2  # o vão entre os ladrilhos e as marcas (`topo`, no pacote)


def shrink(rgb, n, lam=.9, k=7):
    """A redução que guarda o detalhe: em cada célula pesa mais quem foge da vizinhança (a pupila, a linha fina), e a cor que fica é uma
    da pintura, sem mistura. É a mesma dos ícones dos talentos."""
    x = rgb.astype(float)
    h, w = x.shape[:2]
    u = (np.arange(k) + .5) / k
    ys = np.clip(((np.arange(n)[:, None] + u) * h / n).astype(int), 0, h - 1)
    xs = np.clip(((np.arange(n)[:, None] + u) * w / n).astype(int), 0, w - 1)
    s = x[ys[:, :, None, None], xs[None, None, :, :]].transpose(0, 2, 1, 3, 4).reshape(n, n, k * k, 3)
    near = np.stack([ndi.convolve(s.mean(2)[..., i], np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]]) / 16, mode="nearest") for i in range(3)], -1)
    weight = (np.sqrt(((s - near[:, :, None]) ** 2).sum(-1)) / 441) ** lam + 1e-4
    goal = (s * weight[..., None]).sum(2) / weight.sum(2)[..., None]
    best = ((s - goal[:, :, None]) ** 2).sum(-1).argmin(2)
    return np.take_along_axis(s, best[..., None, None], 2)[:, :, 0].astype("uint8")


def subject(path, spec):
    """O desenho de uma pintura de fundo liso: o fundo é o que se alcança da beira por cores do tom dele, e o contorno escuro segura."""
    a = np.asarray(Image.open(path).convert("RGB")).astype(float)
    h, w = a.shape[:2]
    edge = round(w * spec.get("beira", .04))
    ring = np.ones((h, w), bool)
    ring[edge:-edge, edge:-edge] = False
    base = np.median(a[ring], 0)
    light = a.mean(2) / max(1, base.mean())
    tone = np.abs(a - base[None, None] * light[..., None]).max(2)
    flat = (tone < spec.get("tom", 26)) & (light > spec.get("escuro", .45)) & (light < spec.get("claro", 1.9))
    lab, _ = ndi.label(ndi.binary_opening(flat, iterations=2))
    reach = np.unique(lab[ring])
    mask = ndi.binary_opening(~np.isin(lab, reach[reach > 0]), EIGHT, iterations=2)
    for x0, y0, x1, y1 in spec.get("tira", []):  # o que sobrou e não é o desenho, em frações da pintura
        mask[round(y0 * h):round(y1 * h), round(x0 * w):round(x1 * w)] = False
    lab, n = ndi.label(mask, EIGHT)
    size = np.bincount(lab.ravel(), minlength=n + 1)
    size[0] = 0
    mask = ndi.binary_fill_holes(np.isin(lab, np.nonzero(size >= max(60, size.max() * spec.get("solto", .01)))[0]))
    return a.astype("uint8"), mask


def window(a, mask, x, y, side, n):
    """Um quadrado da pintura reduzido a n pixels: a cor e o que é desenho. Por fora do desenho vale a cor da beira, sem o fundo."""
    h, w = mask.shape
    rgb, on = np.zeros((side, side, 3), "uint8"), np.zeros((side, side), bool)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(w, x + side), min(h, y + side)
    rgb[y0 - y:y1 - y, x0 - x:x1 - x], on[y0 - y:y1 - y, x0 - x:x1 - x] = a[y0:y1, x0:x1], mask[y0:y1, x0:x1]
    if side == n:
        return rgb, on
    at = ndi.distance_transform_edt(~on, return_indices=True)[1]
    cover = np.asarray(Image.fromarray(on.astype("uint8") * 255).resize((n, n), Image.BOX)) / 255
    return shrink(rgb[at[0], at[1]], n), cover > .42


def piece(key, spec, paintings, n, full):
    """O desenho de um ícone em n pixels, ou None quando a pintura dele não veio."""
    if "de" in spec:
        art = np.array(Image.open(CENAS / spec["de"]).convert("RGBA"))
        return window(art[..., :3], art[..., 3] > 127, *spec["canto"], n)
    path = paintings and paintings / f"{key}.png"
    if not path or not path.exists():
        return None
    a, mask = subject(path, spec)
    ys, xs = np.nonzero(mask)
    side = round(max(np.ptp(xs), np.ptp(ys)) / spec.get("cheio", full))
    return window(a, mask, round((xs.min() + xs.max() - side) / 2), round((ys.min() + ys.max() - side) / 2), side, n)


def ground(color, n):
    """O fundo do ladrilho: a cor em cinco tons, clara no meio e em cima à esquerda, com a passagem em xadrez, e a beira escura."""
    y, x = np.mgrid[0:n, 0:n]
    u, v = (x + .5) / n - .42, (y + .5) / n - .4
    step = np.clip(np.round((1.18 - (u * u + v * v) * 1.75 + ((x + y) % 2 - .5) * .045 - .45) / .75 * 4), 0, 4).astype(int)
    c = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)], float)
    tones = np.stack([c * .5 + [6, 4, 16], c * .66 + [4, 3, 10], c * .84, c, c * 1.13 + [10, 9, 4]])
    return np.clip(tones[step], 0, 255)


def tile(rgb, on, color):
    """O desenho no ladrilho: a sombra para baixo e para a direita, e a linha de fora fechada em um pixel."""
    n = len(on)
    d = max(1, n // 24)
    back, shade = ground(color, n), np.zeros((n, n), bool)
    shade[d:, d:] = on[:-d, :-d]
    back[shade] *= .62
    out = np.where(on[..., None], rgb, back.astype("uint8"))
    line = ~on & ndi.binary_dilation(on, CROSS) & (out.astype(int).sum(2) >= 150)
    out[line] = (out[line] * .42).astype("uint8")
    return np.dstack([out, np.full((n, n), 255, "uint8")]).astype("uint8")


def stamp(rgb, on):
    """A marca do canto: o desenho solto, com um contorno escuro e um fio claro por fora, para ler em cima de qualquer cara. A beira de um
    pixel fica vazia, e a folha deixa um vão acima: numa tela de medida quebrada, a página pegava um fio do vizinho."""
    on, rgb = np.pad(on, 3), np.pad(rgb, ((3, 3), (3, 3), (0, 0)))
    dark = ndi.binary_dilation(on, CROSS)
    light = ndi.binary_dilation(dark, CROSS)
    out = np.zeros((*on.shape, 4), "uint8")
    out[light], out[dark] = (255, 250, 236, 255), (26, 18, 34, 255)
    out[on] = np.dstack([rgb, np.full(on.shape, 255, "uint8")])[on]
    return out


def build(paintings=None):
    plan, path = json.loads((FOLDER / "receita.json").read_text()), FOLDER / "icones.png"
    icons, columns, sides, marks = plan["icones"], plan["colunas"], plan["lados"], plan["marcas"]
    rows = -(-len(icons) // columns)
    size = columns * max(sides), rows * sum(sides) + GAP + marks["lado"]
    old = Image.open(path).convert("RGBA") if path.exists() else None
    sheet = old.copy() if old and old.size == size else Image.new("RGBA", size)
    missing, top = [], 0
    for n in sides:
        for i, (key, spec) in enumerate(icons.items()):
            if got := piece(key, spec, paintings, n, .9):
                sheet.paste(Image.fromarray(tile(*got, spec["cor"])), (i % columns * n, top + i // columns * n))
            else:
                missing.append(key)
        top += rows * n
    for i, (key, spec) in enumerate(marks["desenhos"].items()):
        if got := piece(key, spec, paintings, marks["lado"] - 6, 1):
            sheet.paste(Image.fromarray(stamp(*got)), (i * marks["lado"], top + GAP))
        else:
            missing.append(key)
    if missing and (old is None or old.size != size):
        raise SystemExit(f"Faltam pinturas: {', '.join(dict.fromkeys(missing))}. Passe a pasta delas em --pinturas.")
    sheet.save(path, optimize=True)
    return sheet, list(dict.fromkeys(missing))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pinturas", type=Path, metavar="PASTA", help="as pinturas da fábrica, uma por ícone: <chave>.png")
    p.add_argument("--ver", type=Path, metavar="SAIDA", help="grava também a folha em quatro vezes, para olhar")
    args = p.parse_args()
    sheet, kept = build(args.pinturas)
    print(f"{FOLDER / 'icones.png'}: {sheet.width} × {sheet.height}" + (f"; ficaram como estavam: {', '.join(kept)}" if kept else ""))
    if args.ver:
        big = Image.new("RGBA", sheet.size, "#f1e4c4")
        big.alpha_composite(sheet)
        big.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).convert("RGB").save(args.ver)
