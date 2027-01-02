"""O cachorrinho das compras (01/01/2027, o dono: "o objetivo é usar esse cachorrinho pra ele ir fazer as compras na feira sem
precisar ir até a feira [...] ele só libera quando você tirou o item lendário novo da casinha de cachorro no rancho [...] vai ter uma animação do
cachorrinho indo entregar o item pro pet e todos que estão na cena vê"): quem já tirou a Casinha de cachorro compra de qualquer
lugar, pelas mesmas regras, e a entrega aparece para quem divide o lugar."""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from cardline import auth, pet, petgear, petgoals, petranch
from cardline.server import create_app
from tests.test_pet import DAY, HOUR, T0, WELL, _defense_record, patch_state, people, row_of, settings, state_of  # noqa: F401
from tests.test_pet import _no_daily_goals  # noqa: F401

pytestmark = pytest.mark.contas
WEB = Path(pet.__file__).parent / "web"


def kennel(con, user_id):  # a casinha já saiu da máquina, e está guardada
    with con:
        con.execute("INSERT INTO pet_decor(user_id, key, copies, slot, at) VALUES (?, 'casinha', 1, NULL, '2027-01-01T00:00:00+00:00')", (user_id,))


def test_the_puppy_shops_from_anywhere_once_the_doghouse_is_drawn(settings, people, monkeypatch):
    con, boss, friend, third = people
    mine = pet.hatch(con, boss.id, None, "Bolota", now=T0)
    pet.hatch(con, third.id, None, "Trovão", now=T0)
    for uid in (boss.id, third.id):
        pet.act(con, uid, "ir", "praca", now=T0)
    patch_state(con, mine, **WELL, coins=50_000, capsules=1)
    with pytest.raises(ValueError, match="A loja fica na Feira.*Casinha de cachorro"):  # sem ela, como sempre foi
        pet.act(con, boss.id, "comprar", "biscoito", now=T0 + 1)
    assert not pet.market(con, boss.id, now=T0 + 1)["courier"]
    monkeypatch.setattr(petranch, "roll", lambda rng, have: "casinha")
    assert pet.act(con, boss.id, "rancho", "capsula", now=T0 + 2)["capsule"]["key"] == "casinha"
    far = pet.market(con, boss.id, now=T0 + 3)
    assert far["courier"] and not far["here"] and pet.view(con, boss.id, boss, now=T0 + 3)["pet"]["market"]["courier"]
    # guardada ela já vale: compra no lugar em que ele está, pelo preço da barraca, e a compra já está na sacola
    before, ver = state_of(con, mine), pet.scene_version("praca")
    out = pet.act(con, boss.id, "comprar", "biscoito", now=T0 + 4)
    after = state_of(con, mine)
    assert after["items"]["biscoito"] == before["items"].get("biscoito", 0) + 1 and after["coins"] == before["coins"] - pet.ITEMS["biscoito"]["price"]
    assert after["place"] == "praca" and out["fx"]["kind"] == "entrega" and out["fx"]["arg"] == "comida-biscoito"
    # quem está no lugar vê a mesma entrega, avisado pelo ao-vivo
    assert pet.scene_version("praca") > ver
    shown = lambda at: pet.view(con, third.id, third, now=at)["pet"]["scene"]["others"][0]["shown"]  # noqa: E731
    assert shown(T0 + 5)["fx"] == {"kind": "entrega", "arg": "comida-biscoito"} and shown(T0 + 5)["ago"] == 1
    # comprou mais enquanto ele ainda vem: chega na mesma viagem. Depois, ele faz outra
    pet.act(con, boss.id, "comprar", "biscoito", now=T0 + 4 + pet.ERRAND_COME - .5)
    assert shown(T0 + 8)["at"] == T0 + 4
    pet.act(con, boss.id, "comprar", "biscoito", now=T0 + 9)
    assert shown(T0 + 10)["at"] == T0 + 9
    # na feira ele mesmo pega: sem entrega
    pet.act(con, boss.id, "ir", "feira", now=T0 + 20)
    assert pet.act(con, boss.id, "comprar", "biscoito", now=T0 + 21)["fx"]["kind"] == "comprar"


