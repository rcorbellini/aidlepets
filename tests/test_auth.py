import base64
import json

import pytest
from fastapi.testclient import TestClient

from cardline import auth, db, google
from cardline.config import Settings
from cardline.server import create_app

pytestmark = pytest.mark.contas  # aqui o login é o de verdade


def jwt(claims: dict) -> str:
    part = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip("=")  # noqa: E731
    return f"{part({'alg': 'RS256'})}.{part(claims)}.assinatura"


class FakeGoogle:
    """O Google do fluxo de dispositivo: o código e, na segunda consulta, a conta que autorizou."""

    def __init__(self, monkeypatch):
        self.email = None
        self.polls = 0
        monkeypatch.setattr(google, "_request", self.request)

    def request(self, method, url, **kwargs):
        if url == google.DEVICE_URL:
            assert kwargs["form"]["scope"] == auth.SCOPE
            return 200, {}, {"device_code": "dc", "user_code": "ABCD-EFGH", "verification_url": "https://www.google.com/device",
                             "expires_in": 1800, "interval": 0}
        self.polls += 1
        if self.polls % 2:
            return 428, {}, {"error": "authorization_pending"}
        return 200, {}, {"access_token": "x", "id_token": jwt({"email": self.email, "email_verified": True, "name": "Fulano"})}


@pytest.fixture
def settings(tmp_path, monkeypatch):
    s = Settings(root=tmp_path, admin_email="dono@teste.dev")
    google.save_client(s, "123-abc.apps.googleusercontent.com", "segredo")
    return s


def login(client, google, email):
    google.email = email
    started = client.post("/api/auth/start").json()
    assert started["user_code"] == "ABCD-EFGH"
    for _ in range(3):
        r = client.post("/api/auth/poll", json={"id": started["id"]})
        if r.status_code != 200 or r.json()["status"] == "done":
            return r
    return r


def test_login_with_a_google_code_opens_a_session(settings, monkeypatch):
    google = FakeGoogle(monkeypatch)
    with TestClient(create_app(settings)) as client:
        assert client.get("/api/auth/me").json() == {"user": None, "guests": True, "google": True, "web": False}
        assert client.get("/api/notifications").status_code == 401
        r = login(client, google, "Dono@Teste.dev")
        assert r.json()["user"]["email"] == "dono@teste.dev" and auth.COOKIE in r.cookies
        me = client.get("/api/auth/me").json()
        assert me["user"]["name"] == "Fulano" and me["admin"] is True
        assert client.get("/api/notifications").status_code == 200
        assert client.post("/api/auth/logout").status_code == 200
        assert client.get("/api/notifications").status_code == 401


def test_anyone_gets_in_unless_the_entry_is_closed(settings, monkeypatch):
    google = FakeGoogle(monkeypatch)
    with TestClient(create_app(settings)) as client:  # padrão: qualquer conta do Google entra
        assert login(client, google, "qualquer@teste.dev").json()["status"] == "done"


def test_only_the_admin_invited_and_allowed_emails_get_in(settings, monkeypatch):
    google = FakeGoogle(monkeypatch)
    settings.allowed_emails = []  # entrada fechada: só o administrador e quem recebeu um compartilhamento
    with TestClient(create_app(settings)) as client:
        r = login(client, google, "estranho@teste.dev")
        assert r.status_code == 403 and "não tem acesso" in r.json()["detail"]
        login(client, google, "dono@teste.dev")
        auth.share(db.connect(settings.db_path), auth.admin(db.connect(settings.db_path), settings).id, "amigo@teste.dev")  # o convite veio do cardline
        other = TestClient(client.app)
        assert login(other, google, "amigo@teste.dev").json()["status"] == "done"  # convidado entra


def test_without_an_id_token_the_account_comes_from_userinfo(settings, monkeypatch):
    def fake(method, url, **kwargs):
        if url == google.TOKEN_URL:
            return 200, {}, {"access_token": "tok"}
        assert url == auth.USERINFO_URL and kwargs["headers"]["Authorization"] == "Bearer tok"
        return 200, {}, {"email": "Alguem@Gmail.com", "email_verified": True, "name": "Alguém"}

    monkeypatch.setattr(google, "_request", fake)
    assert auth.poll_login(settings, "dc") == {"email": "alguem@gmail.com", "name": "Alguém", "picture": None}


