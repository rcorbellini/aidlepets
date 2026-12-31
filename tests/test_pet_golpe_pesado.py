"""O tanque de Golpe pesado. A espera e as marcas só duram a luta e pertencem a quem vai bater."""
import time

import pytest
from fastapi.testclient import TestClient

from cardline import auth, pet, petarena, petarms, petdefense, petfighter, petgear, petpower, petreunion, petskills, petunique
from cardline.server import create_app
from test_pet import T0, WELL, patch_state, people, settings  # noqa: F401
from test_pet_lendarios_trocas import arena, duel, hits, worn
from test_pet_perto_e_longe import FOE, ROW, sheets, state
from test_petarms import arm, boss_fight

PIECES = ("elmo_fortaleza", "amuleto_retorno", "lenco_espreita", "botas_arranque")


def test_the_tank_talent_trades_rate_for_damage_at_every_rank_in_all_three_fields():
    assert "golpe_pesado" in petskills.ORDER["tanque"]
    ranks = [sheets(state("golpe_pesado", rank)) for rank in range(6)]
    for field, base in ranks[0].items():
        for before, after in zip(ranks, ranks[1:]):
            assert before[field]["rate"] > after[field]["rate"]
            assert before[field]["dmg"] < after[field]["dmg"]
        final = ranks[-1][field]
        assert final["rate"] == pytest.approx(.5 * base["rate"], abs=.001)
        assert final["dmg"] == pytest.approx(2 * base["dmg"], abs=.002)
        assert final["splash"] == base["splash"]


def test_the_four_legendary_items_reach_the_three_sheets_and_the_boots_speed_up_the_hunt():
    def fields(items):
        return (arena(ROW, state(), items=items), petreunion.brawler(ROW, state(), items, T0, "praca"),
                petdefense.fighter(ROW, state(), items, T0, True, "praca"))

    gear = [worn(key)[0] for key in PIECES]
    for item in gear:
        assert item["effect"] in {petunique.pick(item["kind"], seed) for seed in range(50)}
    for heavy, plain in zip(fields(gear), fields([item | {"effect": "nenhum"} for item in gear])):
        assert heavy["rate"] == pytest.approx(.9 * .85 * plain["rate"], abs=.001)
        assert heavy["thorns"] > plain["thorns"]
        if "speed" in heavy:
            assert heavy["speed"] == pytest.approx(1.25 * plain["speed"])
        else:
            assert petdefense._hunt_step(heavy)[0] > petdefense._hunt_step(plain)[0]
        wind = petfighter.Windup(heavy, 30)
        assert wind.incoming(0) == wind.returned(0) == 1
        assert wind.incoming(1.5) == pytest.approx(.925)
        assert wind.returned(1.5) == pytest.approx(1.1)
        assert wind.attack(1.5, 1) == pytest.approx((1, .3))
        assert wind.incoming(1.5) == wind.returned(1.5) == 1
        assert wind.incoming(20) == pytest.approx(.85)
        assert wind.returned(20) == pytest.approx(1.2)
        assert wind.attack(20, 1) == pytest.approx((1, .6))


def test_seals_are_independent_per_fighter_and_target_and_reset_on_a_new_life():
    f = {"arm": {"key": "sinete", "v": .1}, "wind_guard": .15}
    a, b = (petfighter.Windup(f, 20) for _ in range(2))
    marks = []
    a.mark(1, 0, marks)
    a.mark(2, 1, marks)
    assert a.priority([1, 0]) == 0  # empate, continua no de antes
    for t in (3, 4, 5):
        a.mark(t, 1, marks)
    b.mark(5, 1, marks)
    assert len(marks) == 2 + petarms.SEAL_MAX
    assert a.priority([0, 1]) == 1 and a.priority([0]) == 0
    assert b.attack(6, 1) == (1.1, 0)
    assert a.priority([0, 1]) == 1 and a.attack(7, 1) == (1.3, 0)
    assert a.attack(8, 1) == (1, 0) and a.priority([0, 1]) == 0
    a.reset(10)
    assert a.priority([0, 1]) is None and a.incoming(10) == 1
    assert [m[1] for m in marks] == [10, 7, 7, 7, 6]


def actor(row, x):
    """No treino, de pé o tempo todo, sem a rede alterar a postura nem o ritmo."""
    return arena(row, state(), {"hp_max": 10 ** 7, "still": True, "puppet": True, "spot": (x, 25), "skill": None,
                                "every": 1000, "rate": .25, "gain": 1, "crit": 0, "double": 0, "element": None})


