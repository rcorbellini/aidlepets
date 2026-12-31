"""As magias em cena, para conferir o desenho no chão de verdade de um lugar: os poderes, os golpes, os combos e as habilidades.

    uv run -q --with playwright --with pillow python scripts/qa_magia.py PASTA_DO_QA praia --poder brasa,brasa+rocha,brasa+mare
    uv run -q --with playwright --with pillow python scripts/qa_magia.py PASTA_DO_QA vulcao --poder todos --saida poderes.png
    uv run -q --with playwright --with pillow python scripts/qa_magia.py PASTA_DO_QA praia --golpe brasa+mare,brasa+mare! --saida golpe.gif
    uv run -q --with playwright --with pillow python scripts/qa_magia.py PASTA_DO_QA praia --combo todos --tamanho 1.4 --quadro 100,104,84
    uv run -q --with playwright --with pillow python scripts/qa_magia.py PASTA_DO_QA praia --arma todas --quadro 96,100,76

Cada par é `elemento[+segundo]`, com os nomes de `petpower.ELEMENTS`; `todos` são os trinta e sete. No golpe, o `!` no fim é o crítico. A
habilidade aceita os dois elementos (`meteoro+mare+rocha`) e aparece com o bichinho da conta usando.
Em .png, uma linha por par e um quadro por coluna; em .gif, todos andando lado a lado. O fundo é a cena do lugar, sem ninguém. A página
é a de verdade, com o servidor de QA no ar (docs/qa.md).
"""

import argparse
import base64
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
from qa_scene import put
from qa_shots import COOKIE, session

ELS = ("brasa", "mare", "folha", "raio", "sombra", "rocha")
ALL = ["neutro"] + [f"{a}+{b}" if a != b else a for a in ELS for b in (a, *[x for x in ELS if x != a])]
COMBOS = [f"{a}+{b}" for i, a in enumerate(ELS) for b in ELS[i:]] + ["neutro+brasa", "neutro+neutro"]
SKILLS = ("furia", "tiro", "cambalhota", "leque", "meteoro", "avatar", "investida", "brado", "carapaca", "casca_emprestada", "abraco", "compasso")
STEPS = {"poder": (.02, .08, .14, .22, .36, .5, .6, .72, .84, .93), "golpe": (.06, .2, .34, .48, .55, .64, .74, .84, .93, .98),
         "combo": (.04, .12, .2, .26, .32, .42, .54, .66, .78, .92), "habilidade": (.04, .12, .2, .3, .4, .5, .6, .7, .82, .94), "marca": (0, .1, .2, .3, .4, .5), "arma": (.03, .08, .14, .22, .3, .42, .55, .68, .82, .95)}
