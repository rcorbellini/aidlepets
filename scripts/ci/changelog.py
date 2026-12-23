"""O changelog do jogo pelos PRs (23/12/2026, o dono: "Da pra fazer um template de PR e um dos campos ser o que vai pro
changelog não?"). Cada PR diz no campo "Para o changelog" o que muda para quem joga, e a publicação junta os campos.

    python3 scripts/ci/changelog.py --conferir            # o check do PR: o campo está preenchido? (lê o evento do GitHub)
    python3 scripts/ci/changelog.py --juntar SAIDA.json   # na publicação: os campos dos PRs juntados na main

O campo é uma lista, uma mudança por linha, com `Novo:`, `Mudou:` ou `Consertado:`; ou só `nada`. O texto de um PR é dado:
nunca entra num comando, e a página o escapa. O autor pode editar o PR depois do merge: a edição que não é do dono, feita
depois do merge, deixa o campo de fora e a issue da publicação avisa.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

OWNER = "rcorbellini"
HEADING = "Para o changelog"
KINDS = ("Novo", "Mudou", "Consertado")
SINCE = "2026-12-23T16:30:29Z"  # os PRs juntados antes disto escreveram direto no bichinho-changelog.json
LINE_MAX, LINES_MAX = 600, 12
HOW = (f'Preencha o campo "## {HEADING}" do PR, uma mudança por linha ("- Novo: …", "- Mudou: …" ou "- Consertado: …"), '
       'ou escreva "nada" se quem joga não percebe a mudança.')


def field(body: str | None) -> list[str]:
    """As linhas do campo (vazia: `nada`). ValueError diz o que falta."""
    text = re.sub(r"<!--.*?(-->|\Z)", "", (body or "").replace("\r\n", "\n"), flags=re.S)
    parts = re.split(rf"^##[ \t]+{HEADING}[ \t]*$", text, flags=re.M | re.I)
    if len(parts) != 2:
        raise ValueError("O PR não tem o campo do changelog." if len(parts) < 2 else "O PR tem o campo do changelog duas vezes.")
    own = re.split(r"^(?:#{1,2}[ \t]|---|🤖)", parts[1], flags=re.M)[0]
    lines: list[str] = []
    for raw in own.splitlines():
        line = "".join(c for c in raw if c.isprintable()).strip()
        if not line:
            continue
        if re.match(r"[-*] ", line):
            lines.append(line[2:].strip())
        elif lines and raw[:1] in " \t":  # a continuação do item
            lines[-1] += " " + line
        else:
            lines.append(line)
    if not lines:
        raise ValueError("O campo do changelog está vazio.")
    if len(lines) == 1 and lines[0].rstrip(".").lower() == "nada":
        return []
    for line in lines:
        kind, sep, rest = line.partition(": ")
        if kind not in KINDS or not rest.strip():
            raise ValueError(f"Esta linha do changelog não começa por {', '.join(f'{k}:' for k in KINDS)} “{line[:80]}”")
        if len(line) > LINE_MAX:
            raise ValueError(f"Uma linha do changelog passa de {LINE_MAX} letras: “{line[:80]}…”")
    if len(lines) > LINES_MAX:
        raise ValueError(f"O changelog do PR tem {len(lines)} linhas; o máximo é {LINES_MAX}.")
    return lines


def collect(prs: list[dict]) -> list[dict]:
    """Os PRs juntados, do mais novo para o mais velho: `{pr, lines}` ou, com problema, `{pr, lines: [], problem}`."""
    out = []
    for pr in sorted((p for p in prs if p["mergedAt"] >= SINCE), key=lambda p: p["mergedAt"], reverse=True):
        item: dict = {"pr": int(pr["number"]), "lines": []}
        edited, editor = pr.get("lastEditedAt"), (pr.get("editor") or {}).get("login")
        if edited and edited > pr["mergedAt"] and editor != OWNER:
            item["problem"] = "editado"
        else:
            try:
                item["lines"] = field(pr["body"])
            except ValueError:
                item["problem"] = "campo"
        out.append(item)
    return out


QUERY = """query($owner: String!, $name: String!, $after: String) { repository(owner: $owner, name: $name) {
  pullRequests(states: MERGED, baseRefName: "main", first: 100, after: $after, orderBy: {field: UPDATED_AT, direction: DESC}) {
    pageInfo { hasNextPage endCursor }
    nodes { number body mergedAt updatedAt lastEditedAt editor { login } } } } }"""


def merged(repo: str, token: str) -> list[dict]:
    """Todo PR juntado na main de `SINCE` em diante (quem foi juntado depois também foi atualizado depois)."""
    owner, name = repo.split("/")
    out, after = [], None
    while True:
        data = json.dumps({"query": QUERY, "variables": {"owner": owner, "name": name, "after": after}}).encode()
        req = urllib.request.Request("https://api.github.com/graphql", data=data, method="POST",
                                     headers={"Authorization": f"Bearer {token}", "User-Agent": "aidlepets-esteira"})
        with urllib.request.urlopen(req, timeout=30) as r:
            got = json.loads(r.read())
        if got.get("errors"):
            raise SystemExit(f"O GitHub não devolveu os PRs: {got['errors'][0].get('message')}")
        page = got["data"]["repository"]["pullRequests"]
        out += page["nodes"]
        if not page["pageInfo"]["hasNextPage"] or page["nodes"][-1]["updatedAt"] < SINCE:
            return out
        after = page["pageInfo"]["endCursor"]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    what = p.add_mutually_exclusive_group(required=True)
    what.add_argument("--conferir", action="store_true")
    what.add_argument("--juntar", type=Path, metavar="SAIDA")
    a = p.parse_args(argv)
    if a.conferir:
        event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
        try:
            lines = field(event["pull_request"]["body"])
        except ValueError as e:
            safe = str(e).replace("%", "%25").replace("\n", " ")
            print(f"::error::{safe} {HOW}")
            return 1
        print(f"O changelog leva {len(lines)} do PR." if lines else "Nada para o changelog neste PR.")
        return 0
    found = collect(merged(os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_TOKEN"]))
    a.juntar.write_text(json.dumps(found, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(found)} PRs juntados, {sum(len(i['lines']) for i in found)} linhas de changelog.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
