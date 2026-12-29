"""A sonda e as áreas no chão: o que a página desenha é o tamanho da regra (`petfighter.areas`), nos três campos."""
import math

import pytest

from test_petarms import AB, pair  # antes dos outros: o `pet` é quem se importa primeiro
from test_pet import T0, patch_state, people, settings  # noqa: F401

from cardline import pet, petarena, petarms, petdefense, petfighter, petpower, petreunion, petskills

ON_SELF = ("vulto", "vento", "gosmas")  # a arma que age nele mesmo: sem alcance


def spot(track, t):
    """Onde ele estava no segundo t e o quanto isso é incerto: a trilha guarda um ponto de vez em quando, arredondado. No empurrão,
    ela guarda o antes e o depois no mesmo segundo, e vale o antes."""
    now = next((p for p in track if abs(p[0] - t) < .01), None)
    if now:
        return now[1:3], .2
    a = [p for p in track if p[0] < t][-1]
    b = next((p for p in track if p[0] > t), a)
    k = (t - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 0
    return (a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k), .2 + math.dist(a[1:3], b[1:3])


def inside(a, b, reach):
    """Se os dois estavam a essa distância, com a folga da trilha; e se a conta foi justa (a folga é pequena)."""
    (p, u), (q, v) = a, b
    return math.dist(p, q) <= reach + u + v, u + v < 3


@pytest.mark.parametrize("key", [k for k in petarms.ARMS if k not in ON_SELF])
def test_whoever_the_arm_catches_in_the_arena_is_inside_the_area_the_page_draws(key):
    tight = 0
    for salt in range(24):
        fs = pair(key)
        reach, ring = petfighter.areas(fs[0], "arena", petarena.sand_zoom(fs))["arma"]
        _, rp = petarena.brawl(fs, [0, 1], AB.NOW, salt)
        for t, who, name, hit, x, y, dur in rp.get("arms", []):
            if who or name != key:
                continue
            me, point = spot(rp["tracks"][0], t), ((x, y), .1)
            if key == "trovao" and dur:  # o Cetro marca o ponto; quem leva é quem está nele na queda (`dura` zero)
                ok, fine = inside(me, point, reach)
                assert ok, t
                tight += fine
            for j in hit:
                foe = spot(rp["tracks"][j], t)
                if dur:
                    ok, fine = inside(me, foe, reach)
                    assert ok, (key, t)
                    tight += fine
                if ring:
                    assert inside(point, foe, ring)[0], (key, t)
    assert tight, key


@pytest.mark.parametrize("reach", [None, 70.0])  # com 70, a areia encolhe
def test_the_power_in_the_arena_hits_inside_the_line_and_the_burst(reach):
    tight = 0
    for salt in range(8):
        fs = pair(element="mare")
        fs[0]["reach"] = reach or fs[0]["reach"]
        far, burst = petfighter.areas(fs[0], "arena", petarena.sand_zoom(fs))["poder"]
        assert reach is None or far == petarena.ZOOM
        _, rp = petarena.brawl(fs, [0, 1], AB.NOW, salt)
        for t, who, x, y, _el, hit, *_ in rp["powers"]:
            if who == 0:
                ok, fine = inside(spot(rp["tracks"][0], t), ((x, y), .1), far)
                assert ok, t
                tight += fine
                assert all(inside(((x, y), .1), spot(rp["tracks"][j], t), burst)[0] for j in hit)
    assert tight


def test_the_line_shrinks_with_the_sand_and_the_burst_does_not():
    """A areia cabe o maior alcance da luta (`petarena.sand_zoom`): com alguém que alcança longe, os passos de todos encolhem."""
    fs = pair("trovao")
    near = petfighter.areas(fs[0], "arena", petarena.sand_zoom(fs))
    fs[1]["reach"] = 90.0
    zoom = petarena.sand_zoom(fs)
    far = petfighter.areas(fs[0], "arena", zoom)
    assert zoom == 90.0 / petarena.ZOOM > 1
    for slot in ("poder", "arma"):
        assert far[slot][0] == pytest.approx(near[slot][0] * petarena.sand_zoom(pair("trovao")) / zoom, abs=.11) and far[slot][1] == near[slot][1]
    late = fs[1] | {"join": 30.0}  # quem chega depois não mexe na areia
    assert petarena.sand_zoom([fs[0], late]) == petarena.sand_zoom([fs[0]])
    assert [s["areas"] for s in pet._snaps(fs, ["adulto"] * 2, [0, 1])][0] == far  # é o que a reprise leva


def test_an_arm_that_acts_on_the_pet_itself_has_no_area_and_the_root_of_a_boss_holds_one():
    for key in petarms.ARMS:
        f = pair(key)[0]
        got = petfighter.areas(f, "arena")
        assert ("arma" in got) == (key not in ON_SELF), key
        if "arma" in got:
            boss = petfighter.areas(f, "chefoes")["arma"]
            assert bool(got["arma"][1]) == (key in ("trovao", "gelo", "raizes")), key
            assert bool(boss[1]) == (key in ("trovao", "gelo")), key
            assert got["arma"][0] >= round(f["arm"]["reach"], 1), key


def test_every_ability_says_how_far_it_goes_and_the_wide_ones_say_the_burst():
    row, st, items = AB.make(5, element="brasa", level=120)
    f = petdefense.fighter(row, st, items, AB.NOW, True, "vulcao") | {"radius": 1.3}
    for key, spec in petskills.SKILLS.items():
        me = f | {"skill": {k: v for k, v in spec.items() if k not in ("label", "build", "text", "ref")} | {"key": key}}
        got = {field: petfighter.areas(me, field)["habilidade"] for field in ("defesa", "arena", "chefoes")}
        wide = key in ("meteoro", "avatar", "leque", "investida")
        assert all(near > 0 and bool(burst) == wide for near, burst in got.values()), key
    meteor = f | {"skill": {"key": "meteoro", "radius": 1.6}}
    assert petfighter.areas(meteor)["habilidade"][1] == round(petpower.POWER_RADIUS * 1.3 * 1.6, 1)  # a Vastidão alarga a queda
    assert petfighter.areas(meteor, "chefoes")["poder"][1] == round(petreunion.SPLASH_R * 1.3, 1)
    shout = f | {"skill": {"key": "brado", "reach": 24.0}}
    assert petfighter.areas(shout, "arena", 2.0)["habilidade"][0] == 24.0 and petfighter.areas(shout, "arena", 2.0)["poder"][0] == round(f["reach"] / 2, 1)


def test_the_defense_view_carries_the_second_element_and_the_areas_of_each_one(settings, people):
    con, boss, *_ = people
    pid = pet.hatch(con, boss.id, None, "Gota", now=T0)
    patch_state(con, pid, element2="mare")
    pet.act(con, boss.id, "ir", "praia", now=T0 + 1)
    me = next(f for f in petdefense.view(con, boss, T0 + 60)["defense"]["team"] if f["mine"])
    assert me["element2"] == "mare" and me["areas"]["poder"][0] == round(me["reach"], 1) and me["areas"]["poder"][1] >= petpower.POWER_RADIUS
