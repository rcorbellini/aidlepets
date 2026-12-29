"""A arte do app do relógio (`relogio/`): os mapas, os bichinhos ilustrados e os ícones, tirados do desenho da própria página.

O relógio não roda o canvas do jogo. Este script abre a página no servidor de teste, pede a ela que desenhe cada lugar parado
(sem o Natal, sem a noite e sem ninguém) e guarda o PNG com até 256 cores, que é o que o Zepp OS mostra com menos memória.
Junto sai o `relogio/lib/maps.js`, com o passeio de cada lugar: uma volta que o chão deixa andar.

    uv run python scripts/qa_server.py /tmp/qa --port 8791
    uv run -q --with playwright python scripts/relogio_arte.py /tmp/qa --port 8791

Mudou o cenário, a espécie ou o ícone na página? Rode de novo e confira com `git diff --stat relogio/assets`.
"""

from __future__ import annotations

import argparse
import base64
import io
import itertools
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import Page, Playwright, sync_playwright
from qa_shots import COOKIE

from cardline import pet, petart, petdefense

ROOT = Path(__file__).resolve().parent.parent / "relogio"
ASSETS = ROOT / "assets" / "gtr-mini"
ZOOM = 3  # os pixels do relógio por pixel do desenho: na tela de 416 cabem 138 dos 188 da cena
PET_ZOOM = 4  # o bichinho sai um pouco maior que o mapa: na tela de 1,28 polegada, um filhote a 3 tinha 3 mm
FINE = 2 * ZOOM  # a página pinta no dobro e a redução alisa: a pintura do chão é mais fina que o desenho
QUEEN_ZOOM = 2  # a Rainha com os pescoços passa da tela a 3: a 2 ela cabe inteira
SCENE = (188, 300)
CROP = (20, 300)  # sem a faixa do alto, que fica fora da tela mesmo com o bichinho lá em cima
BOX = 56  # a caixa do bichinho ilustrado, em pixels do desenho; o pé fica em (28, 52), e o veterano mais alto tem 38
STAGES = ("filhote", "jovem", "adulto", "veterano")
ICONS = {"comer": "food", "cuidar": "joy", "energia": "energy", "curandeiro": "health"}  # as quatro barras, em volta da tela
BUTTONS = {"comer": "food", "lugares": "places", "alvo": "events"}
CREAM, INK, LOW, FILL = (255, 250, 240), (12, 31, 39), (236, 220, 182), (255, 178, 62)  # os tons do caderno de campo (`campo.css`)

# o lugar desenhado parado: as mesmas peças e a mesma ordem do quadro do jogo (`petDraw`)
DRAW_PLACE = """([key, fine]) => {
  const [W, H] = [188, 300], scene = petScenery.get(key);
  if (!scene || (key === 'feira' && !petStalls.ready()) || (key === 'rancho' && !petRanch.ready())) return null;  // a pintura ainda não chegou
  const cv = document.createElement('canvas');
  cv.width = W * fine; cv.height = H * fine;
  const c = cv.getContext('2d');
  c.scale(fine, fine); c.imageSmoothingEnabled = false;
  scene.ground(c, 0, false);
  const things = [...scene.props, ...petLayout(key, W)].filter(o => !o.contact).map(o => ({ y: o.y,
    draw: o.obj ? () => scene.draw(c, o, 0, false) : o.decor ? () => petRanch.draw(c, o.kind, o.x, o.y)
      : () => PET_PROPS[o.kind](c, o.x, o.y, 0) }));
  things.sort((a, b) => a.y - b.y).forEach(o => o.draw());
  // o passeio: uma volta curta em torno do meio, só por onde o chão deixa. Os pontos são os do pé dele
  const stops = [[94, 172], [126, 160], [104, 200], [66, 176]], walk = [];
  const near = ([fx, fy]) => {
    for (let r = 0; r < 40; r += 4) for (let k = 0; k < 8; k++) {
      const x = Math.round(fx - 12 + Math.cos(k * Math.PI / 4) * r), y = Math.round(fy - 24 + Math.sin(k * Math.PI / 4) * r);
      if (scene.path({ x: x + 1, y }, { x, y }).length) return { x, y };
    }
    return null;
  };
  if (scene.path) {
    const spots = stops.map(near).filter(Boolean);
    spots.forEach((a, i) => {
      const b = spots[(i + 1) % spots.length];
      walk.push([a.x + 12, a.y + 24], ...scene.path(a, b).reverse().map(([x, y]) => [x + 12, y + 24]));  // o caminho vem do fim para o começo
    });
  }
  return { url: cv.toDataURL(), walk: walk.length ? walk : stops };
}"""

