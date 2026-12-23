"""A versão de cada publicação (`scripts/ci/versao.py`): o que entra na release, o que passa para a próxima milestone, os
nomes das versões e a ordem das chamadas (a release sai antes de a milestone fechar)."""

import importlib.util
import re
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("versao", ROOT / "scripts" / "ci" / "versao.py")
versao = importlib.util.module_from_spec(spec)
spec.loader.exec_module(versao)

COMMIT = "a" * 40


def pr(n, merged=True, state="closed", title=None):
    return {"number": n, "title": title or f"PR {n}", "state": state, "labels": [],
            "pull_request": {"merged_at": "2026-12-22T10:00:00Z" if merged else None}}


def issue(n, state="closed", reason="completed", title=None, labels=()):
    return {"number": n, "title": title or f"Issue {n}", "state": state, "state_reason": reason,
            "labels": [{"name": lb} for lb in labels]}


class FakeGitHub(versao.GitHub):
    """A API num dicionário: as milestones, os itens de cada uma, os merges que estão no commit publicado."""

    def __init__(self, milestones, items, shipped, releases=()):
        super().__init__("rcorbellini/aidlepets", "x")
        self.milestones, self.items, self.shipped, self.releases = milestones, items, shipped, list(releases)
        self.calls = []

    def call(self, method, path, body=None):
        self.calls.append((method, path, body))
        if method == "GET" and path.startswith("/releases/tags/"):
            if path.rsplit("/", 1)[-1] in self.releases:
                return {"tag_name": path.rsplit("/", 1)[-1]}
            raise urllib.error.HTTPError(path, 404, "Not Found", {}, None)
        if method == "GET" and path == "/releases/latest":
            if self.releases:
                return {"tag_name": self.releases[-1]}
            raise urllib.error.HTTPError(path, 404, "Not Found", {}, None)
        if method == "GET" and path.startswith("/pulls/"):
            return {"merge_commit_sha": f"m{path.rsplit('/', 1)[-1]}"}
        if method == "GET" and path.startswith("/compare/"):
            n = int(re.match(r"/compare/m(\d+)\.\.\.", path).group(1))
            return {"status": "ahead" if n in self.shipped else "diverged"}
        if method == "POST" and path == "/milestones":
            m = {"number": 100 + len(self.milestones), "title": body["title"], "state": "open", "html_url": "u"}
            self.milestones.append(m)
            return m
        if method == "POST" and path == "/releases":
            return {"html_url": f"https://github.com/rcorbellini/aidlepets/releases/tag/{body['tag_name']}"}
        return {}

    def pages(self, path, limit=20):
        self.calls.append(("GET", path, None))
        if path.startswith("/milestones"):
            return list(self.milestones)
        m = int(re.search(r"milestone=(\d+)", path).group(1))
        return list(self.items.get(m, []))


def test_the_versions_count_up_from_the_biggest_title():
    assert versao.next_title([]) == "v1"
    assert versao.next_title(["v1", "v9", "v10", "outra coisa"]) == "v11"
    assert versao.version_number("v3") == 3 and versao.version_number("3") is None


def test_the_open_milestone_is_the_lowest_open_version():
    ms = [{"number": 1, "title": "v1", "state": "closed"}, {"number": 3, "title": "v3", "state": "open"},
          {"number": 2, "title": "v2", "state": "open"}, {"number": 4, "title": "ideias", "state": "open"}]
    assert versao.current_milestone(ms)["title"] == "v2"


def test_only_what_went_live_enters_the_release_and_the_open_rest_moves_on():
    items = [pr(1), pr(2), pr(3, merged=False, state="open"), pr(4, merged=False), issue(5), issue(6, state="open"),
             issue(7, reason="not_planned"), issue(8, title="[publicar] agora", labels=["publicar"])]
    prs, issues, move = versao.sort_items(items, shipped={1})
    assert [p["number"] for p in prs] == [1]
    assert [i["number"] for i in issues] == [5]
    assert [i["number"] for i in move] == [2, 3, 6]  # o #2 juntou depois do commit publicado


def test_closing_a_version_releases_the_published_commit_moves_the_rest_and_closes_last():
    gh = FakeGitHub([{"number": 1, "title": "v1", "state": "open", "html_url": "https://github.com/x/milestone/1"}],
                    {1: [pr(6, title="A virada"), pr(9), issue(10, state="open")]}, shipped={6})
    done = versao.close_version(gh, COMMIT)
    assert done["versao"] == "v1" and done["proxima"] == "v2" and done["passaram"] == [9, 10]
    writes = [(m, p, b) for m, p, b in gh.calls if m != "GET"]
    assert writes[0] == ("POST", "/milestones", {"title": "v2", "description": versao.DESCRIPTION})
    assert ("PATCH", "/issues/9", {"milestone": 101}) in writes and ("PATCH", "/issues/10", {"milestone": 101}) in writes
    release = next(b for m, p, b in writes if p == "/releases")
    assert release["tag_name"] == "v1" and release["target_commitish"] == COMMIT
    assert "A virada (#6)" in release["body"] and "#9" not in release["body"]
    assert writes[-1] == ("PATCH", "/milestones/1", {"state": "closed"})  # a milestone só fecha depois da release


def test_the_next_version_already_opened_by_hand_is_reused():
    gh = FakeGitHub([{"number": 1, "title": "v1", "state": "open"}, {"number": 2, "title": "v2", "state": "open"}],
                    {1: [issue(3, state="open")]}, shipped=set(), releases=["v0"])
    done = versao.close_version(gh, COMMIT)
    assert done["proxima"] == "v2"
    assert not any(p == "/milestones" and m == "POST" for m, p, _ in gh.calls)
    assert ("PATCH", "/issues/3", {"milestone": 2}) in gh.calls
    body = next(b for m, p, b in gh.calls if p == "/releases")["body"]
    assert "compare/v0...v1" in body


def test_without_an_open_version_the_publication_still_gets_one():
    gh = FakeGitHub([{"number": 1, "title": "v1", "state": "closed"}], {}, shipped=set(), releases=["v1"])
    done = versao.close_version(gh, COMMIT)
    assert done["versao"] == "v2" and done["proxima"] == "v3"


def test_an_existing_release_stops_before_changing_anything():
    gh = FakeGitHub([{"number": 1, "title": "v1", "state": "open"}], {}, shipped=set(), releases=["v1"])
    try:
        versao.close_version(gh, COMMIT)
        raise AssertionError("devia parar")
    except SystemExit as e:
        assert "Já existe a release v1" in str(e)
    assert all(m == "GET" for m, _, _ in gh.calls)


def test_the_publish_pipeline_closes_the_version_only_after_a_real_publication():
    text = (ROOT / ".github" / "workflows" / "publicar.yml").read_text(encoding="utf-8")
    job = re.search(r"^  versao:\n((?:    .*\n|\s*\n)+)", text, re.MULTILINE).group(1)
    assert "needs.publicar.outputs.resultado == 'publicado'" in job
    assert "runs-on: ubuntu-latest" in job and "self-hosted" not in job
    assert "needs: [autor, changelog, publicar, versao]" in text  # a issue conta a release (ou que ela não saiu)


def test_the_open_version_pipeline_never_checks_out_code():
    text = (ROOT / ".github" / "workflows" / "milestone.yml").read_text(encoding="utf-8")
    assert "actions/checkout" not in text and "pull_request_target" not in text
