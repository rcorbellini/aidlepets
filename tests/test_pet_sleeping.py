"""O sono por conta própria (01/01/2027, o dono: "eles deveriam dormir sozinho só quando tá zerado a energia e o dorminhoco quando
tivesse com uma ou menos. E em eventos eles nunca deveriam dormir"): a barra tem dez gomos, e é por ela que se conta."""

import json

import pytest

from cardline import db, pet, petagenda, petbrain, petdefense, pethora, petrupture, petrupture_live
from test_petsessions import crowd, row_of, state_of

HOUR = 3600.0
T0 = 1_800_014_400.0  # 15/01/2027, 9 h em Brasília: entre dois chefões de evento
WELL = dict(food=90.0, joy=90.0, health=100.0, spoil=60.0, respect=90.0, sleep_until=0.0)


@pytest.fixture
def con(tmp_path):
    return db.connect(tmp_path / "sono.db")


@pytest.fixture
def traits(monkeypatch):
    """O jeito de todos, para o teste escolher (`traits.update(dorminhoco=1.0)`)."""
    found = dict.fromkeys(pet.PERSONAS, 0.0)
    monkeypatch.setattr(pet, "personality", lambda seed, state: dict(found))
    return found


def patch(con, pid, **changes):
    place = changes.get("place") or row_of(con, pid)["place"]
    with con:
        con.execute("UPDATE pets SET state = ?, place = ? WHERE id = ?", (json.dumps(state_of(con, pid) | changes), place, pid))


def adult(con, place="praca", now=T0, name="Ana", **changes):
    (user, pid), = crowd(con, place, [name], now)
    patch(con, pid, **(WELL | {"xp": pet.STAGES[2][2], "level": pet.level_of(pet.STAGES[2][2]), "at": now, "will_at": now, "energy": 100.0} | changes))
    return user, pid


def look(con, user, now):
    return pet.view(con, user.id, user, now=now)["pet"]


def will_lines(con, pid) -> list[str]:
    return [r["text"] for r in con.execute("SELECT text FROM pet_events WHERE pet_id = ? AND kind = 'will' ORDER BY id", (pid,))]


