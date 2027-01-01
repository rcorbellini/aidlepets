"""A agenda dos eventos (`petagenda`, 10/12/2026): o que está acontecendo agora em todos os lugares e o que vem nos
próximos sete dias, com as sessões do painel do administrador marcadas como experimentais e quem chamou o covil e a
Trombeta. A rota pede a sessão ou o token, como o resto da API."""
import json

import pytest
from fastapi.testclient import TestClient

from cardline import auth, db, pet, petagenda, petchest, petdefense, pethora, petlair, petnoite, petreunion, petsessions
from cardline.config import Settings
from cardline.server import create_app

pytestmark = pytest.mark.contas  # aqui o login é o de verdade
HOUR = 3600.0


def quiet_time() -> float:
    """O começo de um trecho de seis horas sem Reunião por perto (o chefão de evento chega uma hora depois)."""
    t = (int(1_800_000_000.0 // petdefense.BOSS_EVERY) + 1) * petdefense.BOSS_EVERY
    while petreunion.next_start(t - 7 * HOUR) < t + 7 * HOUR:
        t += petdefense.BOSS_EVERY
    return t + 60.0


@pytest.fixture
def world(tmp_path, monkeypatch):
    settings = Settings(root=tmp_path, admin_email="dono@teste.dev")
    con = db.connect(settings.db_path)
    petsessions.clear()
    with TestClient(create_app(settings)) as client:
        yield client, con
    petsessions.clear()


def test_the_week_brings_the_event_bosses_the_reunion_and_the_arena_night(world):
    _, con = world
    now = quiet_time()
    v = petagenda.view(con, now)
    kinds = [x["kind"] for x in v["next"]]
    assert kinds.count("evento") >= 24  # um a cada seis horas, menos os da janela da Reunião
    assert kinds.count("reuniao") == 1 and kinds.count("arena") == 1
    first = v["next"][0]
    assert first["kind"] == "evento" and not first["live"] and not first["experimental"]
    assert first["place"] == petdefense.boss_at(now + petdefense.BOSS_DELAY)["place"]  # o mesmo do relógio do jogo
    assert all(x["starts_at"] < v["until"] for x in v["next"])
    rv = next(x for x in v["next"] if x["kind"] == "reuniao")
    assert len(rv["bosses"]) == 3 and rv["place"] == petreunion.host(petreunion.next_start(now))


def test_the_admin_session_comes_marked_experimental_with_the_power(world):
    _, con = world
    now = quiet_time()
    admin = auth.upsert_user(con, "dono@teste.dev", "Dono").id
    petsessions.create(con, admin, "evento", "vulcao", now + 2 * HOUR + 1800, 45, 1.5, now)
    v = petagenda.view(con, now)
    ses = next(x for x in v["next"] if x.get("experimental"))
    assert ses["kind"] == "evento" and ses["place"] == "vulcao" and ses["power"] == 1.5
    assert "experimental" in v["experimental_text"].lower()
    live = petagenda.view(con, now + 2 * HOUR + 1900)  # quando começa, vem em "agora", com a vida
    now_ev = next(x for x in live["now"] if x["kind"] == "evento")
    assert now_ev["experimental"] and now_ev["live"] and now_ev["bosses"][0]["hp_pct"] == 100


def test_a_lair_call_on_the_field_comes_now_with_the_tier_and_who_called(world):
    _, con = world
    now = quiet_time()
    user = auth.upsert_user(con, "amiga@teste.dev", "Amiga Souza")
    other = auth.upsert_user(con, "outro@teste.dev", "Outro Lima")
    pid = pet.hatch(con, user.id, None, "Musgo", now=now)
    with con:
        con.execute("INSERT INTO pet_bosses(slot, place, hp, hp_max, starts_at, ends_at, owner, tier, t0, t1) VALUES (-7, 'pantano', 25, 100, ?, ?, ?, 359, ?, ?)",
                    (petdefense._iso(now - 600), petdefense._iso(now + 3000), user.id, now - 600, now + 3000))
        con.execute("INSERT INTO pet_boss_hits(slot, user_id, pet_id, dmg, combos) VALUES (-7, ?, ?, 0, 0)", (user.id, pid))
        con.execute("UPDATE users SET public = 0 WHERE id = ?", (user.id,))  # o perfil público é o padrão
    mine = next(x for x in petagenda.view(con, now, user)["now"] if x["kind"] == "covil")
    assert mine["place"] == "pantano" and mine["tier"] == 359 and mine["bosses"][0]["hp_pct"] == 25
    assert mine["by"]["mine"] and mine["by"]["pet"] == "Musgo"
    theirs = next(x for x in petagenda.view(con, now, other)["now"] if x["kind"] == "covil")["by"]
    assert theirs["pet"] == "Musgo" and not theirs["mine"] and theirs["handle"] is None  # a conta dela é privada para o outro
    with con:
        con.execute("UPDATE users SET public = 1 WHERE id = ?", (user.id,))
    seen = next(x for x in petagenda.view(con, now, other)["now"] if x["kind"] == "covil")["by"]
    assert seen["handle"] == f"@{auth.get_user(con, user.id).handle}"
    with con:
        con.execute("UPDATE pet_bosses SET done = ? WHERE slot = -7", (now - 1,))
    with con:
        con.execute("UPDATE pet_boss_hits SET dmg = 100 WHERE slot = -7")
    assert not [x for x in petagenda.past_items(con, now, user)["items"] if x["kind"] == "covil"]
    assert not [x for x in petagenda.view(con, now)["now"] if x["kind"] == "covil"]  # quem caiu sai do campo


def test_the_route_asks_for_the_login_or_the_token(world):
    client, con = world
    assert client.get("/api/pet/eventos").status_code == 401  # nenhuma rota fica exposta sem entrar
    user = auth.upsert_user(con, "amiga@teste.dev", "Amiga Souza")
    client.cookies.set(auth.COOKIE, auth.new_session(con, user.id))
    r = client.get("/api/pet/eventos")
    assert r.status_code == 200, r.text
    assert r.json()["next"] and "now" in r.json()
    client.cookies.clear()
    token, _ = auth.new_token(con, user.id, "Meu agente", "bichinho", 30)
    by_token = client.get("/api/pet/eventos", headers={"Authorization": f"Bearer {token}"})
    assert by_token.status_code == 200 and by_token.json()["next"]


def test_the_queen_session_comes_as_the_queen_and_experimental(world):
    _, con = world
    now = quiet_time()
    admin = auth.upsert_user(con, "dono@teste.dev", "Dono").id
    place = next(p for p in petlair.bosses() if p not in (petdefense.boss_at(now + HOUR) or {}).get("place", ""))
    petsessions.create(con, admin, "rainha", place, None, 60, 2.0, now)
    q = next(x for x in petagenda.view(con, now + 60)["now"] if x["kind"] == "rainha")
    assert q["experimental"] and q["power"] == 2.0 and q["place"] == place and pet.PLACES[place]["label"] == q["place_label"]


def test_the_challenger_horn_comes_as_its_own_kind_with_who_blew_it(world):
    _, con = world
    now = quiet_time() + 4 * HOUR  # depois do chefão de evento da agenda: a trombeta só toca fora dele
    user = auth.upsert_user(con, "amiga@teste.dev", "Amiga Souza")
    pet.hatch(con, user.id, None, "Musgo", now=now)
    place = petdefense.event_places()[0]
    petsessions.horn(con, user.id, place, now)
    v = petagenda.view(con, now + 60)
    horn = next(x for x in v["now"] if x["kind"] == "trombeta")
    assert horn["place"] == place and not horn["experimental"] and horn["by"]["pet"] == "Musgo"
    assert not [x for x in v["now"] if x["kind"] == "evento"]  # não aparece duas vezes
    assert json.dumps(v)  # a resposta sai em JSON


def test_the_past_week_brings_the_board_my_share_and_my_chest(world):
    _, con = world
    now = quiet_time()
    me = auth.upsert_user(con, "eu@teste.dev", "Eu Souza")
    other = auth.upsert_user(con, "outro@teste.dev", "Outro Lima")
    mine_pet = pet.hatch(con, me.id, None, "Musgo", now=now)
    theirs_pet = pet.hatch(con, other.id, None, "Brasa", now=now)
    slot = int((now - 2 * 86400) // petdefense.BOSS_EVERY)
    start, done = now - 2 * 86400, now - 2 * 86400 + 600
    with con:
        con.execute("UPDATE users SET public = 0 WHERE id = ?", (other.id,))
        con.execute("INSERT INTO pet_bosses(slot, place, hp, hp_max, starts_at, ends_at, done, sync_v) VALUES (?, 'pantano', 0, 100, ?, ?, ?, 1)",
                    (slot, petdefense._iso(start), petdefense._iso(start + 3600), done))
        con.execute("INSERT INTO pet_boss_hits(slot, user_id, pet_id, dmg, combos) VALUES (?, ?, ?, 30, 2)", (slot, me.id, mine_pet))
        con.execute("INSERT INTO pet_boss_hits(slot, user_id, pet_id, dmg, combos) VALUES (?, ?, ?, 70, 5)", (slot, other.id, theirs_pet))
        petchest.boss(con, me.id, "pantano", "chefao", done + 60,
                      {"boss": petdefense.BOSSES["pantano"]["key"], "coins": 50, "mats": {"pedra": 1}})
    item = petagenda.past_items(con, now, me)["items"][0]
    assert item["kind"] == "evento" and item["fell"] and item["fighters"] == 2
    assert [p["share"] for p in item["players"]] == [0.7, 0.3]
    assert "owner" not in item["players"][0]  # a conta privada vem sem nome
    assert item["mine"]["rank"] == 2 and item["players"][1]["pet"] == "Musgo"
    assert {"icon": "moeda", "n": 50, "label": "moedas"} in item["reward"]["row"] and not item["reward"]["opened"]
    petchest.open_place(con, me.id, "pantano", now, item["reward"]["chest"])
    assert petagenda.past_items(con, now, me)["items"][0]["reward"] == item["reward"] | {"opened": True}
    assert not petagenda.past_items(con, now + 8 * 86400, me)["items"]  # passou de sete dias


def test_the_podium_brings_the_drawing_of_the_top_three_once(world):
    # o dono (01/01/2027): "Precisa aparecer a parte de finalização do evento, aquele tipo podium"
    _, con = world
    now = quiet_time()
    me = auth.upsert_user(con, "eu@teste.dev", "Eu Souza")
    people = [me] + [auth.upsert_user(con, f"c{i}@teste.dev", f"Conta {i} Lima") for i in range(4)]
    pets = [pet.hatch(con, u.id, None, f"Bicho{i}", now=now) for i, u in enumerate(people)]
    with con:
        con.execute("UPDATE users SET public = 1")
        con.execute("UPDATE users SET public = 0 WHERE id = ?", (people[1].id,))
        for day in (2, 3):  # duas lutas na semana, com os mesmos cinco
            start = now - day * 86400
            slot = int(start // petdefense.BOSS_EVERY)
            con.execute("INSERT INTO pet_bosses(slot, place, hp, hp_max, starts_at, ends_at, done, sync_v) VALUES (?, 'pantano', 0, 100, ?, ?, ?, 1)",
                        (slot, petdefense._iso(start), petdefense._iso(start + 3600), start + 600))
            for i, (u, pid) in enumerate(zip(people, pets)):  # o 1º sou eu, o 2º é a conta privada
                con.execute("INSERT INTO pet_boss_hits(slot, user_id, pet_id, dmg, combos) VALUES (?, ?, ?, ?, 0)", (slot, u.id, pid, 50 - 10 * i))
    past = petagenda.past_items(con, now, me)
    assert len(past["items"]) == 2
    for item in past["items"]:
        assert [p.get("look") for p in item["players"]] == [str(pets[0]), None, str(pets[2]), None, None]  # a privada sobe sem desenho
    assert sorted(past["looks"], key=int) == [str(pets[0]), str(pets[2])]  # cada desenho vai uma vez só
    assert all(list(look["frames"]) == ["idle"] for look in past["looks"].values())


def test_the_result_of_the_hour_of_bosses_waits_for_its_own_chest(world):
    # cada chefão da Hora deixa um baú; o resultado dela sai uma vez, com o baú da Hora, e não fica pedindo placar a cada leitura
    _, con = world
    now = quiet_time()
    me = auth.upsert_user(con, "eu@teste.dev", "Eu Souza")
    pet.hatch(con, me.id, None, "Musgo", now=now)
    things = {"boss": petdefense.BOSSES["pantano"]["key"], "coins": 50, "mats": {"pedra": 1}}
    with con:
        petchest.boss(con, me.id, "pantano", "chefao", now, things | {"event_slot": pethora.BASE + 1})
        petchest.boss(con, me.id, "pantano", "chefao", now, things | {"event_slot": int(now // petdefense.BOSS_EVERY)})
    chests = {c["id"]: json.loads(c["data"]).get("event_slot") for c in con.execute("SELECT id, data FROM pet_chests")}
    waiting = pet.view(con, me.id, me, now=now + 1)["event_chests"]
    assert waiting == [i for i, slot in chests.items() if not pethora.of_slot(slot)] and len(chests) == 2


def test_the_past_route_asks_for_the_login(world):
    client, _ = world
    assert client.get("/api/pet/eventos/passados").status_code in (401, 403)


def test_a_fight_where_every_boss_fell_leaves_now_and_goes_to_the_past(world):
    # o dono (29/12/2026): "já derrotamos os 3 chefes do evento de hoje e continua aparecendo, tanto no mapa quanto na cena"
    _, con = world
    now = quiet_time() + HOUR + 60  # dentro da janela do chefão de evento
    me = auth.upsert_user(con, "eu@teste.dev", "Eu Souza")
    pid = pet.hatch(con, me.id, None, "Musgo", now=now)
    ev = petdefense.boss_at(now)
    assert ev is not None
    with con:
        con.execute("INSERT INTO pet_bosses(slot, place, hp, hp_max, starts_at, ends_at, sync_v) VALUES (?, ?, 40, 100, ?, ?, 1)",
                    (ev["slot"], ev["place"], petdefense._iso(ev["start"]), petdefense._iso(ev["end"])))
        con.execute("INSERT INTO pet_boss_hits(slot, user_id, pet_id, dmg, combos) VALUES (?, ?, ?, 60, 1)", (ev["slot"], me.id, pid))
    assert [x["kind"] for x in petagenda.view(con, now, me)["now"]] == ["evento"]  # ferido, ainda está de pé
    with con:
        con.execute("UPDATE pet_bosses SET hp = 0, done = ? WHERE slot = ?", (now + 30, ev["slot"]))
    later = now + 60  # caiu, e a janela dele ainda não acabou
    assert not petagenda.view(con, later, me)["now"]
    past = petagenda.past_items(con, later, me)["items"]
    assert [x["kind"] for x in past] == ["evento"] and past[0]["fell"] and past[0]["mine"]["share"] == 1.0


def test_the_reunion_leaves_now_only_when_the_three_fell(world):
    _, con = world
    start = petreunion.next_start(quiet_time())
    rv = petreunion.spec(start)
    now = start + 60
    with con:
        for slot in rv["slots"]:
            con.execute("INSERT INTO pet_bosses(slot, place, hp, hp_max, starts_at, ends_at, sync_v) VALUES (?, ?, 100, 100, ?, ?, 1)",
                        (slot, rv["place"], petdefense._iso(start), petdefense._iso(rv["end"])))
        con.execute("UPDATE pet_bosses SET hp = 0, done = ? WHERE slot IN (?, ?)", (now, *rv["slots"][:2]))
    item = next(x for x in petagenda.now_items(con, now + 1) if x["kind"] == "reuniao")
    assert [b["down"] for b in item["bosses"]] == [True, True, False]  # dois caíram, o terceiro ainda segura a Reunião
    with con:
        con.execute("UPDATE pet_bosses SET hp = 0, done = ? WHERE slot = ?", (now, rv["slots"][2]))
    assert not [x for x in petagenda.now_items(con, now + 1) if x["kind"] == "reuniao"]


def test_the_pet_token_can_book_two_bosses_cancel_one_and_return_after_the_fall(world, monkeypatch):
    client, con = world
    now = quiet_time()
    monkeypatch.setattr("cardline.server.time.time", lambda: now)
    user = auth.upsert_user(con, "eu@teste.dev", "Eu Souza")
    pet.hatch(con, user.id, None, "Musgo", now=now)
    token, _ = auth.new_token(con, user.id, "bot", "bichinho", 30)
    headers = {"Authorization": f"Bearer {token}"}
    url = "/api/pet/eventos"
    events = client.get(url, headers=headers).json()["next"]
    first, second = [x for x in events if x["kind"] == "evento"][:2]

    def save(key, on=True):
        return client.post(url + "/escalar", headers=headers, json={"event": key, "on": on})

    assert save("evento:rancho:inventado").status_code == 400
    for x in (first, second):
        assert save(x["lineup"]["id"]).status_code == 200
    assert save(second["lineup"]["id"], False).status_code == 200
    assert sum(bool(x.get("lineup", {}).get("on")) for x in client.get(url, headers=headers).json()["next"]) == 1
    petagenda.drive(con, now)
    assert pet.active(con, user.id)["place"] == "rancho"
    now += HOUR
    petagenda.drive(con, now)
    assert pet.active(con, user.id)["place"] == first["place"]
    assert client.get(url, headers=headers).json()["now"][0]["lineup"]["placed"]
    boss = petdefense.boss_at(now)
    with con:
        con.execute("INSERT OR REPLACE INTO pet_bosses(slot, place, hp, hp_max, starts_at, ends_at, done) VALUES (?, ?, 0, 100, ?, ?, ?)",
                    (boss["slot"], first["place"], first["starts_at"], first["ends_at"], now + 10))
    petagenda.drive(con, now + 30)
    assert pet.active(con, user.id)["place"] == "rancho"
    now += 60
    assert save(first["lineup"]["id"]).status_code == 400


def test_a_manual_move_cancels_the_event_return(world):
    _, con = world
    now = quiet_time() + HOUR
    user = auth.upsert_user(con, "eu@teste.dev", "Eu Souza")
    pet.hatch(con, user.id, None, "Musgo", now=now)
    x = petagenda.view(con, now, user)["now"][0]
    petagenda.lineup(con, user.id, x["lineup"]["id"], True, now)
    row = pet.active(con, user.id)
    assert row["place"] == x["place"]
    dest = "campo" if row["place"] != "campo" else "praia"
    with con:
        state = pet._open(row, now + 10)
        pet._travel(con, row, state, dest, now + 10)
        pet._save(con, row, state, now + 10)
    petagenda.drive(con, now + 30)
    petagenda.drive(con, now + 4 * HOUR)
    assert pet.active(con, user.id)["place"] == dest


def test_a_wander_or_a_friends_call_keeps_the_event_return(world):
    _, con = world
    now = quiet_time() + HOUR
    user = auth.upsert_user(con, "eu@teste.dev", "Eu Souza")
    pet.hatch(con, user.id, None, "Musgo", now=now)
    x = petagenda.view(con, now, user)["now"][0]
    petagenda.lineup(con, user.id, x["lineup"]["id"], True, now)
    away = next(p for p in ("praia", "bosque") if p != x["place"])
    row = pet.active(con, user.id)
    with con:  # ele sai por vontade dele no meio da luta, e um amigo o chama
        state = pet._open(row, now + 10)
        pet._travel(con, row, state, away, now + 10, keep_return=True)
        pet._save(con, row, state, now + 10)
        con.execute("UPDATE pets SET state = json_set(state, '$.called', json(?)) WHERE id = ?",
                    (json.dumps({"slot": 1, "place": away, "from": x["place"], "by": user.id, "until": now + 5 * HOUR}), row["id"]))
    petagenda.drive(con, now + 4 * HOUR)
    assert pet.active(con, user.id)["place"] == away  # o chamado do amigo vem primeiro
    with con:
        con.execute("UPDATE pets SET state = json_remove(state, '$.called') WHERE id = ?", (row["id"],))
    petagenda.drive(con, now + 4 * HOUR + 30)
    assert pet.active(con, user.id)["place"] == "rancho"


def test_the_boss_after_the_arena_night_still_brings_it_home(world):
    """A Noite acaba às 22h, quando chega um chefão de evento: ele volta da Arena antes de ir, e no fim volta para casa."""
    _, con = world
    user = auth.upsert_user(con, "eu@teste.dev", "Eu Souza")
    night = petnoite.upcoming(quiet_time())
    pet.hatch(con, user.id, None, "Musgo", now=night["start"] - 2 * HOUR)
    row = pet.active(con, user.id)
    with con:
        state = pet._open(row, night["start"] - HOUR)
        pet._travel(con, row, state, "campo", night["start"] - HOUR)
        petnoite.escalate(con, row, state, row["id"], night["start"] - HOUR)
        pet._save(con, row, state, night["start"] - HOUR)
    boss = next(x for x in petagenda.view(con, night["end"] - 60, user)["next"] if x["kind"] == "evento")
    assert petagenda._epoch(boss["starts_at"]) == night["end"]
    petnoite.drive(con, night["start"] + 5)
    assert pet.active(con, user.id)["place"] == pet.ARENA
    petagenda.lineup(con, user.id, boss["lineup"]["id"], True, night["end"] - 60)
    petagenda.drive(con, night["end"] + 1)
    assert pet.active(con, user.id)["place"] == pet.ARENA
    petnoite.drive(con, night["end"] + 2)
    assert pet.active(con, user.id)["place"] == "campo"
    petagenda.drive(con, night["end"] + 31)
    assert pet.active(con, user.id)["place"] == boss["place"]
    petagenda.drive(con, petagenda._epoch(boss["ends_at"]) + 1)
    assert pet.active(con, user.id)["place"] == "campo"


def test_one_lineup_after_the_other_returns_to_the_first_origin(world):
    _, con = world
    now = quiet_time() + HOUR
    user = auth.upsert_user(con, "eu@teste.dev", "Eu Souza")
    pet.hatch(con, user.id, None, "Musgo", now=now)
    x = petagenda.view(con, now, user)["now"][0]
    petagenda.lineup(con, user.id, x["lineup"]["id"], True, now)
    row = pet.active(con, user.id)
    state = pet._open(row, now + 60)
    went = pet.go_alone(con, row, state, next(p for p in ("praia", "bosque") if p != x["place"]), now + 60)
    assert went["was"] == x["place"] and went["origin"] == "rancho" and "event_return" not in state


def test_a_lair_call_beyond_the_level_says_so_instead_of_never_going(world):
    _, con = world
    now = quiet_time()
    user, other = (auth.upsert_user(con, f"{n}@teste.dev", n) for n in ("eu", "bia"))
    pet.hatch(con, user.id, None, "Musgo", now=now)
    place = max(pet.PLACES, key=lambda p: pet.PLACES[p].get("min", 0))
    con.execute(
        "INSERT INTO pet_bosses(slot, place, hp, hp_max, starts_at, ends_at, owner, tier, t0, t1) VALUES (-9, ?, 100, 100, ?, ?, ?, 3, ?, ?)",
        (place, petdefense._iso(now - 10), petdefense._iso(now + HOUR), other.id, now - 10, now + HOUR))
    con.commit()
    call = next(x for x in petagenda.view(con, now, user)["now"] if x["kind"] == "covil")
    with pytest.raises(ValueError, match="abre no nível"):
        petagenda.lineup(con, user.id, call["lineup"]["id"], True, now)
