"""O changelog e as versões na publicação (`scripts/ci/changelog.py` e `scripts/ci/carimbar.py`): o campo do PR, o que fica de
fora, a versão que só muda quando o conteúdo muda, e o carimbo lido pelo servidor de verdade."""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "ci" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


changelog, carimbar = load("changelog"), load("carimbar")
TODAY = date(2026, 12, 25)


def body(text):
    return f"**Antes:** x\r\n\r\n## Para o changelog\r\n\r\n{text}\r\n\r\n## Conferido\r\n\r\n- [ ] Os testes passam\r\n"


def test_the_field_reads_the_lines_and_nothing_else_of_the_pr():
    assert changelog.field(body("<!-- - Novo: exemplo -->\n- Novo: abre 10 de uma vez.\n  E mostra tudo.\n* Consertado: a janela.")) == [
        "Novo: abre 10 de uma vez. E mostra tudo.", "Consertado: a janela."]
    assert changelog.field(body("Nada.")) == changelog.field(body("- nada")) == []
    assert changelog.field("## Para o changelog\n- Mudou: x\n\n🤖 Generated with [Claude Code](https://claude.com)\n") == ["Mudou: x"]


@pytest.mark.parametrize("text, why", [
    ("", "vazio"), ("<!-- Novo: x -->", "vazio"), ("- abre 10 de uma vez", "não começa"), ("- Novo: ", "não começa"),
    ("- Novo: " + "x" * 700, "600"), ("\n".join(["- Novo: x"] * 13), "13 linhas"), ("- nada\n- Novo: x", "não começa")])
def test_the_field_says_what_is_missing(text, why):
    with pytest.raises(ValueError, match=why):
        changelog.field(body(text))
    for none in (None, "", "sem campo"):
        with pytest.raises(ValueError, match="não tem o campo"):
            changelog.field(none)


def test_the_template_alone_does_not_pass_the_check(tmp_path, monkeypatch, capsys):
    """O modelo intocado está vazio (o exemplo é comentário); preenchido, passa."""
    template = (ROOT / ".github" / "PULL_REQUEST_TEMPLATE.md").read_text(encoding="utf-8")
    event = tmp_path / "event.json"
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(event))
    event.write_text(json.dumps({"pull_request": {"body": template}}))
    assert changelog.main(["--conferir"]) == 1 and "vazio" in capsys.readouterr().out
    event.write_text(json.dumps({"pull_request": {"body": template.replace("## Conferido", "- Novo: x\n\n## Conferido")}}))
    assert changelog.main(["--conferir"]) == 0


def test_an_edit_after_the_merge_only_counts_from_the_owner():
    def pr(n, at="2026-12-25T10:00:00Z", edited=None, who=None, text="- Novo: x"):
        return {"number": n, "mergedAt": at, "body": body(text), "lastEditedAt": edited, "editor": {"login": who} if who else None}
    late = "2026-12-25T11:00:00Z"
    got = changelog.collect([pr(1, at="2026-12-23T10:00:00Z"), pr(80), pr(81, edited=late, who="visita"), pr(82, edited=late, who="rcorbellini"),
                             pr(83, edited="2026-12-25T09:00:00Z", who="visita"), pr(84, text=""), pr(85, edited=late), pr(86, text="nada")])
    assert {i["pr"]: i.get("problem", len(i["lines"])) for i in got} == {80: 1, 81: "editado", 82: 1, 83: 1, 84: "campo", 85: "editado", 86: 0}


def test_each_version_moves_only_when_its_content_moves():
    old = {"manual": {"version": "2026.12.25.9", "print": "a"}, "contrato": {"version": "2026.12.23.10", "print": "b"},
           "equilibrio": {"version": "2026-12-23f", "print": "c"}}
    same = {k: {"version": "main", "print": v["print"]} for k, v in old.items()}
    assert carimbar.versions(same, old, TODAY) == {k: v["version"] for k, v in old.items()}
    moved = {k: {"version": "main", "print": "novo"} for k in old}
    assert carimbar.versions(moved, old, TODAY) == {"manual": "2026.12.25.10", "contrato": "2026.12.25.1", "equilibrio": "2026-12-25a"}
    assert carimbar.versions(moved, {}, TODAY)["equilibrio"] == "2026-12-25a"
    assert [carimbar.following("equilibrio", f"2026-12-25{x}", TODAY)[10:] for x in ("a", "z", "za")] == ["b", "za", "zb"]