def signet(value):
    return arena(ROW, state(), items=[arm("sinete")])["arm"] | {"cd": .8, "slip": 0, "v": value}


@pytest.mark.parametrize("every, kinds", [(1000, (0, 1)), (1, (2,))])
def test_in_the_arena_the_wearers_next_attack_spends_the_stack_even_while_the_target_is_attacking(monkeypatch, every, kinds):
    monkeypatch.setattr(petarena, "aim", lambda *args: 1)
    a, b = actor(ROW, 50) | {"every": every}, actor(FOE, 55) | {"rate": 2}
    plain, sealed = (duel(a | {"arm": signet(value)}, b, limit=12) for value in (0, .1))
    marks = [m for m in sealed["fx"] if m[2] == "sinete"]
    assert any(m[0] < s[0] < m[1] for m in marks for s in sealed["shots"] if s[1] == 1)
    doses = []
    for before, after in zip(plain["shots"], sealed["shots"]):
        t, i, j, dmg, kind = after[:5]
        if i == 0 and kind in kinds:
            n = sum(end == t and target == j for _, end, _, target in marks)
            doses.append(n)
            assert dmg == pytest.approx(before[3] * (1 + n * .1), abs=.15)
        elif i == 1:
            assert before == after
    assert 0 in doses and petarms.SEAL_MAX in doses


def test_arena_seals_do_not_amplify_the_second_blow_or_the_neighbor_hit_by_a_power(monkeypatch):
    monkeypatch.setattr(petarena, "aim", lambda *args: 1)

    def fight(value, every):
        a = actor(ROW, 50) | {"arm": signet(value), "double": 1, "every": every}
        b = actor(FOE, 58) | {"passive": True}
        c = actor(FOE | {"id": 3, "seed": 9}, 66) | {"passive": True}
        return petarena.brawl([a, b, c], [0, 1, 1], T0, 1, limit=7)[1]

    for every in (1000, 1):
        plain, marked = (fight(value, every) for value in (0, .1))
        t = next(m[1] for m in marked["fx"] if m[2] == "sinete")
        before, after = ([s[3] for s in r["shots"] if s[0] == t and s[1] == 0] for r in (plain, marked))
        assert len(before) == len(after) == 2
        assert before[0] < after[0] and before[1] == after[1]


def test_in_the_arena_the_signet_keeps_its_target_after_a_taunt_ends_and_a_miss_spends_the_marks(monkeypatch):
    monkeypatch.setattr(petarena, "aim", lambda *args: 0)
    a = actor(ROW, 50) | {"arm": signet(.1), "rate": .2}
    b = actor(FOE, 62) | {"passive": True}
    c = actor(FOE | {"id": 3, "seed": 9}, 53) | {"passive": True}
    # A provocação acaba depois da primeira marca. O desafio, a partir daí, chamaria o portador de volta ao adversário 1.
    a["aid_taunt"] = (3.1, 2)
    replay = petarena.brawl([a, b, c], [0, 1, 1], T0, 1, limit=8)[1]
    marks = [m for m in replay["fx"] if m[2] == "sinete"]
    miss = next(s for s in replay["shots"] if s[0] > 3 and s[1] == 0)
    assert miss[4] == 3 and miss[2] == 2
    assert [m[3] for m in marks if m[1] == miss[0]] == [2, 2, 2]
    assert all(a[3] == [2] for a in replay["arms"] if a[0] <= miss[0])


def test_arena_waiting_helps_against_incoming_hits_and_improves_return_and_critical_damage(monkeypatch):
    monkeypatch.setattr(petarena, "aim", lambda *args: 1)
    monkeypatch.setattr(petpower, "crit", lambda *args: 1)
    a = actor(ROW, 50) | {"thorns": .2}
    b = actor(FOE, 55) | {"rate": 1.1}
    plain = duel(a, b, limit=10)
    waiting = duel(a | {"wind_guard": .15, "wind_return": .2, "wind_crit": .6}, b, limit=10)
    before, after = (hits(r, 1, 0, (1,)) for r in (plain, waiting))
    assert min(y / x for x, y in zip(before, after)) == pytest.approx(.85, abs=.002)
    assert max(x / y for x, y in zip(hits(waiting, 0, 1, (9,)), after)) == pytest.approx(.24, abs=.002)
    assert hits(waiting, 0, 1, (1,))[1] / hits(plain, 0, 1, (1,))[1] == pytest.approx(1 + .6 / petarena.CRIT_K, abs=.002)


