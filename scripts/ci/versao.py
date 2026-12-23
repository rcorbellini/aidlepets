"""A versão de cada publicação (pedido do dono, 22/12/2026): os PRs e as issues entram na milestone aberta, e quando a
esteira Publicar põe um commit no ar, esta rotina monta a release com o que a milestone levou, fecha a milestone e abre a
próxima.

As versões se chamam `v1`, `v2`, `v3`…: o título da milestone é o nome da tag e da release. A release aponta para o commit
publicado, não para a main de agora.

O que entra na release:

- o PR juntado cujo merge já está no commit publicado (um PR juntado enquanto a publicação rodava fica para a próxima);
- a issue fechada como feita.

O que ainda está aberto na milestone (um PR, uma issue) passa para a próxima, para a milestone fechada só guardar o que
foi para o ar. PR fechado sem merge e issue fechada como "não vai ser feita" ficam onde estão, fora da release. As issues
de publicação (a etiqueta `publicar` ou o título `[publicar]`) nunca contam.

Roda na máquina do GitHub, no job "Fechar a versão" da `.github/workflows/publicar.yml`, só quando a publicação trocou a
versão no ar. Não toca na produção: só fala com a API do GitHub. Na mão, `--ensaio` mostra o que faria sem mudar nada:
`GITHUB_TOKEN=... GITHUB_REPOSITORY=rcorbellini/aidlepets python3 scripts/ci/versao.py COMMIT --ensaio`.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

VERSION_RE = re.compile(r"^v(\d+)$")
PUBLISH_LABEL = "publicar"
DESCRIPTION = ("A versão que vai para o ar na próxima publicação. A publicação pela issue [publicar] fecha esta milestone, "
               "monta a release com os PRs e as issues dela e abre a próxima.")


# --- As regras (sem rede: os testes conferem estas) ------------------------------------------------------------------------

def version_number(title: str) -> int | None:
    """O número da versão pelo título da milestone (`v12` → 12); outro título não é versão."""
    m = VERSION_RE.match((title or "").strip())
    return int(m.group(1)) if m else None


def next_title(titles: list[str]) -> str:
    """O título da próxima versão: uma acima da maior que já existe, aberta ou fechada."""
    numbers = [n for n in (version_number(t) for t in titles) if n is not None]
    return f"v{max(numbers, default=0) + 1}"


def current_milestone(milestones: list[dict]) -> dict | None:
    """A milestone aberta que esta publicação fecha: a versão aberta de menor número (as outras abertas são para depois)."""
    versions = [m for m in milestones if m.get("state") == "open" and version_number(m.get("title", "")) is not None]
    return min(versions, key=lambda m: version_number(m["title"])) if versions else None


def is_publish_issue(item: dict) -> bool:
    labels = {(lb.get("name") or "") for lb in item.get("labels", [])}
    return PUBLISH_LABEL in labels or (item.get("title") or "").startswith("[publicar]")


def sort_items(items: list[dict], shipped: set[int]) -> tuple[list[dict], list[dict], list[dict]]:
    """Separa os itens da milestone em (os PRs que foram para o ar, as issues feitas, o que passa para a próxima).

    `shipped` são os números dos PRs juntados cujo merge está no commit publicado (a rotina confere pela API).
    """
    prs, issues, move = [], [], []
    for item in sorted(items, key=lambda i: i["number"]):
        if is_publish_issue(item):
            continue
        if "pull_request" in item:
            merged = bool((item["pull_request"] or {}).get("merged_at"))
            if merged and item["number"] in shipped:
                prs.append(item)
            elif merged or item.get("state") == "open":  # juntado depois do commit publicado, ou ainda aberto
                move.append(item)
        elif item.get("state") == "closed":
            if item.get("state_reason") in (None, "completed"):
                issues.append(item)
        else:
            move.append(item)
    return prs, issues, move


def release_notes(title: str, commit: str, repo: str, prs: list[dict], issues: list[dict], previous_tag: str | None,
                  milestone_url: str) -> str:
    """O texto da release: o commit no ar, os PRs, as issues e a comparação com a versão anterior."""
    server = "https://github.com"
    lines = [f"A versão **{title}** está no ar no aidlepets.com com o commit "
             f"[`{commit[:7]}`]({server}/{repo}/commit/{commit}).", ""]
    if prs:
        lines += ["## PRs", ""] + [f"- {p['title']} (#{p['number']})" for p in prs] + [""]
    if issues:
        lines += ["## Issues", ""] + [f"- {i['title']} (#{i['number']})" for i in issues] + [""]
    if not prs and not issues:
        lines += ["Nenhum PR nem issue na milestone desta versão.", ""]
    lines.append(f"Milestone: {milestone_url}")
    if previous_tag:
        lines.append(f"O que mudou desde a {previous_tag}: {server}/{repo}/compare/{previous_tag}...{title}")
    return "\n".join(lines) + "\n"


# --- A API do GitHub ---------------------------------------------------------------------------------------------------------

class GitHub:
    def __init__(self, repo: str, token: str, dry: bool = False):
        self.repo, self.token, self.dry = repo, token, dry

    def call(self, method: str, path: str, body: dict | None = None):
        if self.dry and method != "GET":
            print(f"[ensaio] {method} {path} {json.dumps(body or {}, ensure_ascii=False)}")
            return {"number": 0, "html_url": "(ensaio)", "title": (body or {}).get("title", "")}
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(f"https://api.github.com/repos/{self.repo}{path}", data=data, method=method,
                                     headers={"Authorization": f"Bearer {self.token}",
                                              "Accept": "application/vnd.github+json",
                                              "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "aidlepets-esteira"})
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            return json.loads(raw) if raw else None

    def pages(self, path: str, limit: int = 20) -> list:
        out = []
        for page in range(1, limit + 1):
            got = self.call("GET", f"{path}{'&' if '?' in path else '?'}per_page=100&page={page}")
            out += got
            if len(got) < 100:
                break
        return out

    def contains(self, sha: str, commit: str) -> bool:
        """O merge `sha` está no commit publicado?"""
        status = self.call("GET", f"/compare/{sha}...{commit}").get("status")
        return status in ("ahead", "identical")

    def latest_tag(self) -> str | None:
        try:
            return self.call("GET", "/releases/latest").get("tag_name")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            raise


def close_version(gh: GitHub, commit: str) -> dict:
    """Monta a release da milestone aberta, abre a próxima e fecha a atual. Devolve o que fez."""
    milestones = gh.pages("/milestones?state=all")
    titles = [m["title"] for m in milestones]
    current = current_milestone(milestones)
    if current is None:  # ninguém abriu a versão: esta publicação vira uma versão vazia
        current = gh.call("POST", "/milestones", {"title": next_title(titles), "description": DESCRIPTION})
        titles.append(current["title"])
        print(f"Não havia milestone aberta: abri a {current['title']} para esta publicação.")
    title = current["title"]
    try:
        gh.call("GET", f"/releases/tags/{title}")
        raise SystemExit(f"Já existe a release {title}: feche ou renomeie a milestone e rode de novo.")
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise

    items = gh.pages(f"/issues?milestone={current['number']}&state=all") if current["number"] else []
    shipped = set()
    for item in items:
        if (item.get("pull_request") or {}).get("merged_at") and not is_publish_issue(item):
            sha = gh.call("GET", f"/pulls/{item['number']}").get("merge_commit_sha")
            if sha and gh.contains(sha, commit):
                shipped.add(item["number"])
    prs, issues, move = sort_items(items, shipped)

    # a próxima: a versão aberta logo acima (alguém já pode tê-la aberto), ou uma nova acima de todas
    following = current_milestone([m for m in milestones if m.get("number") != current["number"]])
    if following is not None:
        following_title = following["title"]
    else:
        following_title = next_title(titles)
        following = gh.call("POST", "/milestones", {"title": following_title, "description": DESCRIPTION})
    for item in move:
        gh.call("PATCH", f"/issues/{item['number']}", {"milestone": following["number"]})

    previous = gh.latest_tag()
    body = release_notes(title, commit, gh.repo, prs, issues, previous, current.get("html_url", ""))
    release = gh.call("POST", "/releases", {"tag_name": title, "target_commitish": commit, "name": title, "body": body,
                                            "make_latest": "true"})
    gh.call("PATCH", f"/milestones/{current['number']}", {"state": "closed"})
    return {"versao": title, "release": release.get("html_url", ""), "proxima": following_title, "prs": len(prs),
            "issues": len(issues), "passaram": [i["number"] for i in move], "body": body}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("commit", help="o commit que a publicação pôs no ar (40 caracteres)")
    parser.add_argument("--ensaio", action="store_true", help="mostra o que faria, sem mudar nada no GitHub")
    args = parser.parse_args(argv)
    if not re.fullmatch(r"[0-9a-f]{40}", args.commit):
        print("::error::O commit precisa ter os 40 caracteres do SHA.")
        return 2
    gh = GitHub(os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_TOKEN"], dry=args.ensaio)
    done = close_version(gh, args.commit)
    print(done["body"])
    moved = ", ".join(f"#{n}" for n in done["passaram"]) or "nada"
    print(f"Versão {done['versao']}: {done['prs']} PRs e {done['issues']} issues. Passou para a {done['proxima']}: {moved}.")
    if os.environ.get("GITHUB_OUTPUT") and not args.ensaio:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"versao={done['versao']}\nrelease={done['release']}\nproxima={done['proxima']}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
