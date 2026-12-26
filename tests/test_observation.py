"""O ensaio mede excesso sem interferir na página ou em quem joga pelo token."""

import asyncio
import json
import os
import time

import pytest
from fastapi.testclient import TestClient

from cardline import auth, db, observation
from cardline.config import Settings
from cardline.server import create_app

pytestmark = pytest.mark.contas


def test_trial_records_real_http_without_blocking_or_leaking(tmp_path):
    settings = Settings(root=tmp_path)
    con = db.connect(settings.db_path)
    user = auth.upsert_user(con, "teste@teste.dev", "Pessoa")
    tokens = [auth.new_token(con, user.id, f"Bot {n}", "bichinho", 30)[0] for n in range(2)]
    with TestClient(create_app(settings)) as client:
        for i in range(12):
            assert client.get("/api/pet?segredo=oculto", headers={"Authorization": "Bearer " + tokens[i % 2]}).status_code == 200
        client.cookies.set(auth.COOKIE, auth.new_session(con, user.id))
        assert client.get("/api/pet").status_code == 200
        client.cookies.clear()
        assert client.get("/api/oculto").status_code == 401
    raw = (settings.data_dir / "observacao-72h.jsonl").read_text()
    assert all(x not in raw for x in [*tokens, "oculto", "testclient", "teste.dev"])
    rows = list(map(json.loads, raw.splitlines()))
    assert len(rows) == 14 and rows[-1]["account"] is None and rows[-1]["status"] == 401
    assert len({r["account"] for r in rows[:-1]}) == 1
    assert rows[-2]["source"] == "session" and rows[0]["source"] == "token"
    assert rows[-2]["would_429"] == ["/api/pet"] and rows[0]["route"] == "/api/pet"


def test_burst_refill_and_isolation(tmp_path):
    trial = observation.Trial(tmp_path)
    def spar(key, now):
        return trial.simulate(key, "POST", "/api/pet/spar", now)
    assert all(not spar("a", 0) for _ in range(5))
    assert spar("a", 3) == ["/api/pet/spar"]
    assert not spar("b", 3) and not spar("a", 4)
    assert not trial.simulate("a", "GET", "/api/pet", 4)


def test_window_survives_restart_and_expires(tmp_path):
    t = observation.Trial(tmp_path)
    t.start()
    t.rows.append("{}\n")
    t.flush()
    restarted = observation.Trial(tmp_path)
    restarted.start()
    assert t.end == restarted.end and t.path.exists()
    past = time.time() - observation.RETENTION - 1
    os.utime(t.marker, (past, past))
    restarted.start()
    restarted.flush()
    assert not t.path.exists() and t.marker.exists()


def test_sse_concurrency_is_released(tmp_path):
    t = observation.Trial(tmp_path)
    t.start()
    async def run():
        gate = asyncio.Event()
        async def serve(scope, receive, send):
            scope["observer_identify"](7, "token")
            await send({"type": "http.response.start", "status": 200})
            if t.streams.total() == 4:
                gate.set()
            await gate.wait()
        async def send(message):
            pass
        app = observation.Observe(serve, t)
        path = "/api/pet/ao-vivo"
        await asyncio.wait_for(asyncio.gather(*(app(dict(type="http", method="GET", path=path,
            route=type("Route", (), {"path": path})), None, send) for _ in range(4))), timeout=2)
    asyncio.run(run())
    assert not t.streams
    assert sum("sse" in json.loads(row)["would_429"] for row in t.rows) == 1


def test_report_separates_real_and_simulated_rejections():
    from scripts.observacao_api import summary

    rows = [dict(at=at, ms=5, status=429 if at == 70 else 200, would_429=["read"] if at < 2 else [])
            for at in (1, 1.1, 2, 70)]
    assert summary(rows) == (4, 2, 3, 5, 1, 1, 2)


def test_expired_trial_never_restarts_or_changes_responses(tmp_path):
    trial = observation.Trial(tmp_path)
    trial.start()
    past = time.time() - observation.WINDOW - 1
    os.utime(trial.marker, (past, past))
    trial.start()

    async def serve(scope, receive, send):
        assert "observer_identify" not in scope
        return 204

    middleware = observation.Observe(serve, trial)
    assert asyncio.run(middleware(dict(type="http", path="/api/pet"), None, None)) == 204
    assert not trial.rows