def test_the_signet_in_the_defense_repeats_the_target_and_spends_only_on_the_blow():
    f = petdefense.fighter(ROW, state(), [], T0, True, "praca") | {"rate": .23, "reach": 1000, "dmg": 100, "hp": 10 ** 7, "skill": None,
                                                                "every": 1000, "crit": 0, "double": 0}
    def run(value):
        fighter = f | {"arm": signet(value) | {"reach": 1000}}
        return petdefense.simulate("praca", 65, [fighter], record=True, seed="fixo")

    plain, marked = run(0), run(.1)
    shots = [s for s in marked["shots"] if s[1] == 0 and s[4] == 0]
    assert all(a[3] == [shots[1][2]] for a in marked["arms"][:5])
    marks = [m for m in marked["tracks"][0]["fx"] if m[2] == "sinete"]
    assert [sum(end == s[0] for _, end, _ in marks) for s in shots[:3]] == [0, 2, 3]
    base = hits(plain, 0, shots[1][2], (0,))[2]
    assert base > 0 and shots[2][3] == pytest.approx(1.3 * base)


def test_the_signet_amplifies_the_boss_hit_and_misses_also_erase_the_mark():
    plain, marked = (boss_fight("sinete", "vulcao", v=value)["replay"] for value in (0, .1))
    marks = [m for m in marked["marks"] if m[2] == "sinete"]
    counts = []
    for before, after in zip(plain["shots"], marked["shots"]):
        t, _, target, kind, dmg = after[:5]
        n = sum(m[1] == t and m[3] == target for m in marks)
        if n:
            counts.append((n, kind))
            assert dmg == pytest.approx(before[4] * (1 + n * .1), abs=1.2)
    assert (2, 0) in counts and (1, 3) in counts


def test_heavy_counter_has_the_same_rank_in_every_field():
    for rank, multiplier in enumerate((0, .7, 1.2, 1.6, 1.9, 2.2)):
        st = state("golpe_pesado", rank)
        fighters = sheets(st)
        fighters["covil"] = petreunion.brawler(ROW, st, [], T0, "pico", False, "covil")
        for fighter in fighters.values():
            assert fighter.get("heavy_counter", 0) == pytest.approx(multiplier)


def test_heavy_counter_stores_the_entire_interval_per_attacker_with_no_timer_or_total_cap():
    wind = petfighter.Windup({"hp_max": 100, "heavy_counter": 2.2, "wind_return": .2}, 100)
    wind.hold(0, 50)
    assert wind.counterblow(1.5, 0) == pytest.approx(50 * .55 * 1.1)
    assert wind.counterblow(3, 0) == wind.counterblow(10, 0) == pytest.approx(50 * .55 * 1.2)
    wind.hold(0, 50)
    assert wind.counterblow(11, 0) == pytest.approx(100 * 2.2 * 1.2)
    for _ in range(4):
        wind.hold(1, 200)  # uma vida por pancada
    assert wind.counterblow(15, 1) == pytest.approx(400 * 2.2 * 1.2)
    assert wind.counterblow(15, 0) == pytest.approx(100 * 2.2 * 1.2)
    assert wind.counterblow(15, 2) == 0
    wind.attack(15, 2)  # mesmo uma tentativa contra outro alvo gasta a espera
    assert wind.counterblow(19, 0) == wind.counterblow(19, 1) == 0
    wind.hold(0, 90)
    wind.reset(20)  # caiu ou saiu da sala
    assert wind.counterblow(25, 0) == 0


