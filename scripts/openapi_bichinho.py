"""Gera o contrato das automações do bichinho (`docs/openapi-bichinho.json`) a partir do código (`cardline/petopenapi.py`).

    uv run python scripts/openapi_bichinho.py             # grava o arquivo
    uv run python scripts/openapi_bichinho.py --conferir  # só confere: sai com 1 se o arquivo está velho

O arquivo é o que o `GET /api/pet/openapi` serve, guardado no git para o diff mostrar o que mudou no contrato. A
rotina de publicação (`docs/operacao.md`) pede para rodar o `--conferir` e revisar o texto antes de publicar."""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cardline import petopenapi  # noqa: E402
from cardline.config import Settings  # noqa: E402
from cardline.server import create_app  # noqa: E402

OUT = ROOT / "docs" / "openapi-bichinho.json"


def render() -> str:
    """O contrato como o servidor o serve, em JSON estável (as chaves em ordem)."""
    app = create_app(Settings(root=Path(tempfile.mkdtemp()), admin_email="contrato@cardline.invalid"))
    return json.dumps(petopenapi.spec(app), ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--conferir", action="store_true", help="só confere se o arquivo está em dia")
    a = p.parse_args()
    new = render()
    old = OUT.read_text() if OUT.exists() else None
    if new == old:
        print(f"{OUT.relative_to(ROOT)} em dia.")
        return 0
    if a.conferir:
        print(f"{OUT.relative_to(ROOT)} está velho: o contrato mudou. Revise o texto em cardline/petopenapi.py e "
              "rode scripts/openapi_bichinho.py.")
        return 1
    OUT.write_text(new)
    print(f"{OUT.relative_to(ROOT)} gravado. Revise o diff antes do commit.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
