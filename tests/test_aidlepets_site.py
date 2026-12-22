"""O aidlepets: o bichinho no domínio próprio, com o banco dele (a cópia do cardline da virada, em 22/12/2026). As cartas
ficaram no cardline; o túnel ainda leva as rotas do bichinho que chegam pelo cardline.com.br para cá."""
import pytest
from fastapi.testclient import TestClient

from cardline.config import Settings, for_site
from cardline.server import PET_ROUTES, create_app


def test_the_aidlepets_process_answers_on_its_own_address(tmp_path):
    base = Settings(root=tmp_path, public_url="https://cardline.com.br", aidlepets_url="https://aidlepets.com")
    pets = for_site(base, "aidlepets")
    assert pets.public_url == "https://aidlepets.com" and pets.site == "aidlepets"
    with pytest.raises(SystemExit):
        for_site(base, "outro")


def test_the_pet_routes_are_the_ones_the_tunnel_sends_from_the_cardline_address():
    for path in ("/api/pet", "/api/pet/act", "/api/pet/ao-vivo", "/api/pet-chat", "/api/pet-chat/12/items/3", "/api/ideas",
                 "/api/ideas/4", "/api/bots/estado"):
        assert PET_ROUTES.fullmatch(path), path
    for path in ("/api/petx", "/api/runs", "/api/notifications", "/api/auth/me", "/api/pets", "/api/bots"):
        assert not PET_ROUTES.fullmatch(path), path


def test_the_page_is_only_the_pet_and_the_card_routes_are_gone(tmp_path):
    settings = for_site(Settings(root=tmp_path, public_url="https://cardline.com.br", aidlepets_url="https://aidlepets.com"),
                        "aidlepets")
    with TestClient(create_app(settings)) as client:
        page = client.get("/")
        assert 'data-site="aidlepets"' in page.text and "<title>aidlepets</title>" in page.text
        assert client.get("/api/meta").json()["site"] == "aidlepets"
        for path in ("/api/runs", "/api/collection", "/api/sealed", "/api/lists", "/api/trades", "/api/feed", "/termos"):
            assert client.get(path).status_code in (401, 404), path

        def via(host, path):
            return client.get(path, headers={"cf-visitor": '{"scheme":"https"}', "host": host}, follow_redirects=False)

        # a regra do túnel traz as rotas do bichinho que chegam pelo cardline.com.br: ficam aqui, sem redirecionar
        assert via("cardline.com.br", "/api/bots/estado").status_code != 308
        # o resto vai para o endereço do aidlepets
        r = via("cardline.com.br", "/")
        assert r.status_code == 308 and r.headers["location"] == "https://aidlepets.com/"


def test_the_rehearsal_runs_without_the_agenda_and_without_phone_notices(tmp_path, monkeypatch):
    import time
    from cardline import push, server

    def no_real_push(*a, **k):
        raise AssertionError("o ensaio não monta o envio dos avisos")

    monkeypatch.setattr(push, "PushJob", no_real_push)
    ticks = []
    monkeypatch.setattr(server.petrupture, "reserve", lambda c, when: ticks.append(when))
    settings = for_site(Settings(root=tmp_path), "aidlepets")
    settings.rehearsal = True
    with TestClient(create_app(settings)) as client:
        time.sleep(0.3)
        # a cópia leva as inscrições dos celulares de verdade: o ensaio não manda nada
        assert client.post("/api/push/test").status_code == 409
    assert ticks == []  # e a agenda do bichinho não roda na cópia
