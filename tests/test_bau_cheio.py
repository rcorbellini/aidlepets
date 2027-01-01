"""O baú cheio desmonta o item que vale menos, pelo nível, e o raro novo não vira pó tendo um raro pior guardado (a sugestão
#81 da caixa, 23/12/2026). E a regra do desmanche, que a pessoa configura, marca no lote e tira do saque de rotina só o que ela
escolheu (a sugestão #88, 01/01/2027)."""

import json
import random

import pytest

from cardline import auth, db, pet, petchest, petdefense, petgear, petreport, petscrap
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


# --- a regra do desmanche, a do lote e a do automático (a sugestão #88 da caixa) ------------------------------------

LOOT = "defesa:praca:5100:chefao"
ALL = {"rarities": ["comum", "incomum", "raro"], "level": "qualquer"}  # até o raro, de qualquer nível, guardando a melhor de cada tipo


def piece(rarity="raro", level=300, kind="elmo", seed=2) -> dict:
    return {"kind": kind, "shape": 0, "rarity": rarity, "level": level, "element": None, "seed": seed}


def drop(con, uid, item, source=LOOT, state=None, **kw):
    """Um item caindo: o id (None se não entrou), as moedas e o que virou pó."""
    state, lost = state or {"coins": 0}, []
    with con:
        entered = petgear.add(con, uid, item, source, T0, state, lost=lost, **kw)
    return entered, state["coins"], lost


def set_rule(con, uid, **changes):
    return petscrap.change(con, uid, changes, True)


def marked(con, uid, **changes) -> set[int]:
    return set(petscrap.change(con, uid, changes, False)["marked"])


def wear(con, uid, level, kind="elmo", pet_id=None, rarity="lendario") -> int:
    """Veste uma peça num bichinho da conta (sem dizer qual, no ativo)."""
    pet_id = pet_id or pet.active(con, uid)["id"]
    with con:
        con.execute("DELETE FROM pet_gear WHERE pet_id = ? AND kind = ?", (pet_id, kind))
        new = petgear.add(con, uid, piece(rarity, level, kind), "ferreiro:estoque", T0, force=True)
        con.execute("UPDATE pet_gear SET pet_id = ? WHERE id = ?", (pet_id, new))
    return new


@pytest.fixture
def geared(chest):
    """A conta com um bichinho ativo, sem nada no baú nem vestido."""
    con, uid, put = chest
    pet.hatch(con, uid, None, "Gota", now=T0)
    with con:
        con.execute("DELETE FROM pet_gear WHERE user_id = ?", (uid,))
    return con, uid, put


def test_the_rule_starts_careful_and_off(geared):
    con, uid, put = geared
    r = petscrap.rule(con, uid)
    assert (r["rarities"], r["level"], r["keep"], r["auto"]) == (["comum", "incomum"], "equipado", 1, False)
    put("comum", 100), put("comum", 90)
    assert marked(con, uid) == set()  # nada vestido no lugar: qualquer peça serviria nele
    assert drop(con, uid, piece("comum", 1))[0]  # desligado, entra como sempre


@pytest.mark.parametrize("bad", [
    {"rarities": []}, {"rarities": ["epico"]}, {"rarities": ["comum", "lendario"]}, {"kinds": []}, {"kinds": ["reliquia"]}, {"kinds": ["arma"]},
    {"level": "epico"}, {"level": 0}, {"level": -5}, {"level": 10 ** 20}, {"level": "9" * 30}, {"level": ""}, {"level": True},
    {"keep": -1}, {"keep": 10}, {"keep": True}])
def test_a_wrong_rule_is_refused_and_changes_nothing(geared, bad):
    con, uid, _ = geared
    set_rule(con, uid, **ALL)
    before = petscrap.rule(con, uid)
    with pytest.raises(ValueError):
        set_rule(con, uid, **bad)
    assert petscrap.rule(con, uid) == before


def test_the_preview_saves_nothing_and_tells_what_it_pays(geared):
    con, uid, put = geared
    put("raro", 500)
    low = put("raro", 100)
    seen = petscrap.change(con, uid, ALL, False)
    item = petgear.own(con, uid, low)
    assert (seen["saved"], seen["marked"], seen["coins"], seen["po"]) == (False, [low], petgear.scrap_value(item), petgear.scrap_po(item))
    assert petscrap.rule(con, uid) == petscrap.DEFAULT and len(petgear.items(con, uid)) == 2


