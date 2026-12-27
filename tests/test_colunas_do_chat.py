"""O computador largo (1600 px ou mais): cada parte do conteúdo tem o seu lugar ao lado da cena."""

import re
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent / "cardline" / "web"


def test_every_content_part_has_its_place_beside_the_scene():
    # no computador o #pet-content é `display: contents`: quem fica sem lugar cai na primeira vaga da grade e empurra a
    # cena (foi o que o chat fez, 23/12/2026). O diálogo fica fora da grade.
    app = (WEB / "app.js").read_text()
    content = re.search(r'<div id="pet-content">(.+?)</div></div>\';', app, re.S)[1]
    parts = {"#" + i for i in re.findall(r'id="([\w-]+)"', content)} | {".petcol"}
    assert parts == {"#pet-side", ".petcol", "#pet-tree", "#pet-diary-feedback"}
    assert '<dialog id="pet-chat-body"' in app
    assert 'aria-haspopup="dialog" aria-controls="pet-chat-body"' in app
    wide = (WEB / "campo.css").read_text().split("/* ---- o computador largo")[1].split("/* ---- a raridade no caderno")[0]
    rows = {p: re.search(rf"\.pettallwide {re.escape(p)} {{[^}}]*grid-row: (\d)", wide)[1] for p in parts | {"#pet-top"}}
    assert rows["#pet-side"] == rows["#pet-top"] == rows[".petcol"]  # a ficha, a cena e as colunas na mesma linha
    assert rows["#pet-tree"] > rows["#pet-top"]  # a árvore dos talentos embaixo, sem tirar a ficha do lugar
    assert "pet-talent-open" not in wide


def test_chat_stays_available_during_travel_without_preview():
    app = (WEB / "app.js").read_text()
    assert "data-chat-preview" not in app and "data-chat-dismiss" not in app
    for function in ("petUnderHtml", "petTallOverHtml"):
        body = app.split(f"function {function}(", 1)[1].split("\n}", 1)[0]
        assert "chat ? petChatLine(" in body
    opening = app.split("function petChatOpen()", 1)[1].split("\n}", 1)[0]
    assert ".showModal()" in opening and "petGo(" not in opening