def test_shopping_from_afar_keeps_every_rule_of_the_stall(settings, people):
    """O preço, o estoque do dia, a cota da semana, o nível da barraca e as moedas são os da Feira. Na expedição, nem ele compra."""
    con, boss, *_ = people
    mine = pet.hatch(con, boss.id, None, "Feirante", now=T0)
    patch_state(con, mine, **WELL, coins=100_000, xp=pet.xp_for(12))
    _defense_record(con, boss.id, 10_000)
    kennel(con, boss.id)
    offer = pet.market(con, boss.id, now=T0)["smith"][1]
    out = pet.act(con, boss.id, "ferreiro", "1", now=T0 + 1)
    assert out["fx"] == out["fx"] | {"kind": "entrega", "arg": "trouxa"} and state_of(con, mine)["coins"] == 100_000 - offer["price"]  # o equipamento vem embrulhado
    with pytest.raises(ValueError, match="já foi vendido"):
        pet.act(con, boss.id, "ferreiro", "1", now=T0 + 2)
    assert pet.act(con, boss.id, "berrante", now=T0 + 3)["fx"]["arg"] == "berrante"
    with pytest.raises(pet.Limit, match="um Berrante de laço por semana"):
        pet.act(con, boss.id, "berrante", now=T0 + 4)
    with pytest.raises(ValueError, match="nível"):  # o baú de 80 pede o ateliê 3
        pet.act(con, boss.id, "bau", "80", now=T0 + 5)
    petgear.give(con, boss.id, "loja:atelie", 3)
    assert pet.act(con, boss.id, "bau", "80", now=T0 + 6)["fx"]["arg"] == "bau-80"
    petgear.give(con, boss.id, "loja:quitanda", 3)
    assert pet.act(con, boss.id, "vender", "biscoito", now=T0 + 7)["fx"]["arg"] == "achado-moeda"  # vender também: ele leva e traz a moeda
    patch_state(con, mine, coins=100_000)
    look = next(x for x in pet.wardrobe(con, boss.id, now=T0)["looks"] if x["price"] and not x["owned"])
    assert pet.act(con, boss.id, "estilo", f"comprar:{look['key']}", now=T0 + 8)["fx"]["arg"] == "trouxa"
    patch_state(con, mine, energy=20.0, sleep_until=T0 + 5 * HOUR)  # dormindo também: quem trabalha é o cachorrinho
    assert pet.act(con, boss.id, "comprar", "biscoito", now=T0 + 10)["fx"]["kind"] == "entrega" and pet.asleep(state_of(con, mine), T0 + 11)
    patch_state(con, mine, sleep_until=0, coins=0)
    with pytest.raises(ValueError, match="Faltam moedas"):
        pet.act(con, boss.id, "comprar", "biscoito", now=T0 + 12)
    patch_state(con, mine, coins=1000, trip={"route": "mina", "start": T0, "end": T0 + DAY})
    with pytest.raises(ValueError, match="está na expedição"):
        pet.act(con, boss.id, "comprar", "biscoito", now=T0 + 13)


def test_the_buy_goals_wait_for_nothing_when_the_puppy_can_go(settings, people):
    con, boss, *_ = people
    mine = pet.hatch(con, boss.id, None, "Bolota", now=T0)
    patch_state(con, mine, **WELL, coins=5000)
    patch_state(con, mine, energy=20.0, sleep_until=T0 + 5 * HOUR)
    reach = lambda: petgoals._reach(con, row_of(con, mine), state_of(con, mine), "quitanda", T0 + 1, 10)  # noqa: E731
    assert reach()[0] == "depois"
    kennel(con, boss.id)
    when, how = reach()
    assert when == "agora" and "cachorrinho" in how and "`ir`" not in how


def test_the_doghouse_only_cheers_the_ranch():
    """Nada de dano nem de vida: posta no rancho, ela mexe na alegria dele e no trabalho dos moradores, e em mais nada."""
    item = petranch.ITEMS[petranch.COURIER]
    assert item["rarity"] == "lendario" and item["kind"] in petranch.KINDS
    plain, placed = petranch.effects([], None), petranch.effects([["casinha", 1]], None)
    assert {k for k in plain if plain[k] != placed[k]} == {"joy", "res"} and placed["joy"] < 1
    assert {k for k in plain["res"] if plain["res"][k] != placed["res"][k]} == {"work"} and placed["res"]["work"] > 1


def test_a_bot_with_the_pet_token_shops_from_afar_too(settings, people):
    con, boss, *_ = people
    mine = pet.hatch(con, boss.id, None, "Bolota", now=T0)
    patch_state(con, mine, **WELL, coins=5000)
    token, _ = auth.new_token(con, boss.id, "Teste", "bichinho", 30)
    headers = {"Authorization": f"Bearer {token}"}
    with TestClient(create_app(settings)) as client:
        client.cookies.clear()
        buy = lambda: client.post("/api/pet/act", json={"action": "comprar", "arg": "biscoito"}, headers=headers)  # noqa: E731
        assert client.get("/api/pet/feira", headers=headers).json()["courier"] is False
        refused = buy()
        assert refused.status_code == 400 and "Casinha de cachorro" in refused.json()["detail"]
        kennel(con, boss.id)
        assert client.get("/api/pet/feira", headers=headers).json()["courier"] is True
        got = buy()
        assert got.status_code == 200 and got.json()["result"]["fx"]["kind"] == "entrega"