def test_who_saves_epics_and_rares_to_raise_their_rarity_loses_none_unless_chosen(geared):
    """O caso do dono: ele guarda os épicos para subir de raridade. Nenhuma regra marca um épico, e o raro só entra escolhido."""
    con, uid, put = geared
    wear(con, uid, 5000)
    epics = {put("epico", n, effect="x") for n in (100, 200, 300)}
    rares = {put("raro", n) for n in (400, 300, 200, 100)}
    common = put("comum", 50)
    assert marked(con, uid) == {common}  # a de começo
    assert marked(con, uid, rarities=["comum", "incomum", "raro"], keep=0) == rares | {common}
    trio = marked(con, uid, rarities=["comum", "incomum", "raro"], keep=3)  # o cubo pede três iguais: os três melhores ficam
    assert len(rares - trio) == 3 and {petgear.own(con, uid, i)["level"] for i in trio} == {100, 50}
    set_rule(con, uid, rarities=["comum", "incomum", "raro"], level="qualquer", keep=0, auto=True)  # a mais dura que existe
    assert drop(con, uid, piece("epico", 1))[0] and drop(con, uid, piece("raro", 1))[0] is None
    assert epics <= {i["id"] for i in petgear.items(con, uid)}


def test_no_rule_ever_marks_what_is_protected(geared, monkeypatch):
    """Regras e baús ao acaso: o épico, o lendário, a relíquia, a arma, o refinado, o vestido e o salvo nunca entram, e a regra
    respeita a raridade, o tipo, o nível e quantas guardar."""
    con, uid, _ = geared
    monkeypatch.setattr(petgear, "CHEST", 1000)
    rng, pid = random.Random(88), pet.active(con, uid)["id"]
    for kind in petgear.KINDS:
        wear(con, uid, rng.randint(200, 800), kind)
    with con:
        for _ in range(300):
            item = petgear.make(rng, rng.randint(1, 900)) | {"rarity": rng.choice(list(petgear.RARITIES))}
            new = petgear.add(con, uid, item, "presente", T0, force=True)
            if new and rng.random() < .1:
                con.execute("UPDATE pet_gear SET refine = 1 WHERE id = ?", (new,))
        loose = [i["id"] for i in petgear.items(con, uid) if i["pet_id"] is None]
        saved = set(rng.sample(loose, 20))
        state = json.loads(con.execute("SELECT state FROM pets WHERE id = ?", (pid,)).fetchone()[0]) | {"loadouts": [{"name": "Arena", "items": sorted(saved)}]}
        con.execute("UPDATE pets SET state = ? WHERE id = ?", (json.dumps(state), pid))
    everything = {i["id"]: dict(i) for i in petgear.items(con, uid)}
    top = {i["kind"]: i["level"] for i in everything.values() if i["pet_id"]}
    seen = 0
    for _ in range(60):
        r = {"rarities": rng.sample(petgear.FUEL, rng.randint(1, 3)), "level": rng.choice(["equipado", "rancho", "qualquer", 400]), "keep": rng.randint(0, 4),
             "by_set": rng.random() < .5, "kinds": rng.sample(list(petgear.KINDS), rng.randint(1, 6))}
        out = marked(con, uid, **r)
        seen += len(out)
        for i in (everything[n] for n in out):
            assert i["rarity"] in r["rarities"] and i["kind"] in r["kinds"] and not i["pet_id"] and not i["refine"] and i["id"] not in saved
            assert i["level"] <= (top[i["kind"]] if r["level"] in ("equipado", "rancho") else 399 if r["level"] == 400 else 10 ** 9)
            stay = [k for k in everything.values() if k["id"] not in out and not k["pet_id"] and k["rarity"] in petgear.FUEL]
            assert sum(petscrap.covers(k, i, r["by_set"]) for k in stay) >= r["keep"]
    assert seen > 1000


def test_the_level_compares_with_the_active_pet_or_with_the_ranch_too(geared):
    con, uid, put = geared
    pet.derive(con, uid, None, None, "Brasa", T0 + 1, wild=3)  # o outro da conta, com uma peça mais baixa que a do ativo
    other = con.execute("SELECT id FROM pets WHERE user_id = ? AND stash IS NOT NULL", (uid,)).fetchone()[0]
    with con:
        con.execute("DELETE FROM pet_gear WHERE user_id = ?", (uid,))
    wear(con, uid, 500), wear(con, uid, 300, pet_id=other), wear(con, uid, 900, "botas", pet_id=other)
    low, mid, high = put("comum", 200), put("comum", 400), put("comum", 501)
    with con:
        boots = petgear.add(con, uid, piece("comum", 10, "botas"), "presente", T0)
    assert marked(con, uid, keep=0) == {low, mid}  # a de 501 passa da equipada
    assert marked(con, uid, keep=0, level="rancho") == {low}  # a de 400 ainda serve ao morador
    assert marked(con, uid, keep=0, level=450) == {low, mid, boots}
    assert marked(con, uid, keep=0, level="qualquer") == {low, mid, high, boots}  # só aqui as botas entram: o ativo está sem elas


