"""Gera a marca do aidlepets: o símbolo, o nome e os ícones do app, tudo a partir dos desenhos em pixel deste arquivo.

O símbolo é um bichinho com um olho aberto e o outro fechado: ele joga enquanto você descansa. Os olhos também são o cursor
de um terminal (▮ e ▬), porque quem joga pode ser o seu agente de IA. A regra da marca está em docs/design.md, "A marca".

- `web/brand/simbolo.svg`: o símbolo sozinho, sem fundo (o topo da página e a entrada).
- `web/brand/nome-escuro.svg` e `nome-claro.svg`: o nome, para fundo escuro e para fundo claro.
- `favicon*`, `icon-*` (os "maskable", que o Android recorta) e `badge-96.png` (a silhueta branca das notificações).

    uv run python scripts/make_brand.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image

WEB = Path(__file__).resolve().parent.parent / "cardline" / "web"

NIGHT, INK = "#0c1f27", "#14272c"  # o petróleo da noite do Bosque e a tinta do texto claro
AMBER, CREAM = "#ffb23e", "#eef4e6"
# a luz vem de cima e da esquerda, e a sombra puxa para o vermelho (docs/bichinho-arte.md)
INKS = {"o": "#7a2f24", "d": "#d9772b", "b": AMBER, "l": "#ffd98a", "e": NIGHT, "c": "#ff7a59"}

SYMBOL = """
.ooo........ooo.
obbbo......obbdo
oblcbo....obcbdo
obcccboooobcccdo
obccbbbbbbbbccdo
.oblbbbbbbbbbdo.
oblllbbbbbbbbbdo
obllbbbbbbbbbbdo
oblbeebbbbbbbbdo
obbbeebbbbbbbbdo
obbbeebbbeeeebdo
obccbbbeebbbccdo
odbbbbbbbbbbbddo
.odddbbbbbbdddo.
..obbdooooobbdo.
...ooo.....ooo..
""".split()

GLYPHS = {  # o nome: minúsculas de 5 de altura, com a haste até 8 (as linhas vão da haste ao pé da letra p)
    "a": ("....", "....", "....", ".###", "#..#", "#..#", "#..#", ".###", "....", "...."),
    "i": ("#", "#", ".", "#", "#", "#", "#", "#", ".", "."),
    "d": ("...#", "...#", "...#", ".###", "#..#", "#..#", "#..#", ".###", "....", "...."),
    "l": ("#", "#", "#", "#", "#", "#", "#", "#", ".", "."),
    "e": ("....", "....", "....", ".##.", "#..#", "####", "#...", ".###", "....", "...."),
    "p": ("....", "....", "....", "###.", "#..#", "#..#", "#..#", "###.", "#...", "#..."),
    "t": ("...", ".#.", ".#.", "###", ".#.", ".#.", ".#.", "..#", "...", "..."),
    "s": ("....", "....", "....", ".###", "#...", ".##.", "...#", "###.", "....", "...."),
}



def runs(rows, color) -> str:
    """Os pixels em retângulos, um por trecho da mesma cor na linha."""
    out = []
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            n = 1
            while x + n < len(row) and row[x + n] == row[x]:
                n += 1
            if row[x] != ".":
                out.append(f'<path fill="{color(row[x])}" d="M{x} {y}h{n}v1h-{n}z"/>')
            x += n
    return "".join(out)


def svg(rows, color, label: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {len(rows[0])} {len(rows)}" shape-rendering="crispEdges"'
            f' role="img" aria-label="{label}">{runs(rows, color)}</svg>\n')


def word() -> list[str]:
    """O nome, com o "ai" marcado (`A`) e o resto na cor do texto (`T`)."""
    rows = [""] * 10
    for i, ch in enumerate("aidlepets"):
        mark = "A" if i < 2 else "T"
        for y, line in enumerate(GLYPHS[ch]):
            rows[y] += ("." if i else "") + line.replace("#", mark)
    return rows


def symbol(px: int, white: bool = False) -> Image.Image:
    im = Image.new("RGBA", (16, 16))
    for y, row in enumerate(SYMBOL):
        for x, ch in enumerate(row):
            if ch != "." and not (white and ch == "e"):  # na silhueta, os olhos ficam vazados
                im.putpixel((x, y), (255, 255, 255, 255) if white else (*bytes.fromhex(INKS[ch][1:]), 255))
    return im.resize((px, px), Image.NEAREST)


def tile(size: int, fill: float, radius: float = 0) -> Image.Image:
    """O símbolo no quadrado de petróleo. O pixel é sempre inteiro: o símbolo ocupa o maior múltiplo de 16 que cabe."""
    px = max(16, int(size * fill) // 16 * 16)
    im = Image.new("RGBA", (size, size), NIGHT)
    if radius:
        from PIL import ImageDraw
        mask = Image.new("L", (size * 4, size * 4))
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, size * 4 - 1, size * 4 - 1), size * 4 * radius, fill=255)
        im.putalpha(mask.resize((size, size), Image.LANCZOS))
    im.alpha_composite(symbol(px), ((size - px) // 2, (size - px) // 2))
    return im


def main() -> None:
    brand = WEB / "brand"
    brand.mkdir(exist_ok=True)
    (brand / "simbolo.svg").write_text(svg(SYMBOL, INKS.__getitem__, "aidlepets"))
    for name, text, ai in (("escuro", CREAM, AMBER), ("claro", INK, "#a85a00")):
        (brand / f"nome-{name}.svg").write_text(svg(word(), {"A": ai, "T": text}.__getitem__, "aidlepets"))
    for size in (32, 64):
        symbol(size).save(WEB / f"favicon-{size}.png", optimize=True)
    symbol(64).save(WEB / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    tile(180, .8).convert("RGB").save(WEB / "icon-180.png", optimize=True)
    for size in (192, 512):
        tile(size, .8, .22).save(WEB / f"icon-{size}.png", optimize=True)
        tile(size, .6).convert("RGB").save(WEB / f"icon-maskable-{size}.png", optimize=True)
    symbol(96, white=True).save(WEB / "badge-96.png", optimize=True)


if __name__ == "__main__":
    main()