def test_who_can_get_in(settings, tmp_path):
    settings.allowed_emails = []  # entrada fechada
    con = db.connect(settings.db_path)
    assert auth.allowed(con, settings, "Dono@Teste.dev")  # o administrador, mesmo antes da primeira entrada
    assert not auth.allowed(con, settings, "qualquer@teste.dev")
    settings.allowed_emails = ["*"]
    assert auth.allowed(con, settings, "qualquer@teste.dev")
    fresh = Settings(root=tmp_path / "nova", allowed_emails=[])  # sem admin_email: o primeiro a entrar vira o administrador
    con = db.connect(fresh.db_path)
    assert auth.allowed(con, fresh, "primeiro@teste.dev")
    auth.upsert_user(con, "primeiro@teste.dev")
    assert auth.is_admin(con, fresh, auth.by_email(con, "primeiro@teste.dev"))
    assert not auth.allowed(con, fresh, "segundo@teste.dev")


def test_on_the_public_address_the_google_button_signs_in(settings, monkeypatch):
    from urllib.parse import parse_qs, urlparse

    settings.public_url = "https://cardiline.com.br"
    auth.save_web_client(settings, "web-123.apps.googleusercontent.com", "segredo-web")
    exchanged = {}

    def fake(method, url, **kwargs):
        assert url == google.TOKEN_URL
        exchanged.update(kwargs["form"])
        return 200, {}, {"id_token": jwt({"iss": "https://accounts.google.com", "aud": "web-123.apps.googleusercontent.com",
                                          "email": "Dono@Teste.dev", "email_verified": True, "name": "Dono"})}

    monkeypatch.setattr(google, "_request", fake)
    with TestClient(create_app(settings), base_url="https://cardiline.com.br") as client:
        lan = "http://192.168.31.51:8000"  # pela rede de casa (http): entra pelo código
        assert client.get(f"{lan}/api/auth/me").json()["web"] is False
        assert client.get(f"{lan}/api/auth/google", follow_redirects=False).status_code == 404
        assert client.get("/api/auth/me").json() == {"user": None, "guests": True, "google": True, "web": True}
        go = client.get("/api/auth/google", follow_redirects=False)
        to = urlparse(go.headers["location"])
        q = {k: v[0] for k, v in parse_qs(to.query).items()}
        assert go.status_code == 303 and to.netloc == "accounts.google.com"
        assert q["redirect_uri"] == "https://cardiline.com.br/api/auth/google/callback" and q["code_challenge_method"] == "S256"
        assert client.get("/api/auth/google/callback?state=forjado&code=x", follow_redirects=False).headers["location"].startswith("/?login_erro=")
        back = client.get(f"/api/auth/google/callback?state={q['state']}&code=abc", follow_redirects=False)
        assert back.status_code == 303 and back.headers["location"] == "/" and auth.COOKIE in back.cookies
        assert exchanged["code"] == "abc" and exchanged["redirect_uri"] == q["redirect_uri"] and exchanged["code_verifier"]
        assert client.get("/api/auth/me").json()["user"]["email"] == "dono@teste.dev"
        again = client.get(f"/api/auth/google/callback?state={q['state']}&code=abc", follow_redirects=False)
        assert "login_erro" in again.headers["location"]  # o mesmo retorno não serve duas vezes


def test_google_name_with_the_same_nickname_is_not_repeated(tmp_path):
    con = db.connect(tmp_path / "c.db")
    # com o apelido igual ao nome, o Google manda "Nome (Nome)"; apelido diferente fica como veio
    assert auth.upsert_user(con, "a@teste.dev", "Ana Lima (Ana Lima)").name == "Ana Lima"
    assert auth.upsert_user(con, "b@teste.dev", "Bruno Reis (Bru)").name == "Bruno Reis (Bru)"
    assert auth.clean_name(None) is None


