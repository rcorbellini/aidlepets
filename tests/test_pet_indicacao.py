"""A indicação: o link, os presentes da entrada, do vínculo e das fases, e os cuidados contra o abuso."""

import json

import pytest
from fastapi.testclient import TestClient

from cardline import auth, db, google, pet, petreferral
from cardline.config import Settings
from cardline.server import create_app

from tests.test_auth import FakeGoogle, login

pytestmark = pytest.mark.contas  # aqui o login é o de verdade


@pytest.fixture
def settings(tmp_path):
    s = Settings(root=tmp_path, admin_email="dono@teste.dev")
    google.save_client(s, "123-abc.apps.googleusercontent.com", "segredo")
    return s


def gifts(con, user_id):
    return [(r["step"], r["side"]) for r in con.execute("SELECT step, side FROM referral_gifts WHERE user_id = ? ORDER BY id", (user_id,))]


def test_the_referral_link_pays_both_sides_at_start_link_and_each_stage(settings, monkeypatch):
    fake = FakeGoogle(monkeypatch)
    con = db.connect(settings.db_path)
    with TestClient(create_app(settings)) as host, TestClient(create_app(settings)) as friend:
        login(host, fake, "ana@teste.dev")
        ana = auth.by_email(con, "ana@teste.dev")
        mine = host.get("/api/pet/indicacao").json()
        code = mine["code"]
        assert mine["url"].endswith(f"/?indicacao={code}") and mine["referred"] == 0
        assert host.get("/api/pet/indicacao").json()["code"] == code  # o código não muda
        assert [r["step"] for r in mine["rewards"]] == list(petreferral.STEPS)
        # o link guarda o código no navegador de quem chega, e a prévia mostra de quem é, sem e-mail
        landing = friend.get(f"/?indicacao={code}")
        assert friend.cookies.get(petreferral.COOKIE) == code and f"/agente.md?indicacao={code}" in landing.headers["link"]
        preview = friend.get(f"/api/auth/indicacao/{code}").json()
        assert preview["handle"] == ana.handle and "email" not in preview
        assert friend.get("/api/auth/indicacao/zzzzzzzz").status_code == 404
        # a visitante que nasce pelo link ganha a entrada; quem indicou, nada só por ela entrar
        assert friend.post("/api/auth/guest", headers={"X-Aidlepets-Guest": "1"}).status_code == 200
        assert petreferral.COOKIE not in friend.cookies  # usado, sai do navegador
        guest = friend.get("/api/auth/me").json()["user"]
        assert gifts(con, guest["id"]) == [("entrada", "indicado")] and gifts(con, ana.id) == []
        # sem bichinho, o presente espera; depois de chocar, abre no bolso dele
        assert friend.post("/api/pet/act", json={"action": "presente_indicacao", "arg": "todos"}).status_code in (400, 404, 409)
        assert friend.post("/api/pet", json={"name": "Brisa"}).status_code == 201
        before = friend.get("/api/pet").json()
        assert before["referral"] == {"waiting": 1}
        coins = before["pet"]["coins"]
        opened = friend.post("/api/pet/act", json={"action": "presente_indicacao", "arg": "todos"}).json()
        assert "5.000 moedas" in opened["result"]["text"] and opened["referral"] == {"waiting": 0}
        after = friend.get("/api/pet").json()
        assert after["pet"]["coins"] == coins + 5_000 and after["referral"] == {"waiting": 0}
        # vincular o Google: os dois ganham o ovo
        assert login(friend, fake, "bia@teste.dev").json()["user"]["id"] == guest["id"]
        assert gifts(con, guest["id"])[-1] == ("vinculo", "indicado") and gifts(con, ana.id)[-1] == ("vinculo", "indicou")
        assert friend.post("/api/pet/act", json={"action": "presente_indicacao", "arg": "todos"}).status_code == 200
        eggs = pet.eggs(con, guest["id"])
        assert len(eggs) == 1 and eggs[0]["origin"] == "indicacao" and eggs[0]["floor"] == "raro"
        # a fase: o primeiro bichinho que vira adulto paga o jovem e o adulto (o caminho), uma vez por conta
        row = con.execute("SELECT * FROM pets WHERE user_id = ?", (guest["id"],)).fetchone()
        state = json.loads(row["state"])
        state["xp"] = pet.STAGES[2][2]
        with con:
            con.execute("UPDATE pets SET state = ? WHERE id = ?", (json.dumps(state), row["id"]))
        friend.get("/api/pet")
        assert [s for s, side in gifts(con, ana.id)][-2:] == ["jovem", "adulto"]
        with con:
            assert petreferral.grew(con, guest["id"], "adulto") == []  # outro bichinho adulto não paga de novo
        summary = host.get("/api/pet/indicacao").json()
        assert summary["referred"] == 1 and summary["linked"] == 1 and summary["friends"][0]["stages"] == ["jovem", "adulto"]
        assert len(summary["waiting"]) == 3  # o vínculo, o jovem e o adulto de quem indicou


