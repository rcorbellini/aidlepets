"""Gera o manual do jogador do bichinho (`docs/manual-bichinho.md`) e confere se ele acompanha o jogo.

    uv run python scripts/manual_bichinho.py             # grava o arquivo
    uv run python scripts/manual_bichinho.py --conferir  # só confere: sai com 1 se o arquivo está velho

O `--conferir` olha duas coisas:
1. o arquivo está igual ao que o código gera (um número que mudou numa constante muda o manual sozinho);
2. os commits deste branch que mexeram nos módulos de cada seção (`petmanual.SECTIONS[...]["sources"]`). Cada um é uma
   regra que pode ter mudado: leia a seção e corrija o texto se precisar. É só o lembrete, não falha.

A versão do manual sai na publicação (`cardline/petversions.py`).

A rotina de publicação (`docs/operacao.md`, passo 2) pede para rodar o `--conferir` antes de publicar."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cardline import petmanual  # noqa: E402

OUT = ROOT / "docs" / "manual-bichinho.md"


def _git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout.strip()


def pending(base: str = "origin/main") -> dict[str, list[str]]:
    """As seções e os commits deste branch nos módulos delas: a regra que cada um mudou pode ter deixado o texto falso."""
    out: dict[str, list[str]] = {}
    for s in petmanual.SECTIONS:
        try:
            log = _git("log", "--no-merges", "--format=%h %s", f"{base}..HEAD", "--", *[f"cardline/{m}.py" for m in s["sources"]])
        except (subprocess.CalledProcessError, FileNotFoundError):
            return {}
        if log:
            out[s["title"]] = log.splitlines()
    return out


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--conferir", action="store_true", help="só confere se o manual está em dia com o jogo")
    a = p.parse_args()
    new = petmanual.markdown()
    old = OUT.read_text() if OUT.exists() else None
    rel = OUT.relative_to(ROOT)
    if not a.conferir:
        if new != old:
            OUT.write_text(new)
            print(f"{rel} gravado. Revise o diff antes do commit.")
        else:
            print(f"{rel} em dia.")
        return 0
    bad = 0
    if new != old:
        print(f"{rel} está velho: o texto ou um número do jogo mudou. Revise as seções e rode "
              "scripts/manual_bichinho.py.")
        bad = 1
    todo = pending()
    if todo:
        print("Este branch mexeu no jogo. Confira se estas seções ainda dizem a verdade:")
        for title, commits in todo.items():
            print(f"\n  {title}")
            for c in commits[:8]:
                print(f"    {c}")
            if len(commits) > 8:
                print(f"    … e mais {len(commits) - 8}")
        print("\nCorrija o que ficou falso em cardline/petmanual.py e rode scripts/manual_bichinho.py.")
    if not bad:
        print(f"{rel} em dia com o código.")
    return bad


if __name__ == "__main__":
    raise SystemExit(main())
