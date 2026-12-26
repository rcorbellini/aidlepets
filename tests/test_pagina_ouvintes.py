"""O que a página desenha precisa ter quem escute: um botão sem ouvinte não dá erro nenhum, só não faz nada."""
import re
from collections import Counter
from pathlib import Path

import cardline

WEB = Path(cardline.__file__).parent / "web"


def test_the_close_button_of_every_dialog_has_a_listener():
    """O ✕ parou de fechar as janelas em 22/12/2026: o ouvinte saiu junto com o código das cartas."""
    js = (WEB / "app.js").read_text()
    assert "data-close" in js
    listener = re.search(r"\$\('#dlg'\)\.addEventListener\('click', ev => \{(.*?)\n\}\);", js, re.S)
    assert listener and "[data-close]" in listener[1] and "'dlg'" in listener[1] and ".close()" in listener[1]


def test_every_data_button_has_someone_reading_it():
    """Todo botão marcado só por um `data-…` tem um leitor nos arquivos da página."""
    js = "".join(p.read_text() for p in WEB.glob("*.js"))
    names = set()
    for tag in re.findall(r"<button\b[^>]*>", js):
        if " id=" not in tag:
            found = re.findall(r"\s(data-[a-z0-9-]+)", tag)
            if found:
                names.add(tuple(found))
    def read(name: str) -> bool:
        camel = re.sub(r"-([a-z0-9])", lambda m: m[1].upper(), name[5:])
        return f"[{name}" in js or f"dataset.{camel}" in js or f"ttribute('{name}'" in js
    dead = [group for group in names if not any(read(n) for n in group)]
    assert not dead, dead


def test_no_two_page_functions_share_a_name():
    """Duas funções com o mesmo nome não dão erro: a de baixo apaga a de cima. Foi como a língua do Sapo-rei tomou o lugar das línguas
    de fogo da Labareda, que saíam como um risco rosa no alto da cena (24/12/2026)."""
    names = [n for p in WEB.glob("*.js") for n in re.findall(r"^(?:async )?function\*? ([\w$]+)", p.read_text(), re.MULTILINE)]
    twice = [n for n, times in Counter(names).items() if times > 1]
    assert not twice, twice