def test_the_admin_is_told_when_a_new_account_logs_in_for_the_first_time(settings, monkeypatch):
    from cardline import notify
    google = FakeGoogle(monkeypatch)
    settings.allowed_emails = ["novo@teste.dev"]
    con = db.connect(settings.db_path)
    with TestClient(create_app(settings)) as client:
        assert login(client, google, "dono@teste.dev").json()["status"] == "done"
        boss = auth.by_email(con, "dono@teste.dev")
        assert [n["kind"] for n in notify.of(con, boss.id)] == []  # o próprio administrador não gera aviso
        other = TestClient(client.app)
        assert login(other, google, "novo@teste.dev").json()["status"] == "done"
        assert [n["text"] for n in notify.of(con, boss.id)] == [f"Nova conta: Fulano (@{auth.by_email(con, 'novo@teste.dev').handle})"]
        again = TestClient(client.app)
        assert login(again, google, "novo@teste.dev").json()["status"] == "done"  # entrar de novo não avisa de novo
        assert len(notify.of(con, boss.id)) == 1


def test_a_new_account_follows_the_official_profile_once_and_can_stop(settings, monkeypatch):
    """A conta nova segue o perfil oficial (o do administrador), para o Início já ter novidades, sem outro aviso para ele.
    Quem deixou de seguir não volta a seguir ao entrar de novo. Com o perfil oficial privado, ninguém segue sozinho (seria
    acesso sem o aceite)."""
    from cardline import follows, notify
    google = FakeGoogle(monkeypatch)
    settings.allowed_emails = ["novo@teste.dev", "outro@teste.dev"]
    con = db.connect(settings.db_path)
    with TestClient(create_app(settings)) as client:
        assert login(client, google, "dono@teste.dev").json()["status"] == "done"
        boss = auth.by_email(con, "dono@teste.dev")
        assert follows.counts(con, boss.id)["followers"] == 0  # o próprio administrador não se segue
        assert login(TestClient(client.app), google, "novo@teste.dev").json()["status"] == "done"
        new = auth.by_email(con, "novo@teste.dev")
        assert follows.status(con, new.id, boss.id) == "ok"
        assert [n["kind"] for n in notify.of(con, boss.id)] == ["admin"]  # só o aviso da conta nova
        follows.unfollow(con, new.id, boss.id)
        assert login(TestClient(client.app), google, "novo@teste.dev").json()["status"] == "done"
        assert follows.status(con, new.id, boss.id) is None
        con.execute("UPDATE users SET public = 0 WHERE id = ?", (boss.id,))
        con.commit()
        assert login(TestClient(client.app), google, "outro@teste.dev").json()["status"] == "done"
        assert follows.status(con, auth.by_email(con, "outro@teste.dev").id, boss.id) is None


def enter_guest(client):
    assert client.post("/api/auth/guest", headers={"X-Aidlepets-Guest": "1"}).status_code == 200
    return client.get("/api/auth/me").json()