def test_a_pr_enters_the_changelog_once_and_the_days_never_repeat():
    first, fresh = carimbar.changelog({}, [{"pr": 80, "lines": ["Novo: a"]}, {"pr": 81, "lines": [], "problem": "campo"}], TODAY)
    assert len(fresh) == 2 and first == {"prs": [80, 81], "changelog": [{"date": "2026-12-25", "changes": ["Novo: a"]}]}
    second, fresh = carimbar.changelog(first, [{"pr": 82, "lines": ["Mudou: b"]}, {"pr": 80, "lines": ["Novo: a"]}], TODAY)
    assert [p["pr"] for p in fresh] == [82] and second["changelog"] == [{"date": "2026-12-25", "changes": ["Mudou: b", "Novo: a"]}]
    third, _ = carimbar.changelog(second, [{"pr": 83, "lines": ["Novo: c"]}], date(2026, 12, 26))
    page = carimbar.joined(third["changelog"], [{"date": "2026-12-25", "changes": ["Novo: a", "Novo: velho"]}, {"date": "2026-12-23", "changes": ["x"]}])
    assert page == [{"date": "2026-12-26", "changes": ["Novo: c"]}, {"date": "2026-12-25", "changes": ["Mudou: b", "Novo: a", "Novo: velho"]},
                    {"date": "2026-12-23", "changes": ["x"]}]


def test_the_stamp_reaches_the_copy_that_goes_live(tmp_path):
    """O caminho inteiro com duas cópias de verdade: o manual que mudou ganha versão, o contrato igual fica com a dele, e o
    módulo do jogo lê o que o carimbo gravou."""
    for name in ("ativa", "nova"):
        shutil.copytree(ROOT / "cardline", tmp_path / name / "cardline",
                        ignore=lambda d, names: [n for n in names if n in ("__pycache__", "versoes.json", "pets", "places")])
        shutil.copytree(ROOT / "tests" / "numeros", tmp_path / name / "tests" / "numeros")
    state = {"versions": {"manual": "2026.12.20.4", "contrato": "2026.12.20.5", "equilibrio": "2026-12-23f"}, "prs": [79],
             "changelog": [{"date": "2026-12-20", "changes": ["Novo: de antes"]}]}
    (tmp_path / "ativa" / "cardline" / "versoes.json").write_text(json.dumps(state))
    manual = tmp_path / "nova" / "cardline" / "petmanual.py"
    manual.write_text(manual.read_text().replace('INTRO = ("O manual', 'INTRO = ("Revisto. O manual', 1))
    prs, out = tmp_path / "prs.json", tmp_path / "saida"
    prs.write_text(json.dumps([{"pr": 80, "lines": ["Novo: $(touch x) <b>"]}, {"pr": 81, "lines": [], "problem": "campo"}, {"pr": 79, "lines": ["Novo: já foi"]}]))
    done = subprocess.run([sys.executable, str(ROOT / "scripts" / "ci" / "carimbar.py"), str(tmp_path / "nova"), str(tmp_path / "ativa"), "--mudancas", str(prs)],
                          env={**os.environ, "GITHUB_OUTPUT": str(out)}, capture_output=True, text=True, timeout=300)
    assert done.returncode == 0, done.stdout + done.stderr
    got = json.loads((tmp_path / "nova" / "cardline" / "versoes.json").read_text())
    today = date.today()
    assert got["versions"] == {"manual": today.strftime("%Y.%m.%d.1"), "contrato": "2026.12.20.5", "equilibrio": "2026-12-23f"}
    assert got["prs"] == [79, 80, 81]
    page = json.loads((tmp_path / "nova" / "cardline" / "web" / "bichinho-changelog.json").read_text())
    assert page[0]["date"] == today.isoformat() and page[0]["changes"][0] == "Novo: $(touch x) <b>"
    assert "Novo: já foi" not in json.dumps(page, ensure_ascii=False) and any("Novo: de antes" in e["changes"] for e in page)
    assert "changelog_fora=#81\n" in out.read_text() and "versoes=manual" in out.read_text()


def test_the_versions_and_the_changelog_are_not_written_in_the_pr():
    """No git, a versão é `main`: um número à mão volta a fazer todo PR conflitar."""
    from cardline import petmanual, petmetrics, petopenapi, petversions
    if petversions.FILE.exists():
        pytest.skip("a cópia já tem o carimbo")
    assert petmanual.VERSION == petopenapi.VERSION == petmetrics.BALANCE == "main"
    archive = json.loads((ROOT / "cardline" / "web" / "bichinho-changelog.json").read_text())
    assert archive[0]["date"] == "2026-12-23", "o changelog vai no campo do PR, não no bichinho-changelog.json"
