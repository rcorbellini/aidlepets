"""O baú cheio desmonta o item que vale menos, pelo nível, e o raro novo não vira pó tendo um raro pior guardado (a sugestão
#81 da caixa, 23/12/2026). E o desmanche automático tira do baú as sobras do saque de rotina, sem nunca perder a melhor peça
de cada tipo (a sugestão #88, 01/01/2027)."""

import json
import random

import pytest

from cardline import auth, db, pet, petchest, petdefense, petgear, petreport
from cardline.config import Settings

T0 = 1_800_000_000.0


@pytest.fixture
def chest(tmp_path):
    con = db.connect(Settings(root=tmp_path, admin_email="dono@teste.dev").db_path)
    user = auth.upsert_user(con, "dono@teste.dev", "Dono Silva")

    def put(rarity, level, element=None, refine=0, effect=None):
        with con:
            return con.execute("INSERT INTO pet_gear(user_id, kind, shape, rarity, level, element, seed, found_at, source, effect, refine)"
                               " VALUES (?, 'elmo', 0, ?, ?, ?, 1, '2026-12-22T00:00:00', 'defesa:praca', ?, ?)",
                               (user.id, rarity, level, element, effect, refine)).lastrowid
    yield con, user.id, put
    con.close()


def test_the_lowest_level_leaves_first_even_with_an_element(chest):
    con, uid, put = chest
    low = put("raro", 100, "mare")
    put("raro", 500)  # o elevar usa o nível: este é o combustível melhor, e fica
    assert petgear.spare_for(con, uid, "epico", 900)["id"] == low
    assert petgear.spare_for(con, uid, "raro", 900)["id"] == low


def test_at_the_same_level_the_one_without_element_leaves(chest):
    con, uid, put = chest
    put("raro", 100, "mare")
    plain = put("raro", 100)
    assert petgear.spare_for(con, uid, "raro", 900)["id"] == plain


@pytest.mark.parametrize("rarity", ["comum", "incomum", "raro"])
def test_the_new_item_only_displaces_the_same_rarity_when_its_level_is_higher(chest, rarity):
    con, uid, put = chest
    kept = put(rarity, 100)
    assert petgear.spare_for(con, uid, rarity, 100) is None
    assert petgear.spare_for(con, uid, rarity, 101)["id"] == kept


def test_a_lower_rarity_still_leaves_before_the_same_rarity(chest):
    con, uid, put = chest
    put("raro", 1)
    uncommon = put("incomum", 900)
    assert petgear.spare_for(con, uid, "raro", 500)["id"] == uncommon


def test_epics_legendaries_and_refined_items_are_never_displaced_by_their_equals(chest):
    con, uid, put = chest
    put("epico", 1, effect="x")
    put("lendario", 1, effect="x")
    put("raro", 1, refine=1)
    assert petgear.spare_for(con, uid, "raro", 900) is None
    assert petgear.spare_for(con, uid, "epico", 900) is None


def test_the_better_rare_enters_a_full_chest_and_the_worse_one_pays_the_scrap(chest, monkeypatch):
    con, uid, put = chest
    monkeypatch.setattr(petgear, "CHEST", 2)
    worst, best = put("raro", 100), put("raro", 500)
    old = petgear.own(con, uid, worst)
    state, lost = {"coins": 0}, []
    new = {"kind": "elmo", "shape": 0, "rarity": "raro", "level": 300, "element": None, "seed": 2}
    with con:
        entered = petgear.add(con, uid, new, "teste", 0, state, lost=lost)
    assert {i["id"] for i in petgear.items(con, uid)} == {best, entered}
    assert state["coins"] == petgear.scrap_value(old)
    assert [(x["level"], x["new"]) for x in lost] == [(100, False)]


# --- o desmanche automático (a sugestão #88 da caixa) ---------------------------------------------------------------

LOOT = "defesa:praca:5100:chefao"


