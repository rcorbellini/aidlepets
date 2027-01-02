"""A ficha de Suporte e o custo que seus efeitos cobram em combate."""

import time

import pytest
from fastapi.testclient import TestClient

from cardline import auth, pet, petpower, petsupport, pettalents
from cardline.server import create_app
from tests.test_pet import patch_state, people, settings, state_of  # noqa: F401


def test_support_tree_is_playable_with_token(settings, people):
    con, user, *_ = people
    now = time.time()
    pid = pet.hatch(con, user.id, None, "Cedro", now=now)
    patch_state(con, pid, xp=pet.xp_for(400), level=400)
    token, _ = auth.new_token(con, user.id, "treinador", "bichinho", 30)
    with TestClient(create_app(settings), headers={"Authorization": f"Bearer {token}"}) as client:
        sheet = client.get("/api/pet").json()["pet"]["talents"]
        branch = next(b for b in sheet["tree"]["branches"] if b["key"] == "suporte")
        assert len(branch["talents"]) == 10  # os oito e as duas pedras-chave
        for action, arg in (("talento", "bolha:1"), ("talento", "bolha:2"), ("atributo_talento", "bolha:1:aid_range"),
                            ("talento", "bolha:3"), ("atributo_talento", "bolha:2:aid_force"), ("talento", "bolha:4"),
                            ("talento", "bolha:5:manto"), ("atributo_talento", "bolha:3:aid_range"),
                            ("atributo_talento", "bolha:4:aid_force"), ("caminho", "dupla_confianca")):
            result = client.post("/api/pet/act", json={"action": action, "arg": arg})
            assert result.status_code == 200, result.text
    st = state_of(con, pid)
    mods = pettalents.learned_mods(st, [])
    assert mods["aid_shield"] == 5 and mods["aid_mantle"] == mods["aid_bond"] == 1
    assert (mods["aid_range"], mods["aid_force"]) == (10, 14)
    assert pettalents.lean(st) == "suporte"
    choices = [key for key, (level, spec) in petpower.PATH_OF.items() if spec.get("build") == "suporte"]
    assert len(choices) == 6
    assert petpower.PATH_OF["ultimo_de_pe"][0] == petpower.PATH_OF["chamado_volta"][0]


def test_aid_shares_charge_once_and_opens_only_for_an_ally():
    aid = petsupport.Support([{"aid_share": 5, "aid_open": 5}, {}, {}])
    charge = [0, 4, 7]
    assert aid.share(0, 2, [1, 2], charge, [8, 8, 8]) == pytest.approx(1.4)
    assert charge == [0, 4, 7.6]
    assert aid.hit(0, 3, 0, 100, [1]) == 50
    assert aid.hit(2, 3, 1, 10, []) == 10
    assert aid.hit(1, 3, 2, 10, [0]) == 85
    assert aid.hit(1, 3, 2, 10, [0]) == 10


def test_mantle_blocks_only_its_portion_and_cannot_be_chained():
    aid = petsupport.Support([{"aid_shield": 5, "aid_mantle": 1, "aid_dome": 1}, {}, {"aid_shield": 5, "aid_mantle": 1}])
    hp = [100, 100, 100]
    for t in (0, 1):
        aid.cast(0, t, [1], 100, "fogo", [], None)
    assert aid.holding(0, 6)
    aid.tick(7)
    assert aid.incoming(0, 7, 20, "fogo", [1], hp) == 20
    assert aid.incoming(1, 7, 20, ("fogo", "agua"), [0], hp) == 10
    for t in (8, 9):
        aid.cast(2, t, [1], 100, "fogo", [], None)
    assert aid.incoming(1, 9, 20, "fogo", [0, 2], hp) == 20


