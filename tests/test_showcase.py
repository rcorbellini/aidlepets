"""A página de entrada: a vitrine aberta (os primeiros do servidor), quem aparece nela e o guia do agente de IA."""
import json
import time

import pytest
from fastapi.testclient import TestClient

from cardline import auth, db, pet, petopenapi, petshowcase
from cardline.config import Settings
from cardline.server import create_app


pytestmark = pytest.mark.contas  # a entrada é de quem não tem conta: sem o login automático dos testes


@pytest.fixture
def site(tmp_path):
    settings = Settings(root=tmp_path, public_url="https://aidlepets.com", rehearsal=True)  # a agenda mudaria as forças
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
    assert r.json()["totals"]["pets"] == 3 and len(r.json()["week"]) == 4
    assert client.get("/api/pet").status_code == 401  # só ela é aberta


def test_who_leaves_the_showcase_leaves_at_once(site):
    client, con, ids, _ = site
    assert "BichoBia" in names(client)
    client.cookies.set(auth.COOKIE, auth.new_session(con, ids["Bia"]))
    assert client.get("/api/auth/me").json()["user"]["ranked"] is True
    assert client.patch("/api/profile", json={"ranked": False}).json()["ranked"] is False
    assert names(client) == ["BichoAna", "BichoCaio"]
    profile = client.patch("/api/profile", json={"ranked": True, "public": False}).json()
    assert profile["public"] and "BichoBia" in names(client)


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
    assert all(word in r.text for word in ("token_expiry", "days_left", "7 dias", "1 ano", "revogar o antigo"))
    assert "token_expiry" in client.get("/").text
    for text in ("Play aidlepets.com", "Agent with only a browser? Create the ranch here", "Hand over ranch", "Create private link"):
        assert text in r.text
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


def test_the_declared_agent_shows_next_to_the_pet(site):
    """O valor atravessa o fio: do cabeçalho ou da escolha da pessoa até a vitrine, sempre um da lista."""
    client, con, ids, settings = site

    def shown():
        petshowcase.forget(str(settings.db_path))
        return {p["name"]: p.get("agent") for p in client.get("/api/pet/vitrine").json()["pets"].values()}
    token, meta = auth.new_token(con, ids["Ana"], "agente", "bichinho", 30)
    head = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/pet", headers=head).status_code == 200
    assert shown() == {"BichoAna": None, "BichoBia": None, "BichoCaio": None}  # usou o token, mas ninguém declarou
    wrong = client.get("/api/pet", headers=head | {auth.AGENT_HEADER: "Muse Spark 1.0"})
    assert wrong.status_code == 400 and all(k in wrong.json()["detail"] for k in auth.AGENTS)
    assert client.get("/api/pet", headers=head | {auth.AGENT_HEADER: " Muse "}).status_code == 200  # a caixa não importa
    assert shown() == {"BichoAna": "muse", "BichoBia": None, "BichoCaio": None}

    client.cookies.set(auth.COOKIE, auth.new_session(con, ids["Ana"]))
    path = f"/api/tokens/{meta['id']}"
    assert client.get("/api/tokens").json()["agents"] == auth.AGENTS
    assert client.patch(path, json={"agent": "inventado"}).status_code == 400
    assert client.patch(path, json={"agent": "oculto"}).json()["tokens"][0]["agent"] == "oculto"
    # quem escondeu sai na hora, sem esperar a memória da vitrine, e o cabeçalho não desfaz a escolha
    assert not any(p.get("agent") for p in client.get("/api/pet/vitrine").json()["pets"].values())
    client.get("/api/pet", headers=head | {auth.AGENT_HEADER: "duet"})
    assert shown()["BichoAna"] is None
    client.cookies.set(auth.COOKIE, auth.new_session(con, ids["Bia"]))
    assert client.patch(path, json={"agent": "dot"}).status_code == 404  # o token de outra conta


def test_the_last_used_agent_wins_and_an_old_one_leaves(site):
    client, con, ids, _ = site
    now = time.time()
    for agent, days in (("muse", 2), ("duet", 1), ("dot", 9)):
        _t, meta = auth.new_token(con, ids["Bia"], agent, "bichinho", 30, agent)
        with con:
            con.execute("UPDATE api_tokens SET last_used = ? WHERE id = ?", (pet._iso(now - days * 86400), meta["id"]))
    bia = next(p for p in petshowcase.build(con, now)["pets"].values() if p["name"] == "BichoBia")
    assert (bia["agent"], bia["agent_label"]) == ("duet", "Duet")
    late = petshowcase.build(con, now + 8 * 86400)["pets"].values()
    assert not any(p.get("agent") for p in late)


def test_the_message_and_the_guide_teach_the_same_list(site):
    client, *_ = site
    message = client.get("/").text.split('id="ld-prompt">')[1].split("</p>")[0]
    for text in (message, client.get("/agente.md").text, petopenapi.INTRO):
        assert auth.AGENT_HEADER in text and all(key in text for key in auth.AGENTS)


