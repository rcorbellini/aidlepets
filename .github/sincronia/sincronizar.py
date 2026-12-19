"""Traz da main do Cardline o módulo de pets (as regras de `caminhos.txt`) para este repositório, no mesmo lugar.

    python3 .github/sincronia/sincronizar.py --origem PASTA_DO_CARDLINE --destino . --resumo resumo.md

O que casa com as regras fica igual ao do Cardline: o arquivo novo entra, o que mudou é trocado e o que sumiu de lá some
daqui. O `.github/` do Cardline não vem (a esteira daqui é a mesma, adaptada), mas quando ele muda o PR avisa. O resto deste repositório (o README, a licença, a esteira em `.github/`) a sincronia não toca. Quando algum arquivo
do bichinho muda, o `cardline.ref` passa a apontar o commit do Cardline de onde ele veio: é o núcleo (o servidor, o banco,
as contas, a página) que a esteira monta junto com os pets (`montar.py`). Com `--forcar`, o `cardline.ref` sobe mesmo sem
mudança nos pets (para testar os pets contra o núcleo novo). Sai com 0 e escreve "mudou=sim" ou "mudou=nao" em
`$GITHUB_OUTPUT`.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from caminhos import files, rules  # noqa: E402

REF = Path(".github/sincronia/cardline.ref")
# a árvore do `.github/` do Cardline na última sincronia: a esteira de lá é adaptada à mão aqui, então mudou, avisa no PR
ESTEIRA = Path(".github/sincronia/esteira-cardline.tree")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--origem", type=Path, required=True, help="o clone do Cardline")
    p.add_argument("--destino", type=Path, default=Path("."), help="este repositório")
    p.add_argument("--resumo", type=Path, help="onde escrever o resumo em Markdown (o corpo do PR)")
    p.add_argument("--forcar", action="store_true", help="sobe o cardline.ref mesmo sem mudança nos pets")
    a = p.parse_args()
    src, dst = a.origem.resolve(), a.destino.resolve()
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=src, check=True, capture_output=True, text=True).stdout.strip()
    title = subprocess.run(["git", "log", "-1", "--format=%s", "HEAD"], cwd=src, check=True, capture_output=True,
                           text=True).stdout.strip()
    pats = rules(dst / ".github/sincronia/caminhos.txt")
    theirs, ours = files(src, pats), files(dst, pats)

    added = sorted(k for k in theirs if k not in ours)
    changed = sorted(k for k in theirs if k in ours and theirs[k].read_bytes() != ours[k].read_bytes())
    removed = sorted(k for k in ours if k not in theirs)
    for k in added + changed:
        target = dst / k
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(theirs[k], target)
    for k in removed:
        (dst / k).unlink()
        parent = (dst / k).parent
        while parent != dst and parent.is_dir() and not any(parent.iterdir()):
            parent.rmdir()
            parent = parent.parent

    tree = subprocess.run(["git", "rev-parse", "HEAD:.github"], cwd=src, capture_output=True, text=True).stdout.strip()
    old_tree = (dst / ESTEIRA).read_text().strip() if (dst / ESTEIRA).exists() else ""
    esteira = bool(tree) and tree != old_tree
    if esteira:
        (dst / ESTEIRA).write_text(tree + "\n")

    old = (dst / REF).read_text().strip() if (dst / REF).exists() else ""
    moved = bool(added or changed or removed or esteira)
    if (moved or a.forcar) and old != sha:
        (dst / REF).write_text(sha + "\n")
    mudou = moved or (a.forcar and old != sha)

    lines = [f"Traz o módulo de pets da main do Cardline no commit `{sha[:7]}` ({title}).", "",
             f"- Entraram: {len(added)}", f"- Mudaram: {len(changed)}", f"- Saíram: {len(removed)}",
             f"- O núcleo que a esteira monta junto: `{old[:7] or 'nenhum'}` → `{sha[:7]}`" if mudou and old != sha else
             "- O núcleo que a esteira monta junto não mudou", ""]
    if esteira:
        lines += ["**A esteira do Cardline mudou** (o `.github/` de lá): a daqui é a mesma, adaptada à montagem, e não vem pela "
                  "sincronia. Antes do merge, leve a mudança para o `.github/workflows/` daqui "
                  "([o histórico de lá](https://github.com/rcorbellini/Cardline/commits/main/.github)).", ""]
    for name, group in (("Entraram", added), ("Mudaram", changed), ("Saíram", removed)):
        if group:
            shown = group[:300]
            lines += [f"<details><summary>{name} ({len(group)})</summary>", ""] + [f"- `{k}`" for k in shown]
            if len(group) > len(shown):
                lines.append(f"- … e mais {len(group) - len(shown)}")
            lines += ["", "</details>", ""]
    text = "\n".join(lines) + "\n"
    if a.resumo:
        a.resumo.write_text(text, encoding="utf-8")
    print(text)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"mudou={'sim' if mudou else 'nao'}\nsha={sha}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
