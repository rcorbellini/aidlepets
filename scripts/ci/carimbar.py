"""O carimbo da publicação: as versões e o changelog, gravados só na cópia que vai ao ar (`deploy/publicar.sh`).

    python scripts/ci/carimbar.py NOVA ATIVA [--mudancas PRS.json]

- **As versões** (`cardline/versoes.json`, lido por `cardline/petversions.py`): a do manual e a do contrato mudam quando o
  texto deles muda, e a do equilíbrio, quando a fotografia dos números muda (`tests/numeros/`), sempre contra a cópia que está
  no ar. O que não mudou fica com a versão de antes: o programa só relê o que precisa.
- **O changelog** (`cardline/web/bichinho-changelog.json`): entram os PRs que nenhuma publicação levou ainda (o `--mudancas`,
  de `scripts/ci/changelog.py`), na data de hoje. As publicações de antes vêm do `versoes.json` da ativa, e o arquivo do git
  é o histórico até 23/12/2026.

A main não muda: ela só recebe PR.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

KEYS = ("manual", "contrato", "equilibrio")


def read_here() -> dict:
    """A versão e a impressão de cada um na cópia do PYTHONPATH (roda num processo à parte, um por cópia)."""
    from cardline import petmanual, petmetrics, petopenapi
    from cardline.config import Settings
    from cardline.server import create_app
    root = Path(petmanual.__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory() as tmp:
        spec = petopenapi.spec(create_app(Settings(root=Path(tmp), admin_email="contrato@aidlepets.invalid")))
    spec["info"].pop("version", None)
    photos = {f.name: json.loads(f.read_text(encoding="utf-8")) for f in sorted((root / "tests" / "numeros").glob("*.json"))}
    things = {"manual": (petmanual.VERSION, [petmanual.INTRO, petmanual.sections()]),
              "contrato": (petopenapi.VERSION, spec), "equilibrio": (petmetrics.BALANCE, photos)}
    return {k: {"version": v, "print": hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode()).hexdigest()}
            for k, (v, x) in things.items()}


def read(copy: Path) -> dict:
    env = {**os.environ, "PYTHONPATH": str(copy), "PYTHONSAFEPATH": "1"}
    with tempfile.TemporaryDirectory() as cwd:
        done = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--ler"], cwd=cwd, env=env, capture_output=True,
                              text=True, timeout=300)
    if done.returncode:
        raise RuntimeError(done.stderr[-800:])
    return json.loads(done.stdout.splitlines()[-1])


def following(key: str, old: str | None, today: date) -> str:
    """A versão nova: a data e o número do dia (`2026.12.24.1`) ou, no equilíbrio, a letra (`2026-12-24a`)."""
    if key == "equilibrio":
        day = today.isoformat()
        last = old[len(day):] if old and old.startswith(day) else ""
        return day + ("a" if not last else last[:-1] + chr(ord(last[-1]) + 1) if last[-1] < "z" else last + "a")
    day = today.strftime("%Y.%m.%d")
    last = old[len(day) + 1:] if old and old.startswith(day + ".") else "0"
    return f"{day}.{int(last) + 1 if last.isdigit() else 1}"


def versions(new: dict, old: dict, today: date) -> dict:
    return {k: old[k]["version"] if k in old and old[k]["print"] == new[k]["print"] and old[k]["version"] != "main"
            else following(k, old.get(k, {}).get("version"), today) for k in KEYS}


def changelog(state: dict, prs: list[dict], today: date) -> tuple[dict, list[dict]]:
    """O histórico das publicações com os PRs que faltavam. Devolve o estado novo e os PRs que entraram agora."""
    seen = set(state.get("prs", []))
    fresh = [p for p in prs if p["pr"] not in seen]
    entries = [dict(e) for e in state.get("changelog", [])]
    lines = [x for p in fresh for x in p["lines"]]
    if lines:
        day = today.isoformat()
        if entries and entries[0]["date"] == day:
            entries[0]["changes"] = lines + entries[0]["changes"]
        else:
            entries.insert(0, {"date": day, "changes": lines})
    return {"prs": sorted(seen | {p["pr"] for p in fresh}), "changelog": entries}, fresh


def joined(entries: list[dict], archive: list[dict]) -> list[dict]:
    """O changelog da página: as publicações e o arquivo do git, uma entrada por dia, da mais nova para a mais velha."""
    days: dict[str, list[str]] = {}
    for e in [*entries, *archive]:
        mine = days.setdefault(e["date"], [])
        mine += [c for c in e["changes"] if c not in mine]
    return [{"date": d, "changes": days[d]} for d in sorted(days, reverse=True)]


def output(key: str, value: str) -> None:
    print(f"{key}={value}")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"{key}={value}\n")


def stamp(new: Path, live: Path, prs: list[dict], today: date) -> None:
    try:
        old = read(live)
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as e:  # sem a ativa para comparar, tudo ganha versão nova
        print(f"AVISO: não li as versões da cópia no ar ({live}): {e}")
        old = {}
    given = versions(read(new), old, today)
    file = live / "cardline" / "versoes.json"
    state, fresh = changelog(json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}, prs, today)
    page = new / "cardline" / "web" / "bichinho-changelog.json"
    whole = joined(state["changelog"], json.loads(page.read_text(encoding="utf-8")))
    page.write_text(json.dumps(whole, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (new / "cardline" / "versoes.json").write_text(json.dumps({"versions": given, **state}, ensure_ascii=False, indent=1) + "\n",
                                                  encoding="utf-8")
    back = read(new)  # a cópia abre com o carimbo?
    if {k: back[k]["version"] for k in KEYS} != given:
        raise SystemExit("O carimbo não pegou: a cópia não leu as versões novas.")
    output("versoes", ", ".join(f"{k} {given[k]}" for k in KEYS))
    output("changelog", f"{sum(len(p['lines']) for p in fresh)} linhas de {len(fresh)} PRs")
    output("changelog_fora", " ".join(f"#{p['pr']}" for p in fresh if p.get("problem")))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("nova", type=Path, nargs="?")
    p.add_argument("ativa", type=Path, nargs="?")
    p.add_argument("--mudancas", type=Path, help="os campos dos PRs (scripts/ci/changelog.py --juntar)")
    p.add_argument("--ler", action="store_true", help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    if a.ler:
        print(json.dumps(read_here()))
        return 0
    if not (a.nova and a.ativa):
        p.error("diga a cópia nova e a que está no ar")
    prs = json.loads(a.mudancas.read_text(encoding="utf-8")) if a.mudancas and a.mudancas.is_file() else []
    stamp(a.nova.resolve(), a.ativa.resolve(), prs, date.today())
    return 0


if __name__ == "__main__":
    sys.exit(main())
