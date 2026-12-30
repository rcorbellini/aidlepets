"""O desenho dos únicos no sprite de reserva: o traço de cada um no corpo e os rastros das botas (as Sandálias da Maré
Cheia, as do Vento Verde e as Grevas do Trovão). E o que as Pinças, o Dente e o Sinete deixam em quem levou, na página. A pintura de cada
um é conferida em `test_scene_bundle.py`."""

import shutil
import subprocess
from pathlib import Path

import pytest

from cardline import pet, petart, petunique

BODIES = ("bolota", "bipede", "quadrupede", "ave", "serpente", "fantasma", "inseto", "golem", "anfibio")


def _frame(body: str, kind: str, shape: int, index: int = 0) -> list[str]:
    return petart.frame(11, "folha", "adulto", None, "walk", index, body=body, gear=[(kind, shape, "lendario")])


def test_each_unique_has_its_own_look_on_every_body():
    shapes = [petart.unique_shape(k) for k in petunique.UNIQUES]
    assert len(set(shapes)) == len(petunique.UNIQUES) and all(s >= petart.UNIQUE_SHAPE for s in shapes)
    assert [petart.unique_shape(k) for k in petunique.NEW] == list(range(8, 16))  # o número dos de 02/12/2026 não mudou
    assert petart.unique_shape("punhos_magma") == 16 and petart.unique_shape("bracadeiras_golem") == 27  # nem o dos de 17/11/2026
    assert [petart.unique_shape(k) for k in petunique.TRADES] == list(range(28, 38))  # os de 29/12/2026 vêm depois
    heavy = ("elmo_fortaleza", "amuleto_retorno", "lenco_espreita", "botas_arranque")
    assert [petart.unique_shape(k) for k in heavy] == list(range(38, 42))
    for key, u in petunique.UNIQUES.items():
        looks = set()
        for body in BODIES:
            mine = _frame(body, u["kind"], petart.unique_shape(key))
            assert mine != _frame(body, u["kind"], u["shape"]), (key, body)  # não é o lendário genérico do tipo
            assert mine == _frame(body, u["kind"], petart.unique_shape(key))  # o mesmo bichinho sai sempre igual
            assert not any(ch != "." for row in (mine[0], mine[1]) for ch in row)  # a beira de cima fica livre
            looks.add(tuple(mine))
        assert len(looks) == len(BODIES)


def test_two_uniques_of_the_same_kind_never_look_the_same():
    for kind in petart.GEAR_KINDS:
        keys = petunique.of_kind(kind)
        for body in BODIES:
            frames = {tuple(_frame(body, kind, petart.unique_shape(k))) for k in keys}
            assert len(frames) == len(keys), (kind, body)


def test_the_unique_look_rides_on_the_item_and_only_on_the_legendary():
    item = {"kind": "botas", "shape": 1, "rarity": "lendario", "effect": "sandalias_mare", "element": "mare", "seed": 3, "level": 1}
    assert pet._look(item) == petart.unique_shape("sandalias_mare")
    assert pet._look(dict(item, effect="sandalias_vento")) == petart.unique_shape("sandalias_vento")  # o de antes também
    assert pet._look(dict(item, rarity="epico", effect="furia")) == 1


def test_the_boots_leave_their_trail_unless_one_was_bought():
    item = {"kind": "botas", "shape": 1, "rarity": "lendario", "effect": "sandalias_mare", "element": "mare", "seed": 3, "level": 1}
    assert pet._look_args({}, [item])["trail"] == "mare_cheia"
    assert pet._look_args({"look": {"rastro": "estrelas"}}, [item])["trail"] == "estrelas"
    assert pet._look_args({}, [dict(item, effect="sandalias_vento")])["trail"] == "vento_verde"
    assert pet._look_args({}, [dict(item, effect="grevas_trovao")])["trail"] == "trovao"
    assert not pet._look_args({}, [dict(item, effect="botas_carapaca")]).get("trail")
    assert not pet._look_args({}, [dict(item, effect="grevas_trovao", rarity="epico")]).get("trail")