def test_at_the_same_level_only_what_is_not_rarer_than_the_worn_one_enters(geared):
    """No teto, tudo cai no nível da equipada: a peça igual não eleva nada e sai, e a mais rara que ela ainda serve e fica."""
    con, uid, put = geared
    wear(con, uid, 300, rarity="incomum")
    common, same, rarer = put("comum", 300), put("incomum", 300), put("raro", 300)
    assert marked(con, uid, rarities=["comum", "incomum", "raro"], keep=0) == {common, same} and rarer


def test_keeping_the_best_of_each_set_counts_them_apart(geared):
    con, uid, _ = geared
    with con:
        square, volcano, low = (petgear.add(con, uid, piece(level=n), f"defesa:{place}:900:chefao", T0)
                                for place, n in (("praca", 500), ("vulcao", 300), ("vulcao", 200)))
    assert marked(con, uid, **ALL) == {volcano, low}
    assert marked(con, uid, **ALL, by_set=True) == {low}


@pytest.mark.parametrize("rarity,level", [("raro", 500), ("raro", 300), ("incomum", 500), ("comum", 499)])
def test_an_unwanted_drop_turns_to_dust_even_with_room_and_pays_the_manual_scrap(geared, rarity, level):
    con, uid, put = geared
    kept = put("raro", 500)
    set_rule(con, uid, **ALL, auto=True)
    new = piece(rarity, level)
    entered, coins, lost = drop(con, uid, new)
    assert entered is None and [i["id"] for i in petgear.items(con, uid)] == [kept]
    assert coins == petgear.scrap_value(new) and petgear.mats(con, uid)["po"] == petgear.scrap_po(new)
    assert [(x["level"], x["new"], x["auto"]) for x in lost] == [(level, True, True)]


def test_auto_scrap_never_touches_what_was_in_the_chest_before_it_was_on(geared):
    """O que já estava guardado é escolha de quem joga: o automático só tira o que ele mesmo deixou entrar."""
    con, uid, put = geared
    old = put("raro", 100)
    set_rule(con, uid, **ALL, auto=True)
    first = drop(con, uid, piece(level=200))[0]
    with con:
        bought = petgear.add(con, uid, piece(level=150), "ferreiro:estoque", T0)
    best, _, lost = drop(con, uid, piece(level=300))
    assert {i["id"] for i in petgear.items(con, uid)} == {old, bought, best} and first is not None
    assert [(x["level"], x["new"], x["auto"]) for x in lost] == [(200, False, True)]
    set_rule(con, uid, keep=2)  # mudou a regra: conta do zero, e o que está no baú agora fica
    set_rule(con, uid, keep=1)
    assert drop(con, uid, piece(level=400))[2] == []
    set_rule(con, uid, auto=True)  # gravar a mesma regra não reinicia a conta
    assert [x["level"] for x in drop(con, uid, piece(level=500))[2]] == [400]


def test_what_the_bulk_selector_marks_is_what_the_automatic_would_take(geared):
    """A promessa da tela: testar no lote antes de ligar. O mesmo saque, com o automático ligado ou com o lote no fim, deixa o mesmo baú."""
    con, uid, _ = geared
    for kind in petgear.KINDS:
        wear(con, uid, 450, kind)
    for changes in ({}, ALL, {"rarities": ["raro"], "keep": 3}, ALL | {"by_set": True}, {"level": 600, "keep": 0}):
        left = []
        for auto in (True, False):
            with con:
                con.execute("DELETE FROM pet_gear WHERE user_id = ? AND pet_id IS NULL", (uid,))
                con.execute("UPDATE users SET prefs = NULL WHERE id = ?", (uid,))
            set_rule(con, uid, **changes, auto=auto)
            rng = random.Random(7)
            with con:
                for n in range(50):
                    item = petgear.make(rng, rng.randint(1, 900)) | {"rarity": rng.choice(petgear.FUEL)}
                    petgear.add(con, uid, item | {"seed": n}, rng.choice([LOOT, "covil:dragao:12"]), T0, {"coins": 0})
                if not auto:
                    con.executemany("DELETE FROM pet_gear WHERE id = ?", [(i,) for i in marked(con, uid)])
            left.append({i["seed"] for i in petgear.items(con, uid) if not i["pet_id"]})
        assert left[0] == left[1], changes