def test_guest_can_keep_playing_and_replace_each_expired_token(settings, monkeypatch):
    from datetime import datetime, timedelta

    google = FakeGoogle(monkeypatch)
    con = db.connect(settings.db_path)
    with TestClient(create_app(settings)) as client:
        who = enter_guest(client)
        uid = who["user"]["id"]
        assert not who["admin"] and who["guest"] and not who["user"]["email"]
        assert who["user"]["public"] and not who["user"]["ranked"]
        assert client.post("/api/auth/guest", headers={"X-Aidlepets-Guest": "1"}).status_code == 409
        cookie = client.cookies[auth.COOKIE]
        assert client.get("/api/tokens").json()["days"] == [30]
        first = client.post("/api/tokens", json={"name": "IA", "days": 365}).json()
        assert datetime.fromisoformat(first["expires_at"]) - datetime.fromisoformat(first["created_at"]) == timedelta(days=30)
        token = first["token"]
        headers = {"Authorization": f"Bearer {token}"}
        assert "token_expiry" not in client.get("/api/pet").json()
        assert client.get("/api/pet", headers=headers).json()["token_expiry"] == {
            "guest": True, "expires_at": first["expires_at"], "days_left": 30}
        assert client.post("/api/auth/guest", headers=headers).status_code == 403
        born = client.post("/api/pet", headers=headers, json={"name": "Musgo"})
        assert born.status_code == 201 and born.json()["pet"]["name"] == "Musgo"
        now = datetime.now().astimezone()
        with con:
            con.execute("UPDATE users SET created_at = ? WHERE id = ?", ((now - timedelta(days=31)).isoformat(), uid))
        assert client.get("/api/pet", headers=headers).status_code == 200
        with con:
            con.execute("UPDATE api_tokens SET created_at = ?, expires_at = ? WHERE id = ?",
                        ((now - timedelta(days=30)).isoformat(), now.isoformat(), first["id"]))
        assert client.get("/api/pet", headers=headers).status_code == 401
        assert client.get("/api/pet").json()["pet"]["name"] == "Musgo"
        fresh = client.post("/api/tokens", json={"name": "IA nova"}).json()
        assert datetime.fromisoformat(fresh["expires_at"]) - datetime.fromisoformat(fresh["created_at"]) == timedelta(days=30)
        new_headers = {"Authorization": f"Bearer {fresh['token']}"}
        assert client.get("/api/pet", headers=new_headers).status_code == 200
        assert login(client, google, "nova@teste.dev").json()["user"]["id"] == uid
        assert auth.session_user(con, cookie) is None
        assert not client.get("/api/auth/me").json().get("guest")
        assert client.get("/api/tokens").json()["days"] == [30, 90, 365]
        assert client.get("/api/pet", headers=headers).status_code == 401
        screen = client.get("/api/pet", headers=new_headers).json()
        assert screen["pet"]["name"] == "Musgo"
        assert screen["token_expiry"] == {"guest": False, "expires_at": fresh["expires_at"], "days_left": 30}
        with con:
            con.execute("UPDATE api_tokens SET expires_at = ? WHERE id = ?",
                        ((now + timedelta(hours=6)).isoformat(), fresh["id"]))
        assert client.get("/api/pet", headers=new_headers).json()["token_expiry"]["days_left"] == 1
        assert login(TestClient(client.app), google, "nova@teste.dev").json()["user"]["id"] == uid


def test_guest_never_replaces_an_existing_login(settings, monkeypatch):
    google = FakeGoogle(monkeypatch)
    with TestClient(create_app(settings)) as client:
        old = login(TestClient(client.app), google, "outra@teste.dev").json()["user"]
        guest = enter_guest(client)
        assert login(client, google, "outra@teste.dev").status_code == 403
        assert client.get("/api/auth/me").json()["user"] == guest["user"]
        assert login(TestClient(client.app), google, "outra@teste.dev").json()["user"] == old


def test_guest_web_login_is_tied_to_the_original_browser(settings, monkeypatch):
    settings.public_url = "https://teste.dev"
    auth.save_web_client(settings, "web.apps.googleusercontent.com", "segredo")
    monkeypatch.setattr(auth, "finish_web_login", lambda *args: dict(email="nova@teste.dev", name="Ana", picture=None))
    with TestClient(create_app(settings), base_url=settings.public_url) as client:
        guest = enter_guest(client)
        cookie = client.cookies[auth.COOKIE]
        for changed in (True, False):
            client.get("/api/auth/google", follow_redirects=False)
            state = client.cookies["cardline_entrada"]
            if changed:
                client.cookies.delete(auth.COOKIE)
            back = client.get(f"/api/auth/google/callback?state={state}&code=x", follow_redirects=False)
            if changed:
                assert "login_erro" in back.headers["location"]
                client.cookies.set(auth.COOKIE, cookie, domain="teste.dev")
            else:
                assert back.headers["location"] == "/"
                user = client.get("/api/auth/me").json()["user"]
                assert user["id"] == guest["user"]["id"] and user["email"] == "nova@teste.dev"


def test_guest_respects_closed_registration_and_never_becomes_admin(settings):
    settings.allowed_emails = []
    with TestClient(create_app(settings)) as client:
        assert not client.get("/api/auth/me").json()["guests"]
        assert client.post("/api/auth/guest", headers={"X-Aidlepets-Guest": "1"}).status_code == 403
        settings.admin_email = ""
        con = db.connect(settings.db_path)
        guest = auth.new_guest(con)
        assert not auth.is_admin(con, settings, guest)