SCENE = """
const calls = []; let calm = false;
Object.assign(globalThis, { PET_S: 24, calmMotion: () => calm, petNight: () => false, esc: s => s, petTrailDraw() {}, petDisc() {}, petFootShadow() {}, petBalloon() {}, PET_TRAIL_ART: { star: [0, 1] }, PET_TRAIL_PAL: {},
  PET: { tick: 0, layout: { W: 188, props: [] } }, petItems: { has: () => true, load() {}, sprite: key => ({ key, width: 12, height: 12 }) },
  petCvDraw: (c, art, x, y) => calls.push(['carga', art.key, x, y]),
  petRig: { girth: () => 12, frame: () => ({}), point: (s, a, x, y) => [x + 20, y + 14], draw: (c, s, pose, ms, x, y, flip) => calls.push(['cachorro', pose, x + 12, y + 24, flip]) } });
%s
const play = (a, fx) => Array.from({ length: petCourier.LEN }, (_, k) => {
  const mod = petCourier.fx(fx, k, a, 188); calls.length = 0;
  for (const o of mod.cast({}, a.x, a.y, a.y)) o.draw({});
  return { pose: mod.pose || null, flip: mod.flip ?? null, dog: calls.find(c => c[0] === 'cachorro'), cargo: calls.find(c => c[0] === 'carga') || null };
});
const out = {
  left: play({ id: 1, x: 50, y: 100 }, { kind: 'entrega', arg: 'comida-mel' }),
  corner: play({ id: 2, x: 2, y: 100 }, { kind: 'entrega', arg: 'trouxa' }),
  asleep: play({ id: 3, x: 90, y: 100, asleep: true }, { kind: 'entrega', arg: 'trouxa' }),
  fight: play({ id: 4, x: 90, y: 100, post: true }, { kind: 'entrega', arg: 'trouxa' }),
};
PET.layout.props = [{ decor: true, kind: 'casinha', x: 139, y: 132 }];
out.home = play({ id: 'me', me: true, x: 50, y: 100 }, { kind: 'entrega', arg: 'trouxa' });
calm = true; out.calm = play({ id: 5, x: 50, y: 100 }, { kind: 'entrega', arg: 'trouxa' });
console.log(JSON.stringify({ ...out, len: petCourier.LEN }));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="sem o node")
def test_the_puppy_runs_in_hands_it_over_and_leaves():
    said = subprocess.run(["node", "-"], input=SCENE % (WEB / "petcourier.js").read_text(), capture_output=True, text=True, check=True, timeout=30).stdout
    got = json.loads(said)
    app = (WEB / "app.js").read_text()
    length = int(re.search(r"PET_FX_LEN = \{[^}]*entrega: (\d+)", app)[1])
    assert length == got["len"] and length / 8 < pet.SHOWN_FOR  # quem chega no meio ainda pega o resto
    left = got["left"]
    assert left[0]["dog"][2] < 0 and left[0]["dog"][1] == "run" and left[0]["cargo"][1] == "comida-mel"  # vem da beira mais perto, com a compra na boca
    xs = [f["dog"][2] for f in left]
    assert xs[20] == max(xs) < 50 + 12 and xs[-1] < 10 and left[-1]["dog"][4] is True  # para do lado dele, vira e vai embora
    assert {f["pose"] for f in left} >= {"watch", "happy"} and left[20]["flip"] is True  # o bichinho olha para ele e comemora
    assert left[30]["cargo"][3] < 100 and left[45]["cargo"] is None  # a compra para em cima da cabeça e some na sacola
    assert got["corner"][0]["dog"][2] > 188  # encostado na parede, ele vem do outro lado
    for quiet in ("asleep", "fight"):  # quem dorme continua dormindo, e quem luta não larga a luta
        assert all(f["pose"] is None and f["flip"] is None for f in got[quiet])
    assert abs(got["home"][-1]["dog"][2] - 139) < 30 and got["home"][-1]["dog"][3] > 120  # no rancho, com a casinha posta, ele volta para a porta
    assert len({tuple(f["dog"]) for f in got["calm"]}) == 1 and got["calm"][0]["cargo"]  # com "reduzir movimento", parado do lado com a compra