def piece(rarity="raro", level=300, kind="elmo", seed=2) -> dict:
    return {"kind": kind, "shape": 0, "rarity": rarity, "level": level, "element": None, "seed": seed}


def drop(con, uid, item, source=LOOT, state=None, **kw):
    """Um item caindo: o id (None se não entrou), as moedas e o que virou pó."""
    state, lost = state or {"coins": 0}, []
    with con:
        entered = petgear.add(con, uid, item, source, T0, state, lost=lost, **kw)
    return entered, state["coins"], lost


def turn_on(con, uid, upto="raro"):
    with con:
        petgear.set_auto_scrap(con, uid, upto)


def test_auto_scrap_starts_off_and_only_goes_up_to_rare(chest):
    con, uid, put = chest
    put("raro", 500)
    assert petgear.auto_scrap(con, uid) is None
    assert drop(con, uid, piece())[0]  # desligado, a sobra entra como sempre
    for bad in ("epico", "lendario", "raro:2000", ""):
        with pytest.raises(ValueError):
            petgear.set_auto_scrap(con, uid, bad)
    turn_on(con, uid, "incomum")
    assert petgear.auto_scrap(con, uid) == "incomum"
    with con:
        petgear.set_auto_scrap(con, uid, None)
    assert petgear.auto_scrap(con, uid) is None


@pytest.mark.parametrize("rarity,level", [("raro", 500), ("raro", 300), ("incomum", 500), ("comum", 499)])
def test_a_spare_drop_turns_to_dust_even_with_room_and_pays_the_manual_scrap(chest, rarity, level):
    con, uid, put = chest
    kept = put("raro", 500)
    turn_on(con, uid)
    new = piece(rarity, level)
    entered, coins, lost = drop(con, uid, new)
    assert entered is None and [i["id"] for i in petgear.items(con, uid)] == [kept]
    assert coins == petgear.scrap_value(new) and petgear.mats(con, uid)["po"] == petgear.scrap_po(new)
    assert [(x["level"], x["new"], x["auto"]) for x in lost] == [(level, True, True)]


def test_a_better_drop_enters_and_the_spares_of_its_type_leave(chest):
    con, uid, put = chest
    pet_id = pet.hatch(con, uid, None, "Gota", now=T0)
    with con:
        con.execute("DELETE FROM pet_gear WHERE user_id = ?", (uid,))
    low = put("raro", 100)
    put("incomum", 300), put("raro", 299, "mare")  # antes do novo, nenhuma das duas cobre a outra
    refined, worn, saved, epic = put("raro", 100, refine=1), put("raro", 100), put("raro", 100), put("epico", 100, effect="x")
    higher = put("comum", 301)  # o nível passa o do novo: ainda é o melhor combustível
    with con:
        con.execute("UPDATE pet_gear SET pet_id = ? WHERE id = ?", (pet_id, worn))
        other = petgear.add(con, uid, piece(level=1, kind="botas"), "ferreiro:estoque", T0)
    turn_on(con, uid)
    state = {"coins": 0, "loadouts": [{"name": "Arena", "items": [saved]}]}
    assert petgear.surplus(con, uid, state) == {low}
    entered, _, lost = drop(con, uid, piece(level=300), state=state)
    assert {i["id"] for i in petgear.items(con, uid)} == {entered, refined, worn, saved, epic, higher, other}
    assert sorted(x["level"] for x in lost) == [100, 299, 300] and all(x["auto"] and not x["new"] for x in lost)
    assert petgear.surplus(con, uid, state) == set()