@pytest.mark.parametrize("source,force", [("ferreiro:estoque", False), ("ferreiro:encomenda:praca", False), ("presente", False), ("trombeta:praca:1", False),
                                          ("reuniao:praca:1", False), (LOOT, True)])
def test_purchases_gifts_and_event_prizes_are_never_auto_scrapped(geared, source, force):
    con, uid, put = geared
    put("raro", 500)
    set_rule(con, uid, **ALL, auto=True)
    assert drop(con, uid, piece(), source, force=force)[0]


def test_in_a_full_chest_the_better_drop_takes_the_one_it_replaces_and_not_another_type(geared, monkeypatch):
    con, uid, _ = geared
    monkeypatch.setattr(petgear, "CHEST", 2)
    with con:
        boots = petgear.add(con, uid, piece("comum", 1, "botas"), "ferreiro:estoque", T0)
    set_rule(con, uid, **ALL, auto=True)
    drop(con, uid, piece(level=100))
    entered, _, lost = drop(con, uid, piece(level=300))
    assert {i["id"] for i in petgear.items(con, uid)} == {boots, entered} and [x["level"] for x in lost] == [100]


def test_the_hourly_report_never_blames_a_full_chest_for_the_auto_scrap(geared):
    """O boletim guarda só os primeiros pelo nome: os que passam disso também dizem por que viraram pó."""
    con, uid, put = geared
    put("raro", 500)
    set_rule(con, uid, **ALL, auto=True)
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


def test_the_place_chest_says_which_pieces_left_by_auto_scrap(geared):
    con, uid, put = geared
    put("raro", 500)
    set_rule(con, uid, **ALL, auto=True)
    lost = drop(con, uid, piece())[2]
    with con:
        petchest.defense(con, uid, "praca", T0, level=31, best=30, dusted=[*lost, petgear.lost_entry(piece(), True)])
    assert [g.get("auto", False) for g in petchest.open_place(con, uid, "praca", T0 + 1)[0]["dusted"]] == [True, False]


def test_the_rule_is_of_the_account_and_says_itself_in_words(geared):
    con, uid, _ = geared
    said = set_rule(con, uid, rarities=["raro", "comum"], level="rancho", keep=3, kinds=["botas", "elmo"], auto=True)["text"]
    assert "comum e raro, até o nível das equipadas nele e no rancho, só elmo e botas, guardando as 3 melhores de cada tipo" in said
    assert "ligado" in said and "O que já está no baú fica." in said
    assert "abaixo do nível 2000, sem guardar nenhuma" in set_rule(con, uid, level="2000", keep=0, kinds=list(petgear.KINDS), auto=False)["text"]
    with con:
        con.execute("UPDATE pets SET retired_at = '2027-01-15T00:00:00' WHERE user_id = ?", (uid,))
    pet.hatch(con, uid, None, "Brasa", now=T0 + 4)
    assert pet.chest(con, uid, now=T0 + 5)["scrap_rule"]["level"] == 2000


@pytest.mark.contas
def test_the_token_previews_and_saves_the_rule(tmp_path):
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
    with TestClient(create_app(settings)) as client:
        def send(**body):
            return client.post("/api/pet/gear/regra", json=body, headers=headers)

        def gear():
            return client.get("/api/pet/gear", headers=headers).json()
        assert gear()["scrap_rule"]["auto"] is False and not any(i["marked"] for i in gear()["items"])
        seen = send(**ALL)
        assert seen.status_code == 200 and spare in seen.json()["marked"] and best not in seen.json()["marked"] and not seen.json()["saved"]
        assert gear()["scrap_rule"]["level"] == "equipado"  # a prévia não grava
        assert send(level="99999999999999999999", save=True).status_code == 400 and send(rarities=["epico"]).status_code == 400
        assert send(**ALL, save=True).json()["saved"]
        marked_now = {i["id"] for i in gear()["items"] if i["marked"]}
        assert marked_now == set(seen.json()["marked"])
        assert send(auto=True, save=True).json()["rule"] == petscrap.DEFAULT | ALL | {"auto": True}  # o que não vem fica como está
        assert client.post("/api/pet/act", json={"action": "desmontar", "arg": f"{spare},"}, headers=headers).status_code == 200
        assert best in {i["id"] for i in gear()["items"]}