def test_guest_can_delete_the_account(settings):
    with TestClient(create_app(settings)) as client:
        assert client.post("/api/auth/guest").status_code == 403
        user = enter_guest(client)["user"]
        con = db.connect(settings.db_path)
        with con:
            con.execute("UPDATE users SET created_at = '2020-01-01T00:00:00+00:00' WHERE id = ?", (user["id"],))
        assert client.get("/api/auth/me").json()["guest"]
        assert client.request("DELETE", "/api/account", json={"confirm": user["handle"]}).status_code == 200
        assert auth.get_user(con, user["id"]) is None


def start_agent(client):
    from urllib.parse import urlsplit

    response = client.post("/api/auth/agent", headers={"X-Aidlepets-Guest": "1"})
    assert response.status_code == 201 and response.headers["cache-control"] == "no-store"
    assert auth.COOKIE not in response.cookies
    data = response.json()
    link = urlsplit(data["claim_url"])
    assert link.path == "/retomar" and link.fragment and not link.query
    assert data["token"] not in data["claim_url"]
    return data, link.fragment


def claim(client, secret):
    return client.post("/api/auth/claim", json={"secret": secret}, headers={"X-Aidlepets-Claim": "1"})


def test_agent_starts_plays_and_delivers_without_a_browser(settings, monkeypatch):
    from datetime import datetime, timedelta

    google = FakeGoogle(monkeypatch)
    con = db.connect(settings.db_path)
    with TestClient(create_app(settings)) as agent:
        landing = agent.get("/")
        assert "/agente.md" in landing.headers["link"] and "Play aidlepets.com" in landing.text
        guide = agent.get("/agente.md").text
        assert all(word in guide for word in ("/api/auth/agent", "X-Aidlepets-Guest: 1", "claim_url", "agend", "cafune"))
        data, secret = start_agent(agent)
        now = datetime.now().astimezone()
        for field, days in (("expires_at", 30), ("claim_expires_at", 7)):
            assert timedelta(days=days, seconds=-10) < datetime.fromisoformat(data[field]) - now <= timedelta(days=days)
        assert con.execute("SELECT token_hash FROM claim_links").fetchone()[0] != secret
        assert agent.get("/api/auth/me").json()["user"] is None
        headers = {"Authorization": f"Bearer {data['token']}"}
        assert agent.get("/api/pet/openapi", headers=headers).status_code == 200
        assert agent.get("/api/pet/manual", headers=headers).status_code == 200
        assert agent.post("/api/pet", headers=headers, json={"name": "Pipoca"}).status_code == 201
        assert agent.post("/api/pet/act", headers=headers, json={"action": "carinho", "arg": "cafune"}).status_code == 200
        assert agent.post("/api/auth/agent", headers=headers).status_code == 403
        assert agent.post("/api/auth/claim", headers=headers, json={"secret": secret}).status_code == 403
        assert agent.post("/api/pet/claim-link", headers=headers).status_code in (404, 405)
        assert agent.get("/api/tokens", headers=headers).status_code == 403
        owner = TestClient(agent.app)
        preview = owner.get("/retomar")
        assert preview.headers["cache-control"] == "no-store" and auth.COOKIE not in preview.cookies
        assert owner.post("/api/auth/claim", json={"secret": secret}).status_code == 403
        assert claim(owner, secret).status_code == 200
        assert claim(TestClient(agent.app), secret).status_code == 410
        assert owner.get("/api/pet").json()["pet"]["name"] == "Pipoca"
        who = owner.get("/api/auth/me").json()
        assert who["guest"] and who["user"]["public"] and not who["user"]["ranked"]
        assert login(owner, google, "dona@teste.dev").status_code == 200
        assert owner.get("/api/tokens").json()["days"] == [30, 90, 365]
        screen = agent.get("/api/pet", headers=headers).json()
        assert screen["pet"]["name"] == "Pipoca"
        assert screen["token_expiry"]["expires_at"] == data["expires_at"]
        assert not screen["token_expiry"]["guest"]