@pytest.mark.parametrize("enemy_power", [False, True])
def test_arena_counter_stores_direct_hits_after_three_seconds_and_never_chains(monkeypatch, enemy_power):
    monkeypatch.setattr(petarena, "aim", lambda *args: 1)
    monkeypatch.setattr(petarena, "LUCK", (1., 1.))
    # O tanque bate a cada 5 s. O rival põe na reserva cada golpe ou poder que mira nele.
    a = actor(ROW, 50) | {"hp_max": 10000, "dmg": 30., "armor": 0., "guard": .75, "rate": .2,
                          "double": 1., "crit": 0., "lifesteal": .2, "heavy_counter": 2.2}
    b = actor(FOE, 55) | {"hp_max": 50000, "dmg": 400., "splash": 300., "armor": 0., "guard": 0.,
                          "rate": 1., "every": 1 if enemy_power else 1000, "heavy_counter": 2.2, "thorns": .3}
    plain, heavy = (duel(a | {"heavy_counter": k}, b, limit=11) for k in (0, 2.2))
    before, after = (hits(r, 0, 1, (0, 1)) for r in (plain, heavy))
    assert len(after) == len(before) == 6
    assert after[1::2] == before[1::2]  # o Duplo
    assert after[2] > before[2]
    assert hits(plain, 1, 0, (0, 1, 2, 9)) == hits(heavy, 1, 0, (0, 1, 2, 9))
    healing = hits(plain, -1, 0, (7,))
    assert healing and healing == hits(heavy, -1, 0, (7,))
    if not enemy_power:
        times = [s[0] for s in heavy["shots"] if s[1] == 0 and s[4] in (0, 1)]
        received = [s for s in heavy["shots"] if s[1] == 1 and s[4] == 0 and times[0] < s[0] < times[2]]
        assert received[-1][0] > times[0] + 3
        held = 400 * len(received)
        assert after[2] - before[2] == pytest.approx(2.2 * held * (held / a["hp_max"]) ** 2, abs=.1)


def _counter_round(**mods):
    f = sheets(state("golpe_pesado"))["chefão"] | {"guard": .97, "taunt": 1, "rate": .35, "double": 1, "bleed": .15,
                                                "lifesteal": .01, "crit": 1, "awake": True, "skill": None} | mods
    place = "vulcao"
    spec = petdefense.BOSSES[place]
    bro = {"k": 0, "place": place, "key": spec["key"], "label": spec["label"], "element": spec["element"],
           "role": petreunion.ROLE_OF[place], "hp": petreunion.HP, "hp_max": petreunion.HP, "alive": True}
    event = petreunion.solo_event(place, {"keys": []}, 1, False)
    return petreunion.fight([f], [0], [True], [bro], "teste", length=50, event=event, record=True)


def test_heavy_counter_only_adds_to_the_main_hit_without_extra_bleed_double_or_healing():
    plain, heavy = _counter_round(heavy_counter=0), _counter_round()
    a, b = plain["pets"][0], heavy["pets"][0]
    assert b["held"][0] == a["held"][0] > 0
    assert b["healed"] == pytest.approx(a["healed"]) and a["healed"] > 0
    extra = heavy["log"]["revide do tanque"]
    assert extra > 0 and b["dealt"][0] - a["dealt"][0] == pytest.approx(extra)
    # A reprise anota o Duplo antes da pancada principal, no mesmo instante.
    shots = heavy["replay"]["shots"]
    before = plain["replay"]["shots"]
    assert any(s[4] > old[4] for s, old in zip(shots, before))
    for i, s in enumerate(shots):
        if s[3] == 4 or (i + 1 < len(shots) and shots[i + 1][:4] == s[:4]):
            assert s == before[i]


def test_heavy_counter_respects_reunion_scaling_and_is_never_a_power():
    extra = _counter_round()["log"]["revide do tanque"]
    assert 0 < _counter_round(tame=.5)["log"]["revide do tanque"] < .5 * extra
    powers = _counter_round(every=1, gain=1.)
    assert powers["pets"][0]["held"][0] > 0 and powers["log"]["revide do tanque"] == 0


@pytest.mark.contas
def test_the_bichinho_token_invests_in_heavy_blow_and_equips_all_four_pieces(settings, people):
    con, user, *_ = people
    now = time.time()
    pid = pet.hatch(con, user.id, None, "Gota", now=now)
    patch_state(con, pid, level=100, xp=pet.xp_for(100), **WELL)
    with con:
        items = [petgear.add(con, user.id, worn(k)[0], "teste", now) for k in PIECES]
    token, _ = auth.new_token(con, user.id, "jogador", "bichinho", 30)
    with TestClient(create_app(settings), headers={"Authorization": f"Bearer {token}"}) as client:
        for action, arg in [("talento", "golpe_pesado:1")] + [("vestir", str(i)) for i in items]:
            result = client.post("/api/pet/act", json={"action": action, "arg": arg})
            assert result.status_code == 200, result.text
        learned = client.get("/api/pet").json()["pet"]["talents"]["learned"]
        heavy = next(t for t in learned if t["key"] == "golpe_pesado")
        assert heavy["rank"] == 1
        assert "70% do que segurou do alvo" in heavy["effect"]["total"]
    assert set(PIECES) <= {i["effect"] for i in petgear.worn(con, pid)}