ARMS = {"trovao": 1.2, "vulto": 2, "onda": 2, "sopro": 1.4, "raizes": 1.6, "gelo": 2.2, "lingua": .7, "vento": 2, "veneno": 2, "mordida": 1.6, "gosmas": 2, "pisao": 1.6, "sinete": .4}  # a arma e quanto o efeito dela dura na foto
MARKS = ("burn", "slow", "root", "stun", "vuln", "crack", "bleed", "cut*2", "cut*4", "cut*6", "scar", "disrupt", "slip", "sinete", "sinete*2", "sinete*3", "burn+vuln+crack+cut*4+scar")
LONG = {"poder": 1.3, "golpe": .49, "combo": 1.6, "habilidade": 2.4, "marca": 1.25, "arma": 2.2}
# A cena parada e sem ninguém: só o lugar, para o desenho aparecer inteiro.
FREEZE = "() => { clearInterval(PET.timer); PET.timer = 1; petLive = () => false; loadDefense = async () => {}; PET.def = null; petCast = () => {}; PET.actors = new Map(); petFrame(); }"
WARM = """([kind, keys, s]) => {
  const two = keys.map(k => k.replace('!', '').split('+').filter(e => petMagic.poderes[e])), of = kind === 'combo';
  return petMagic.warm({ els: of ? [] : two.flat().concat(kind === 'habilidade' ? 'brasa' : kind === 'arma' ? 'raio' : []), s: [s], pairs: of ? two.map(([a, b = a]) => [a, b]) : [], big: [s], arms: kind === 'arma' });
}"""
# Um pedaço da cena com o efeito por cima, no instante p: [x, y] é o pé dele em unidades da cena.
DRAW = """([kind, key, p, tk, [x, y], [w, h, foot], s, spice]) => {
  const ARMS = %s;
  const LOGS = { furia: [[1, 0, 'furia', 0, 4]], tiro: [[1.8, 0, 'tiro', 1]], cambalhota: [[1, 0, 'cambalhota', 1]], leque: [[1, 0, 'leque', 0, 4]], meteoro: [[2, 0, 'meteoro', 2]], avatar: [[1, 0, 'avatar', 0, 4]],
    investida: [[1, 0, 'investida', 2]], brado: [[1, 0, 'brado', 3]], carapaca: [[1, 0, 'carapaca', 0], [4, 0, 'carapaca', 2, 120]], casca_emprestada: [[1, 0, 'casca_emprestada', 1, 1, 4]], abraco: [[1, 0, 'abraco', 1, 1, 3.5]], compasso: [[1, 0, 'compasso', 0, 4]] };
  const src = document.querySelector('#pet-scene'), d = src.width / PET.layout.W, cv = document.createElement('canvas'), c = cv.getContext('2d');
  cv.width = w * d; cv.height = h * d; c.imageSmoothingEnabled = false; c.fine = true;
  const X = x - w / 2, Y = y - foot;
  c.drawImage(src, -X * d, -Y * d); PET_SCENE_CANVASES.set(cv, d); c.setTransform(d, 0, 0, d, -X * d, -Y * d);
  const crit = key.endsWith('!'), [el, own] = key.replace('!', '').split('+');
  if (kind === 'poder') petPowerFx(el, spice ? own : null, spice, own)(c, x, y, p, tk, s, [x - 30, y - 12], el === 'raio' ? [[x + 24, y - 10]] : []);
  else if (kind === 'combo') petComboFx(c, x, y, p, tk, el, own, s);
  else if (kind === 'marca') {  // o que fica em quem levou, no bichinho da conta
    const sp = S.pet.pet.sprite;
    c.globalAlpha = .25; petDisc(c, '#000', x, y, 8, 2); c.globalAlpha = 1; petBlitActor(c, sp, 'idle', 0, sp.frames.idle[0], x - 12, y - 23, false);
    for (const k of key.split('+')) { const [m, n = 1] = k.split('*'); petMagic.mark(c, m, x, y, y - 23 + petTopRow(sp), tk, +n); }
  } else if (kind === 'arma') {  // quem usa à esquerda e o alvo à direita, com outro atrás dele
    const [arm, first = 'raio'] = key.split('+'), dur = ARMS[arm], ev = [1, 0, arm, [1, 2], 0, 0, dur], evs = arm === 'trovao' ? [ev, [1 + dur, 0, arm, [1, 2], 0, 0, 0]] : [ev], from = petArmSpan(ev)[0], to = petArmSpan(evs.at(-1))[1], time = from + (to - from) * p, tick = Math.floor(time * 8), sp = S.pet.pet.sprite;
    const feet = [[x - w * .24, y], [x + w * .22, y + 1], [x + w * .32, y - 15]].map(v => v.map(Math.round)), things = [], topOf = i => feet[i][1] - 23 + petTopRow(sp), veil = i => petArmDim([ev], i, time);
    feet.forEach(([fx, fy], i) => things.push({ y: fy, draw: () => { c.globalAlpha = .25 * veil(i); petDisc(c, '#000', fx, fy, 8, 2); c.globalAlpha = veil(i); petBlitActor(c, sp, i ? 'idle' : 'guard', time * 1000, sp.frames.idle[0], fx - 12, fy - 23, i > 0); c.globalAlpha = 1; } }));
    petAbilityLayer(things, c, [], time, tick, { arms: evs, foot: i => feet[i], top: topOf, half: () => petRig.girth(sp), el: () => first, dir: () => 1, eyes: () => null, spot: () => [feet[1][0], feet[1][1]], foes: () => (['sopro', 'lingua', 'mordida', 'sinete'].includes(arm) ? [1] : [1, 2]).map(i => [...feet[i], topOf(i), petRig.girth(sp)]) });
    things.sort((a, b) => a.y - b.y).forEach(t => t.draw());
    if (arm === 'sinete' && time >= 1) petMagic.mark(c, 'sinete', ...feet[1], topOf(1), tk);
  } else if (kind === 'habilidade') {  // quem usa à esquerda (o bichinho da conta) e o amigo ou o alvo à direita, pela camada das lutas
    const [skill, first = 'brasa', second] = key.split('+'), log = LOGS[skill], span = petAbilitySpan(log, 0), time = span[0] - .1 + (span[1] - span[0] + .1) * p, tick = Math.floor(time * 8);
    const sp = S.pet.pet.sprite, feet = [[x - w * .2, y], [x + w * .24, y + 2]].map(v => v.map(Math.round)), things = [];
    feet.forEach(([fx, fy], i) => things.push({ y: fy, draw: () => { c.globalAlpha = .25; petDisc(c, '#000', fx, fy, 8, 2); c.globalAlpha = 1; petBlitActor(c, sp, i ? 'idle' : 'guard', time * 1000, sp.frames.idle[0], fx - 12, fy - 23, i > 0); } }));
    petAbilityLayer(things, c, log, time, tick, { foot: i => feet[i], top: i => feet[i][1] - 23 + petTopRow(sp), half: () => petRig.girth(sp), el: () => first, own: () => second, foe: () => [feet[1][0], feet[1][1] - 12], land: () => feet[1], dir: () => 1 });
    things.sort((a, b) => a.y - b.y).forEach(t => t.draw());
  }
  else {
    const t = p * .49, [tx, ty] = [x + w * .3, y - foot * .55], at = [x - w * .36, y - foot * .2];
    if (t < .25) PET_SHOT_FX[el](c, ...at, tx, ty, t / .25, tk, crit, own); else PET_HIT_FX[el](c, tx, ty, Math.min(1, (t - .25) / .24), tk, crit, own);
  }
  return cv.toDataURL();
}""" % json.dumps(ARMS)


