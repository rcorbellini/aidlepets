"""A vida dos monstrinhos por fase (02/01/2027, o pedido do dono): os itens pesam menos na defesa e no covil, os monstrinhos
crescem mais a cada fase (2.000, 4.000 e 6.000), e os outros modos ficam como eram."""

import math
import random

import pytest

from cardline import pet, petdefense, petfighter, petgear, petreunion
from scripts.arena_balance import NOW, make

ROW, STATE, _ = make(17, level=60)


def state(force: int = 800) -> dict:
    return STATE | {"stats": {s: force for s in pet.STATS}}


def gear(level: int) -> list[dict]:
    return [dict(petgear.make(random.Random(7), level), kind=kind, level=level, rarity="raro", element="", effect="", refine=0)
            for kind in petgear.KINDS]


def step(level: int) -> float:
    """O quanto a vida cresce de um nível para o outro, sem o pedaço da reta do começo."""
    a, b = petdefense.life_level(level), petdefense.life_level(level + 1)
    return petdefense.GROWTH ** (b - a)


def test_the_monsters_grow_more_in_each_phase():
    assert [step(n) for n in (500, 3000, 5000, 7000)] == pytest.approx([1.006, 1.0065, 1.0075, 1.011])
    assert petdefense.life_level(2000) == pytest.approx(2000)  # até o 2.000, cada nível vale um
    assert [start for start, _ in petdefense.PHASES] == [start for start, _ in petdefense.GRADES]  # a fase muda com o grau


def test_each_door_is_harder_than_the_one_before():
    doors = [petdefense.wave_hp("pico", n) / petdefense.wave_hp("pico", n - 1) for n, _ in petdefense.GRADES]
    assert doors == sorted(doors) and doors[0] > 5 and doors[-1] > 2 * doors[0]


def test_the_frontier_starts_some_levels_ahead():
    assert petdefense.wave_hp("abismo", 100) == pytest.approx(petdefense.hp_at(100, petdefense.REGIONS["abismo"]["start"]))


@pytest.mark.parametrize("profile", ["defesa", "covil"])
def test_gear_levels_weigh_less_where_the_monsters_grow_less(profile):
    """Mil níveis de item valem perto de mil níveis de monstrinho, e a mesma coisa no golpe, no poder e na vida."""
    low, high = (petfighter.fighter(ROW, state(), gear(n), NOW, "pico", profile) for n in (1000, 2000))
    for key in ("dmg", "splash", "hp"):
        worth = math.log(high[key] / low[key]) / math.log(petdefense.GROWTH)
        assert 1000 < worth < 1250


def test_the_build_is_worth_many_levels_now():
    """Dobrar as forças valia uns dez níveis de monstrinho, e agora vale mais de cem."""
    weak, strong = (petfighter.fighter(ROW, state(n), gear(2000), NOW, "pico", "defesa") for n in (2000, 4000))
    assert math.log(strong["dmg"] / weak["dmg"]) / math.log(petdefense.GROWTH) > 60


@pytest.mark.parametrize("profile", ["arena", "chefoes", "ruptura"])
def test_the_other_modes_keep_the_full_weight_of_the_gear(profile, monkeypatch):
    before = petfighter.fighter(ROW, state(), gear(500), NOW, "pico", profile)
    monkeypatch.setattr(petgear, "SIEGE_GROWTH", 1.5)  # o peso da defesa não chega nos outros modos
    after = petfighter.fighter(ROW, state(), gear(500), NOW, "pico", profile)
    assert all(before[k] == after[k] for k in ("dmg", "splash", "hp"))


def test_the_rupture_keeps_its_own_curve():
    """A Ruptura é um evento nivelado: a vida das levas e o lutador dela não seguem as fases da defesa."""
    assert [petdefense.wave_hp("praia", n, event=True) for n in (1, 75)] == pytest.approx([8.0, 8.0 * 1.075 ** 74])
    plain, event = petdefense.roster("praia", 75), petdefense.roster("praia", 75, True)
    assert [m["kind"] for m in plain] == [m["kind"] for m in event]  # o mesmo sorteio: só a vida muda
    assert event[0]["hp"] / plain[0]["hp"] == pytest.approx(petdefense.event_hp_at(75) / petdefense.hp_at(75))
    items = gear(petdefense.EVENT_LEVEL)
    f = petfighter.fighter(ROW, state(60), items, NOW, "praia", "ruptura")
    assert f["item"] == pytest.approx(petgear.power(items, pet.lead(ROW, STATE)[0]))


def test_the_lair_follows_the_same_phases():
    ref = petreunion.lair_ref(7000)
    assert ref["scale"] == pytest.approx(petreunion.LAIR_SCALE * petdefense.hp_at(7000))
    assert petreunion.lair_ref(7010)["scale"] / ref["scale"] > petreunion.lair_ref(1010)["scale"] / petreunion.lair_ref(1000)["scale"]
