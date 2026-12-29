"""Os golpes do app do relógio (`relogio/`): o que voa, o que estoura e a onda no chão, tirados do desenho da própria página.

Cada golpe vira uma folha de quadros (um PNG com os quadros lado a lado, um a cada `STEP` segundo): o relógio mostra um
pedaço dela por vez, sem trocar de arquivo no meio do golpe. Junto sai o `relogio/lib/fx.js`, com a medida de cada folha.

    uv run python scripts/qa_server.py /tmp/qa --port 8791
    uv run -q --with playwright python scripts/relogio_golpes.py /tmp/qa --port 8791

Mudou o golpe na página (`PET_BOSS_MOVES`, `PET_BOSS_MELEE`) ou uma magia (`petMagic`, docs/cenas/magias)? Rode de novo.
"""

from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import Page, sync_playwright
from relogio_arte import ASSETS, PET_ZOOM, QUEEN_ZOOM, ROOT, ZOOM, image, open_game, save

from cardline import pet, petdefense, petreunion

STEP = .1  # um quadro a cada batida do relógio na luta (`BEAT`, em page/home/index.js)
WIDE = 840  # a largura de uma folha: a do mapa, que o relógio já abre
SIZE = 1.43  # o tamanho dos golpes na cena em pé (`petReuBros`, no app.js)