def picture(raw: str) -> Image.Image:
    return Image.open(io.BytesIO(base64.b64decode(raw.split(",")[1]))).convert("RGB")


def run(a) -> None:
    token, url = session(a.root, "boss")
    put(a.root, a.lugar)
    kind = "golpe" if a.golpe else "combo" if a.combo else "habilidade" if a.habilidade else "marca" if a.marca else "arma" if a.arma else "poder"
    every = {"golpe": [f"{k}{c}" for k in ALL for c in ("", "!")], "combo": COMBOS, "habilidade": list(SKILLS), "marca": list(MARKS), "arma": list(ARMS), "poder": ALL}[kind]
    asked = getattr(a, kind)
    keys = every if asked in ("todos", "todas") else asked.split(",")
    long = LONG[kind]
    errors, rows = [], []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        context = browser.new_context(viewport={"width": 390, "height": 970}, device_scale_factor=2, reduced_motion="reduce" if a.calmo else "no-preference")
        context.add_cookies([{"name": COOKIE, "value": token, "url": url}])
        context.add_init_script(f"Date.prototype.getUTCHours = () => {1 if a.noite else 13}")
        page = context.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url + "/#/inicio/bichinho", wait_until="domcontentloaded")
        page.wait_for_function("k => PET.layout?.key === k && !!PET.layout.scene", arg=a.lugar, timeout=30000)
        page.evaluate(FREEZE)
        page.wait_for_function(WARM, arg=[kind, keys, a.tamanho], timeout=20000)
        moving = a.saida.suffix == ".gif"
        steps = [i / (a.quadros - 1) * .999 for i in range(a.quadros)] if moving else STEPS[kind]
        for key in keys:
            rows.append([picture(page.evaluate(DRAW, [kind, key, p, round(p * long * 8), a.em, a.quadro, a.tamanho, a.tempero])) for p in steps])
        browser.close()
    w, h = rows[0][0].size
    if moving:
        cols = a.colunas or min(6, len(rows))
        frames = []
        for i in range(a.quadros):
            sheet = Image.new("RGB", (cols * (w + 4), -(-len(rows) // cols) * (h + 4)))
            for n, row in enumerate(rows):
                sheet.paste(row[i], (n % cols * (w + 4), n // cols * (h + 4)))
            frames.append(sheet)
        frames[0].save(a.saida, save_all=True, append_images=frames[1:], duration=max(20, round(long * 1000 / a.quadros)), loop=0)
    else:
        sheet = Image.new("RGB", (len(steps) * (w + 4), len(rows) * (h + 4)))
        pen = ImageDraw.Draw(sheet)
        for n, row in enumerate(rows):
            for i, im in enumerate(row):
                sheet.paste(im, (i * (w + 4), n * (h + 4)))
            pen.text((4, n * (h + 4) + 3), keys[n], fill="white", stroke_width=2, stroke_fill="black")
        sheet.save(a.saida)
    print(a.saida, sheet.size)
    assert not errors, errors


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("root", type=Path, help="pasta do servidor de QA")
    p.add_argument("lugar")
    p.add_argument("--poder", default="todos", help="elemento[+segundo], separados por vírgula, ou `todos`")
    p.add_argument("--golpe", help="elemento[+segundo][!], ou `todos`: o voo e o acerto")
    p.add_argument("--combo", help="elemento+elemento, ou `todos`")
    p.add_argument("--marca", help="as chaves de `petMagic.marks`, ou `todas`; `burn+vuln` põe duas juntas, e `cut*4` são quatro feridas abertas")
    p.add_argument("--arma", help="as chaves de `petarms.ARMS`, ou `todas`; `trovao+mare` diz o elemento de quem usa")
    p.add_argument("--habilidade", help="as chaves de `petskills.SKILLS`, ou `todas`")
    p.add_argument("--tamanho", type=float, default=1, help="1 na defesa, 0.85 no chefão, 0.65 na Arena")
    p.add_argument("--tempero", type=float, default=0, help="a fração do segundo elemento que entra no efeito (o arcano: 0.5 na defesa)")
    p.add_argument("--em", type=lambda s: [float(v) for v in s.split(",")], default=[94, 170], help="x,y do pé, em unidades da cena")
    p.add_argument("--quadro", type=lambda s: [float(v) for v in s.split(",")], default=[72, 92, 76], help="largura,altura,pé do recorte")
    p.add_argument("--quadros", type=int, default=32, help="os quadros do .gif")
    p.add_argument("--colunas", type=int, default=0)
    p.add_argument("--calmo", action="store_true", help='com "reduzir movimento"')
    p.add_argument("--noite", action="store_true")
    p.add_argument("--saida", type=Path, default=Path("magias.png"))
    run(p.parse_args())
