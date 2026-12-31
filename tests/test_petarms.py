"""As armas (`petarms`): o sorteio, o oitavo lugar, a melhoria, a habilidade nos três campos e de onde elas caem."""
import json
import random
import sqlite3
import sys
import time
from datetime import datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from cardline.server import create_app
from cardline import auth, db, pet, petarena, petpower, petarms, petchest, petdefense, petgear, petlair, petreunion, petrupture
from test_pet import T0, patch_state, people, row_of, settings, state_of  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import arena_balance as AB  # noqa: E402


def arm(key="trovao", **over):
    """Uma arma pronta, com o sorteio que o teste pede."""
    made = petarms.roll_model(key, 7)
    made["arm"] |= {"good": "sol", "bad": [], "notch": "fundo", "q": 50, "set": None} | over
    return made


def owned(con, user, key="trovao", **over) -> int:
    with con:
        return petgear.add(con, user.id, arm(key, **over), "teste", T0, force=True)


def test_an_arm_item_rolls_one_good_sky_one_to_four_bad_ones_and_never_day_and_night_together():
    seen = set()
    for seed in range(400):
        item = petarms.roll("sombra", seed)
        a = item["arm"]
        assert item == petarms.roll("sombra", seed)  # a mesma semente dá a mesma arma
        assert item["effect"] == "vulto" and item["rarity"] == "lendario"
        assert 1 <= len(a["bad"]) <= 4 and a["good"] not in a["bad"] and not {"dia", "noite"} <= set(a["bad"])
        assert a["q"] in petarms.QUALITY and a["notch"] in petarms.NOTCHES and a["set"] in petgear.SETS
        seen.add((a["good"], a["notch"], a["q"]))
    assert len(seen) > 60  # é um sorteio de verdade: quase nunca sai a mesma
    assert set(petarms.OF_BOSS) == {b["key"] for b in petdefense.BOSSES.values()}  # todos têm uma arma de origem


def test_the_arm_is_the_eighth_item_slot_and_only_counts_for_the_set(settings, people):
    con, boss, *_ = people
    pid = pet.hatch(con, boss.id, None, "Gota", now=T0)
    first, second = owned(con, boss, set="vulcao"), owned(con, boss, "vulto", set="vulcao")
    pet.act(con, boss.id, "vestir", str(first), now=T0 + 1)
    pet.act(con, boss.id, "vestir", str(second), now=T0 + 2)
    worn = [i for i in petgear.worn(con, pid) if i["kind"] == petgear.ARM]  # ele nasce vestindo uma peça comum
    assert [i["id"] for i in worn] == [second]  # uma por vez: a primeira voltou para o baú
    assert petgear.power(worn) == 1.0 and petgear.pct(worn) == {} and petgear.effects(worn) == []
    assert petgear.sets_worn(worn) == {"vulcao": 1}
    assert [s["kind"] for s in petgear.slots()][-2:] == [petgear.RELIC, petgear.ARM] and len(petgear.slots()) == 8
    view = next(i for i in pet.chest(con, boss.id, now=T0 + 3)["items"] if i["id"] == second)
    assert view["arm"]["skill"] == "Sumiço" and view["set"]["key"] == "vulcao" and view["next"]["to"] == 1
    assert not view.get("cube") and not view.get("elevate") and not view.get("assimilate")


def test_an_arm_refines_by_the_rules_of_every_item_and_refuses_the_other_forges(settings, people, monkeypatch):
    con, boss, *_ = people
    pid = pet.hatch(con, boss.id, None, "Gota", now=T0)
    item = owned(con, boss)
    patch_state(con, pid, coins=10 ** 9)
    with con:
        petgear.give(con, boss.id, "po", 10 ** 6)
        petgear.give(con, boss.id, "cristal", 50)
    legend = dict(petgear.own(con, boss.id, item)) | {"kind": "elmo"}
    assert petgear.refine_info(petgear.own(con, boss.id, item)) == petgear.refine_info(legend)
    before = petarms.strength(petgear.own(con, boss.id, item))
    monkeypatch.setattr(petgear, "ROLL", lambda: 0.0)
    pet.act(con, boss.id, "forjar", str(item), now=T0 + 1)
    after = petgear.own(con, boss.id, item)
    assert after["refine"] == 1 and petarms.strength(after) > before
    for action, why in (("desmontar", "desmonta"), ("cubo", "raridade"), ("elevar", "nível"), ("efeito", "efeito"), ("trocar_pedra", "pedra")):
        with pytest.raises(ValueError, match=why):
            pet.act(con, boss.id, action, str(item), now=T0 + 2)
    with pytest.raises(ValueError, match="arma não se desmonta"):  # no lote, também não
        pet.act(con, boss.id, "desmontar", f"{item},{owned(con, boss)}", now=T0 + 3)