# As contas do desenho, na página. O pé de quem apanha fica em (X, Y); `q` é o segundo em volta da hora do golpe.
SETUP = """size => {
  const X = 90, Y = 130, t = { x: X, y: Y, m: [X, Y - 12], top: Y - 24, main: true };
  const foe = (key, more) => ({ ...petBossO(key, X + 30, Y - 10, size, 1, -1, null, 168 / 110 / (172 / 70)), core: [X + 30, Y - 28], ...more });
  const lore = (key, more) => (c, q, tk) => { for (const layer of ['floor', 'ground', 'air']) petBossMoveDraw(c, foe(key, more), [t], q, tk, layer); };
  const melee = (key, y, big) => (c, q, tk) => (PET_BOSS_MELEE[key] || petReuBite)(c, X, y, q, tk, big);
  const wave = (key, lite) => (c, q, tk) => petBossHit(c, foe(key, { lite }), t, q / .6, tk);
  const HIT = {  // o que acontece em cima dele, pelo golpe; o de cada chefão vem antes do geral
    golpe: key => melee(key, Y - 14, 1),
    arrancada: key => key === 'grifo' ? lore(key, { dash: true }) : (c, q, tk) => {
      if (q < 0) return;
      const k = petBossK(key);
      if (q < .14) petFlare(c, X, Y - 12, 4, k);
      petShock(c, X, Y, q / .6, 16, .4, petHot(k));
      if (PET_BOSS_MELEE[key]) melee(key, Y - 12, 1.5)(c, q, tk); else petSparks(c, X, Y - 12, q / .6, 8, 1, petHot(k), { v: 26, g: 50 });
    },
    onda: key => key === 'saporei' ? (c, q) => petMudSplat(c, X, Y - 12, q / .6, .75) : wave(key, true),
    pisao: key => wave(key, false),
    sopro: key => lore(key),
    tinta: () => (c, q, tk) => petKrakenInk(c, 0, 0, X, Y - 12, q, tk, 1),
    raiz: () => (c, q) => { petEntSnare(c, X, Y, q / .9, size / 2, -1); petEntSnare(c, X, Y, q / .9, size / 2, 1); },
    gelo: () => (c, q, tk) => petMamuteGelo(c, foe('mamute', { src: [X, Y] }), [t], q, tk, 'air'),
    raio: () => (c, q, tk) => petAveRaio(c, { z: size, big: false, sky: false, crest: [X, 0], wings: [] }, [t], q, tk),
    ferrao: () => (c, q, tk) => { for (const layer of ['floor', 'air']) PET_BOSS_MOVES.escorpiao.draw(c, foe('escorpiao'), [t], q, tk, layer); },
    veneno: () => (c, q, tk) => petVenomDrip(c, X, Y, Y - 24, 1, tk, 3),
    lingua: () => (c, q) => petSparks(c, X, Y - 8, q, 6, 7, PET_SAPO_BABA, { v: 16, g: 50, spread: 1.6 }),
    escuro: () => (c, q, tk) => petDevoradorBite(c, { lure: [X + 5, Y - 38], mouth: [X + 20, Y - 12], ph: 1, x: X + 30, y: Y }, t, q, tk, PET_EL.sombra[3], 'air'),
  };
  // o voo é desenhado a meio caminho, com o alvo longe: a cabeça dele fica no meio do quadro
  const flight = (draw, a, arc, far = 60) => c => {
    const dx = Math.cos(a) * far, dy = Math.sin(a) * far;
    draw(c, X - dx / 2, Y - dy / 2 + arc, X + dx / 2, Y + dy / 2 + arc);
  };
  const FLY = {
    fogo: a => flight((c, x, y, x2, y2) => petDragaoFireball(c, x, y, x2, y2, -.14, 0, 0), a, 0),
    tinta: a => flight((c, x, y, x2, y2) => petKrakenInk(c, x, y, x2, y2, -.15, 0, 2), a, 10),
    lama: a => flight((c, x, y, x2, y2) => petSapoMud(c, [x, y], { m: [x2, y2] }, -.15, .75, 2), a, Math.round(14 * .75 + 4)),
  };
  const V = PET_VENENO.V, K = PET_ESCORPIAO.K, P = PET_SAPO_PINK;
  const LINK = {  // as peças do que estica do chefão até ele: a ponta e o elo
    lingua: [c => { petDisc(c, P[0], X, Y, 4, 4); petDisc(c, P[2], X, Y, 3, 3); petPx(c, P[4], X - 1, Y - 2, 2, 1); }, c => { petDisc(c, P[0], X, Y, 3, 3); petDisc(c, P[2], X, Y, 2, 2); petPx(c, P[4], X - 1, Y - 1, 1, 1); }],
    ferrao: [c => { petDisc(c, V[0], X, Y, 4, 4); petDisc(c, V[2], X, Y, 3, 3); petDisc(c, V[3], X, Y, 2, 2); petPx(c, V[4], X - 1, Y - 2, 2, 1); },
      c => { c.globalAlpha = .8; petDisc(c, V[3], X, Y, 4, 4); c.globalAlpha = 1; petDisc(c, K[0], X, Y + 1, 3, 3); petDisc(c, K[4], X, Y, 2, 2); petPx(c, K[6], X - 1, Y - 2, 2, 1); }],
    raiz: [c => { petDisc(c, '#2a1a0e', X, Y + 1, 5, 2); petDisc(c, '#6a4424', X, Y, 4, 2); petPx(c, '#a87a48', X - 2, Y - 2, 3, 1); petPx(c, '#a0e090', X - 1, Y - 3, 2, 2); },
      c => { petPx(c, '#2a1a0e', X - 4, Y + 1, 8, 1); petPx(c, '#6a4424', X - 4, Y - 1, 8, 2); petPx(c, '#a87a48', X - 3, Y - 2, 4, 1); petPx(c, '#4ab05a', X + 1, Y - 3); petPx(c, '#a0e090', X, Y - 3); }],
    gelo: [c => petIceSpike(c, X, Y + 1, 9, 4, PET_MAMUTE.I), c => petIceSpike(c, X, Y + 1, 6, 3, PET_MAMUTE.I)],
  };
  const POWER = (el, el2) => (c, q, tk) => el2 ? petVeil(c, .8, c2 => petComboFx(c2, X, Y, Math.min(.999, q / 1.1), tk, el, el2, .75))
    : petVeil(c, .85, c2 => petPowerFx(el)(c2, X, Y, q / 1.1, tk, .5, null, []));
  const SHOT = (el, crit, a) => flight((c, x, y, x2, y2) => PET_SHOT_FX[el](c, x, y, x2, y2, .5, 1, crit), a, 0, el === 'raio' ? 22 : 60);  // o raio é um risco de ponta a ponta: aqui, um pedaço dele
  const BURST = (el, crit) => (c, q, tk) => PET_HIT_FX[el](c, X, Y, q / .2, tk, crit);
  const WAVE = (key, R) => (c, q) => { const u = q / (PET_WAVE_T + .15), th = Math.max(2, Math.round(9 * (1 - u) ** .7)), keep = u < .7 ? 1 : (1 - u) / .3;
    for (const half of [-1, 1]) petReuWave(c, X, Y, Math.round(petWaveR(q, R)), 168 / 110 / (172 / 70), th, keep, petBossK(key), half); };
  const CRIA = (f, left) => c => {  // a cria da Gosmatriz no pulinho dela, com o contorno perolado que a página põe
    const a = petMobs.pace('gosma', [0, 2, 3, 5][f]);
    for (const edge of [null, PET_REU_PEARL[2]]) petMobs.draw(c, a.key, 'perola', X, Y, { ...a, dir: left ? -1 : 1, edge });
  };
  const POP = (c, q) => petGosmaPop(c, X, Y - 5, 4, q / .6, PET_GOSMA_RAMPS.neutro, 3);
  const BITE = (c, q) => petMobs.piece(c, petMobs.bichos.gosma.peca, 'perola', petMobs.beat(q / .42), X, Y - 9);
  window.watchFx = { CRIA, POP, BITE, HIT, FLY, LINK, POWER, SHOT, BURST, WAVE };
  window.watchPaint = (draw, q, tk, [left, up, down], fine) => {  // o recorte em volta do pé: os respingos que caem fora dele só esticariam a folha
    const cv = document.createElement('canvas');
    cv.width = 2 * X * fine; cv.height = 180 * fine;
    const c = cv.getContext('2d');
    c.scale(fine, fine); c.imageSmoothingEnabled = false;
    c.beginPath(); c.rect(X - left, Y - up, 2 * left, up + down); c.clip();
    draw(c, q, tk);
    return cv.toDataURL();
  };
  return [X, Y];
}"""

