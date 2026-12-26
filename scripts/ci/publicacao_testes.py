"""Reaproveita o check Testes do push na main para o commit que vai ao ar.

O resultado da consulta vale somente para esse SHA. Sem confirmação da CI, a publicação
roda a suíte na cópia, como na publicação manual. Uma falha confirmada impede a troca.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time


def api(path: str) -> dict:
    return json.loads(subprocess.check_output(["gh", "api", path], text=True))


def status(repo: str, sha: str) -> str:
    runs = api(f"repos/{repo}/actions/workflows/testes.yml/runs?branch=main&event=push&head_sha={sha}")["workflow_runs"]
    exact = [r for r in runs if r["head_sha"] == sha and r["head_branch"] == "main" and r["event"] == "push"]
    if not exact:
        return "ausente"
    run = max(exact, key=lambda r: (r["run_number"], r["run_attempt"]))
    jobs = api(f"repos/{repo}/actions/runs/{run['id']}/attempts/{run['run_attempt']}/jobs?per_page=100")["jobs"]
    check = [j for j in jobs if j["name"] == "Testes"]
    if len(check) == 1 and check[0]["status"] == "completed":
        conclusion = check[0]["conclusion"]
        if conclusion == "success":
            return "passou"
        if conclusion in ("failure", "timed_out", "action_required"):
            return "falhou"
    return "ausente" if run["status"] == "completed" else "aguardando"


def wait(repo: str, sha: str, seconds: int = 600) -> str:
    end = time.monotonic() + seconds
    while True:
        try:
            result = status(repo, sha)
        except (OSError, subprocess.SubprocessError, ValueError, KeyError) as exc:
            print(f"Não foi possível consultar a CI: {exc}")
            return "ausente"
        if result != "aguardando" or time.monotonic() >= end:
            return result
        print("O check Testes da main ainda está rodando.", flush=True)
        time.sleep(15)


def main(sha: str) -> int:
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("Informe o SHA completo do commit.")
    result = wait(os.environ["GITHUB_REPOSITORY"], sha)
    if result == "falhou":
        print("::error::O check Testes da main falhou. Corrija o commit antes de publicar.")
        return 1
    if result == "passou":
        print(f"O check Testes da main passou para {sha}.")
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
            out.write(f"testado={sha}\n")
    else:
        print("Sem o check confirmado para este commit. A suíte roda na cópia.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