def test_other_arms_erase_a_bad_sky_and_raise_the_quality_of_the_item(settings, people):
    con, boss, *_ = people
    pet.hatch(con, boss.id, None, "Gota", now=T0)
    item = owned(con, boss, bad=["chuva", "neve"], q=50)
    rain, snow, sun = owned(con, boss, "pisao", good="chuva"), owned(con, boss, "gelo", good="neve"), owned(con, boss, good="sol")
    view = next(i for i in pet.chest(con, boss.id, now=T0)["items"] if i["id"] == item)["improve"]
    assert {c["flaw"]: [d["id"] for d in c["donors"]] for c in view["clean"]} == {"chuva": [rain], "neve": [snow]}  # de qualquer modelo
    assert view["polish"]["to"] == 75 and view["polish"]["arms"] == petarms.RUNGS[75]
    with pytest.raises(ValueError, match="tempo ruim"):
        pet.act(con, boss.id, "limpar_arma", f"{item}:{sun}", now=T0 + 1)
    pet.act(con, boss.id, "vestir", str(rain), now=T0 + 1)
    with pytest.raises(ValueError, match="vestida"):
        pet.act(con, boss.id, "limpar_arma", f"{item}:{rain}", now=T0 + 2)
    pet.act(con, boss.id, "tirar", str(rain), now=T0 + 3)
    for donor in (rain, snow):
        out = pet.act(con, boss.id, "limpar_arma", f"{item}:{donor}", now=T0 + 4)
    assert petarms.of(petgear.own(con, boss.id, item))["bad"] == [] and "perfeita" not in out["text"]
    left = [i["id"] for i in petgear.items(con, boss.id)]
    assert rain not in left and snow not in left and sun in left  # só as gastas somem
    with pytest.raises(ValueError, match="são 3"):
        pet.act(con, boss.id, "polir_arma", f"{item}:{sun}", now=T0 + 5)
    for to in (75, 100):
        spent = [owned(con, boss) for _ in range(petarms.RUNGS[to])]
        out = pet.act(con, boss.id, "polir_arma", f"{item}:{','.join(map(str, spent))}", now=T0 + 6)
        assert petarms.of(petgear.own(con, boss.id, item))["q"] == to
    assert "perfeita" in out["text"] and petarms.perfect(petgear.own(con, boss.id, item))
    with pytest.raises(ValueError, match="100"):
        pet.act(con, boss.id, "polir_arma", f"{item}:{sun}", now=T0 + 7)
    with pytest.raises(ValueError, match="uma vez só"):  # ela mesma não entra
        pet.act(con, boss.id, "limpar_arma", f"{item}:{item}", now=T0 + 8)


def test_the_arm_sheet_always_grows_with_refine_quality_and_the_good_sky():
    for key in petarms.ARMS:
        base = petarms.strength(arm(key))
        assert petarms.strength(arm(key) | {"refine": 15}) > base and petarms.strength(arm(key, q=100)) > base > petarms.strength(arm(key, q=0))
        full = arm(key, q=100) | {"refine": 50}
        assert petarms.strength(full) > petarms.strength(arm(key, q=100) | {"refine": 49})  # sem teto: o último + ainda vale
        assert petarms.strength(full, 1.6) == pytest.approx(1.6 * petarms.strength(full))
        assert petarms.ARMS[key]["unit"] != "parte" or petarms.strength(full, petarms.CEIL) < .9
    rolled = petarms.of(arm(good="chuva", bad=["noite", "neve"]))
    assert petarms.sky_k(rolled, {"chuva", "dia"}) > 1 > petarms.sky_k(rolled, {"sol", "noite"}) > petarms.sky_k(rolled, {"neve", "noite"}) >= petarms.FLOOR
    assert petarms.sky_k(rolled, {"nublado", "dia"}) == 1.0  # o nublado não mexe em ninguém