DRAW_PET = """async ([sprite, pose, flip, box, fine]) => {
  const cv = document.createElement('canvas');
  cv.width = cv.height = box * fine;
  const c = cv.getContext('2d');
  c.scale(fine, fine); c.imageSmoothingEnabled = false;
  const paint = () => { c.clearRect(0, 0, box, box); return petRig.draw(c, sprite, pose, pose === 'sleep' ? 9e3 : 0, box / 2 - 12, box - 4 - 24, flip); };
  for (let i = 0; i < 250; i++) {  // as camadas chegam pela rede: pinta até o desenho parar de mudar
    const ready = paint();  // false: a pose ainda não chegou, e a página pôs a de pé no lugar dela
    const first = cv.toDataURL();
    await new Promise(r => setTimeout(r, 40));
    paint();
    const again = cv.toDataURL();
    if (ready && first === again && c.getImageData(0, 0, cv.width, cv.height).data.some(v => v)) return again;
  }
  return null;
}"""

DRAW_BOSS = """async ([key, queen, dir, atk]) => {
  const far = ['saporei', 'avetrovao'].includes(key) ? 3 : 2;  // a língua e o raio saem de longe: a pose é outra
  const make = () => queen ? petQueenCv({ front: key, back: petQueenHeads({ phase: 1 }, key)[1], phase: 1 }, { dir, atk: atk ? 2 : 0, rest: true })
    : petChiefs.body(key, { dir, atk: atk ? far : 0, rest: true });
  let body = make();
  for (let i = 0; i < 250 && body.waiting; i++) { await new Promise(r => setTimeout(r, 40)); body = make(); }  // a pintura chega pela rede
  return body.waiting ? null : [body.src.toDataURL(), body.width, body.height];
}"""


def image(url: str) -> Image.Image:
    return Image.open(io.BytesIO(base64.b64decode(url.split(",", 1)[1]))).convert("RGBA")


