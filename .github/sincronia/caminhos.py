"""As regras de `caminhos.txt`: o que é do módulo de pets. Usado pela sincronia e pela montagem da esteira."""

from __future__ import annotations

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKIP = {".git"}


def _regex(rule: str) -> re.Pattern:
    out, i = "", 0
    while i < len(rule):
        if rule.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif rule.startswith("**", i):
            out, i = out + ".*", i + 2
        elif rule[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif rule[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(rule[i]), i + 1
    return re.compile(out + r"\Z")


def rules(path: Path = HERE / "caminhos.txt") -> list[re.Pattern]:
    lines = (line.strip() for line in path.read_text(encoding="utf-8").splitlines())
    return [_regex(line) for line in lines if line and not line.startswith("#")]


def files(root: Path, pats: list[re.Pattern]) -> dict[str, Path]:
    """Os arquivos de `root` que casam com alguma regra, pelo caminho relativo (com `/`)."""
    out = {}
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if rel.parts and rel.parts[0] in SKIP or not p.is_file() or p.is_symlink():
            continue
        key = rel.as_posix()
        if any(r.match(key) for r in pats):
            out[key] = p
    return out
