"""A página de entrada: a vitrine aberta (os primeiros do servidor), quem aparece nela e o guia do agente de IA."""
import json
import time

import pytest
from fastapi.testclient import TestClient

from cardline import auth, db, pet, petshowcase
from cardline.config import Settings
from cardline.server import create_app


pytestmark = pytest.mark.contas  # a entrada é de quem não tem conta: sem o login automático dos testes


@pytest.fixture
def site(tmp_path):
    settings = Settings(root=tmp_path, public_url="https://aidlepets.com")
    con = db.connect(settings.db_path)
    ids = {}
    for name in ("Ana", "Bia", "Caio"):
        user = auth.upsert_user(con, f"{name.lower()}@teste.dev", f"{name} Sobrenome")
        pet.hatch(con, user.id, None, f"Bicho{name}")
        ids[name] = user.id
    for name, xp in (("Ana", 5000), ("Bia", 9000), ("Caio", 100)):
        row = con.execute("SELECT id, state FROM pets WHERE user_id = ?", (ids[name],)).fetchone()
        with con:
            con.execute("UPDATE pets SET state = ? WHERE id = ?", (json.dumps(json.loads(row["state"]) | {"xp": xp}), row["id"]))
    petshowcase.forget(str(settings.db_path))
    with TestClient(create_app(settings)) as client:
        yield client, con, ids, settings


def names(client):
    d = client.get("/api/pet/vitrine").json()
    return [d["pets"][str(r["id"])]["name"] for r in d["tops"]["nivel"]]


def test_the_showcase_is_open_and_never_says_whose_pet_it_is(site):
    client, con, ids, _ = site
    r = client.get("/api/pet/vitrine")
    assert r.status_code == 200 and names(client) == ["BichoBia", "BichoAna", "BichoCaio"]
    assert "Sobrenome" not in r.text and "@" not in r.text and "handle" not in r.text and "owner" not in r.text
    assert r.json()["totals"]["pets"] == 3 and len(r.json()["week"]) == 3
    assert client.get("/api/pet").status_code == 401  # só ela é aberta


def test_who_leaves_the_showcase_leaves_at_once(site):
    client, con, ids, _ = site
    assert "BichoBia" in names(client)
    client.cookies.set(auth.COOKIE, auth.new_session(con, ids["Bia"]))
    assert client.get("/api/auth/me").json()["user"]["ranked"] is True
    assert client.patch("/api/profile", json={"ranked": False}).json()["ranked"] is False
    assert names(client) == ["BichoAna", "BichoCaio"]
    client.patch("/api/profile", json={"ranked": True, "public": False})  # o perfil privado também não aparece
    assert "BichoBia" not in names(client)


def test_the_token_reads_the_showcase_too(site):
    client, con, ids, _ = site
    token, _meta = auth.new_token(con, ids["Ana"], "agente", "bichinho", 30)
    assert client.get("/api/pet/vitrine", headers={"Authorization": f"Bearer {token}"}).status_code == 200


def test_reading_the_showcase_writes_nothing(tmp_path):
    # sem o servidor: a agenda dele anda o jogo por conta própria e gravaria no meio da conferência
    con = db.connect(tmp_path / "vitrine.db")
    pet.hatch(con, auth.upsert_user(con, "ana@teste.dev", "Ana").id, None, "Bicho")
    before = list(con.iterdump())
    for hours in (0, 6, 48):
        petshowcase.build(con, time.time() + hours * 3600)
    assert list(con.iterdump()) == before


def test_the_agent_guide_is_open_and_points_to_real_routes(site):
    client, con, ids, _ = site
    r = client.get("/agente.md")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/markdown")
    assert "https://aidlepets.com/api/pet/openapi" in r.text and "Authorization: Bearer" in r.text
    token, _meta = auth.new_token(con, ids["Ana"], "agente", "bichinho", 30)
    for path in ("/api/pet", "/api/pet/openapi", "/api/pet/manual?formato=md"):
        assert f"https://aidlepets.com{path}" in r.text
        assert client.get(path, headers={"Authorization": f"Bearer {token}"}).status_code == 200