def pair(key=None, element="brasa", foe="folha", build="golpe", monkey=None):
    out = []
    for i, (el, item) in enumerate(((element, arm(key) | {"id": 9, "pet_id": 1, "source": "t", "refine": 15} if key else None), (foe, None))):
        row, st, items = AB.make(100 + i, element=el, level=120)
        out.append(petarena.fighter(row, st, items + ([item] if item else []), AB.NOW))
    return out


def test_every_arm_comes_out_in_the_arena_and_the_fight_without_one_has_none():
    assert all("arms" not in petarena.brawl(pair(), [0, 1], AB.NOW, s)[1] for s in range(3))
    for key in petarms.ARMS:
        used = []
        for salt in range(12):
            _, replay = petarena.brawl(pair(key), [0, 1], AB.NOW, salt)
            used += [a for a in replay.get("arms", []) if a[1] == 0 and a[2] == key]
            json.dumps(replay)  # a reprise vai para o banco
        assert used, key


def test_the_arm_damage_in_the_arena_follows_the_element_of_the_arm_not_of_the_pet():
    """O dono, 30/12/2026: "vamos fazer as armas que dão dano o dano ser do tipo da arma e não do personagem". O Garfo do Abismo é de
    sombra (o Devorador-rei): na roda, ele vence a folha e empata com a rocha, mesmo na mão de um bichinho da maré (que empata com a
    folha e perde para a rocha). O tamanho continua saindo do poder dele."""
    assert {k: petarms.element(k) for k in petarms.DAMAGE} == {"trovao": "raio", "veneno": "brasa", "mordida": "sombra"}
    strong, even = pair("mordida", "mare", "folha")[0], pair("mordida", "mare", "rocha")[0]
    assert strong["element"] == "mare" and strong["arm"]["element"] == "sombra"
    assert strong["arm"]["hit"] == pytest.approx(even["arm"]["hit"]) and strong["arm"]["hit"] == pytest.approx(max(petreunion.dps(strong), strong["splash"] * petpower.POWER_K) * strong["arm"]["v"] * petarms.HIT_ARENA, rel=1e-3)
    seen = {}
    for foe in ("folha", "rocha"):
        for salt in range(20):
            fs = pair("mordida", "mare", foe)
            fs[0]["splash"] = fs[0]["dmg"] = 1e-6  # só a arma fere
            fs[1].update(guard=0.0, armor=0.0, passive=True)
            _, replay = petarena.brawl(fs, [0, 1], AB.NOW, salt)
            hits = [s[3] for s in replay["shots"] if s[1] == 0 and len(s) > 5 and s[5] == "mordida"]
            if hits:
                seen[foe] = hits[0]
                break
    assert seen["folha"] / seen["rocha"] == pytest.approx(petarena.EDGE[1] / petarena.EDGE[0], rel=.05)


@pytest.mark.parametrize("key", ["sopro", "trovao", "vulto"])
def test_the_arm_comes_out_when_the_cooldown_ends_even_without_attacking(key):
    """O dono, 30/12/2026: "zerou cooldown solta". No treino de defesa ele não bate (`passive`), e no de ataque o treinador não
    bate nele: a arma sai assim mesmo, na primeira vez aos `FIRST` segundos e de novo a cada recarga."""
    row, st, items = AB.make(5, element="mare", level=120)
    items = items + [arm(key) | {"id": 9, "pet_id": 1, "source": "t", "refine": 15}]
    for mode in ("ataque", "defesa"):
        out = petarena.spar(row, st, items, AB.NOW, mode, 3)
        me = petarena.fighter(row, st, items, AB.NOW)
        casts = sorted(a[0] for a in out["replay"].get("arms", []) if a[1] == 0 and a[6] > 0)
        assert casts and casts[0] <= 10, (key, mode, casts)  # a primeira, logo que o treinador entra no alcance
        assert all(b - a <= me["arm"]["cd"] + petarms.SLIP_LATE + .5 for a, b in zip(casts, casts[1:])), (key, mode, casts)


