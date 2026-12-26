"""O check reutilizado na publicação precisa ser o do push na main, para o SHA exato."""
from scripts.ci import publicacao_testes as ci

SHA = "a" * 40


def run(**extra):
    return {"id": 12, "head_sha": SHA, "head_branch": "main", "event": "push",
            "run_number": 10, "run_attempt": 2, "status": "in_progress"} | extra


def test_only_the_exact_push_and_attempt_can_authorize_reuse(monkeypatch):
    paths = []

    def api(path):
        paths.append(path)
        if "/workflows/" in path:
            return {"workflow_runs": [run(head_sha="b" * 40, run_number=11), run(event="pull_request"), run()]}
        return {"jobs": [{"name": "Testes", "status": "completed", "conclusion": "success"}]}

    monkeypatch.setattr(ci, "api", api)
    assert ci.status("owner/repo", SHA) == "passou"
    assert paths[-1].endswith("/runs/12/attempts/2/jobs?per_page=100")


def test_ruler_success_or_another_commit_is_not_enough(monkeypatch):
    monkeypatch.setattr(ci, "api", lambda p: {"workflow_runs": [run(head_sha="b" * 40)]})
    assert ci.status("owner/repo", SHA) == "ausente"
    monkeypatch.setattr(ci, "api", lambda p: {"workflow_runs": [run()]} if "/workflows/" in p else
                        {"jobs": [{"name": "Régua · economia", "status": "completed", "conclusion": "success"}]})
    assert ci.status("owner/repo", SHA) == "aguardando"


def test_a_failed_check_forbids_publication(monkeypatch, tmp_path):
    monkeypatch.setenv("GITHUB_REPOSITORY", "owner/repo")
    out = tmp_path / "output"
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    monkeypatch.setattr(ci, "api", lambda p: {"workflow_runs": [run()]} if "/workflows/" in p else
                        {"jobs": [{"name": "Testes", "status": "completed", "conclusion": "failure"}]})
    assert ci.main(SHA) == 1 and not out.exists()


def test_unknown_or_cancelled_checks_require_the_local_suite(monkeypatch, tmp_path):
    monkeypatch.setenv("GITHUB_REPOSITORY", "owner/repo")
    out = tmp_path / "output"
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    monkeypatch.setattr(ci, "api", lambda p: {"workflow_runs": [run(status="completed")]} if "/workflows/" in p else
                        {"jobs": [{"name": "Testes", "status": "completed", "conclusion": "cancelled"}]})
    assert ci.main(SHA) == 0 and not out.exists()
    monkeypatch.setattr(ci, "wait", lambda *_: "passou")
    assert ci.main(SHA) == 0 and out.read_text() == f"testado={SHA}\n"
