"""Confere os lugares no servidor de QA: põe os bichinhos lá, anda até cada interação e fotografa.

    uv run --with playwright python scripts/qa_scene.py PASTA_DO_QA --place todas
    uv run --with playwright python scripts/qa_scene.py PASTA_DO_QA --place bosque,rancho --telas 390,320,1200

Cada peça e cada contato de uma atividade é visitado com o plano, o caminho e o gesto do próprio jogo. A prova falha se o
bichinho não chega, se a cena parada se mexe, se a cena viva não se mexe ou se a página rola de lado.
"""

import argparse
import json
import sqlite3
import time
from pathlib import Path

from playwright.sync_api import sync_playwright
from qa_shots import COOKIE, session

from cardline.pet import PLACES

# Compara o cenário isolado, para os golpes e o relógio da defesa não falsearem a prova.
CHECK = """() => {
  const { scene, W } = PET.layout;
  const draw = (t, moving) => {
    const cv = document.createElement('canvas');
    cv.width = W * 2; cv.height = 600;
    const ctx = cv.getContext('2d');
    ctx.scale(2,2); ctx.imageSmoothingEnabled = false;
    scene.ground(ctx,t,moving);
    for (const o of scene.props) if (o.obj) scene.draw(ctx,o,t,moving);
    scene.air?.(ctx,t,moving);
    return cv.toDataURL();
  };
  const ways = petRoad(W, PET.layout.key), survival = PET_SURVIVAL.has(PET.layout.key), fort = PET_FORTS.has(PET.layout.key);
  return {
    still: draw(3,false) === draw(9,false),
    live: draw(3,true) !== draw(9,true),
    tall: PET_H === 300 && W === 188,
    fits: document.documentElement.scrollWidth <= innerWidth,
    canvas: PET_DRAW_ERR.size === 0,
    walk: scene.path({x:75,y:125},{x:20,y:125}).length > 0,
    routes: survival ? ways.bent && ways.lanes.length === 16 : !fort || ways.lanes.length === 4 && ways.lanes.every(l => l.mouth),
    homes: scene.homes.length >= 6,
  };
}"""

# Cada atividade com lugar marcado, em cada peça que serve a ela. O sorteio é fixo, para a prova escolher o alvo.
VISIT = """() => {
  const { props, W } = PET.layout, tick = PET.tick, random = Math.random, out = [];
  const before = props.map(o => [o, o.arrivedAt, o.sippedAt, o.pickedUntil, o.startled, o.tuggedAt]);
  try {
    for (const [act, kinds] of Object.entries(PET_ACT_SPOTS)) {
      const near = props.filter(o => kinds?.includes(o.kind) && !o.decor);
      near.forEach((o, i) => {
        const a = {x:82, y:124, habits:{acts:{[act]:1}}}, rolls = [0, .5, .5, (i + .5) / near.length];
        Math.random = () => rolls.shift() ?? .5;
        petPlan(a, W);
        const plan = a.plan, target = plan?.prop;
        for (let n = 0; n < 650 && a.plan?.phase === 'go'; n++) { PET.tick++; petStep(a, W, true); }
        const there = a.plan?.phase === 'do' && target === o && Math.hypot(a.x - plan.x, a.y - plan.y) < 3;
        let gesture;
        for (let n = 0; n < 4; n++) { PET.tick++; gesture = petStep(a, W, true); }
        petStep(a, W, false);  // a luta interrompe: ele larga a peça na hora
        out.push([act, o.kind, there && !!gesture?.pose && !a.plan]);
      });
    }
    return out;
  } finally {
    for (const [o, arrivedAt, sippedAt, pickedUntil, startled, tuggedAt] of before) Object.assign(o, {arrivedAt, sippedAt, pickedUntil, startled, tuggedAt});
    PET.tick = tick; Math.random = random;
  }
}"""

# No meio da viagem, a primeira bola do Kraken cruza o topo do arco. Só depois vem a mancha.
INK = """() => {
  const cv = document.createElement('canvas');
  cv.width = 160; cv.height = 100;
  const c = cv.getContext('2d');
  const o = {key:'kraken', src:[20,60], s:1, k:petBossK('kraken')};
  const targets = [{x:120,y:60,m:[120,60],at:.5}];
  const alpha = (x,y) => c.getImageData(x,y,1,1).data[3];
  petBossMoveDraw(c,o,targets,.35,0,'air');
  const arc = alpha(70,50) && !alpha(120,60);
  c.clearRect(0,0,160,100);
  petBossMoveDraw(c,o,targets,.5,0,'air');
  return !!arc && !!alpha(120,60);
}"""


def put(root: Path, place: str):
    """Leva os bichinhos do banco de teste para o lugar, descansados. Só mexe na pasta do QA."""
    con = sqlite3.connect(next(root.rglob("cardline.db")), timeout=20)
    now = time.time()
    with con:
        for pet, state in con.execute("SELECT id, state FROM pets").fetchall():
            state = json.loads(state) | {"food": 95, "energy": 95, "joy": 95, "clean": 95, "health": 100.0, "place": place, "at": now, "trip": None}
            con.execute("UPDATE pets SET state = ?, place = ?, updated_at = ? WHERE id = ?", (json.dumps(state), place, int(now), pet))
    con.close()


def run(root: Path, places, widths):
    token, url = session(root, "boss")
    failed = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        for place in places:
            put(root, place)
            out = root / "scenes" / place
            out.mkdir(parents=True, exist_ok=True)
            for width in widths:
                context = browser.new_context(
                    viewport={"width": width, "height": 970},
                    reduced_motion="reduce" if width == 320 else "no-preference",
                )
                context.add_cookies([{"name": COOKIE, "value": token, "url": url}])
                page = context.new_page()
                errors = []
                page.on("pageerror", lambda e, log=errors: log.append(str(e)))
                page.goto(url + "/#/inicio/bichinho", wait_until="domcontentloaded")
                page.wait_for_function("key => PET.layout?.key === key && !!PET.layout.scene", arg=place, timeout=20000)
                result = page.evaluate(CHECK)
                if place == "praia" and width != 320:
                    result["ink"] = page.evaluate(INK)
                visits = [] if width == 320 else page.evaluate(VISIT)  # em 320 a prova é a cena parada
                bad = [k for k, v in result.items() if not v] + [f"{act}:{kind}" for act, kind, ok in visits if not ok] + errors
                page.locator("#pet-scene").screenshot(path=out / f"{width}.png")
                print(place, width, bad or f"ok, {len(visits)} interações", flush=True)
                failed += [(place, width, x) for x in bad]
                context.close()
        browser.close()
    assert not failed, failed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("root", type=Path)
    parser.add_argument("--place", default="todas", help="um lugar, vários com vírgula ou todas")
    parser.add_argument("--telas", default="390,320,1200")
    opt = parser.parse_args()
    run(opt.root, sorted(PLACES) if opt.place == "todas" else opt.place.split(","), [int(w) for w in opt.telas.split(",")])