def test_claim_keeps_the_other_ranch_and_respects_the_deadline(settings):
    with TestClient(create_app(settings)) as client:
        assert client.post("/api/auth/agent").status_code == 403
        _, secret = start_agent(client)
        current = enter_guest(client)
        assert claim(client, secret).status_code == 409
        assert client.get("/api/auth/me").json()["user"] == current["user"]
        assert claim(TestClient(client.app), secret).status_code == 200
        other = TestClient(client.app)
        _, expired = start_agent(other)
        with db.connect(settings.db_path) as con:
            con.execute("UPDATE claim_links SET expires_at = '2020-01-01T00:00:00+00:00'")
        assert claim(other, expired).status_code == 410
        assert auth.COOKIE not in other.cookies
        settings.allowed_emails = []
        assert other.post("/api/auth/agent", headers={"X-Aidlepets-Guest": "1"}).status_code == 403


def test_only_one_browser_can_confirm_the_same_delivery(settings):
    from concurrent.futures import ThreadPoolExecutor

    with TestClient(create_app(settings)) as client:
        _, secret = start_agent(client)
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: claim(TestClient(client.app), secret).status_code, range(2)))
        assert sorted(results) == [200, 410]
        assert db.connect(settings.db_path).execute("SELECT COUNT(*) FROM sessions").fetchone()[0] == 1


def test_claim_table_migrates_from_101(tmp_path):
    import sqlite3

    path = tmp_path / "antes.db"
    with sqlite3.connect(path) as old:
        old.executescript("CREATE TABLE users(id INTEGER PRIMARY KEY, handle TEXT, public INTEGER DEFAULT 1); PRAGMA user_version = 101;")
    with db.connect(path) as con:
        assert con.execute("PRAGMA user_version").fetchone()[0] >= 102
        assert con.execute("SELECT COUNT(*) FROM claim_links").fetchone()[0] == 0


def test_guest_hands_over_the_same_ranch_and_loses_the_session(settings, monkeypatch):
    google = FakeGoogle(monkeypatch)
    path = "/api/auth/claim-link"
    headers = {"X-Aidlepets-Claim": "1"}
    with TestClient(create_app(settings)) as browser:
        assert browser.post(path, headers=headers).status_code == 403
        guest = enter_guest(browser)
        assert browser.post("/api/pet", json={"name": "Pipoca"}).status_code == 201
        token = browser.post("/api/tokens", json={"name": "IA"}).json()["token"]
        bearer = {"Authorization": f"Bearer {token}"}
        assert browser.post(path).status_code == 403
        assert browser.post(path, headers={**headers, **bearer}).status_code == 403
        first = browser.post(path, headers=headers)
        assert first.status_code == 201 and first.headers["cache-control"] == "no-store"
        assert set(first.json()) == {"claim_url", "claim_expires_at"}
        second = browser.post(path, headers=headers).json()
        owner = TestClient(browser.app)
        assert claim(owner, first.json()["claim_url"].split("#")[1]).status_code == 410
        assert claim(owner, second["claim_url"].split("#")[1]).status_code == 200
        assert owner.get("/api/auth/me").json()["user"]["id"] == guest["user"]["id"]
        assert browser.get("/api/auth/me").json()["user"] is None
        assert browser.post(path, headers=headers).status_code == 403
        assert browser.get("/api/pet", headers=bearer).json()["pet"]["name"] == "Pipoca"
        pending = owner.post(path, headers=headers).json()
        assert login(owner, google, "dona@teste.dev").status_code == 200
        assert owner.post(path, headers=headers).status_code == 403
        assert claim(browser, pending["claim_url"].split("#")[1]).status_code == 410


def view_link(client, token, **body):
    from urllib.parse import urlsplit

    response = client.post("/api/pet/view-link", headers={"Authorization": f"Bearer {token}"}, json=body)
    assert response.status_code == 201
    link = urlsplit(response.json()["view_url"])
    assert link.path == "/olhar" and link.fragment and not link.query
    return link.fragment


def look(client, secret):
    return client.post("/api/auth/view", json={"secret": secret}, headers={"X-Aidlepets-View": "1"})