def test_reserve_is_paid_once_and_call_reduces_remaining_wait_once_per_fall():
    aid = petsupport.Support([{"aid_reserve": 5, "aid_last": 1}, {}, {"aid_call": 1}])
    hp = [aid.reserve(0, 100), 30, 20]
    assert hp[0] == 80
    assert aid.incoming(1, 5, 75, None, [0], hp) == 29
    assert hp[0] == 54
    aid.reset_life(0)
    assert aid.incoming(1, 6, 75, None, [0], hp) == 75
    calls = []
    for t in (6, 8):
        aid.cast(2, t, [], 500, "fogo", [1], lambda j, fraction: calls.append((j, fraction)))
    assert calls == [(1, .3)]
    aid.reset_life(1)
    assert aid.cast(2, 20, [], 500, "fogo", [1], lambda *_: None)


def test_shield_replay_stops_at_break_and_mantle_at_end_of_alliance():
    aid = petsupport.Support([{"aid_shield": 5}, {"aid_shield": 5, "aid_mantle": 1}, {}])
    hp = [200, 200, 200]
    for t in (0, 1):
        aid.cast(0, t, [2], 100, "brasa", [], None)
        aid.cast(1, t, [2], 100, "mare", [], None)
    assert aid.incoming(2, 2, 100, None, [0, 1], hp) == 10
    aid.tick(2.5)
    aid.reset_alliances()
    assert [(kind, duration) for _, _, _, kind, _, duration in aid.events] == [("shield", 1), ("mantle", 1.5)]
    assert aid.incoming(2, 2.6, 100, "mare", [0, 1], hp) == 100


def helper(**mods):
    """Um suporte de 1.000 de vida (o 0) e dois amigos de 100 (o 1 e o 2)."""
    return petsupport.Support([mods | {"hp_max": 1000}, {"hp_max": 100}, {"hp_max": 100}])


def heal(s, hp, times=1):
    for _ in range(times):
        s.basic(0, 0.0, [1, 2], hp, [1000, 100, 100], 10, lambda j, apply: 0.0, None)
    return hp


def test_the_support_has_two_keystones_and_three_abilities_like_the_other_builds():
    from cardline import petskills
    stones = [k for k, s in petskills.STONES.items() if s["build"] == "suporte"]
    assert [petskills.STONES[k]["need"] for k in stones] == [20, 40]
    assert {len(petskills.MENU[b]) for b in pettalents.BRANCHES} == {3} and petskills.MENU["suporte"] == petsupport.SKILLS
    mods = pettalents.learned_mods({"talents": stones, "talent_tree": pettalents.new_tree()}, [])
    assert mods["aid_triage"] == pytest.approx(1) and mods["aid_spill"] == pytest.approx(1) and mods["hp"] == pytest.approx(.9)


def test_triage_heals_by_his_life_and_on_every_blow_when_a_friend_is_low():
    assert heal(helper(aid_heal=5), [1000, 40, 100])[1] == 40  # sem ela, só um golpe em cada três cura
    low = heal(helper(aid_heal=5, aid_triage=1), [1000, 40, 100])
    assert low[1] == pytest.approx(40 + .8 * petsupport.TRIAGE_HIT * 1000)
    assert heal(helper(aid_heal=5, aid_triage=1), [1000, 60, 100])[1] == 60  # acima da metade, o ritmo de sempre


def test_the_overflowing_heal_becomes_a_bubble_up_to_the_cap():
    s = helper(aid_heal=5, aid_triage=1, aid_spill=1)
    hp = heal(s, [1000, 100, 100], 6)
    assert hp == [1000, 100, 100]
    assert 0 < s.bubble(1, 1) <= petsupport.SPILL_TOP * 100
    assert s.incoming(1, 1.0, 10, None, [0], hp) == 0 and s.credit[0] == pytest.approx(10)


def test_the_lent_shell_holds_and_pays_back_only_who_hit_it():
    s, hp = helper(aid_heal=1), [1000, 50, 100]
    row = s.use(0, {"key": "casca_emprestada", "dur": 4.0, "cap": .1, "back": .15}, 0.0, [1, 2], hp, [1000, 100, 100])
    assert row[4] == 1  # o mais ferido
    assert s.incoming(1, 1.0, 60, None, [0], hp, attacker="x") == 0
    assert s.payback(1.0) == []
    assert s.incoming(1, 2.0, 60, None, [0], hp) == pytest.approx(20)  # segurava 100; esta pancada não tem dono (o veneno)
    assert s.payback(2.0) == [(0, "x", pytest.approx(9))] and row[5] == 2.0
    assert not s.shells