def test_the_best_piece_of_each_type_always_stays(chest):
    """Mil itens ao acaso: nenhum que virou pó era melhor que tudo o que ficou, e o baú não enche com o saque de rotina."""
    con, uid, _ = chest
    turn_on(con, uid)
    rng, seen = random.Random(88), []
    with con:
        for _ in range(1000):
            item = petgear.make(rng, rng.randint(1, 900)) | {"rarity": rng.choice(petgear.FUEL)}
            seen.append(item)
            petgear.add(con, uid, item, rng.choice([LOOT, "covil:reigosma:12"]), T0, {"coins": 0})
    left = petgear.items(con, uid)
    assert all(any(petgear.covers(i, item) for i in left) for item in seen)
    assert len(left) <= len(petgear.KINDS) * len(petgear.FUEL) < petgear.chest(con, uid)
    assert petgear.surplus(con, uid) == set()


def test_a_new_pet_keeps_the_first_piece_of_each_type(chest):
    """A regra é da conta e fica quando o bichinho troca: o nível baixo do novo não pode virar motivo para perder o saque."""
    con, uid, _ = chest
    turn_on(con, uid)
    for kind in petgear.KINDS:
        assert drop(con, uid, piece("comum", 3, kind))[0], kind


def test_the_rarity_limit_keeps_the_rares_for_the_cube_and_the_sets(chest):
    con, uid, put = chest
    put("raro", 500)
    turn_on(con, uid, "incomum")
    assert drop(con, uid, piece("raro", 300))[0]
    assert drop(con, uid, piece("incomum", 300))[0] is None


@pytest.mark.parametrize("source,force", [("ferreiro:estoque", False), ("ferreiro:encomenda:praca", False), ("presente", False), ("trombeta:praca:1", False),
                                          ("reuniao:praca:1", False), (LOOT, True)])
def test_purchases_gifts_and_event_prizes_are_never_auto_scrapped(chest, source, force):
    con, uid, put = chest
    put("raro", 500)
    turn_on(con, uid)
    assert drop(con, uid, piece(), source, force=force)[0]


def test_epics_from_the_defense_are_never_auto_scrapped(chest):
    con, uid, put = chest
    put("epico", 500, effect="x")
    turn_on(con, uid)
    assert drop(con, uid, piece("epico", 300))[0]


def test_in_a_full_chest_the_better_drop_takes_its_own_spare_and_not_another_type(chest, monkeypatch):
    con, uid, put = chest
    monkeypatch.setattr(petgear, "CHEST", 2)
    with con:
        boots = petgear.add(con, uid, piece("comum", 1, "botas"), "ferreiro:estoque", T0)
    put("raro", 100)
    turn_on(con, uid)
    entered, _, lost = drop(con, uid, piece(level=300))
    assert {i["id"] for i in petgear.items(con, uid)} == {boots, entered} and [x["level"] for x in lost] == [100]


def test_the_hourly_report_never_blames_a_full_chest_for_the_auto_scrap(chest):
    """O boletim guarda só os primeiros pelo nome: os que passam disso também dizem por que viraram pó."""
    con, uid, put = chest
    put("raro", 500)
    turn_on(con, uid)
    lost = [x for _ in range(petreport.LOST_KEEP + 3) for x in drop(con, uid, piece())[2]]
    hour = {"what": "defesa", "place": "praca", "hour": T0, "rounds": 1, "won": 1}
    d = petreport.merge(petreport.merge({}, petdefense._lost(lost[:5])), petdefense._lost(lost[5:]))
    assert d["scrapped"] == d["scrapped_auto"] == len(lost) and len(d["dusted"]) == petreport.LOST_KEEP
    said = petreport.text("Gota", d | hour)
    assert "Pelo desmanche automático, viraram pó" in said and f"e mais {len(lost) - 6}." in said and "baú cheio" not in said
    full = petdefense._lost([petgear.lost_entry(piece(), True)] * (petreport.LOST_KEEP + 2))  # os dois motivos na mesma hora
    said = petreport.text("Gota", petreport.merge(full, d) | hour)
    assert "Com o baú cheio, viraram pó: " in said and f"Pelo desmanche automático, viraram pó: mais {len(lost)}." in said
    assert petgear.lost_clause(lost[:1]).startswith("pelo desmanche automático, virou pó: ")  # no meio da frase do covil