def test_view_link_shows_the_screen_but_never_acts(settings, monkeypatch):
    FakeGoogle(monkeypatch)
    with TestClient(create_app(settings)) as agent:
        data, _ = start_agent(agent)
        token = data["token"]
        secret = view_link(agent, token)
        con = db.connect(settings.db_path)
        assert con.execute("SELECT token_hash FROM view_links").fetchone()[0] != secret

        browser = TestClient(agent.app)
        assert browser.get("/olhar").headers["referrer-policy"] == "no-referrer"
        assert browser.post("/api/auth/view", json={"secret": secret}).status_code == 403
        opened = look(browser, secret)
        assert opened.status_code == 200 and opened.json()["path"].startswith("/@visitante-")
        me = browser.get("/api/auth/me").json()
        assert me["view"]["expires_at"] and me["user"]["email"] == "" and not me["admin"]
        assert browser.get(f"/api/profiles/{me['user']['handle']}").json()["own"]
        screen = browser.get("/api/pet").json()
        assert screen["mine"]
        assert browser.get("/api/meta").status_code == 200
        assert browser.post("/api/pet", json={"name": "Pipoca"}).status_code == 403
        assert browser.post("/api/pet/view-link").status_code == 403  # o link não gera outro
        assert browser.get("/api/tokens").status_code == 403
        assert browser.get("/api/push").status_code == 403
        assert browser.request("DELETE", "/api/account", json={"confirm": me["user"]["handle"]}).status_code == 403
        assert browser.post("/api/auth/claim-link", headers={"X-Aidlepets-Claim": "1"}).status_code == 403
        assert look(TestClient(agent.app), secret).status_code == 200  # serve de novo até vencer

        newer = view_link(agent, token)  # o novo troca o anterior
        assert browser.get("/api/pet").status_code == 401
        assert look(browser, secret).status_code == 410
        assert look(browser, newer).status_code == 200


def test_view_link_expires_and_dies_with_its_token(settings, monkeypatch):
    from datetime import datetime, timedelta

    FakeGoogle(monkeypatch)
    with TestClient(create_app(settings)) as agent:
        data, _ = start_agent(agent)
        headers = {"Authorization": f"Bearer {data['token']}"}
        for bad in ("amanhã", "2099-01-01T00:00:00", "2020-01-01T00:00:00+00:00"):
            assert agent.post("/api/pet/view-link", headers=headers, json={"expires_at": bad}).status_code == 400
        wanted = (datetime.now().astimezone() + timedelta(days=3)).replace(microsecond=0)
        long = agent.post("/api/pet/view-link", headers=headers, json={"expires_at": wanted.isoformat()}).json()
        assert datetime.fromisoformat(long["expires_at"]) == wanted
        capped = agent.post("/api/pet/view-link", headers=headers, json={"expires_at": "2099-01-01T00:00:00+00:00"}).json()
        assert datetime.fromisoformat(capped["expires_at"]) == datetime.fromisoformat(data["expires_at"])
        made = agent.post("/api/pet/view-link", headers=headers).json()
        left = datetime.fromisoformat(made["expires_at"]) - datetime.now().astimezone()
        assert timedelta(minutes=59) < left <= timedelta(minutes=60)

        con = db.connect(settings.db_path)
        secret = view_link(agent, data["token"])
        browser = TestClient(agent.app)
        assert look(browser, secret).status_code == 200
        with con:
            con.execute("UPDATE view_links SET expires_at = '2020-01-01T00:00:00+00:00'")
        assert browser.get("/api/pet").status_code == 401
        assert browser.get("/api/auth/me").json()["user"] is None

        secret = view_link(agent, data["token"])
        assert look(browser, secret).status_code == 200
        with con:
            con.execute("DELETE FROM api_tokens")  # revogar o token fecha o link
        assert browser.get("/api/pet").status_code == 401


def test_view_link_does_not_replace_an_open_account(settings, monkeypatch):
    FakeGoogle(monkeypatch)
    with TestClient(create_app(settings)) as client:
        data, _ = start_agent(client)
        secret = view_link(client, data["token"])
        other = TestClient(client.app)
        current = enter_guest(other)
        assert look(other, secret).status_code == 409
        assert other.get("/api/auth/me").json()["user"] == current["user"]