def next_boss(after=T0) -> dict:
    """O primeiro chefão de evento que começa depois de `after`."""
    slot = int(after // petdefense.BOSS_EVERY)
    start = min(s for n in range(4) if (s := (slot + n) * petdefense.BOSS_EVERY + petdefense.BOSS_DELAY) > after and petdefense.boss_at(s + 1))
    return petdefense.boss_at(start + 1)


def test_the_sleeping_rule_counts_the_pips_the_player_sees(traits):
    """Dez gomos de dez: 0,4 aparece como a barra zerada, e de 1 a 10 acende um gomo só."""
    st = pet._fresh(dict.fromkeys(pet.STATS, 10), T0, 1)
    assert [pet.energy_pips(st | {"energy": e}) for e in (0.0, .4, 1.0, 10.0, 10.4, 11.0, 29.0, 100.0)] == [0, 0, 1, 1, 1, 2, 3, 10]
    assert [pet.drowsy(1, st | {"energy": e}) for e in (0.0, 1.0, 10.0, 29.0)] == [True, False, False, False]
    traits.update(dorminhoco=pet.PERSONA_MIN)
    assert [pet.drowsy(1, st | {"energy": e}) for e in (0.0, 1.0, 10.0, 11.0, 29.0)] == [True, True, True, False, False]
    traits.update(dorminhoco=pet.PERSONA_MIN - .01)  # um tiquinho de sono não faz um dorminhoco
    assert not pet.drowsy(1, st | {"energy": 10.0})


def test_a_sleepy_pet_naps_with_one_pip_and_the_others_stay_awake(con, traits):
    user, pid = adult(con, energy=8.0)
    for h in range(1, 4):  # com um gomo aceso, só o dorminhoco dorme
        patch(con, pid, energy=3.0, at=T0 + h * HOUR - 60)
        assert not look(con, user, T0 + h * HOUR + 1)["asleep"]
    traits.update(dorminhoco=1.0)
    for h in range(4, 9):  # o dorminhoco com dois gomos ou mais segue acordado (antes, cochilava com menos de 30)
        patch(con, pid, energy=15.0, at=T0 + h * HOUR - 60)
        assert not look(con, user, T0 + h * HOUR + 1)["asleep"]
    patch(con, pid, energy=4.0, at=T0 + 9 * HOUR - 60)
    seen = look(con, user, T0 + 9 * HOUR + 1)
    assert seen["asleep"] and seen["mood"]["pose"] == "sleep" and "cochilou sozinho" in will_lines(con, pid)[-1]
    assert not look(con, user, T0 + 11 * HOUR + 60)["asleep"]  # a soneca é curta


def test_a_pet_that_spends_its_last_energy_goes_sleeping_after_the_praise(con, traits, monkeypatch):
    user, pid = adult(con, energy=16.0)
    monkeypatch.setattr(pet.petbrain.Activity, "winner", lambda self, group, floor=2.0: group[0])  # obedece
    out = pet.train(con, user.id, "forca", now=T0 + 10)
    assert state_of(con, pid)["energy"] == 0 and not look(con, user, T0 + 100)["asleep"]  # no meio do mini jogo, não
    pet.train_finish(con, user.id, out["game"]["token"], .9, now=T0 + 120)
    assert not look(con, user, T0 + 121)["asleep"]
    pet.act(con, user.id, "carinho", "elogio", now=T0 + 130)  # dá tempo de elogiar
    assert look(con, user, T0 + 200)["asleep"] and "zerou a energia e dormiu sozinho" in will_lines(con, pid)[-1]
    # quem o acorda manda: ele fica acordado, mesmo cansado, até zerar de novo
    pet.act(con, user.id, "acordar", now=T0 + 300)
    assert not look(con, user, T0 + 400)["asleep"] and not look(con, user, T0 + 2 * HOUR)["asleep"]


def test_an_energy_food_or_a_little_rest_keeps_the_empty_pet_from_sleeping(con, traits):
    user, pid = adult(con, energy=0.0, spent=T0, items={"guarana": 1})
    pet.act(con, user.id, "comer", "guarana", now=T0 + 20)
    assert not look(con, user, T0 + 120)["asleep"] and "spent" not in state_of(con, pid)
    patch(con, pid, energy=0.0, spent=T0 + 200)  # ninguém olhou por meia hora, e a varredura também não passou: ele já se refez
    assert not look(con, user, T0 + 200 + 1800)["asleep"]


def test_a_hatchling_never_goes_sleeping_on_its_own(con, traits):
    traits.update(dorminhoco=1.0)
    user, pid = adult(con, xp=0, level=1, energy=0.0, spent=T0)
    assert not look(con, user, T0 + 120)["asleep"] and not look(con, user, T0 + HOUR)["asleep"]


def test_no_pet_naps_in_the_middle_of_an_event(con, traits):
    """O chefão no lugar: nem o dorminhoco, nem quem zerou a energia. Quem cochilava sozinho acorda quando ele chega, e o
    descanso que o dono mandou continua."""
    traits.update(dorminhoco=1.0)
    boss = next_boss()
    t = boss["start"] + 600
    user, pid = adult(con, boss["place"], t, energy=0.0, spent=t)
    assert pet.fighting(con, state_of(con, pid), t)
    for dt in (120, HOUR, 2 * HOUR):
        patch(con, pid, energy=0.0, spent=t + dt - 100, at=t + dt - 100)
        seen = look(con, user, t + dt)
        assert not seen["asleep"] and seen["mood"]["pose"] != "sleep", dt
    # antes de ele chegar, a soneca vale; na chegada, a agenda do servidor o acorda
    early = boss["start"] - 300
    other, oid = adult(con, boss["place"], early, name="Bia", energy=0.0, spent=early)
    assert look(con, other, early + 70)["asleep"]
    petagenda.drive(con, boss["start"] - 10)
    assert pet.asleep(state_of(con, oid), boss["start"] - 9)
    petagenda.drive(con, boss["start"] + 5)
    assert not pet.asleep(state_of(con, oid), boss["start"] + 6) and "acordou sozinho para o evento" in will_lines(con, oid)[-1]
    rested, rid = adult(con, boss["place"], early, name="Caio", energy=20.0)
    pet.act(con, rested.id, "descansar", now=early + 10)
    petagenda.drive(con, boss["start"] + 5)
    assert look(con, rested, boss["start"] + 60)["asleep"]


def test_the_lineup_wakes_the_sleeping_pet_that_is_already_there(con, traits):
    """A Ruptura e a Hora dos Chefes deixavam dormindo quem já estava no lugar certo: só a viagem acordava."""
    start = next(t for k in range(10_000) if pethora.at(t := T0 + k * 600.0) is not None)
    start = float(pethora.at(start)["start"])
    user, pid = adult(con, "praia", start - HOUR)
    row, st = row_of(con, pid), state_of(con, pid)
    pethora.set_route(con, row, st, "praia", start - HOUR)
    st["sleep_until"] = start + HOUR
    with con:
        assert pethora.guide(con, row, st, start + 10)
    assert not pet.asleep(st, start + 11) and "from" not in st[pethora.MARK]
    st["sleep_until"] = start + HOUR  # o descanso mandado durante a Hora é do dono: ela acorda uma vez só
    with con:
        pethora.guide(con, row, st, start + 60)
    assert pet.asleep(st, start + 61)


def test_the_rift_lineup_wakes_the_pet_sleeping_on_its_front(con, traits):
    from test_petrupture import quiet_time, setup_event
    start = quiet_time()
    user, pid = adult(con, "rancho", start - 7200)
    _event, fronts = setup_event(con, start, pace=True)
    front = fronts[0]["place"]
    patch(con, pid, place=front, xp=10**7)  # a frente já abriu para ele
    petrupture.lineup(con, user.id, [front], start - 600)
    patch(con, pid, sleep_until=start + HOUR, energy=10.0, at=start - 60)
    with con:
        petrupture_live.advance(con, start + 5)
    assert petrupture.drive(con, start + 5) == 1
    st = state_of(con, pid)
    assert not pet.asleep(st, start + 6) and st["place"] == front and "event_return" not in st
    assert any("acordou para a" in r["text"] for r in con.execute("SELECT text FROM notifications WHERE user_id = ?", (user.id,)))


def test_a_tired_pet_is_not_drawn_sleeping_while_awake(con, traits):
    """Com meia barra, a rede escolhia "cochilar" quase sempre, e a página o desenhava dormindo acordado."""
    user, pid = adult(con, energy=40.0)
    row, st = row_of(con, pid), state_of(con, pid)
    assert pet._brain(row, st, pet.senses(st, T0), int(T0 // 30)).winner(petbrain.EXPRESS) == "cochila"
    seen = look(con, user, T0)
    assert not seen["asleep"] and seen["mood"]["pose"] != "sleep" and "acordado" in seen["mood"]["text"]
    assert "cochilar" not in seen["habits"]["acts"]
    rested = pet.habits(row, st | {"energy": 100.0}, T0)["acts"]
    assert seen["habits"]["acts"]["sentar"] > rested["sentar"]  # cansado, ele senta
    # no ponto de dormir, aí sim
    empty = pet.mood(con, row, st | {"energy": 0.0}, T0)
    assert empty["pose"] == "sleep" and "caindo de sono" in empty["text"]
    assert pet.habits(row, st | {"energy": 0.0}, T0)["acts"]["cochilar"] > 1