# o golpe de cada chefão: os quadros, do segundo em que ele começa ao que termina
SPANS = {"golpe": (-.1, .4), "arrancada": (0, .6), "onda": (0, .6), "pisao": (0, .6), "sopro": (0, .9), "tinta": (0, .9), "raiz": (0, .9),
         "gelo": (0, .9), "raio": (0, .6), "ferrao": (0, .6), "veneno": (0, .5), "lingua": (0, .3), "escuro": (-.3, .5)}
CHAINS = ("lingua", "ferrao", "raiz", "gelo")
ON_PET, ON_BOSS = (40, 61, 6), (45, 75, 8)  # o recorte de cada golpe em volta do pé, em pixels do desenho: para os lados, para cima e para baixo
AROUND = 8  # as direções de um tiro
DIM = 76  # a luz das magias pintadas que o relógio não leva
HOPS = 4  # os quadros do pulinho da cria, para cada lado


def kinds(key: str, skill: str, role: str) -> list[str]:
    """Os golpes que um chefão tem na luta solta: o de sempre do papel dele, a arrancada e o da lore (a ninhada da Gosmatriz e o escuro da Sombra não batem)."""
    lore = petreunion.LORE_SKILL.get(key, skill)
    out = ["golpe", "arrancada"] if role == "golpe" else ["onda"]
    return [*dict.fromkeys([*out, *([] if lore in ("divide", "some") else [lore]), *(["veneno"] if lore == "ferrao" else [])])]