def test_the_hug_moves_part_of_the_damage_and_ends_with_the_helper():
    sk = {"key": "abraco", "dur": 3.0, "k": .5, "guard": .3}
    s, hp = helper(aid_heal=1), [1000, 50, 100]
    s.use(0, sk, 0.0, [1, 2], hp, [1000, 100, 100])
    assert s.incoming(1, 1.0, 40, None, [0], hp) == pytest.approx(20) and hp[0] == pytest.approx(1000 - 20 * .7)
    assert s.incoming(1, 5.0, 40, None, [0], hp) == 40  # acabou
    s.use(0, sk, 6.0, [1, 2], hp, [1000, 100, 100])
    s.reset_life(0)
    assert s.incoming(1, 7.0, 40, None, [0], hp) == 40  # quem abraçava caiu


def test_the_beat_speeds_up_friends_in_reach_but_not_himself():
    s = helper(aid_share=1)
    s.use(0, {"key": "compasso", "dur": 6.0, "rate": 1.25}, 0.0, [1], [1000, 100, 100], [1000, 100, 100])
    assert s.haste(1, 1.0, [0]) == 1.25 and s.haste(1, 1.0, [2]) == 1 and s.haste(0, 1.0, [1]) == 1 and s.haste(1, 7.0, [0]) == 1


@pytest.mark.parametrize("key", petsupport.SKILLS)
def test_support_abilities_fire_in_the_three_fields_and_never_alone(key):
    from cardline import petarena, petdefense
    from tests.test_pet import ROW, T0, _boss_room, _bro, _skilled
    from cardline import petreunion
    st = _skilled("suporte", 40, key)
    me, friend = (petarena.fighter(ROW, st, [], T0), petarena.fighter(ROW | {"id": 2, "seed": 9}, _skilled("tanque", 30), [], T0))
    foes = lambda: [petarena.fighter(ROW | {"id": n, "seed": n}, _skilled("golpe", 30), [], T0) for n in (3, 4)]  # noqa: E731
    pairs = [petarena.brawl([dict(me), dict(friend)] + foes(), [0, 0, 1, 1], T0, k)[1] for k in range(12)]
    assert any(s[1] == 0 and s[2] == key for rp in pairs for s in rp.get("skills", []))
    alone = [petarena.brawl([dict(me)] + foes()[:1], [0, 1], T0, k)[1] for k in range(6)]
    assert not any(s[1] == 0 for rp in alone for s in rp.get("skills", []))
    room = _boss_room("suporte", key)
    room[0] = petreunion.brawler(ROW | {"id": 1, "seed": 7}, st, [], T0, "praia", True) | {"awake": True, "auto_k": 0, "aid_range": 300}
    fight = petreunion.fight(room, [0] * 4, [False] * 4, [_bro("praia", 0)], "t", 1.0, record=True,
                             event=petreunion.solo_event("praia", {"keys": []}, 1, False))
    assert fight["log"]["hab:" + key] >= 1
    f = petdefense.fighter(ROW, st | {"place": "praca"}, [], T0, True, "praca")
    mate = petdefense.fighter(ROW | {"id": 2, "seed": 9}, _skilled("golpe", 30) | {"place": "praca"}, [], T0, False, "praca") | {"taunt": .5}  # o amigo que as mordidas procuram
    uses = [petdefense.simulate("praca", n, [f, mate], seed="t")["skill_uses"][0].get(key, 0) for n in (150, 200, 250)]
    assert max(uses) >= 1
    assert petdefense.simulate("praca", 200, [f], seed="t")["skill_uses"][0].get(key, 0) == 0
