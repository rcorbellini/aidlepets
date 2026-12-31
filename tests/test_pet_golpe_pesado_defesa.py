"""O revide na caça com dois monstrinhos mordendo o mesmo tanque."""

import pytest

from test_pet_perto_e_longe import ROW, T0, state
from cardline import petdefense, petfighter


def test_the_heavy_blow_returns_only_the_targets_bites_once_without_stealing_extra_life(monkeypatch):
    # Os dois já começam perto dele. Cada um morde três vezes entre o primeiro ataque e o seguinte.
    monster = petdefense._monster("gosma", petdefense.MONSTERS["gosma"], 1000, 0, "folha", None)
    monster.update(x0=petdefense.PATH - petdefense.SURV_STOP, lane=8, hp=1000., armor=.25, dodge=0)
    monkeypatch.setattr(petdefense, "roster", lambda place, level: [monster, monster.copy()])
    monkeypatch.setattr(petdefense, "LEVEL_TIME", 5.2)
    f = petdefense.fighter(ROW, state("golpe_pesado"), [], T0, True, "praca")
    f.update(rate=.2, dmg=10., hp=1500., guard=.75, defense=0., lifesteal=.25, thorns=0., regen=0., crit=1.,
             double=1., every=1000, skill=None, reach=40., element=None, element2=None)

    def run(counter):
        return petdefense.simulate("praca", 5, [f | {"heavy_counter": counter}], record=True, seed="mordidas")

    plain, heavy = run(0), run(f["heavy_counter"])
    before, after = plain["shots"], heavy["shots"]
    assert len(after) == 4 and before[:2] == after[:2]
    assert before[3] == after[3]  # o segundo golpe do Duplo
    assert plain["post_stats"][0]["cura"] == heavy["post_stats"][0]["cura"] > 0
    t, _, target, hit, _ = after[2]
    bites = [b for b in heavy["bites"] if b[1] == target]
    assert len(bites) == 3 and 3 < bites[-1][0] < t
    wind = petfighter.Windup(f, petdefense.LEVEL_TIME, hp_max=f["hp"])
    for _ in bites:
        wind.hold(target, monster["hp"] * petdefense.ATK_K)
    # A força antes da guarda dele entra na reserva. A armadura da gosma segura o revide mesmo num crítico.
    expected = wind.counterblow(t, target) * (1 - monster["armor"])
    assert hit - before[2][3] == pytest.approx(expected, abs=.1) and expected > 0

    # O escudo absorve as duas pancadas de abertura e uma terceira, com o revide inteiro.
    monster["shield"] = 3
    blocked = run(f["heavy_counter"])["shots"]
    assert blocked[2][3:5] == [0, 10] and blocked[3] == before[3]
