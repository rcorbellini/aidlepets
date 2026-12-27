"""Os dados dos balões da fase são os mesmos na página e pelo token."""
import time

from fastapi.testclient import TestClient
import pytest

from cardline import auth, pet, petarms, petlean
from cardline.server import create_app
from tests.test_pet import people, settings, patch_state, state_of, row_of  # noqa: F401


@pytest.mark.contas
def test_life_and_conditions_on_the_pet_token(settings, people):
    con, user, other, *_ = people
    now = time.time()
    pid = pet.hatch(con, user.id, None, "Cedro", now=now)
    patch_state(con, pid, energy=10., health=10., items={"guarana": 1})
    span = state_of(con, pid)["span"]
    pet.act(con, user.id, "comer", "guarana", now=now)
    token, _ = auth.new_token(con, user.id, "fase", "bichinho", 30)
    with TestClient(create_app(settings), headers={"Authorization": f"Bearer {token}"}) as client:
        p = client.get("/api/pet").json()["pet"]
        life = p["life"]
        assert life["lost"] == 1 and not life["partial"]
        assert life["elapsed"] + life["remaining"] == pytest.approx(span / pet.DAY - 1)
        assert p["scene"]["effects"]["turn"] in ("dia", "noite")
        assert p["scene"]["effects"]["arm_pct"] is None
    public = pet.view(con, user.id, other)["pet"]
    assert "life" not in public and "effects" not in public["scene"]


def test_legacy_losses_account_for_nectar_and_fountain(people):
    con, user, *_ = people
    now = time.time()
    pid = pet.hatch(con, user.id, None, "Cedro", now=now)
    row = row_of(con, pid)
    state = state_of(con, pid)
    del state["lost_days"]
    state["nectar_used"] = 1
    state["span"] += (pet.NECTAR_DAYS[0] - 2 + .4) * pet.DAY
    pet._upgrade(row, state, now)
    assert state["lost_days"] == 2 and state["lost_partial"]
    state["span"] += 3 * pet.DAY
    assert pet._upgrade(row, state, now)["lost_days"] == 2


def test_the_two_skies_share_the_arm_but_birth_only_changes_rest(monkeypatch):
    monkeypatch.setattr(pet, "weather", lambda *_: "calor")
    monkeypatch.setattr(petlean, "is_night", lambda _: False)
    arm = {"kind": "arma", "effect": next(iter(petarms.ARMS)), "arm": {"good": "dia", "bad": ["calor"]}}
    effects = pet._scene_effects({"birth": {"hates": "calor"}}, "brasa", [arm], "vulcao", 0)
    assert effects["arm_pct"] == -25
    assert [e["sign"] for e in effects["clock"]] == [1]
    assert {e["sign"] for e in effects["weather"]} == {-1, 0, 1}
    assert any("compensam" in e["text"] for e in effects["weather"])
    monkeypatch.setattr(petlean, "is_night", lambda _: True)
    night = pet._scene_effects({}, "mare", [arm], "vulcao", 0)
    assert night["arm_pct"] == -45 and not night["clock"]
    assert any("15% mais devagar" in e["text"] for e in night["weather"])

def test_night_separates_emotion_curiosity_and_combat(monkeypatch):
    monkeypatch.setattr(pet, "weather", lambda *_: "nublado")
    monkeypatch.setattr(petlean, "is_night", lambda _: True)
    monkeypatch.setattr(petlean, "_axes", lambda _: {"emocao": .6, "curiosidade": -.4, "coragem": -.3, "laco": .8})
    effects = pet._scene_effects({}, "brasa", [], "vulcao", 0)
    assert effects["turn"] == "noite" and not effects["weather"]
    entries = {e["text"]: e["sign"] for e in effects["clock"]}
    assert entries["Aprende mais com a derrota."] == 1
    assert entries["Acha menos na expedição que sair agora."] == -1
    assert entries["Tende a proteger o parceiro."] == 0
