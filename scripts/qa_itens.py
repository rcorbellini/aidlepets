"""Varre as telas em que os itens aparecem, atrás do que o olho deixa passar: o desenho esticado, o que não chegou, o que vaza da tela e o
erro de JavaScript. O item pintado só fica nítido inteiro ou em duas vezes, e uma medida solta no CSS entorta o pixel sem avisar. Precisa
do servidor de teste no ar (`scripts/qa_server.py`), com um bichinho acordado.

    uv run -q --with playwright python scripts/qa_itens.py "$SCRATCH/qa"                                       # todas, em 390, 320 e 1200 px
    uv run -q --with playwright python scripts/qa_itens.py "$SCRATCH/qa" --so bau,feira --larguras 320 --calmo

As capturas ficam em <pasta>/itens, para olhar depois. `--so` aceita o começo do nome da tela.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright
from qa_shots import COOKIE, session

WINDOWS = {"bau": "petChest()", "chocadeira": "petHatchery()",  # o que se abre numa janela, por cima
           **{f"feira-{stall}": f"petShop('{stall}')" for stall in ("quitanda", "boticario", "atelie", "ferreiro")}}
SCREENS = {"rancho": {"cuidar": "cuidar", "itens": "itens", "eventos": "eventos", **dict.fromkeys(WINDOWS, "cuidar")},  # onde ele está, a tela e a aba dela
           "praia": {"luta": "cuidar", "mapa": "mapa", "defesa": "defesa", "covil": "chefao"}}  # no rancho, estas saem vazias

CHECK = """() => {
  const open = document.querySelector('#dlg[open]'), body = document.querySelector('#dlgbody'), page = document.scrollingElement, px = v => parseFloat(v) || 0;
  const found = { n: 0, bent: new Set(), late: new Set(), out: new Set() };
  for (const el of (open || document.body).querySelectorAll('img')) {
    const box = el.getBoundingClientRect(), name = `${el.className} (em ${el.parentElement.className || el.parentElement.tagName})`;
    if (!box.width || !box.height || !el.checkVisibility()) continue;
    if (el.dataset.item) { found.late.add(el.dataset.item); continue; }
    if (!el.src.startsWith('data:image/png')) continue;  // só o que a página pinta
    const s = getComputedStyle(el), w = el.clientWidth - px(s.paddingLeft) - px(s.paddingRight), h = el.clientHeight - px(s.paddingTop) - px(s.paddingBottom);
    const kx = w / el.naturalWidth, ky = h / el.naturalHeight, fit = { contain: Math.min(kx, ky), none: 1 }[s.objectFit], whole = k => Math.abs(k - Math.round(k)) < .01 && k > .99;
    found.n++;
    if (!whole(fit ?? kx) || !whole(fit ?? ky)) found.bent.add(`${name}: o desenho de ${el.naturalWidth}×${el.naturalHeight} está em ${w.toFixed(1)}×${h.toFixed(1)}`);
    let held = false;  // o que rola ou corta dentro da própria caixa não vaza
    for (let up = el.parentElement; up && !held; up = up.parentElement) held = /auto|scroll|hidden|clip/.test(getComputedStyle(up).overflowX);
    if (!held && (box.right > innerWidth + 1 || box.left < -1)) found.out.add(name);
  }
  const wide = Math.max(page.scrollWidth - page.clientWidth, open ? open.scrollWidth - open.clientWidth : 0, open && body ? body.scrollWidth - body.clientWidth : 0);
  return { n: found.n, bent: [...found.bent], late: [...found.late], out: [...found.out], wide };
}"""
SAY = {"bent": "ESTICADO", "late": "NÃO CHEGOU", "out": "VAZA DA TELA"}


def go(page, base: str, place: str) -> None:
    """Leva o bichinho até lá. Ele pode empacar, então insiste."""
    for _ in range(12):
        if page.request.get(f"{base}/api/pet").json()["pet"]["place"] == place:
            return
        page.request.post(f"{base}/api/pet/act", data={"action": "ir", "arg": place}, headers={"Origin": base})
    print(f"Ele empacou e não foi para {place}: rode de novo.")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--larguras", type=lambda s: [int(x) for x in s.split(",")], default=[390, 320, 1200])
    ap.add_argument("--so", type=lambda s: tuple(s.split(",")), default=("",), help="o começo do nome das telas, separados por vírgula")
    ap.add_argument("--calmo", action="store_true", help="com 'reduzir movimento'")
    args = ap.parse_args()
    token, base = session(args.folder, "boss")
    out, seen, broken = args.folder / "itens", 0, 0
    out.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        for width in args.larguras:
            ctx = browser.new_context(viewport={"width": width, "height": 900}, device_scale_factor=1 if width > 900 else 2, locale="pt-BR",
                                      reduced_motion="reduce" if args.calmo else "no-preference")
            ctx.add_cookies([{"name": COOKIE, "value": token, "url": base}])
            page, errors = ctx.new_page(), []
            page.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
            page.on("console", lambda m, errors=errors: errors.append(m.text) if m.type == "error" else None)  # a cena engole o erro de um quadro e só o escreve aqui
            for place, name, tab in [(place, name, tab) for place, names in SCREENS.items() for name, tab in names.items() if name.startswith(args.so)]:
                go(page, base, place)
                page.goto(f"{base}/#/inicio/bichinho?aba={tab}")
                page.reload()
                page.wait_for_function("() => PET.actors?.get('me') && document.querySelector('.petchestico')", timeout=30000)
                page.wait_for_timeout(2500)
                if name in WINDOWS:
                    page.evaluate(f"() => {{ {WINDOWS[name]}; }}")
                    page.wait_for_selector("#dlg[open] img", timeout=15000)
                    page.wait_for_timeout(1500)
                got = page.evaluate(CHECK)
                page.screenshot(path=str(out / f"{name}-{width}.png"))
                bad = [f"{SAY[k]} {what}" for k in SAY for what in got[k]] + ([f"ROLA DE LADO {got['wide']} px"] if got["wide"] > 0 else []) + [f"ERRO {e[:300]}" for e in errors]
                errors.clear()
                seen += 1
                broken += bool(bad)
                print(f"{width:>5} {name:<16} {got['n']:>3} desenhos", "ok" if not bad else "", flush=True)
                for line in bad:
                    print("      ", line, flush=True)
            ctx.close()
        browser.close()
    print(f"{seen} telas conferidas, {broken} com problema. As capturas estão em {out}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
