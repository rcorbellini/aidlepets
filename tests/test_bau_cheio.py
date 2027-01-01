"""O baú cheio desmonta o item que vale menos, pelo nível, e o raro novo não vira pó tendo um raro pior guardado (a sugestão
#81 da caixa, 23/12/2026)."""

import pytest

from cardline import auth, db, petgear
from cardline.config import Settings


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


# --- a regra do desmanche automático (a sugestão #88 da caixa, 01/01/2027) --------------------------

def _loot(rarity="raro", level=300):
    return {"kind": "elmo", "shape": 0, "rarity": rarity, "level": level, "element": None, "seed": 2}


def test_the_auto_scrap_rule_is_off_until_set_and_never_reaches_epics(chest):
    con, uid, _ = chest
    assert petgear.auto_scrap(con, uid) is None
    with con:
        assert petgear.set_auto_scrap(con, uid, "raro", 2000) == {"rarity": "raro", "level": 2000}
    assert petgear.auto_scrap(con, uid) == {"rarity": "raro", "level": 2000}
    with pytest.raises(ValueError):
        petgear.set_auto_scrap(con, uid, "epico", 2000)
    with con:
        assert petgear.set_auto_scrap(con, uid, None, None) is None
    assert petgear.auto_scrap(con, uid) is None


def test_matching_loot_scraps_on_entry_even_with_room_in_the_chest(chest):
    con, uid, put = chest
    kept = put("raro", 500)  # o combustível guardado não é derrubado pelo loot de rotina
    with con:
        petgear.set_auto_scrap(con, uid, "raro", 2000)
    state, lost = {"coins": 0}, []
    with con:
        entered = petgear.add(con, uid, _loot(), "defesa:praca:5100:subida", 0, state, lost=lost)
    assert entered is None
    assert [i["id"] for i in petgear.items(con, uid)] == [kept]
    assert state["coins"] == petgear.scrap_value(_loot())
    assert petgear.mats(con, uid)["po"] == petgear.scrap_po(_loot())
    assert [(x["level"], x["new"], x.get("auto")) for x in lost] == [(300, True, True)]
    assert petgear.lost_text(lost).startswith("Pela regra do desmanche automático, virou pó:")


def test_the_rule_spares_high_fuel_epics_purchases_and_guaranteed_prizes(chest):
    con, uid, _ = chest
    with con:
        petgear.set_auto_scrap(con, uid, "raro", 2000)
    state = {"coins": 0}
    with con:
        high = petgear.add(con, uid, _loot(level=2000), "defesa:praca:5100:subida", 0, state)
        epic = petgear.add(con, uid, _loot("epico", 300), "covil:gosmatriz:507", 0, state)
        bought = petgear.add(con, uid, _loot(), "ferreiro:estoque", 0, state)
        forced = petgear.add(con, uid, _loot(), "defesa:praca:5100:subida", 0, state, force=True)
    assert None not in (high, epic, bought, forced)
    assert state["coins"] == 0
