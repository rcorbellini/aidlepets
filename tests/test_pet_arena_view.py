"""A Arena à vista: a Noite abre na luta da conta e respeita quem voltou à cena comum, a luta do Torneio dos Trios abre sozinha, e quem não tem
lutador na Arena assiste ao ciclo das contas que vê."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from cardline import auth, db, pet
from cardline.config import Settings


@pytest.mark.skipif(not shutil.which("node"), reason="sem o node")
def test_arena_night_opens_only_for_my_current_cycle_and_respects_close():
    js = (Path(__file__).parents[1] / "cardline/web/app.js").read_text(encoding="utf-8")
    code = js[js.index("function petArenaLiveId("):js.index("function petArenaHeadHtml(")]
    subprocess.run(["node", "-e", code + """
const assert = require('node:assert/strict');
const PET = {}, petSub = {lugares:'mapa'}, petMapView = () => 'vale', petMapPick = () => 'arena';
let petTab = 'cuidar';
const night = {live:true, starts_at:'2026-12-26T20:00:00-03:00'};
const round = {battle:42, at:night.starts_at, next:'2026-12-26T20:03:00-03:00'};
Date.now = () => Date.parse(night.starts_at) + 1000;
const pet = {arena_board:{night, fighter:{id:1}}, arena_round:round, scene:{place:'arena'}};
const mine = {mine:true, pet};
assert.equal(petArenaOn(mine), true);
assert.equal(petArenaOn({mine:false, pet}), false);
PET.arenaClosed = night.starts_at;
assert.equal(petArenaOn(mine), false);
petTab = 'lugares';
PET.arenaView = true;
assert.equal(petArenaOn(mine), true);
round.at = '2026-12-26T19:59:00-03:00';
assert.equal(petArenaLiveId(pet), null);
round.at = night.starts_at;
Date.now = () => Date.parse(round.next);
assert.equal(petArenaLiveId(pet), null);
"""], check=True, timeout=10)


@pytest.mark.skipif(not shutil.which("node"), reason="sem o node")
def test_arena_plays_the_trios_fight_by_itself_and_a_cycle_to_watch():
    """Com a Arena escolhida no mapa, a luta do Torneio dos Trios abre sozinha, com ou sem lutador da conta na Arena (01/01/2027, o dono: "ao
    selecionar a arena nem mostrava a luta ao vivo"). Sem ela, a Arena toca o ciclo da conta ou, sem ninguém nele, um que dá para assistir."""
    js = (Path(__file__).parents[1] / "cardline/web/app.js").read_text(encoding="utf-8")
    code = js[js.index("function petArenaLiveId("):js.index("function petArenaHeadHtml(")]
    subprocess.run(["node", "-e", code + """
const assert = require('node:assert/strict');
const PET = {}, petSub = {lugares:'mapa'}, petMapView = () => 'vale', petMapPick = () => 'arena';
let petTab = 'lugares', now = Date.parse('2027-01-07T20:00:30-03:00');
Date.now = () => now;
const live = {battle:9, at:'2027-01-07T20:00:45-03:00', until:'2027-01-07T20:01:30-03:00', round:1, final:false, mine:true};
const watch = {battle:7, at:'2027-01-07T20:00:00-03:00', next:'2027-01-07T20:03:00-03:00'};
const board = {trios:{live}, watch}, pet = {arena_board:board, scene:{place:'praca'}}, mine = {mine:true, pet};
assert.equal(petArenaLiveId(pet), 9);  // já na contagem, antes de a luta começar
assert.equal(petArenaOn(mine), true);
PET.arenaClosed = 9;  // quem voltou para o seu bichinho não é puxado de novo na mesma luta
assert.equal(petArenaOn(mine), false);
now = Date.parse(live.until);
assert.deepEqual(petArenaNow(pet), {battle:7, guest:true});
assert.equal(petArenaOn(mine), false);  // o ciclo dos outros só abre quando a pessoa escolhe a Arena
PET.arenaView = true;
assert.equal(petArenaOn(mine), true);
board.fighter = {id:1};
pet.arena_round = {battle:8, at:watch.at, next:watch.next};
assert.deepEqual(petArenaNow(pet), {battle:8});
now = Date.parse(watch.next);
assert.equal(petArenaNow(pet), null);
"""], check=True, timeout=10)


@pytest.mark.contas
def test_the_open_arena_cycle_can_be_watched_by_who_sees_every_account_in_it(tmp_path):
    con = db.connect(Settings(root=tmp_path, admin_email="dono@teste.dev").db_path)
    t0, ids = 1_812_345_600.0, []
    ana, bia, caio = (auth.upsert_user(con, f"{n.lower()}@teste.dev", n) for n in ("Ana", "Bia", "Caio"))
    for u in (ana, bia, caio):
        ids.append(pet.hatch(con, u.id, None, u.name, now=t0))
        st = json.loads(con.execute("SELECT state FROM pets WHERE id = ?", (ids[-1],)).fetchone()[0])
        with con:
            con.execute("UPDATE pets SET state = ? WHERE id = ?", (json.dumps(st | {"food": 90.0, "energy": 100.0, "joy": 90.0, "spoil": 80.0, "respect": 80.0, "xp": pet.xp_for(30)}), ids[-1]))
    at = t0 + 60
    battle = [pet.act(con, u.id, "ir", "arena", now=at).get("round") for u in (ana, bia)][-1]  # o segundo chega, e o ciclo sai
    seen = pet.view(con, caio.id, caio, now=at + 1)["pet"]["arena_board"]
    assert seen["fighter"] is None and seen["watch"]["battle"] == battle
    fight = pet.battle_json(con, battle, caio)
    assert fight["mine"] is None and fight["live"]["start"] and len(fight["fighters"]) == 2
    assert pet.battle_json(con, battle, ana)["mine"] is not None
    assert pet.arena_watch(con, caio.id, at + pet.ROUND_EVERY + 1) is None  # acabou
    with con:  # de uma conta que ele não vê, nem o número da luta
        con.execute("UPDATE users SET public = 0 WHERE id = ?", (bia.id,))
    assert pet.arena_watch(con, caio.id, at + 1) is None
    with pytest.raises(LookupError):
        pet.battle_json(con, battle, caio)