def test_the_place_chest_says_which_pieces_left_by_auto_scrap(chest):
    con, uid, put = chest
    put("raro", 500)
    turn_on(con, uid)
    lost = drop(con, uid, piece())[2]
    with con:
        petchest.defense(con, uid, "praca", T0, level=31, best=30, dusted=[*lost, petgear.lost_entry(piece(), True)])
    assert [g.get("auto", False) for g in petchest.open_place(con, uid, "praca", T0 + 1)[0]["dusted"]] == [True, False]


def test_auto_scrap_is_set_asleep_and_on_a_trip_and_survives_the_next_pet(chest):
    con, uid, put = chest
    pid = pet.hatch(con, uid, None, "Gota", now=T0)
    put("raro", 500), put("raro", 300)

    def patch(**changes):
        state = json.loads(con.execute("SELECT state FROM pets WHERE id = ?", (pid,)).fetchone()[0]) | changes
        with con:
            con.execute("UPDATE pets SET state = ? WHERE id = ?", (json.dumps(state), pid))
    patch(sleep_until=T0 + 3600)
    out = pet.act(con, uid, "desmanche_auto", "raro", now=T0 + 1)
    assert out["auto_scrap"] == "raro" and "até o raro" in out["text"] and "1 sobra para desmontar" in out["text"]
    patch(sleep_until=0.0, trip={"to": "trilha", "start": T0, "end": T0 + 7200, "why": "", "seed": 1})
    assert pet.act(con, uid, "desmanche_auto", "incomum", now=T0 + 2)["auto_scrap"] == "incomum"
    for bad in (None, "", "epico", "raro:2000"):  # o erro não muda o que estava ligado
        with pytest.raises(ValueError):
            pet.act(con, uid, "desmanche_auto", bad, now=T0 + 3)
    assert petgear.auto_scrap(con, uid) == "incomum"
    with con:
        con.execute("UPDATE pets SET retired_at = '2027-01-15T00:00:00' WHERE id = ?", (pid,))
    pet.hatch(con, uid, None, "Brasa", now=T0 + 4)
    assert pet.chest(con, uid, now=T0 + 5)["auto_scrap"] == "incomum"
    assert pet.act(con, uid, "desmanche_auto", "desligado", now=T0 + 6)["auto_scrap"] is None


@pytest.mark.contas
def test_the_token_turns_auto_scrap_on_and_reads_the_spares(tmp_path):
    from fastapi.testclient import TestClient

    from cardline.server import create_app
    settings = Settings(root=tmp_path, admin_email="dono@teste.dev")
    con = db.connect(settings.db_path)
    user = auth.upsert_user(con, "amiga@teste.dev", "Amiga Souza")
    token, _ = auth.new_token(con, user.id, "Meu agente", "bichinho", 30)
    headers = {"Authorization": f"Bearer {token}"}
    pet.hatch(con, user.id, None, "Musgo")
    with con:
        best, spare = (petgear.add(con, user.id, piece(level=n), LOOT, T0) for n in (500, 300))

    def act(client, action, arg):
        return client.post("/api/pet/act", json={"action": action, "arg": arg}, headers=headers)
    with TestClient(create_app(settings)) as client:
        gear = client.get("/api/pet/gear", headers=headers).json()
        assert gear["auto_scrap"] is None and {i["id"] for i in gear["items"] if i["surplus"]} == {spare}
        assert act(client, "desmanche_auto", "99999999999999999999").status_code == 400
        on = act(client, "desmanche_auto", "raro")
        assert on.status_code == 200 and on.json()["result"]["auto_scrap"] == "raro"
        assert act(client, "desmontar", f"{spare},").status_code == 200
        gear = client.get("/api/pet/gear", headers=headers).json()
    assert gear["auto_scrap"] == "raro" and best in {i["id"] for i in gear["items"]} and not any(i["surplus"] for i in gear["items"])
