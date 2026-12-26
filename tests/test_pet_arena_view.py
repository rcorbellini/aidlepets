"""A Noite abre na luta da conta e respeita quem voltou à cena comum."""
import shutil
import subprocess
from pathlib import Path

import pytest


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