def save(img: Image.Image, path: Path, colors: int = 256) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if img.mode == "RGBA":  # com transparência, a paleta sai pelo octree (o único do Pillow que guarda o alfa)
        img = img.quantize(colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    else:
        img = img.quantize(colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    img.save(path, optimize=True)


def edge(img: Image.Image) -> int:
    """A cor da beirada do mapa, para o fundo não ficar preto quando o bichinho chega perto dela."""
    w, h = img.size
    strips = [img.crop(b).resize((1, 1), Image.Resampling.BOX).getpixel((0, 0)) for b in ((0, 0, 6, h), (w - 6, 0, w, h))]
    r, g, b = (sum(s[i] for s in strips) // 2 for i in range(3))
    return r << 16 | g << 8 | b


def bake_places(page: Page) -> tuple[dict, dict]:
    out, edges = {}, {}
    for key in pet.PLACES:
        for _ in range(100):
            if got := page.evaluate(DRAW_PLACE, [key, FINE]):
                break
            page.wait_for_timeout(100)
        else:
            raise SystemExit(f"A página não entregou o cenário de {key}.")
        img = image(got["url"]).convert("RGB").resize((SCENE[0] * ZOOM, SCENE[1] * ZOOM), Image.Resampling.BOX)
        img = img.crop((0, CROP[0] * ZOOM, img.width, CROP[1] * ZOOM))
        edges[key] = edge(img)
        save(img, ASSETS / "maps" / f"{key}.png", 64)
        out[key] = [p for i, p in enumerate(got["walk"]) if i == 0 or p != got["walk"][i - 1]]
        print(f"  {key}: {len(out[key])} pontos no passeio", flush=True)
    return out, edges


def bake_pets(page: Page) -> list[str]:
    names = []
    for body, element, stage in itertools.product(petart.BODIES, petart.TONES, STAGES):
        name = f"{body}-{element}-{stage}"
        look = {"rig": {"model": f"{body}-{element}", "stage": stage}}  # a espécie sem o que é só de um: o tom, a afinidade, a raridade
        for file, pose, flip in ((name, "idle", False), (f"{name}-l", "idle", True), (f"{name}-z", "sleep", False)):
            url = page.evaluate(DRAW_PET, [look, pose, flip, BOX, 2 * PET_ZOOM])
            if url is None:
                raise SystemExit(f"A página não desenhou {name} ({pose}).")
            save(image(url).resize((BOX * PET_ZOOM, BOX * PET_ZOOM), Image.Resampling.BOX), ASSETS / "pets" / f"{file}.png", 64)
        names.append(name)
    for path in (ASSETS / "pets").glob("*.png"):  # sai a arte de quem não existe mais
        if path.stem.removesuffix("-l").removesuffix("-z") not in names:
            path.unlink()
    print(f"  {len(names)} bichinhos", flush=True)
    return sorted(names)


def bake_bosses(page: Page) -> dict[str, list[int]]:
    """Os doze chefões e a Rainha com cada cabeça, parados e golpeando, dos dois lados. Devolve o pé de cada um na imagem."""
    feet = {}
    arts = [(b["key"], b["key"], False) for b in petdefense.BOSSES.values()]
    arts += [(f"rainha-{k}", k, True) for k in page.evaluate("PET_QUEEN_FORMS")]
    for file, key, queen in arts:
        poses, zoom = {}, QUEEN_ZOOM if queen else ZOOM
        for suffix, side, atk in (("", 1, False), ("-l", -1, False), ("-a", 1, True), ("-a-l", -1, True)):
            got = page.evaluate(DRAW_BOSS, [key, queen, side, atk])
            if got is None:
                raise SystemExit(f"A página não desenhou {file}{suffix}.")
            poses[suffix] = image(got[0]), got[1] / 2, got[2] - 2  # a imagem e o pé dela, em pixels do desenho
        # o mesmo corte nas quatro, contado a partir do pé: ele não pula quando troca de pose
        dense = poses[""][0].width // round(2 * poses[""][1])  # os pixels da pintura por pixel do desenho
        around = [(b[0] / dense - x, b[1] / dense - y, b[2] / dense - x, b[3] / dense - y) for img, x, y in poses.values() for b in [img.getbbox()]]
        left, top = (math.floor(min(a[i] for a in around)) for i in (0, 1))
        size = [math.ceil(max(a[i + 2] for a in around)) - v for i, v in enumerate((left, top))]
        for suffix, (img, x, y) in poses.items():
            x0, y0 = round((x + left) * dense), round((y + top) * dense)
            part = img.crop((x0, y0, x0 + size[0] * dense, y0 + size[1] * dense)).resize((size[0] * 2 * zoom, size[1] * 2 * zoom), Image.Resampling.NEAREST)
            save(part.resize((size[0] * zoom, size[1] * zoom), Image.Resampling.BOX), ASSETS / "bosses" / f"{file}{suffix}.png", 96)
        feet[file] = [-left * zoom, -top * zoom]
    print(f"  {len(feet)} chefões", flush=True)
    return feet


def glyph(rows: list[str], px: int, color: tuple) -> Image.Image:
    img = Image.new("RGBA", (len(rows[0]) * px, len(rows) * px))
    d = ImageDraw.Draw(img)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "#":
                d.rectangle((x * px, y * px, x * px + px - 1, y * px + px - 1), fill=color)
    return img


def button(icon: Image.Image, face: tuple, down: bool) -> Image.Image:
    """O botão gordinho do caderno de campo: o papel, o contorno grosso e a sombra dura, que some no toque."""
    w, h, sink = 76, 70, 6
    img = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(img)
    top = sink if down else 0
    d.rounded_rectangle((0, top, w - 1, h - 1), 18, fill=INK)
    d.rounded_rectangle((3, top + 3, w - 4, h - 4 - (0 if down else sink)), 15, fill=face)
    img.alpha_composite(icon, ((w - icon.width) // 2, top + (h - sink - icon.height) // 2))
    return img


def bake_icons(page: Page) -> None:
    rows = page.evaluate("names => names.map(n => PET_ICONS[n])", [*ICONS, *BUTTONS])
    for file, art in zip(ICONS.values(), rows):
        save(glyph(art, 2, CREAM), ASSETS / "ui" / f"{file}.png", 8)
    for file, art in zip(BUTTONS.values(), rows[len(ICONS):]):
        icon = glyph(art, 4, INK)
        save(button(icon, CREAM, False), ASSETS / "ui" / f"btn-{file}.png", 32)
        save(button(icon, LOW, True), ASSETS / "ui" / f"btn-{file}-down.png", 32)
        if file == "events":  # com um evento de agora, o botão acende
            save(button(icon, FILL, False), ASSETS / "ui" / "btn-events-live.png", 32)
    Image.new("RGBA", (16, 16)).save(ASSETS / "ui" / "nada.png")  # o lugar de imagem que ainda não tem o que mostrar


def bake_icon() -> None:
    """O ícone na lista de apps: o símbolo da marca no círculo de papel."""
    size = 124
    img = Image.new("RGBA", (size * 4, size * 4))
    ImageDraw.Draw(img).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=(242, 229, 198, 255))
    img = img.resize((size, size), Image.Resampling.LANCZOS)
    mark = Image.open(ROOT.parent / "cardline" / "web" / "icon-512.png").convert("RGBA").resize((88, 88), Image.Resampling.LANCZOS)
    mask = Image.new("L", mark.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 87, 87), 20, fill=255)
    img.paste(mark, (18, 18), mask)
    save(img, ASSETS / "icon.png")


def open_game(pw: Playwright, root: Path, port: int) -> Page:
    """A página do jogo aberta no servidor de teste, com os cenários prontos e sem o Natal."""
    url = f"http://127.0.0.1:{port}"
    ctx = pw.chromium.launch(channel="chrome").new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    ctx.add_cookies([{"name": COOKIE, "value": json.loads((root / "tokens.json").read_text())["friend"], "url": url}])
    page = ctx.new_page()

    def no_xmas(route) -> None:  # a Semana do Natal cobre os cenários de neve: o relógio guarda o de todo dia
        r = route.fetch()
        route.fulfill(response=r, json=r.json() | {"natal": None})
    page.route("**/api/pet", no_xmas)
    page.goto(f"{url}/#/inicio/bichinho")
    page.wait_for_function("() => typeof PET !== 'undefined' && PET.layout && PET_H === 300 && !petXmas()", timeout=20000)
    page.evaluate("() => petScenery.light('dia')")  # o mapa do relógio é um só: o do dia sem sol, que serve a qualquer tempo
    return page


def scenes() -> dict[str, str]:
    """O pacote de cada cenário na página: o nome leva o código do conteúdo, e muda quando o desenho muda."""
    text = (ROOT.parent / "cardline" / "web" / "petbundles.js").read_text(encoding="utf-8")
    return json.loads(text.split(" = ")[1].strip().rstrip(";"))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("root", type=Path, help="a pasta do servidor de teste (com o tokens.json)")
    p.add_argument("--port", type=int, default=8765)
    a = p.parse_args()
    with sync_playwright() as pw:
        page = open_game(pw, a.root, a.port)
        walks, edges = bake_places(page)
        models = bake_pets(page)
        bosses = bake_bosses(page)
        bake_icons(page)
        page.context.browser.close()
    bake_icon()
    lines = ["// Gerado por scripts/relogio_arte.py: não edite à mão.",
             "// `WALKS`: o passeio de cada lugar, em pontos do pé dele na cena de 188 × 300. `MODELS`: os bichinhos com arte pronta.",
             f"export const MAP = {{ zoom: {ZOOM}, top: {CROP[0]}, w: {SCENE[0] * ZOOM}, h: {(CROP[1] - CROP[0]) * ZOOM} }}",
             f"export const PET = {{ zoom: {PET_ZOOM}, box: {BOX * PET_ZOOM} }}", "// a cor da beirada de cada mapa, para o fundo",
             f"export const EDGES = {json.dumps(edges)}",
             "// o cenário da página de onde saiu cada mapa: o teste reclama quando a página troca o dela",
             f"export const SCENES = {json.dumps(scenes())}", "export const WALKS = {"]
    lines += [f"  {k}: {json.dumps(v)}," for k, v in walks.items()] + ["}", f"export const MODELS = {json.dumps(models)}",
              "// o pé de cada chefão na imagem dele", f"export const BOSSES = {json.dumps(bosses)}", ""]
    (ROOT / "lib" / "maps.js").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
