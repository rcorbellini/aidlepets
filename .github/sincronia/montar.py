"""Monta, para a esteira, o código que roda: o núcleo do Cardline com os pets deste repositório por cima.

    python3 .github/sincronia/montar.py --nucleo PASTA_DO_CARDLINE --pets PASTA_DOS_PETS --saida PASTA

O núcleo (o servidor, o banco, as contas, a página, o pyproject e o uv.lock) vem do Cardline no commit do `cardline.ref`.
Tudo o que casa com `caminhos.txt` sai do núcleo e entra o deste repositório, então o que foi apagado aqui também não roda lá.
A `saida` é trocada inteira, menos a `.git` (a esteira faz um commit por montagem: a main de antes e a do PR).
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from caminhos import files, rules  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--nucleo", type=Path, required=True)
    p.add_argument("--pets", type=Path, required=True)
    p.add_argument("--saida", type=Path, required=True)
    p.add_argument("--regras", type=Path, default=Path(__file__).resolve().parent / "caminhos.txt")
    a = p.parse_args()
    out = a.saida.resolve()
    out.mkdir(parents=True, exist_ok=True)
    for child in out.iterdir():
        if child.name != ".git":
            shutil.rmtree(child) if child.is_dir() and not child.is_symlink() else child.unlink()
    pats = rules(a.regras)
    pet_core = files(a.nucleo, pats)
    n = 0
    for src in sorted(a.nucleo.rglob("*")):
        rel = src.relative_to(a.nucleo)
        if rel.parts[0] == ".git" or rel.as_posix() in pet_core or src.is_dir():
            continue
        target = out / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target, follow_symlinks=False)
        n += 1
    pets = files(a.pets, pats)
    for rel, src in pets.items():
        target = out / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)
    print(f"montagem: {n} arquivos do núcleo e {len(pets)} dos pets em {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
