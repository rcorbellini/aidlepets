"""A luta de um chefão no servidor de QA, quadro a quadro: o evento do lugar, a Reunião dos Filhos ou a Rainha das Doze.

    uv run -q --with playwright python scripts/qa_chefao.py PASTA_DO_QA vulcao
    uv run -q --with playwright python scripts/qa_chefao.py PASTA_DO_QA praia --golpe tinta --recorte 130
    uv run -q --with playwright python scripts/qa_chefao.py PASTA_DO_QA bosque --momento --saida raizes.gif
    uv run -q --with playwright python scripts/qa_chefao.py PASTA_DO_QA cidadela --tipo rainha --cabecas grifo,kraken,ent --fase 2
    uv run -q --with playwright python scripts/qa_chefao.py PASTA_DO_QA praca --tipo reuniao --segundos 3,8,14,20

Chama o chefão pelo painel do dono, leva os bichinhos do banco de teste para lá e anda o relógio da rodada na mão. Sem `--golpe`,
`--momento` nem `--segundos`, saem oito quadros espalhados pela rodada. O `--golpe` vai do preparo ao estouro: onda, tinta, sopro,
raio, pisao, lingua, gelo, ferrao, escuro, raiz, arrancada ou some. O que esta rodada não tem vira erro, com a lista do que ela tem.
Com `--cabecas`, a Rainha entra com a da frente e as duas de trás que você pedir, só na página. Em .png é a folha, com os quadros
lado a lado; em .gif, a luta andando. A pasta do QA precisa de um bichinho nascido, e as sessões de chefão dela são apagadas.
"""

import argparse
import base64
import io
import json
import re
import sqlite3
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
from qa_scene import put
from qa_shots import COOKIE, session

FREEZE = "() => { clearInterval(PET.timer); PET.timer = 1; window.qaTime = 0; petDefTime = () => window.qaTime; petLive = () => false; loadDefense = async () => {}; }"
CLOCK = "Date.prototype.getUTCHours = () => %d"
# A vida no meio da fase pedida e, com as cabeças trocadas, o golpe de quem está na frente.
SETUP = """([phase, head]) => {
  const rp = PET.def.data.replay = structuredClone(PET.def.data.replay);
  if (phase) for (const bro of rp.bros) for (const at of bro.track) at[3] = [0, 90, 50, 20][phase];
  if (head) { rp.bros[0].key = head; rp.moments = rp.moments_bro = []; }
}"""
WHEN = """([blow, moment]) => {
  const rp = PET.def.data.replay, hits = (rp.hits || []).filter(h => h[0] > 1), all = [...(rp.moments || []), ...(rp.moments_bro || []).map(m => m.slice(1))];
  return moment ? (all[0] ? [all[0][0]] : ['sem momento nesta rodada']) : (hits.find(h => h[2] === blow) || [`esta rodada tem: ${[...new Set(hits.map(h => h[2]))].join(', ')}`]).slice(0, 1);
}"""
# Quatro quadros antes de cada foto: os efeitos nascem no tempo deles. Num salto de tempo, os três da Reunião já entram no lugar.
FRAME = """t => {
  if (Math.abs(t - window.qaTime) > 1) PET.reuApart = null;
  for (const back of [3, 2, 1, 0]) { window.qaTime = Math.max(0, t - back * .125); PET.tick++; petFrame(); }
  const l = PET.def.reuFrame?.L?.[0];
  return [document.querySelector('#pet-scene').toDataURL(), l ? [l.fx, l.fy] : [94, 170]];
}"""


def fresh(root: Path) -> None:
    """Apaga as sessões de chefão do banco de teste: a de antes fecharia o horário da nova."""
    con = sqlite3.connect(next(root.rglob("cardline.db")), timeout=20)
    with con:
        con.execute("DELETE FROM pet_sessions")
    con.close()


