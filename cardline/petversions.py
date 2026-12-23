"""As versões do manual, do contrato das automações e do equilíbrio (23/12/2026, o dono: "Changelog e versão podia ser fechado
no momento da issue quando fecha o pacote"). Ninguém as sobe à mão: a publicação compara a cópia nova com a que está no ar e
grava o `versoes.json` só na cópia (`scripts/ci/carimbar.py`). Fora dela, no git e nos testes, a versão é `main`."""
from __future__ import annotations

import json
from pathlib import Path

FILE = Path(__file__).with_name("versoes.json")
DEV = "main"


def of(key: str) -> str:
    """A versão de `manual`, `contrato` ou `equilibrio` nesta cópia."""
    return json.loads(FILE.read_text(encoding="utf-8"))["versions"][key] if FILE.exists() else DEV