@pytest.mark.parametrize("key", list(petarms.ARMS))
def test_every_arm_works_in_the_defense_and_against_the_bosses(key):
    row, st, items = AB.make(5, element="mare", level=120)
    item = arm(key) | {"id": 9, "pet_id": 1, "source": "t", "refine": 15}
    f = petdefense.fighter(row, st, items + [item], AB.NOW, True, "vulcao")
    plain = petdefense.fighter(row, st, items, AB.NOW, True, "vulcao")
    assert "arm" not in plain and petdefense.signature([f]) != petdefense.signature([plain])
    uses = 0
    for level in range(20, 400, 40):
        out = petdefense.simulate("vulcao", level, [f], record=True)
        uses += sum(out["arm_uses"])
        json.dumps(out["arms"])
    assert uses or key == "vento" or key == "lingua"  # o Catavento não tem hora na defesa, e o Puxão pede um amigo
    assert "arms" not in petdefense.simulate("vulcao", 50, [plain], record=True)
    fired = 0
    for place in ("praia", "vulcao", "pantano", "bosque"):
        team = [petreunion.brawler(row, st, items + ([item] if i == 0 else []), AB.NOW, place) | {"awake": True, "pet": i + 1} for i in range(3)]
        event = petreunion.solo_event(place, {"keys": []}, 1, False)
        spec = petdefense.BOSSES[place]
        bros = [{"k": 0, "place": place, "key": spec["key"], "label": spec["label"], "element": spec.get("element"), "role": petreunion.ROLE_OF[place],
                 "hp": petreunion.HP, "hp_max": petreunion.HP, "alive": True}]
        res = petreunion.fight(team, [0] * 3, [False] * 3, bros, "teste", event=event, record=True)
        fired += len(res["replay"].get("arms", []))
        json.dumps(res["replay"])
    assert fired


def test_the_arm_comes_out_even_for_whoever_fires_a_power_on_every_hit():
    """O arcano com a garra no fim solta um poder por golpe e nunca tem sobra: a arma não olha a garra (nem a que uma ficha antiga
    ainda diga), só a recarga."""
    row, st, items = AB.make(5, element="mare", level=120)
    items = items + [arm("trovao") | {"id": 9, "pet_id": 1, "source": "t"}]
    spec, place = petdefense.BOSSES["pico"], "pico"
    bro = {"k": 0, "place": place, "key": spec["key"], "label": spec["label"], "element": spec.get("element"), "role": petreunion.ROLE_OF[place],
           "hp": petreunion.HP, "hp_max": petreunion.HP, "alive": True}
    p = petreunion.brawler(row, st, items, AB.NOW, place) | {"awake": True, "every": 1, "gain": 1.0, "skill": None}
    p["arm"] = p["arm"] | {"garra": .5, "slip": 0.0}
    res = petreunion.fight([p], [0], [False], [bro], "teste", event=petreunion.solo_event(place, {"keys": []}, 1, False), record=True)
    assert [a for a in res["replay"].get("arms", []) if a[2] == "trovao"]
    f = petdefense.fighter(row, st, items, AB.NOW, True, "forte") | {"every": 1, "gain": 1.0, "skill": None}
    f["arm"] = f["arm"] | {"garra": .5, "slip": 0.0}
    assert sum(petdefense.simulate("forte", 40, [f])["arm_uses"])


def test_the_lair_pays_the_arm_at_most_once_a_week_per_boss(settings, people, monkeypatch):
    con, boss, *_ = people
    pid = pet.hatch(con, boss.id, None, "Gota", now=T0)
    monkeypatch.setattr(petarms, "COVIL_CHANCE", 1.0)
    arms = lambda: [i for i in petgear.items(con, boss.id) if i["kind"] == petgear.ARM]  # noqa: E731
    for tier, at in ((1, T0), (2, T0 + 60), (2, T0 + 120)):
        with con:
            petlair.settle(con, row_of(con, pid), state_of(con, pid), "praca", tier, 1.0, at)
    assert [i["effect"] for i in arms()] == [petarms.OF_BOSS[petdefense.BOSSES["praca"]["key"]]]
    with con:
        petlair.settle(con, row_of(con, pid), state_of(con, pid), "vulcao", 1, 1.0, T0 + 180)  # outro chefão, outra chance
        petlair.settle(con, row_of(con, pid), state_of(con, pid), "praca", 2, 1.0, T0 + 8 * 86400)  # a semana seguinte
    assert sorted(i["effect"] for i in arms()) == ["gosmas", "gosmas", "sopro"]
    view = {b["place"]: b["arm"] for b in petlair.view(con, boss.id, "praca", T0 + 8 * 86400 + 60)["bosses"]}
    assert not view["praca"]["open"] and view["vulcao"]["open"]