def test_the_root_opens_on_the_landing_and_a_profile_does_not(site):
    client, *_ = site
    assert 'class="landing" id="login">' in client.get("/").text
    assert 'class="landing" id="login" hidden>' in client.get("/@alguem").text


def test_the_page_no_longer_carries_the_cardline_brand(site):
    client, *_ = site
    assert "Cardline" not in client.get("/nao-existe", headers={"accept": "text/html"}).text
    for path in ("/brand/simbolo.svg", "/brand/nome-escuro.svg", "/brand/nome-claro.svg", "/landing/bosque-noite.webp",
                 "/fontes/jersey-10.woff2", "/icon-512.png"):
        assert client.get(path).status_code == 200, path


def test_the_arena_top_is_the_last_arena_night_with_who_fought_it(tmp_path):
    """O placar da última Noite da agenda (22/12/2026, o dono), com o bichinho que lutou, mesmo que seja um morador do rancho."""
    from cardline import petnoite
    con = db.connect(tmp_path / "noite.db")
    now = time.time()
    assert petshowcase.build(con, now)["tops"]["arena"] == []
    start = petnoite._scheduled(now) - petnoite.WEEK
    ids, pids = {}, {}
    for name in ("Ana", "Bia", "Caio"):
        ids[name] = auth.upsert_user(con, f"{name.lower()}@teste.dev", name).id
        pet.hatch(con, ids[name], None, f"Bicho{name}")
        pids[name] = con.execute("SELECT id FROM pets WHERE user_id = ?", (ids[name],)).fetchone()[0]
    with con:  # o da Bia foi para o rancho depois da Noite, e outro virou o ativo
        con.execute("UPDATE pets SET stash = ? WHERE id = ?", (pet._iso(now), pids["Bia"]))
        con.execute("UPDATE users SET ranked = 0 WHERE id = ?", (ids["Caio"],))
    pet.derive(con, ids["Bia"], None, None, "Outro", wild=7)
    with con:
        con.execute("UPDATE pets SET stash = NULL WHERE name = 'Outro'")

    def cycle(at, points):
        log = {"cycle": 1, "scores": {str(ids[n]): {"pontos": p} for n, p in points.items()},
               "who": {str(ids[n]): f"Bicho{n}" for n in points}, "pets": {str(ids[n]): pids[n] for n in points}}
        cols = {r["name"]: r for r in con.execute("PRAGMA table_info(pet_battles)")}
        row = {"at": pet._iso(at), "log": json.dumps(log)}
        for c, r in cols.items():
            if c not in row and r["notnull"] and r["dflt_value"] is None and not r["pk"]:
                row[c] = pids["Ana"] if "INT" in r["type"] else ""
        with con:
            con.execute(f"INSERT INTO pet_battles ({', '.join(row)}) VALUES ({', '.join('?' * len(row))})", list(row.values()))
    cycle(start + 60, {"Ana": 5, "Bia": 9, "Caio": 50})
    cycle(start + 300, {"Ana": 2, "Bia": 1})
    cycle(start - 3600, {"Ana": 99})  # fora da Noite não conta
    d = petshowcase.build(con, max(now, start + petnoite.STAY + petnoite.SETTLE + 1))
    assert d["tops"]["arena"] == [{"id": pids["Bia"], "value": 10}, {"id": pids["Ana"], "value": 7}]
    assert d["pets"][pids["Bia"]]["name"] == "BichoBia" and d["night"]


def test_the_tab_icon_carries_its_version(site):
    import re
    client, *_ = site
    icons = re.findall(r'href="(/(?:favicon|icon)[^"]+)"', client.get("/").text)
    assert len(icons) == 3 and all("?v=" in i for i in icons) and all(client.get(i).status_code == 200 for i in icons)


def test_the_installed_app_gets_the_icons_with_their_version(site):
    """O instalador do celular lê os ícones do manifesto: cada um com a versão, para o cache não devolver o antigo."""
    client, *_ = site
    r = client.get("/manifest.json")
    assert r.status_code == 200 and r.json()["name"] == "aidlepets" and len(r.json()["icons"]) == 4
    for icon in r.json()["icons"]:
        assert "?v=" in icon["src"] and client.get(icon["src"]).status_code == 200
