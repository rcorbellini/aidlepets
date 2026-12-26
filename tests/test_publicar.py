"""A publicação (`deploy/publicar.sh`) para antes da troca quando o commit não abre com a configuração da casa."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def publish(tmp_path, toml: str = "", local: str = "", ci_testado: str = "", ensaio: bool = False) -> tuple[subprocess.CompletedProcess, str, str]:
    """Roda o script de verdade num repositório mínimo e numa casa de mentira. O systemctl daqui só anota que foi chamado."""
    repo, home, tools = tmp_path / "repo", tmp_path / "casa", tmp_path / "bin"
    (repo / "cardline").mkdir(parents=True)
    (repo / "cardline" / "__init__.py").write_text("")
    shutil.copy(ROOT / "cardline" / "config.py", repo / "cardline")
    git = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@teste.dev", "-c", "commit.gpgsign=false"]
    for args in (["init", "-q"], ["add", "."], ["commit", "-qm", "x"]):
        subprocess.run([*git, *args], check=True)
    sha = subprocess.run([*git, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    (home / "data").mkdir(parents=True)
    (home / "cardline.toml").write_text(toml)
    (home / "data" / "config.toml").write_text(local)
    (home / ".venv" / "bin").mkdir(parents=True)
    tools.mkdir()
    for path, body in ((home / ".venv" / "bin" / "python", f'exec "{sys.executable}" "$@"'),
                       (tools / "systemctl", f'touch "{tmp_path}/reiniciou"'),
                       (tools / "uv", f'touch "{tmp_path}/conferiu-dependencias"')):
        path.write_text(f"#!/bin/sh\n{body}\n")
        path.chmod(0o755)
    dropin, output = tmp_path / "dropin.conf", tmp_path / "saida"
    dropin.write_text("[Service]\nEnvironment=PYTHONPATH=/versoes/anterior\n")
    env = {**os.environ, "PATH": f"{tools}:{os.environ['PATH']}", "AIDLEPETS_CASA": str(home), "AIDLEPETS_RELEASES": str(tmp_path / "versoes"),
           "AIDLEPETS_DROPIN": str(dropin), "AIDLEPETS_UNIDADE": "nenhuma", "AIDLEPETS_TRAVA": str(tmp_path / "trava"),
           "AIDLEPETS_RUNNER_SERVICO": str(tmp_path / "runner"), "GITHUB_OUTPUT": str(output)}  # nunca a saída da esteira de verdade
    env["AIDLEPETS_CI_TESTADO"] = sha if ci_testado == "mesmo" else ci_testado
    args = ["--ensaio"] if ensaio else []
    done = subprocess.run(["bash", str(ROOT / "deploy" / "publicar.sh"), sha, *args], cwd=repo, env=env, capture_output=True, text=True, timeout=120)
    assert not (tmp_path / "reiniciou").exists() and "/versoes/anterior" in dropin.read_text()
    return done, output.read_text(), done.stdout


def test_an_old_key_in_the_house_stops_before_the_suite(tmp_path):
    for i, where in enumerate(({"toml": "chave_que_saiu = 1\n"}, {"local": "chave_que_saiu = 1\n"})):
        (tmp_path / str(i)).mkdir()
        done, output, log = publish(tmp_path / str(i), **where)
        assert done.returncode == 1 and "resultado=configuracao" in output
        assert "chave_que_saiu" in done.stderr and "pull --ff-only" in done.stderr
        assert "== 2." not in log


def test_the_current_configuration_goes_on_to_the_suite(tmp_path):
    done, output, log = publish(tmp_path, toml=(ROOT / "cardline.toml").read_text())
    assert "== 2." in log and "resultado=configuracao" not in output


def test_only_the_same_sha_reuses_the_suite_and_checks_dependencies_and_openapi(tmp_path):
    done, _, log = publish(tmp_path, ci_testado="mesmo")
    assert (tmp_path / "conferiu-dependencias").exists()
    assert "Suíte confirmada no GitHub" in log
    assert "scripts/openapi_bichinho.py" in done.stderr  # a cópia mínima não contém o script


def test_a_different_sha_or_rehearsal_runs_the_suite(tmp_path):
    for i, opts in enumerate(({"ci_testado": "b" * 40}, {"ci_testado": "mesmo", "ensaio": True})):
        place = tmp_path / str(i)
        place.mkdir()
        _, _, log = publish(place, **opts)
        assert "Suíte confirmada no GitHub" not in log
        assert not (place / "conferiu-dependencias").exists()
