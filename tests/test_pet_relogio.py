"""O relógio (`relogio/`) lê o jogo pelo token: aqui a resposta de verdade do servidor passa pelo código do lado do celular,
e o que ele manda de volta é aceito pelas rotas. Um campo que muda de nome no servidor apaga a tela do pulso em silêncio: é
isto que estes testes seguram."""
import json
import re
import shutil
import subprocess
from datetime import UTC, datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from test_petrupture import quiet_time, setup_event
from test_petsessions import crowd

from cardline import (
    auth,
    db,
    pet,
    petagenda,
    petart,
    petdefense,
    pethora,
    petlair,
    petlive,
    petnatal,
    petnoite,
    petreunion,
    petrupture,
    petrupture_live,
    petsessions,
)
from cardline.config import Settings
from cardline.server import create_app

ROOT = Path(__file__).resolve().parents[1] / "relogio"
HOUR = 3600.0
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="sem o node")


def phone(screens: dict, asks: list[dict], now: float = 0) -> dict:
    """O que o lado do celular responde ao relógio (`answers`) e o que ele mandou para a rede (`sent`)."""
    out = subprocess.run(["node", str(ROOT / "test" / "ler.js")], input=json.dumps({"screens": screens, "asks": asks, "now": now}), check=False,
                         capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def agenda(con, user, now: float) -> list[dict]:
    """A tela de eventos do relógio naquele instante."""
    screens = {"/api/pet": pet.view(con, user.id, user, now), "/api/pet/eventos": petagenda.view(con, now, user)}
    got, = phone(screens, [{"method": "events"}], now)["answers"]
    assert got["ok"], got
    return got["rows"]


@pytest.fixture
def con(tmp_path):
    return db.connect(tmp_path / "db.sqlite")


@pytest.mark.contas
def test_the_watch_reads_the_token_screens_and_the_routes_take_what_it_sends(tmp_path, monkeypatch):
    # A tela precisa de um lugar fechado por nível. Na Hora dos Chefes, a visita abre todos os lugares.
    now = quiet_time()
    monkeypatch.setattr("cardline.server.time.time", lambda: now)
    settings = Settings(root=tmp_path, admin_email="dono@teste.dev")
    c = db.connect(settings.db_path)
    friend = auth.upsert_user(c, "amiga@teste.dev", "Amiga")
    with TestClient(create_app(settings)) as client:
        client.cookies.set(auth.COOKIE, auth.new_session(c, friend.id))
        head = {"Authorization": f"Bearer {client.post('/api/tokens', json={'name': 'Relógio'}).json()['token']}"}
        client.cookies.clear()
        pet.hatch(c, friend.id, None, "Musgo")

        def send(ask: dict):
            """O pedido do relógio pelas rotas de verdade, com o corpo que o celular montou."""
            method, path, body = phone({}, [{"method": "act", "params": ask}])["sent"][0]
            return client.request(method, path, json=body, headers=head)

        went = send({"a": "ir", "g": "bosque"})
        assert went.status_code == 200, went.text
        screens = {p: client.get(p, headers=head).json() for p in ("/api/pet", "/api/pet/eventos", "/api/pet/defense")}
        state, places, foods, events = phone(screens, [{"method": m} for m in ("state", "places", "foods", "events")])["answers"]
        assert state["ok"] and state["name"] == "Musgo" and state["place"] == "bosque" and state["label"] == "Bosque"
        assert len(state["needs"]) == 4 and all(0 <= n <= 100 for n in state["needs"]) and 15 <= state["next"] <= 110
        assert state["low"] == -1  # recém-nascido, não falta nada
        assert state["sprite"].get("rects") or state["sprite"].get("model")
        assert len(json.dumps(state)) < 16_000  # o Bluetooth é lento: a tela do jogo tem uns 160 KB
        assert places["rows"][0] == {"key": "bosque", "label": "Bosque", "here": True, "min": None, "event": places["rows"][0]["event"]}
        assert {r["key"] for r in places["rows"]} == set(pet.PLACES) and any(r["min"] for r in places["rows"])
        assert foods["rows"] and any(r["n"] is None for r in foods["rows"]) and events["ok"]

        # o servidor conhece cada ação: a recusa, quando vem, é da regra do jogo (400), nunca da rota ou do formato
        fed = send({"a": "comer", "g": foods["rows"][0]["key"]})
        assert fed.status_code == 200 and fed.json()["result"]["text"] and fed.json()["pet"]
        me = str(screens["/api/pet"]["pet"]["id"])
        for ask in ({"a": "reuniao", "g": "on"}, {"a": "reuniao", "g": ""}, {"a": "ruptura", "g": "pico,praia"}, {"a": "ruptura", "g": ""},
                    {"a": "escalar", "g": me}, {"a": "desescalar"}, {"a": "rota_hora", "g": "pico,praia"}, {"a": "sem_rota_hora"},
                    {"a": "estilo", "g": "resgatar:nada"}):
            r = send(ask)
            assert r.status_code in (200, 400) and "não existe essa ação" not in r.text.lower(), (ask, r.status_code, r.text[:200])


def test_the_watch_shows_him_where_the_defense_put_him(con):
    """O caminho da rodada, no lugar em que a página também o desenha: dentro da cena e do começo ao fim da rodada."""
    now = 1_800_000_000.0
    (user, _), = crowd(con, "bosque", ["Ana"], now - 2 * HOUR)
    screens = {"/api/pet": pet.view(con, user.id, user, now), "/api/pet/defense": petdefense.view(con, user, now)}
    state, = phone(screens, [{"method": "state"}], now)["answers"]
    assert state["guard"] and len(state["path"]) > 5 and 0 <= state["t"] <= petdefense.LEVEL_TIME * state["pace"]
    assert all(12 <= x <= 176 and 60 <= y <= 254 for _, x, y in state["path"])
    assert len({(x, y) for _, x, y in state["path"]}) > 3 and state["end"] >= state["path"][-1][0] - 1


def fight(con, user, now: float, defense: dict | None = None) -> dict:
    """O mapa do relógio naquele instante de luta."""
    screens = {"/api/pet": pet.view(con, user.id, user, now), "/api/pet/defense": defense or petdefense.view(con, user, now)}
    state, = phone(screens, [{"method": "state"}], now)["answers"]
    assert state["ok"], state
    return state


def test_the_watch_draws_the_event_boss_where_he_fights(con):
    item = next(i for i in petagenda.next_items(1_800_000_000.0, con=con) if i["kind"] == "evento" and i["place"] == "praia")
    start = datetime.fromisoformat(item["starts_at"]).timestamp()
    (user, _), = crowd(con, "praia", ["Ana"], start - 2 * HOUR)
    state = fight(con, user, start + 260)
    boss, = state["bosses"]
    assert boss["art"] == "kraken" and state["boss"]["label"] == "Kraken" and 1 <= state["boss"]["hp"] <= 100
    assert len(boss["path"]) > 20 and boss["hits"] and boss["down"] is None and len(state["path"]) > 20  # os dois no mesmo campo e na mesma rodada
    assert len({(x, y) for _, x, y in boss["path"]}) > 3 and all(12 <= x <= 176 and 60 <= y <= 254 for _, x, y in boss["path"])
    assert len(json.dumps(state)) < 20_000


def strikes(state: dict) -> dict:
    """As folhas que o relógio mostra em cada golpe e em cada tiro dessa luta."""
    out = subprocess.run(["node", str(ROOT / "test" / "golpes.js")], input=json.dumps(state), check=False, capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def test_the_watch_draws_every_blow_of_every_boss_and_his_own_shots(con):
    """Um golpe novo no servidor sem desenho no relógio passaria em branco: aqui, cada um dos 12 luta a rodada dele."""
    items = {i["place"]: i for i in reversed(petagenda.next_items(1_800_000_000.0, con=con)) if i["kind"] == "evento"}
    assert items.keys() == petdefense.BOSSES.keys()
    kinds = set()
    for n, (place, item) in enumerate(items.items()):
        start = datetime.fromisoformat(item["starts_at"]).timestamp()
        (user, _), = crowd(con, place, [f"Ana{n}"], start - 2 * HOUR)
        screen, key = petdefense.view(con, user, start + 260), petdefense.BOSSES[place]["key"]
        state, defense = fight(con, user, start + 260, screen), screen["defense"]
        me = next(i for i, f in enumerate(defense["team"]) if f.get("mine"))
        got = strikes(state)
        assert len(got["blows"]) == sum(any(who == me for who, _ in h[3]) for h in defense["replay"]["hits"]), key
        for _, _, kind, seen in got["blows"]:
            assert (f"{key}-{kind}" if kind != "cria" else "cria-mordida") in seen, (key, kind, seen)
            kinds.add((key, kind))
        assert got["shots"], key
        for _, _, kind, seen in got["shots"]:
            wanted = {0: ["tiro-neutro", "acerto-neutro"], 1: ["tiro-neutro", "acerto-neutro"], 2: ["poder-neutro"]}.get(kind, ["tiro-neutro"])
            assert kind == 5 or set(wanted) <= set(seen), (key, kind, seen)
    assert len({key for key, _ in kinds}) == 12 and {k for _, k in kinds} >= {"golpe", "onda", "cria", "raiz", "pisao", "raio"}


def test_every_strike_the_rules_allow_has_a_sheet_of_the_right_size():
    """Os golpes que o servidor pode dar (o papel de cada um e o da lore), os elementos e os combos, sem depender do sorteio da luta."""
    sheets = strikes({"bosses": [], "brood": [], "blows": [], "shots": [], "element": "neutro"})["sheets"]
    for place, boss in petdefense.BOSSES.items():
        lore = petreunion.LORE_SKILL.get(boss["key"], boss["skill"])
        usual = ["golpe", "arrancada"] if petreunion.ROLE_OF[place] == "golpe" else ["onda"]
        for kind in usual + [lore] * (lore not in ("divide", "some")):  # a ninhada e o escuro da Sombra não batem
            assert f"{boss['key']}-{kind}" in sheets, (boss["key"], kind)
    for element in pet.ELEMENTS:
        assert {f"tiro-{element}", f"acerto-{element}", f"poder-{element}"} <= sheets.keys()
    assert sum(k.startswith("combo-") for k in sheets) == 21
    files = {f.stem for f in (ROOT / "assets/gtr-mini/fx").glob("*.png")}
    assert files == sheets.keys()
    for name, (w, h, _, _, cols, frames) in sheets.items():
        assert Image.open(ROOT / f"assets/gtr-mini/fx/{name}.png").size == (w * cols, h * -(-frames // cols)), name


def test_the_watch_draws_the_three_brothers_of_the_reunion(con):
    start = petreunion.next_start(1_800_000_000.0)
    rv = petreunion.spec(start)
    (user, _), = crowd(con, rv["place"], ["Ana"], start - 2 * HOUR)
    state = fight(con, user, start + 260)
    bros = petdefense.view(con, user, start + 260)["defense"]["reunion"]["bros"]
    assert [b["art"] for b in state["bosses"]] == [b["key"] for b in bros] and len(bros) == 3
    assert state["boss"]["label"] == "Reunião" and 90 <= state["boss"]["hp"] <= 100


def test_the_watch_draws_the_queen_and_the_lair_boss(con):
    now = quiet_time()
    boss = "vulcao"
    admin = auth.upsert_user(con, "dono@teste.dev", "Dono").id
    (user, _), = crowd(con, boss, ["Ana"], now - 2 * HOUR)
    petsessions.create(con, admin, "rainha", boss, None, 60, 2.0, now)
    state = fight(con, user, now + 260)
    queen, = state["bosses"]
    assert queen["art"].startswith("rainha-") and state["boss"]["label"] == petdefense.QUEEN_LABEL and len(queen["path"]) > 20

    later = now + 3 * HOUR
    (other, pid), = crowd(con, "pico", ["Bia"], later - 60)
    with con:
        state = json.loads(con.execute("SELECT state FROM pets WHERE id = ?", (pid,)).fetchone()[0])
        state["items"] = dict.fromkeys(pet.ITEMS, 99)  # a comida do chamado
        con.execute("UPDATE pets SET state = ? WHERE id = ?", (json.dumps(state), pid))
    petlair.summon(con, other, "pico", 1, later)
    state = fight(con, other, later + 60)
    assert [b["art"] for b in state["bosses"]] == [petdefense.BOSSES["pico"]["key"]] and len(state["bosses"][0]["path"]) > 5 and state["boss"]


def test_the_watch_draws_the_corrupted_boss_of_the_rupture(con, monkeypatch):
    start = quiet_time()
    _, fronts = setup_event(con, start, pace=True)
    users = [crowd(con, f["place"], [f"Ana{i}"], start - 1)[0][0] for i, f in enumerate(fronts)]
    real = petlive._run

    def waves_pass(F, row, record=False):  # as levas passam sem simular; a luta do chefão é a de verdade
        if F["kind"] == petrupture_live.BOSS:
            return real(F, row, record)
        return {"passed": True, "time": 21.0, "post_stats": [{"efetivo": 42} for _ in petlive._args(F, row)["fighters"]]}

    monkeypatch.setattr(petlive, "_run", waves_pass)
    boss_at = start + 21 + (petrupture.WAVES - 1) * (21 + petrupture.BREATH) + fronts[-1]["offset"]
    with con:
        petrupture_live.advance(con, boss_at)
    state = fight(con, users[-1], boss_at + 20)
    assert [b["art"] for b in state["bosses"]] == [petdefense.BOSSES[fronts[-1]["place"]]["key"]]
    assert state["boss"]["label"].split()[-1].startswith("corrompid") and 1 <= state["boss"]["hp"] <= 100 and len(state["bosses"][0]["path"]) > 5


def test_the_watch_sends_him_to_the_event_boss_of_now(con):
    item = next(i for i in petagenda.next_items(1_800_000_000.0, con=con) if i["kind"] == "evento" and i["place"] == "praia")
    at = datetime.fromisoformat(item["starts_at"]).timestamp() + 60
    (user, _), = crowd(con, "rancho", ["Ana"], at - 2 * HOUR)
    row = next(r for r in agenda(con, user, at) if r["live"] and r["place"] == item["place_label"])
    assert row["hp"] == 100 and row["title"] == item["bosses"][0]["label"] and row["time"].startswith("até ")
    assert row["act"]["a"] == "ir" and row["act"]["g"] == "praia"
    state, = phone({"/api/pet": pet.view(con, user.id, user, at)}, [{"method": "state"}], at)["answers"]
    assert state["live"] and state["boss"] is None  # o chefão é na praia, e ele está no rancho


def test_the_watch_enlists_in_the_reunion_and_takes_it_back(con):
    start = petreunion.next_start(1_800_000_000.0)
    (user, _), = crowd(con, "rancho", ["Ana"], start - 2 * HOUR)
    row = next(r for r in agenda(con, user, start - HOUR) if r.get("act", {}).get("a") == "reuniao")
    assert row["act"]["g"] == "on" and not row["on"]
    petreunion.lineup(con, user.id, True, start - HOUR)
    row = next(r for r in agenda(con, user, start - HOUR) if r.get("act", {}).get("a") == "reuniao")
    assert row["act"]["g"] == "" and row["on"]


def test_the_watch_enlists_in_the_arena_night_and_asks_first(con):
    start = petnoite.upcoming(1_800_000_000.0)["start"]
    (user, pid), = crowd(con, "rancho", ["Ana"], start - 2 * HOUR)
    row = next(r for r in agenda(con, user, start - HOUR) if r.get("act", {}).get("a") == "escalar")
    assert row["act"]["g"] == str(pid) and row["act"]["ask"]
    pet.act(con, user.id, "escalar", row["act"]["g"], start - HOUR)
    row = next(r for r in agenda(con, user, start - HOUR) if r.get("act", {}).get("a") == "desescalar")
    assert row["on"] and "escalado" in row["note"]


def test_the_watch_sets_the_route_of_the_boss_hour(con):
    start = pethora.upcoming(1_800_000_000.0)["start"]
    (user, _), = crowd(con, "rancho", ["Ana"], start - 2 * HOUR)
    row = next(r for r in agenda(con, user, start - HOUR) if r.get("act", {}).get("a") == "rota_hora")
    pet.act(con, user.id, "rota_hora", row["act"]["g"], start - HOUR)  # a rota que o relógio montou, com todos os lugares, vale
    assert next(r for r in agenda(con, user, start - HOUR) if r.get("act", {}).get("a") == "sem_rota_hora")["on"]


def test_the_watch_enlists_in_the_rupture(con):
    start = quiet_time()
    (user, _), = crowd(con, "rancho", ["Ana"], start - petrupture.TEASE - 10)
    _, fronts = setup_event(con, start, pace=True)
    row = agenda(con, user, start - HOUR)[0]
    assert row["act"]["a"] == "ruptura" and row["act"]["g"].split(",") == [f["place"] for f in fronts]
    petrupture.lineup(con, user.id, row["act"]["g"].split(","), start - HOUR)
    row = agenda(con, user, start - HOUR)[0]
    assert row["on"] and row["act"] == {"a": "ruptura", "g": "", "label": "Tirar da escala"}


def test_the_watch_takes_the_christmas_gift_once(con):
    at = datetime(2026, 12, 24, 18, tzinfo=UTC).timestamp()
    assert petnatal.at(at)
    (user, _), = crowd(con, "rancho", ["Ana"], at - 2 * HOUR)
    row = next(r for r in agenda(con, user, at) if r.get("act", {}).get("a") == "estilo")
    assert row["place"] == "Todos os lugares"  # o Natal tem um lugar na agenda (a feira), mas vale em todos
    pet.act(con, user.id, "estilo", row["act"]["g"], at)
    assert not [r for r in agenda(con, user, at) if r.get("act", {}).get("a") == "estilo"]


def test_the_watch_has_the_map_of_every_place_and_the_sprite_art_of_every_species_and_boss():
    """Lugar, espécie ou chefão novo sem a arte do relógio: rode `scripts/relogio_arte.py`."""
    data = (ROOT / "lib" / "maps.js").read_text(encoding="utf-8")
    art = ROOT / "assets" / "gtr-mini"
    walks = re.findall(r"^  (\w+): \[\[", data, re.MULTILINE)
    assert set(walks) == set(pet.PLACES) == {p.stem for p in (art / "maps").glob("*.png")}
    models = json.loads(re.search(r"MODELS = (\[.*?\])", data).group(1))
    pages = json.loads((ROOT.parent / "cardline" / "web" / "petmodels.js").read_text(encoding="utf-8").split(" = ", 1)[1].rstrip(";\n"))
    drawn = {f"{species}-{stage}" for species, plan in pages.items() if "filhote" in plan["idades"] for stage in plan["idades"]}  # o cachorrinho das compras não é bichinho de ninguém: não vai para o pulso
    assert drawn == set(models) and all((art / "pets" / f"{m}{s}.png").exists() for m in models for s in ("", "-l", "-z"))
    bosses = json.loads(re.search(r"BOSSES = (\{.*?\})", data).group(1))
    known = {art for b in petdefense.BOSSES.values() for art in (b["key"], f"rainha-{b['key']}")}  # a Rainha sem a arte da cabeça some da luta no relógio
    assert known <= set(bosses) and all((art / "bosses" / f"{b}{s}.png").exists() for b in bosses for s in ("", "-l", "-a", "-a-l"))


def test_the_watch_maps_come_from_the_scenes_the_page_draws_today():
    """O Bosque novo entrou na página e o relógio ficou com o antigo (25/12/2026). Mudou um cenário: rode `scripts/relogio_arte.py`."""
    def scenes(path: Path, name: str) -> dict:
        return json.loads(re.search(rf"{name} = (\{{.*?\}})", path.read_text(encoding="utf-8")).group(1))
    page = scenes(ROOT.parent / "cardline" / "web" / "petbundles.js", "PET_BUNDLES")
    watch = scenes(ROOT / "lib" / "maps.js", "SCENES")
    assert watch == page, f"mapas velhos no relógio: {sorted(k for k in watch.keys() | page.keys() if watch.get(k) != page.get(k))}"