def test_the_golem_lair_alternates_the_announced_arm_each_monday_even_after_week_53(people, monkeypatch):
    con, user, *_ = people
    monday = datetime(2026, 12, 28).timestamp()
    pid = pet.hatch(con, user.id, None, "Gota", now=monday)
    monkeypatch.setattr(petarms, "COVIL_CHANCE", 1.0)
    assert petarms.roll("golem", 7) == petarms.roll_model("pisao", 7)  # a Marreta é a arma original
    assert petarms.weekly("golem", monday - 1) == "pisao"
    for week, key in enumerate(("sinete", "pisao", "sinete")):
        now = monday + week * 7 * 86400
        view = petlair.view(con, user.id, "pedreira", now)
        preview = next(b["arm"] for b in view["bosses"] if b["here"])
        assert preview["open"] and preview["key"] == key and preview["skill"] == petarms.ARMS[key]["skill"]
        with con:
            for dt in (0, 60):
                petlair.settle(con, row_of(con, pid), state_of(con, pid), "pedreira", 1, 1.0, now + dt)
        items = [i for i in petgear.items(con, user.id) if i["kind"] == petgear.ARM]
        assert len(items) == week + 1 and max(items, key=lambda i: i["id"])["effect"] == key


def test_the_rupture_draws_the_arm_of_the_last_front_to_fall(tmp_path):
    con = db.connect(tmp_path / "db.sqlite")
    start = 1_800_000_000.0
    with con:
        fronts = petrupture._draw(con, start, start + petrupture.STAY, 52)
        for last in fronts[:2]:
            assert petrupture._labels(last)["arm"]["key"] == petarms.OF_BOSS[petdefense.BOSSES[last["place"]]["key"]]
        from cardline import auth
        user = auth.upsert_user(con, "ana@teste.dev", "Ana")
        event = petrupture._create(con, start, fronts, 52)
        state = petrupture.load(event) | {"boss": {"place": fronts[1]["place"]}}
        state["players"] = {str(user.id): {"valid": petrupture.PRESENCE, "wins": 3}}
        petrupture.complete(con, event, state, start + 60, True)
    gear = petrupture.load(con.execute("SELECT * FROM pet_ruptures").fetchone())["gear"]
    assert gear["kind"] == petgear.ARM and petarms.ARMS[gear["effect"]]["boss"] == petdefense.BOSSES[fronts[1]["place"]]["key"]


@pytest.mark.parametrize(("legacy", "key"), [(False, "sinete"), (True, "pisao")])
def test_the_rupture_keeps_the_announced_golem_arm_when_it_ends_on_monday(tmp_path, legacy, key):
    con = db.connect(tmp_path / "db.sqlite")
    start = datetime(2027, 1, 3, 23, 59).timestamp()
    with con:
        fronts = petrupture._draw(con, start, start + petrupture.STAY, 1)
        if legacy:  # uma edição já anunciada antes de o Golem ter duas armas
            for f in fronts:
                del f["arm"]
        event = petrupture._create(con, start, fronts, 1)
        preview = petrupture._view(con, event, None, set(), start - 3600)
        assert next(f["arm"]["key"] for f in preview["fronts"] if f["place"] == "pedreira") == key
        user = auth.upsert_user(con, "ana@teste.dev", "Ana")
        state = petrupture.load(event) | {"boss": {"place": "pedreira"}}
        state["players"] = {str(user.id): {"valid": petrupture.PRESENCE, "wins": 3}}
        petrupture.complete(con, event, state, start + 120, True)
    assert petrupture.settle_ready(con, start + 121) == 1
    assert petrupture.settle_ready(con, start + 122) == 0
    assert [i["effect"] for i in petgear.items(con, user.id) if i["kind"] == petgear.ARM] == [key]