def test_every_agent_has_its_icon():
    from pathlib import Path
    from xml.etree import ElementTree

    art = Path("cardline/web/landing.js").read_text(encoding="utf-8").split("const AGENT_ART = {")[1].split("};")[0]
    icons = set()
    for key in auth.AGENTS:
        drawn = art.split(f"  {key}: '")[1].split("'")[0]
        svg = ElementTree.fromstring(f"<svg>{drawn}</svg>")
        assert svg.find("path") is not None and drawn not in icons, key
        icons.add(drawn)


def test_an_old_bank_gains_the_agent_column(tmp_path):
    path = tmp_path / "antigo.db"
    con = db.connect(path)
    user = auth.upsert_user(con, "ana@teste.dev", "Ana")
    auth.new_token(con, user.id, "antigo", "bichinho", 30)
    con.executescript("ALTER TABLE api_tokens RENAME COLUMN agent TO outra; PRAGMA user_version = 97;")
    con.close()
    con = db.connect(path)
    assert con.execute("PRAGMA user_version").fetchone()[0] == db.SCHEMA_VERSION >= 98
    assert auth.tokens(con, user.id)[0]["agent"] is None


def test_browser_agent_finds_the_api_before_guest_play(site):
    client, *_ = site
    home = client.get("/")
    assert "/llms.txt" in home.headers["link"]
    assert home.text.index("Start with the API") < home.text.index("Agent with only a browser? Create the ranch here") < home.text.index("login-body")
    index = client.get("/llms.txt")
    assert index.headers["content-type"].startswith("text/plain")
    assert "/agente.md" in index.text and client.get("/agente.md").text in index.text
    assert all(step in index.text for step in ("Entregar rancho", "minijogos", "uma visita a cada 30 minutos", "claim_url", "/@nome", "/retomar"))


def test_the_page_defaults_to_english_without_changing_the_api_language(site):
    client, con, ids, _ = site
    # A escolha é do navegador, independente do idioma do sistema e da conta do perfil.
    for path in ("/", "/@ana", "/retomar", "/nao-existe"):
        page = client.get(path, headers={"Accept": "text/html", "Accept-Language": "pt-BR"}).text
        assert '<html lang="en">' in page
        assert 'data-language="pt-BR" lang="pt-BR">Português</button>' in page
        assert '/messages.js?v=' in page and '/i18n.js?v=' in page
    assert client.get("/manifest.json").json()["lang"] == "en"
    token, _ = auth.new_token(con, ids["Ana"], "agente", "bichinho", 30)
    response = client.get("/api/pet", headers={"Authorization": f"Bearer {token}", "Accept-Language": "en"})
    assert response.status_code == 200
    assert response.json()["pet"]["name"] == "BichoAna"
    assert response.json()["pet"]["stage_label"] == "Jovem"
    # Mesmo na página inglesa, um agente continua lendo os dados originais e só as combinações já descobertas.
    data = response.json()
    assert data["dex"]["milestones"][-1]["text"] == "o amuleto brilhante: o dobro da chance de brilhante"
    for element in data["album"]["elements"]:
        assert element["label"] == pet.ELEMENTS[element["key"]]["label"]
        assert all(f["label"] == "???" and f["combo"] is None for f in element["forms"])
    assert client.get("/api/pet/vitrine").json()["week"] == petshowcase.week()


def test_the_rare_food_quota_is_the_same_for_an_agent_in_english(site):
    client, con, ids, _ = site
    uid = ids["Ana"]
    token, _ = auth.new_token(con, uid, "agente", "bichinho", 30)
    row = pet.active(con, uid)
    state = json.loads(row["state"])
    state["items"]["pimenta_dragao"] = 31
    state["shop"] = {"day": pet._day(time.time()), "n": {"pimenta_dragao": 4}}
    with con:
        con.execute("INSERT INTO pet_mats(user_id, key, n) VALUES (?, 'loja:quitanda', 9)", (uid,))
        con.execute("UPDATE pets SET state = ? WHERE id = ?", (json.dumps(state), row["id"]))
    response = client.get("/api/pet/feira", headers={"Authorization": f"Bearer {token}", "Accept-Language": "en"})
    assert response.status_code == 200
    stall = next(st for st in response.json()["stalls"] if st["key"] == "quitanda")
    foods = {item["key"]: item for item in stall["items"]}
    pepper = foods["pimenta_dragao"]
    assert pepper["label"] == "Pimenta-dragão" and pepper["n"] == 31
    assert pepper["sold"] and pepper["left"] == 0 and pepper["daily"] == 4
    assert foods["alga_lunar"]["left"] == 4 and not foods["alga_lunar"]["sold"]


def test_activity_migration_starts_without_inventing_actions(tmp_path):
    import sqlite3
    path = tmp_path / "antigo.db"
    with sqlite3.connect(path) as old:
        old.executescript("CREATE TABLE users(id INTEGER PRIMARY KEY, handle TEXT); INSERT INTO users VALUES(1, 'ana');"
                          "PRAGMA user_version = 104;")
    con = db.connect(path)
    db.MIGRATIONS[105](con)
    assert tuple(con.execute("SELECT handle, last_pet_action FROM users").fetchone()) == ("ana", None)