class Book:
    """Junta os quadros de cada golpe numa folha e guarda a medida: [largura, altura, x do pé, y do pé, colunas, quadros]."""

    def __init__(self, page: Page) -> None:
        self.page, self.sheets = page, {}
        self.x, self.y = page.evaluate(SETUP, SIZE)

    def add(self, name: str, draw: str, frames: list[tuple[float, int]], zoom: int, around: tuple = (90, 130, 50), colors: int = 32, fine: int = 1, dim: int = 0) -> None:
        """`fine`: em quantas vezes a página pinta. O que vem pintado é mais fino que o desenho: sai no dobro e a redução alisa.
        `dim`: a luz mais fraca que isso (de 0 a 255) fica de fora: em 32 cores ela vira anéis e só aumenta a folha."""
        cells = [image(self.page.evaluate(f"([q, tk, i, around, fine]) => watchPaint(({draw})(i), q, tk, around, fine)", [q, tk, i, around, fine])) for i, (q, tk) in enumerate(frames)]
        for cell in cells if dim else ():
            cell.putalpha(cell.getchannel("A").point(lambda v: v if v > dim else 0))
        boxes = [b for b in (c.getbbox() for c in cells) if b]
        if not boxes:
            raise SystemExit(f"A página não desenhou {name}.")
        x0, y0, x1, y1 = (f(b[i] for b in boxes) for i, f in enumerate((min, min, max, max)))
        x0, y0, x1, y1 = x0 // fine, y0 // fine, -(-x1 // fine), -(-y1 // fine)
        w, h = (x1 - x0) * zoom, (y1 - y0) * zoom
        cols = max(1, min(len(cells), WIDE // w))
        sheet = Image.new("RGBA", (cols * w, -(-len(cells) // cols) * h))
        for i, cell in enumerate(cells):
            part = cell.crop((x0 * fine, y0 * fine, x1 * fine, y1 * fine))
            sheet.paste(part.resize((w, h), Image.Resampling.BOX if fine > 1 else Image.Resampling.NEAREST), (i % cols * w, i // cols * h))
        save(sheet, ASSETS / "fx" / f"{name}.png", colors)
        self.sheets[name] = [w, h, (self.x - x0) * zoom, (self.y - y0) * zoom, cols, len(cells)]


def steps(start: float, end: float) -> list[tuple[float, int]]:
    return [(round(start + i * STEP, 2) + .001, i) for i in range(round((end - start) / STEP))]


def bake(page: Page) -> tuple[dict, dict, dict]:
    book, moves = Book(page), {}
    turn = f"i / {AROUND} * 2 * Math.PI"
    for place, b in petdefense.BOSSES.items():
        key = b["key"]
        moves[key] = kinds(key, b["skill"], petreunion.ROLE_OF[place])
        for kind in moves[key]:
            book.add(f"{key}-{kind}", f"() => watchFx.HIT.{kind}('{key}')", steps(*SPANS[kind]), PET_ZOOM, ON_PET)
        if "onda" in moves[key] and key != "saporei" or "pisao" in moves[key]:
            book.add(f"onda-{key}", f"() => watchFx.WAVE('{key}', 48)", steps(.05, .95), ZOOM, colors=16)
    for name in ("fogo", "tinta", "lama"):
        book.add(f"voo-{name}", f"i => watchFx.FLY.{name}({turn})", [(0, 0)] * AROUND, ZOOM)
    for name in CHAINS:
        book.add(f"elo-{name}", f"i => watchFx.LINK.{name}[i]", [(0, 0)] * 2, ZOOM)
    page.evaluate("Promise.all(['praca', 'golpes'].map(async k => { while (!petMobs.sheet(k)) await new Promise(r => setTimeout(r, 50)); }))")
    book.add("cria", f"i => watchFx.CRIA(i % {HOPS}, i >= {HOPS})", [(0, 0)] * (2 * HOPS), ZOOM, colors=48, fine=2 * ZOOM)
    book.add("cria-estouro", "() => watchFx.POP", steps(0, .6), ZOOM)
    book.add("cria-mordida", "() => watchFx.BITE", steps(0, .4), PET_ZOOM, ON_PET, fine=2 * PET_ZOOM)
    # as magias são pintadas (`petMagic`): espera as folhas chegarem e pinta no dobro, como a cria
    page.evaluate("""async () => { const o = PET_COMBO_ORDER, all = { els: o, s: [.5, 1], pairs: o.flatMap((a, i) => o.slice(i + 1).map(b => [a, b])), big: [.75] };
      while (!petMagic.warm(all)) await new Promise(r => setTimeout(r, 50)); }""")
    for el in (*pet.ELEMENTS, *(["neutro"] if "neutro" not in pet.ELEMENTS else [])):
        book.add(f"tiro-{el}", f"i => watchFx.SHOT('{el}', i >= {AROUND}, {turn})", [(0, 0)] * (2 * AROUND), ZOOM, fine=2 * ZOOM, dim=DIM)
        book.add(f"acerto-{el}", f"i => watchFx.BURST('{el}', i > 1)", [(.02, 0), (.12, 1), (.02, 0), (.12, 1)], ZOOM, fine=2 * ZOOM, dim=DIM)
        book.add(f"poder-{el}", f"() => watchFx.POWER('{el}')", steps(0, 1.1), ZOOM, ON_BOSS, fine=2 * ZOOM, dim=DIM)
    for a, b in itertools.combinations(page.evaluate("PET_COMBO_ORDER"), 2):
        book.add(f"combo-{a}-{b}", f"() => watchFx.POWER('{a}', '{b}')", steps(0, 1.1), ZOOM, ON_BOSS, fine=2 * ZOOM, dim=DIM)
    mouths = page.evaluate("""([keys, less]) => Object.fromEntries([...keys.map(k => [k, petChiefs.muzzle(k, { dir: 1 })]),
      ...PET_QUEEN_FORMS.map(k => [`rainha-${k}`, petQueenCv({ front: k, back: petQueenHeads({ phase: 1 }, k)[1], phase: 1 }, { dir: 1, atk: 2, rest: true }).at(['mamute', 'golem', 'ent'].includes(k) ? 'garra' : 'boca').map(v => v * less)])]
      .map(([k, p]) => [k, p.slice(0, 2).map(Math.round)]))""", [list(moves), QUEEN_ZOOM / ZOOM])
    return book.sheets, moves, mouths


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("root", type=Path, help="a pasta do servidor de teste (com o tokens.json)")
    p.add_argument("--port", type=int, default=8765)
    a = p.parse_args()
    for old in (ASSETS / "fx").glob("*.png"):
        old.unlink()
    with sync_playwright() as pw:
        page = open_game(pw, a.root, a.port)
        sheets, moves, mouths = bake(page)
        page.context.browser.close()
    lines = ["// Gerado por scripts/relogio_golpes.py: não edite à mão.",
             "// `SHEETS`: cada folha de quadros, com [largura e altura do quadro, onde fica o pé (ou o meio) nele, colunas, quadros].",
             "export const SHEETS = {", *(f"  '{k}': {json.dumps(v)}," for k, v in sheets.items()), "}",
             "// quanto tempo separa dois quadros, e os golpes que começam antes da hora em que pegam",
             f"export const STEP = {STEP}, STARTS = {json.dumps({k: a for k, (a, _) in SPANS.items() if a})}",
             "// de onde sai o golpe de cada chefão, a partir do pé dele, virado para a direita", f"export const MOUTHS = {json.dumps(mouths)}", ""]
    (ROOT / "lib" / "fx.js").write_text("\n".join(lines))
    print(f"  {len(sheets)} folhas, {sum(f.stat().st_size for f in (ASSETS / 'fx').glob('*.png')) // 1024} KB; os golpes: {moves}")


if __name__ == "__main__":
    main()