def test_migration_adds_the_arm_column_to_an_old_chest(tmp_path):
    path = tmp_path / "old.sqlite"
    con = db.connect(path)
    con.executescript("ALTER TABLE pet_gear RENAME COLUMN arm TO outra; PRAGMA user_version = 98;")
    con.close()
    con = db.connect(path)
    assert "arm" in {r["name"] for r in con.execute("PRAGMA table_info(pet_gear)")}
    assert con.execute("PRAGMA user_version").fetchone()[0] == db.SCHEMA_VERSION


def boss_fight(key, place, pets=1, salt="teste", **over):
    """Uma luta no chefão de evento de `place`, todos com a arma `key` (sem se atrapalhar), a perfeita."""
    team = []
    for i in range(pets):
        row, st, items = AB.make(5 + i, element="mare", level=120)
        item = [arm(key) | {"id": 9, "pet_id": 1, "source": "t", "refine": 50}] if key else []
        p = petreunion.brawler(row, st, items + item, AB.NOW, place) | {"awake": True, "pet": i + 1}
        if key:
            p["arm"] = p["arm"] | {"slip": 0.0} | over
        team.append(p)
    spec = petdefense.BOSSES[place]
    bro = {"k": 0, "place": place, "key": spec["key"], "label": spec["label"], "element": spec.get("element"), "role": petreunion.ROLE_OF[place],
           "hp": petreunion.HP, "hp_max": petreunion.HP, "alive": True}
    return petreunion.fight(team, [0] * pets, [False] * pets, [bro], salt, event=petreunion.solo_event(place, {"keys": []}, 1, False), record=True)


def test_nothing_finds_the_pet_in_the_dark_and_every_blow_from_there_is_critical():
    """O dono, 24/12/2026: a Adaga tira ele da mira do chefão, e ele continua batendo."""
    crits = blows = hidden = 0
    for place in ("pico", "vulcao", "praia", "cidadela", "gruta"):
        rec = boss_fight("vulto", place)["replay"]
        spans = [(a[0], a[0] + a[6]) for a in rec.get("arms", [])]
        dark = lambda t: any(a + .15 < t < b - .15 for a, b in spans)  # noqa: E731
        hidden += len(spans)
        assert not [h for h in rec["hits"] if dark(h[0]) and h[2] != "veneno" and h[3]]  # o veneno já no corpo continua
        shots = [s[3] for s in rec["shots"] if dark(s[0]) and s[3] in (0, 1)]
        blows, crits = blows + len(shots), crits + shots.count(1)
    assert hidden and blows and crits == blows


def test_every_arm_that_comes_out_against_a_boss_does_something():
    """A revisão de 24/12/2026: a arma que saía e não mudava nada gastava a garra à toa."""
    for key in petarms.ARMS:
        uses = effect = 0
        for place in ("praia", "vulcao", "pico", "gruta", "abismo", "cidadela"):
            log = boss_fight(key, place, pets=2)["log"]
            uses += log["arma:" + key]
            effect += log["arma efeito:" + key]
        assert uses and effect > 0, key


def test_the_wind_turns_the_powers_that_hurt_and_comes_out_where_the_lore_does_not():
    """Desde 30/12/2026 ela sai assim que a recarga zera (o dono: "zerou cooldown solta"), também onde o golpe da lore não fere."""
    for place in ("pantano", "praca", "gruta"):  # a língua, a ninhada e o escuro da Sombra não ferem
        log = boss_fight("vento", place)["log"]
        assert log["arma:vento"]
    for place in ("cidadela", "abismo", "dunas"):  # a arrancada, a boca e o veneno
        assert sum(boss_fight("vento", place, salt=str(s))["log"]["arma efeito:vento"] for s in range(4)) > 0, place


def test_the_bite_cuts_half_of_the_heal_and_the_poison_of_each_pet_runs_apart():
    log = boss_fight("mordida", "praia")["log"]
    assert log["arma efeito:cura cortada"] > 0 and log["cura:cura"] > 0
    one, two = (boss_fight("veneno", "vulcao", pets=n)["log"]["arma efeito:veneno"] for n in (1, 2))
    assert two > 1.3 * one