def test_activity_counts_successful_game_writes_once_per_account(site):
    client, con, ids, settings = site
    guest = auth.new_guest(con)
    token, _ = auth.new_token(con, ids["Ana"], "agente", "bichinho", 30)
    headers = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/pet", headers=headers).status_code == 200
    assert client.post("/api/pet/act", headers=headers, json={"action": "invalida"}).status_code == 400
    assert petshowcase.player_counts(con, time.time())["active_24h"] == 0
    for name in ("Lua", "Sol"):
        assert client.patch("/api/pet", headers=headers, json={"name": name}).status_code == 200
    client.cookies.set(auth.COOKIE, auth.new_session(con, ids["Bia"]))
    assert client.post("/api/pet/act", json={"action": "carinho"}).status_code == 200
    now = time.time()
    petshowcase.record_action(con, guest.id, now - 1)
    petshowcase.record_action(con, ids["Caio"], now - 86400)
    assert petshowcase.player_counts(con, now) == {"players": 4, "registered": 3, "active_24h": 3, "registered_active_24h": 2}
    assert petshowcase.player_counts(con, now + 86400)["active_24h"] == 0
    petshowcase.forget(str(settings.db_path))
    assert client.get(petshowcase.PATH, headers=headers).json()["totals"]["active_24h"] == 3
    spec = client.get(petopenapi.PATH, headers=headers).json()
    op = spec["paths"][petshowcase.PATH]["get"]
    assert op["security"] == []
    assert op["responses"]["200"]["content"]["application/json"]["schema"]["$ref"] == "#/components/schemas/Showcase"


def test_agent_breakdown_uses_one_visible_recent_declaration(site):
    client, con, ids, _ = site
    now = time.time()
    for name, agent, age in (("Ana", "muse", 20), ("Ana", "dot", 10), ("Ana", "duet", 8 * 86400),
                             ("Bia", "oculto", 10), ("Caio", "muse", 10)):
        _, meta = auth.new_token(con, ids[name], "agente", "bichinho", 30, agent)
        with con:
            con.execute("UPDATE api_tokens SET last_used = ? WHERE id = ?", (pet._iso(now - age), meta["id"]))
    with con:
        con.execute("UPDATE users SET ranked = 0 WHERE id = ?", (ids["Caio"],))
    totals = client.get(petshowcase.PATH).json()["totals"]
    assert totals["agents"] == 2 and totals["registered"] == 3
    assert totals["by_agent"] == {key: int(key == "dot") for key in auth.AGENTS}


def test_power_ranks_ranches_once_including_reserves_but_not_retired_or_hidden(site):
    client, con, ids, _ = site
    now = time.time()
    for name in ("Reserva", "Salão"):
        pet.derive(con, ids["Ana"], None, None, name, wild=7)
    with con:
        con.execute("UPDATE pets SET retired_at = ? WHERE name = 'Salão'", (pet._iso(now),))
        con.execute("UPDATE users SET ranked = 0 WHERE id = ?", (ids["Caio"],))
    rows = con.execute("SELECT * FROM pets WHERE user_id = ? AND retired_at IS NULL", (ids["Ana"],)).fetchall()
    assert len(rows) == 2
    expected = sum(pet._power(con, r, pet._stored(r, now) if r["stash"] else pet._open(r, now), now) for r in rows)
    data = client.get(petshowcase.PATH).json()
    podium = [(data["pets"][str(r["id"])]["name"], r["value"]) for r in data["tops"]["poder"]]
    assert sorted(name for name, _ in podium) == ["BichoAna", "BichoBia"]
    assert dict(podium)["BichoAna"] == round(expected, 2)
    assert podium[0][1] >= podium[1][1]


def test_monstrodex_versions_are_private_and_available_by_token(site):
    """A história, a origem e o visual são de quem criou, inclusive no acesso do agente."""
    from cardline import petart, petstories

    client, con, ids, _ = site
    token, _ = auth.new_token(con, ids["Ana"], "agente", "bichinho", 30)
    data = client.get("/api/pet", headers={"Authorization": f"Bearer {token}"}).json()
    rows = data["dex"]["species"]
    assert set(petstories.STORIES) == {row["key"] for row in rows}
    assert all(pt and en and pt != en for pt, en in petstories.STORIES.values())
    created, = (row for row in rows if row["rank"])
    assert created["family"] in petart.BODIES.values()
    assert (created["story"], created["story_en"]) == petstories.STORIES[created["key"]]
    specimen, = created["specimens"]
    assert specimen["name"] == "BichoAna" and specimen["stage"] == "jovem"
    assert specimen["rig"]["model"] == data["pet"]["sprite"]["rig"]["model"]
    assert specimen["source"] == "rancho" and not specimen["shiny"]
    assert all(not row["specimens"] and "story" not in row for row in rows if not row["rank"])
    client.cookies.set(auth.COOKIE, auth.new_session(con, ids["Bia"]))
    other = client.get("/api/pet", headers={"X-Cardline-Owner": str(ids["Ana"])}).json()
    assert other["mine"] is False and "dex" not in other