def test_a_lentidao_de_cada_contexto_fala_so_do_lugar_dela():
    """O dono (02/12/2026): na defesa, o texto não fala da arena. A lentidão em volta tira só o movimento na defesa e contra
    os chefões, e o movimento e o ataque na arena; sem contexto, diz os dois lugares."""
    from cardline import petgear, petunique
    d = petunique.describe("monoculo_fundo", petgear.mod_text)
    ctx = {c["key"]: c["text"] for c in d["contexts"]}
    assert ctx["pve"].endswith("de lentidão em volta (no movimento)") and "arena" not in ctx["pve"]
    assert "(no movimento e no ataque)" in ctx["pvp"]
    assert "na arena, no movimento e no ataque" in petgear.mod_text({"slow": 1.3})


@pytest.mark.skipif(not shutil.which("node"), reason="sem o node")
def test_the_wounds_that_stack_are_counted_on_who_took_them():
    """Cada golpe das Pinças abre uma ferida, e a reprise manda as marcas juntas: uma gota por ferida, até seis. A da Sangria é a
    mesma ferida renovada, e a marca que a página não conhece é ignorada."""
    js = (Path(__file__).parents[1] / "cardline/web/petmagic.js").read_text(encoding="utf-8")
    code = js[js.index("  const BLOOD = ["):js.index("  // -- as armas em uso")]
    subprocess.run(["node", "-e", """
const assert = require('node:assert/strict');
const GLOW = {}, GOLD = [], toneOf = () => [], calmMotion = () => false, petHalo = () => {}, petFade = () => {};
let drawn = [];
const petPx = (c, ink, x, y, w, h) => drawn.push([ink, x, y, w, h]);
const bit = (c, kind, x, y, px, tones) => drawn.push(tones === GORE ? ['ferida', x, y] : [kind]), piece = (c, name) => drawn.push([name]);
""" + code + """
const see = (fx, top = 76, who) => { drawn = []; wear({}, fx, 1, 50, 100, top, 0, who); return drawn; };
const open = (n, kind) => Array.from({ length: n }, () => [0, 3, kind]), wounds = seen => seen.filter(d => d[0] === 'ferida');
assert.deepEqual([1, 2, 4, 6, 9].map(n => wounds(see(open(n, 'cut'))).length), [1, 2, 4, 6, 6]);
assert.equal(wounds(see([...open(2, 'cut'), [2, 5, 'cut'], [0, .5, 'cut']])).length, 2);  // só a que está aberta agora
assert.equal(see(open(5, 'bleed')).length, see(open(1, 'bleed')).length);
assert.equal(wounds(see([[0, 3, 'cut', 0], [0, 3, 'cut', 2]], 76, 2)).length, 1);  // na Arena, a de cada um
assert.ok(see(open(3, 'scar')).filter(d => d[0] === 'sinal-corte').length === 1);
assert.deepEqual(see(open(1, 'marca_nova')), []);
const one = see(open(1, 'sinete'));
assert.ok(one.length);
assert.deepEqual([1, 2, 3, 4].map(n => see(open(n, 'sinete')).length / one.length), [1, 2, 3, 3]);
assert.equal(new Set(see(open(3, 'sinete')).map(p => p.join())).size, 3 * one.length);  // três selos em lugares distintos
assert.deepEqual(see([[0, 1, 'sinete', 10], [0, 2, 'sinete', 11], [.4, 2, 'sinete', 10]], 76, 10), one);  // só a cria certa e só o que ainda vale
assert.ok(wounds(see(open(3, 'cut'))).every(([, , y]) => y > 100));  // no pé
assert.ok(wounds(see(open(3, 'cut'), 30)).every(([, , y]) => y < 40));  // no chefão, embaixo da barra de vida
"""], check=True, timeout=10)
