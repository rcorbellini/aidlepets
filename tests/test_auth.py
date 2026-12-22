import base64
import json

import pytest
from fastapi.testclient import TestClient

from cardline import auth, db, youtube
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
        monkeypatch.setattr(youtube, "_request", self.request)

    def request(self, method, url, **kwargs):
        if url == youtube.DEVICE_URL:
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
    youtube.save_client(s, "123-abc.apps.googleusercontent.com", "segredo")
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
        assert client.get("/api/auth/me").json() == {"user": None, "google": True, "web": False}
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
    def google(method, url, **kwargs):
        if url == youtube.TOKEN_URL:
            return 200, {}, {"access_token": "tok"}
        assert url == auth.USERINFO_URL and kwargs["headers"]["Authorization"] == "Bearer tok"
        return 200, {}, {"email": "Alguem@Gmail.com", "email_verified": True, "name": "Alguém"}

    monkeypatch.setattr(youtube, "_request", google)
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

    def google(method, url, **kwargs):
        assert url == youtube.TOKEN_URL
        exchanged.update(kwargs["form"])
        return 200, {}, {"id_token": jwt({"iss": "https://accounts.google.com", "aud": "web-123.apps.googleusercontent.com",
                                          "email": "Dono@Teste.dev", "email_verified": True, "name": "Dono"})}

    monkeypatch.setattr(youtube, "_request", google)
    with TestClient(create_app(settings), base_url="https://cardiline.com.br") as client:
        lan = "http://192.168.31.51:8000"  # pela rede de casa (http): entra pelo código
        assert client.get(f"{lan}/api/auth/me").json()["web"] is False
        assert client.get(f"{lan}/api/auth/google", follow_redirects=False).status_code == 404
        assert client.get("/api/auth/me").json() == {"user": None, "google": True, "web": True}
        go = client.get("/api/auth/google", follow_redirects=False)
        to = urlparse(go.headers["location"])
        q = {k: v[0] for k, v in parse_qs(to.query).items()}
        assert go.status_code == 303 and to.netloc == "accounts.google.com"
        assert q["redirect_uri"] == "https://cardiline.com.br/api/auth/google/callback" and q["code_challenge_method"] == "S256"
        assert client.get(f"/api/auth/google/callback?state=forjado&code=x", follow_redirects=False).headers["location"].startswith("/?login_erro=")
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
