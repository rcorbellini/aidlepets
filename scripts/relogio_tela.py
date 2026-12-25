"""Abre o app do relógio (`relogio/`) no navegador, em 416 × 416, jogando num servidor de QA, e fotografa cada tela.

As páginas, o lado do celular e a conversa entre os dois (o ZML) são os de verdade; só o Zepp OS é de mentira
(`relogio/test/tela/zos.js`). O pedido sai para https://aidlepets.com, como no aparelho, e aqui cai no servidor de teste.

    uv run --no-sync --with playwright python scripts/relogio_tela.py <arquivo com o token> <pasta das fotos> --port 8791
"""

import argparse
import functools
import http.server
import threading
import urllib.error
import urllib.request
from pathlib import Path

from playwright.sync_api import Page, Route, TimeoutError, sync_playwright

ROOT = Path(__file__).resolve().parents[1] / "relogio"


class Files(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        if path.startswith("/zml/"):  # o pacote exporta os caminhos sem a pasta nem a extensão
            return str(ROOT / "node_modules/@zeppos/zml/dist" / (path[5:].split("?")[0] + ".js"))
        return super().translate_path(path)

    def log_message(self, *args: object) -> None:
        pass


def serve() -> str:
    web = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Files, directory=str(ROOT)))
    threading.Thread(target=web.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{web.server_port}"


def open_watch(play, token: str, port: int) -> tuple[Page, list[str]]:
    """O relógio aberto no mapa, e a lista (viva) dos erros que a página soltar."""
    browser = play.chromium.launch(channel="chrome", args=["--disable-web-security"])  # o app Zepp não tem CORS
    page = browser.new_page(viewport={"width": 416, "height": 416})
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type in ("error", "warning") else None)

    def game(route: Route) -> None:
        req = route.request
        ask = urllib.request.Request(req.url.replace("https://aidlepets.com", f"http://127.0.0.1:{port}"), method=req.method,
                                     data=req.post_data_buffer, headers={k: v for k, v in req.headers.items() if k in ("authorization", "content-type")})
        try:
            with urllib.request.urlopen(ask, timeout=30) as r:
                status, body = r.status, r.read()
        except urllib.error.HTTPError as e:
            status, body = e.code, e.read()
        route.fulfill(status=status, body=body, headers={"content-type": "application/json", "access-control-allow-origin": "*"})

    page.route("https://aidlepets.com/**", game)
    page.add_init_script(f"window.TOKEN = {token!r}")
    page.goto(serve() + "/test/tela/index.html")
    return page, errors


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("token", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--port", type=int, default=8791)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as play:
        page, errors = open_watch(play, args.token.read_text().strip(), args.port)
        shot = lambda name: page.screenshot(path=args.out / f"{name}.png", omit_background=True)
        try:
            page.wait_for_function("window.getApp?.()?._options.globalData.state", timeout=8000)
        except TimeoutError:
            shot("falha")
            raise SystemExit(f"o mapa não abriu: {errors}") from None
        page.wait_for_timeout(1500)
        shot("mapa")
        print("o mapa pesou", page.evaluate("BYTES"), "bytes no Bluetooth")
        for name, nth in (("comida", 0), ("eventos", 1), ("lugares", 2)):
            page.locator("#pagina button").nth(nth).click()
            page.wait_for_function("document.querySelector('#pagina').textContent.length > 30 && !document.querySelector('#pagina').textContent.includes('Carregando')", timeout=8000)
            shot(name)
            height = page.evaluate("document.querySelector('#pagina').scrollHeight")
            for i, y in enumerate(range(300, height - 300, 300), 2):
                page.evaluate("y => { document.querySelector('#pagina').scrollTop = y }", y)
                shot(f"{name}-{i}")
            page.evaluate("voltar()")
            page.wait_for_timeout(600)
        print("erros:", errors or "nenhum")


if __name__ == "__main__":
    main()
