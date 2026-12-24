"""O computador largo (1600 px ou mais): cada parte do conteúdo tem o seu lugar nas três colunas."""

import re
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent / "cardline" / "web"


def test_every_content_part_has_its_place_in_the_three_columns_with_the_chat():
    # nas três colunas o #pet-content é `display: contents`: quem fica sem lugar cai na primeira vaga da grade e empurra a
    # cena (foi o que o chat fez, 23/12/2026)
    content = re.search(r'<div id="pet-content">(.+?)</div></div>', (WEB / "app.js").read_text())[1]
    parts = set(re.findall(r'id="([\w-]+)"', content)) - {"pet-diary-feedback"}  # só para o leitor de tela, não ocupa espaço
    assert {"pet-side", "pet-bar", "pet-chat-body", "pet-pane"} <= parts
    css = (WEB / "campo.css").read_text()
    place = {i: re.search(rf"\.pettallwide:not\(\.pet-talent-open\) #{i} {{ grid-column: (\d); grid-row: (\d)", css) for i in parts}
    assert not [i for i, m in place.items() if not m]
    cells = [m.groups() for m in place.values()]
    assert len(set(cells)) == len(cells)  # duas partes no mesmo lugar ficariam uma por cima da outra
    assert place["pet-chat-body"][1] == place["pet-bar"][1] == place["pet-pane"][1]  # o conteúdo todo na coluna da direita