def run(a) -> None:
    token, url = session(a.root, "boss")
    fresh(a.root)
    put(a.root, a.lugar)
    errors, frames = [], []
    heads = a.cabecas.split(",") if a.cabecas else []

    def scene(route) -> None:  # sem a neve do Natal e, na Rainha, com as cabeças pedidas
        got = route.fetch()
        data = got.json() | {"natal": None}
        queen = (((data.get("pet") or {}).get("scene") or {}).get("boss") or {}).get("queen")
        if queen and heads:
            n = a.fase or 1
            queen |= {"heads": heads[1:n] + heads[:1] + heads[n:], "phase": n}
        route.fulfill(response=got, json=data)

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        context = browser.new_context(viewport={"width": a.largura, "height": 970}, device_scale_factor=2, reduced_motion="reduce" if a.calmo else "no-preference")
        context.add_cookies([{"name": COOKIE, "value": token, "url": url}])
        context.add_init_script(CLOCK % (1 if a.noite else 13))
        called = context.request.post(url + "/api/admin/chefoes", data={"kind": a.tipo, "place": a.lugar, "minutes": 60})
        assert called.ok, json.loads(called.text()).get("detail")
        page = context.new_page()
        page.route(re.compile(r"/api/pet($|\?)"), scene)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url + "/#/inicio/bichinho", wait_until="domcontentloaded")
        page.wait_for_function("k => PET.layout?.key === k && PET.def?.place === k && !!PET.def.data.replay?.bros", arg=a.lugar, timeout=60000)
        page.wait_for_timeout(2500)  # as folhas do chefão chegam com a cena
        page.wait_for_function("() => [...PET.actors.values()].every(a => petRig.painted(a.sprite))", timeout=60000)
        page.evaluate(FREEZE)
        page.evaluate(SETUP, [a.fase, heads[0] if heads else None])
        if a.golpe or a.momento:
            at = page.evaluate(WHEN, [a.golpe, a.momento])[0]
            assert not isinstance(at, str), at
            steps = (-.6, -.3, -.1, .05, .2, .4, .7, 1.2) if a.golpe else (-.8, -.3, .2, .8, 1.6, 3, 5, 8)
            times = [at + q for q in steps]
        else:
            times = a.segundos or [2 + i * 5 for i in range(8)]
        if a.saida.suffix == ".gif":  # o filme cobre do primeiro ao último quadro, oito por segundo
            times = [times[0] + i / 8 for i in range(round((times[-1] - times[0]) * 8) + 1)]
        for t in times:
            raw, (cx, cy) = page.evaluate(FRAME, max(0, t))
            frame = Image.open(io.BytesIO(base64.b64decode(raw.split(",")[1]))).convert("RGB")
            if a.recorte:
                k, n = frame.width / 188, a.recorte
                x, y = max(0, min(188 - n, cx - n / 2)), max(0, cy - n + 26)
                frame = frame.crop((round(x * k), round(y * k), round((x + n) * k), round((y + n) * k)))
            frames.append(frame)
        errors += page.evaluate("[...PET_DRAW_ERR]")
        browser.close()
    if a.saida.suffix == ".gif":
        frames[0].save(a.saida, save_all=True, append_images=frames[1:], duration=125, loop=0)
    else:
        w, h = frames[0].size
        sheet = Image.new("RGB", (min(len(frames), 4) * (w + 4), -(-len(frames) // 4) * (h + 4)))
        for i, frame in enumerate(frames):
            sheet.paste(frame, (i % 4 * (w + 4), i // 4 * (h + 4)))
        sheet.save(a.saida)
    print(a.saida)
    assert not errors, errors


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("root", type=Path, help="pasta do servidor de QA")
    p.add_argument("lugar")
    p.add_argument("--tipo", choices=("evento", "reuniao", "rainha"), default="evento")
    p.add_argument("--golpe", help="o golpe, do preparo ao estouro")
    p.add_argument("--momento", action="store_true", help="o momento do chefão, do aviso à janela")
    p.add_argument("--segundos", type=lambda s: [float(v) for v in s.split(",")], help="os segundos da rodada, separados por vírgula")
    p.add_argument("--fase", type=int, choices=(1, 2, 3), help="inteiro, furioso ou ferido")
    p.add_argument("--cabecas", help="as da Rainha: a da frente e as duas de trás, separadas por vírgula")
    p.add_argument("--recorte", type=float, help="o lado do quadrado em volta do chefão, em unidades da cena (a largura toda tem 188)")
    p.add_argument("--largura", type=int, default=390)
    p.add_argument("--calmo", action="store_true", help='com "reduzir movimento"')
    p.add_argument("--noite", action="store_true")
    p.add_argument("--saida", type=Path, default=Path("chefao.png"))
    run(p.parse_args())