def test_the_quick_swap_offers_the_most_upgraded_arm_of_each_skill_and_works_with_the_token_action(settings, people):
    """A troca rápida da barra (24/12/2026): uma arma por habilidade, a mais melhorada, sem tirar a de um morador."""
    con, boss, *_ = people
    pid = pet.hatch(con, boss.id, None, "Gota", now=T0)
    low, high, bite, taken = owned(con, boss), owned(con, boss), owned(con, boss, "mordida"), owned(con, boss)
    with con:
        con.execute("UPDATE pet_gear SET refine = 7 WHERE id = ?", (high,))
        other = con.execute("INSERT INTO pets(user_id, game, name, seed, element, born_at, state, updated_at, stash) SELECT user_id, game, 'Morador', 5, element,"
                            " born_at, state, updated_at, 'x' FROM pets WHERE id = ?", (pid,)).lastrowid
        con.execute("UPDATE pet_gear SET refine = 9, pet_id = ? WHERE id = ?", (other, taken))
    pet.act(con, boss.id, "vestir", str(low), now=T0 + 1)
    ids = lambda: {g["arm"]["key"]: g["id"] for g in pet.view(con, boss.id, boss, now=T0 + 2)["pet"]["arm_swap"]}  # noqa: E731
    assert ids() == {"trovao": high, "mordida": bite}
    pet.act(con, boss.id, "vestir", str(ids()["trovao"]), now=T0 + 3)
    assert [i["id"] for i in petgear.arms(petgear.worn(con, pid))] == [high] and ids()["trovao"] == high
    row = lambda i: con.execute("SELECT * FROM pet_gear WHERE id = ?", (i,)).fetchone()  # noqa: E731
    with con:  # empate: fica a que ele já veste
        con.execute("UPDATE pet_gear SET refine = 7 WHERE id = ?", (low,))
    assert petarms.swaps([row(low), row(high)], pid)[0]["id"] == high


@pytest.mark.parametrize("key", petarms.DAMAGE)
def test_coach_counts_weapon_damage_and_casts_separately(key):
    row, state, items = AB.make(5, element="brasa", level=120)
    items.append(arm(key) | {"id": 9, "pet_id": 1, "source": "t"})
    result = petarena.spar(row, state, items, AB.NOW, "ataque", 1)
    end, replay = result["total"], result["replay"]
    assert result["arm"]["key"] == key
    assert result["meter"][0]["arma"] == result["meter"][0]["arma_usos"] == 0
    assert end["arma_usos"] == sum(a[6] > 0 for a in replay["arms"]) > 0
    assert end["arma"] > 0
    if key == "veneno":
        assert end["arma"] == end["arma_efeito"] <= end["efeito"]
    else:
        assert end["arma"] == round(sum(s[3] for s in replay["shots"] if s[5:] == [key]))
        assert end["arma_efeito"] == 0
    assert end["habilidade"] == round(sum(s[3] for s in replay["shots"] if len(s) > 5 and s[5] != key))


def test_coach_does_not_credit_the_bolt_to_the_talent_or_count_its_landing_twice():
    replay = {"time": 5, "powers": [[1, 0]], "fx": [],
              "arms": [[2, 0, "trovao", [], 1, 1, 1], [3, 0, "trovao", [1], 1, 1, 0]],
              "shots": [[1, 0, 1, 10, 2], [2, 0, 1, 7, 1, "furia"], [3, 0, 1, 14, 2, "trovao"]]}
    before = petarena.tally(replay, "ataque", 2)
    assert (before["arma_usos"], before["arma"]) == (1, 0)
    end = petarena.tally(replay, "ataque", 5)
    assert (end["arma_usos"], end["arma"], end["habilidade"], end["por_poder"], end["dano"]) == (1, 14, 7, 10, 31)


@pytest.mark.contas
@pytest.mark.parametrize("key", ["trovao", "sinete"])
def test_coach_reports_equipped_weapon_by_token(settings, people, key):
    con, user, *_ = people
    now = time.time()
    pet.hatch(con, user.id, None, "Gota", now=now)
    item = owned(con, user, key)
    token, _ = auth.new_token(con, user.id, "treinador", "bichinho", 30)
    with TestClient(create_app(settings), headers={"Authorization": f"Bearer {token}"}) as client:
        assert client.post("/api/pet/act", json={"action": "vestir", "arg": str(item)}).status_code == 200
        result = client.post("/api/pet/spar", json={"mode": "ataque"}).json()["result"]
        assert result["arm"] == {"key": key, "label": petarms.ARMS[key]["label"]}
        assert result["total"]["arma"] == result["meter"][-1]["arma"]