def test_a_referral_cannot_be_reused_or_self_made_and_new_guests_alone_pay_the_referrer_nothing(settings):
    con = db.connect(settings.db_path)
    ana = auth.upsert_user(con, "ana@teste.dev", "Ana")
    code = petreferral.code_of(con, ana.id)
    with con:
        assert not petreferral.attach(con, ana.id, code, "google")  # ninguém se indica
        assert not petreferral.attach(con, auth.new_guest(con).id, "naoexiste", "visitante")  # código de fora da forma
    guest = auth.new_guest(con)
    with con:
        assert petreferral.attach(con, guest.id, code.upper(), "visitante")  # o código vale sem diferenciar maiúsculas
        assert not petreferral.attach(con, guest.id, code, "visitante")  # a conta é indicada uma vez só
    assert gifts(con, guest.id) == [("entrada", "indicado")] and gifts(con, ana.id) == []  # quem indicou, nada ainda
    # a fase antes do vínculo paga só a quem entrou; quem indicou leva quando ela vincula o Google
    with con:
        assert petreferral.grew(con, guest.id, "jovem") == ["jovem"]
    assert gifts(con, ana.id) == []
    with con:
        assert petreferral.linked(con, guest.id) and not petreferral.linked(con, guest.id)  # o vínculo paga uma vez
    assert gifts(con, ana.id) == [("vinculo", "indicou"), ("jovem", "indicou")]


def test_only_the_first_referrals_of_the_week_pay_the_referrer(settings):
    from datetime import datetime, timedelta

    con = db.connect(settings.db_path)
    ana = auth.upsert_user(con, "ana@teste.dev", "Ana")
    code = petreferral.code_of(con, ana.id)
    monday = datetime(2027, 1, 4, 10, tzinfo=petreferral.TZ).timestamp()  # uma segunda-feira
    guests = []
    for k in range(petreferral.WEEK_CAP + 2):  # sete contas na mesma semana, pelo mesmo código (o agente que cria várias)
        g = auth.new_guest(con)
        with con:
            assert petreferral.attach(con, g.id, code, "agente", monday + k * 3600)
            petreferral.linked(con, g.id, monday + k * 3600 + 60)
            petreferral.grew(con, g.id, "veterano", monday + k * 3600 + 120)
        guests.append(g)
    assert all(gifts(con, g.id)[:2] == [("entrada", "indicado"), ("vinculo", "indicado")] for g in guests)  # todas ganham as delas
    assert gifts(con, ana.id).count(("vinculo", "indicou")) == petreferral.WEEK_CAP  # quem indicou, só pelas cinco primeiras
    assert gifts(con, ana.id).count(("veterano", "indicou")) == petreferral.WEEK_CAP
    assert petreferral.week_used(con, ana.id, monday) == petreferral.WEEK_CAP
    # a semana seguinte começa do zero
    later = auth.new_guest(con)
    with con:
        petreferral.attach(con, later.id, code, "agente", monday + 7 * 86400)
        petreferral.linked(con, later.id, monday + 7 * 86400 + 60)
    assert gifts(con, ana.id).count(("vinculo", "indicou")) == petreferral.WEEK_CAP + 1
    assert petreferral.week_used(con, ana.id, monday - timedelta(days=1).total_seconds()) == 0  # o domingo de antes é outra semana


def test_an_agent_starts_referred_through_the_api_and_the_guide_says_how(settings):
    con = db.connect(settings.db_path)
    ana = auth.upsert_user(con, "ana@teste.dev", "Ana")
    code = petreferral.code_of(con, ana.id)
    with TestClient(create_app(settings)) as agent:
        guide = agent.get(f"/agente.md?indicacao={code}").text
        assert f"/api/auth/agent?indicacao={code}" in guide and "presente_indicacao" in guide
        assert f"?indicacao={code}" not in agent.get("/agente.md").text
        data = agent.post(f"/api/auth/agent?indicacao={code}", headers={"X-Aidlepets-Guest": "1"})
        assert data.status_code == 201 and data.headers["cache-control"] == "no-store"
        headers = {"Authorization": f"Bearer {data.json()['token']}"}
        me = agent.get("/api/pet/indicacao", headers=headers).json()  # o escopo do token alcança a indicação
        assert me["referred_by"]["who"]["handle"] == ana.handle and len(me["waiting"]) == 1
        assert gifts(con, ana.id) == []  # quem indicou ganha do vínculo em diante


def test_the_referral_schema_migrates_from_the_previous_version(tmp_path):
    path = tmp_path / "antigo.db"
    con = db.connect(path)
    for table in ("referral_gifts", "referrals", "referral_codes"):
        con.execute(f"DROP TABLE {table}")
    con.execute("PRAGMA user_version = 107")
    con.commit()
    con.close()
    con = db.connect(path)
    names = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    assert {"referral_codes", "referrals", "referral_gifts"} <= names
