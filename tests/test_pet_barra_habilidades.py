"""A barra de habilidades da cena (`petSkillBar`, 23/12/2026): o estado de cada encaixe sai só da reprise."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

import cardline
from cardline import petpower, petskills

APP = Path(cardline.__file__).parent / "web" / "app.js"


def _piece(js: str, start: str, end: str) -> str:
    return start + js.split(start, 1)[1].split(end, 1)[0]


def test_every_power_and_ability_has_its_own_drawing():
    """Na barra e nas listas, o ladrilho pintado; em cima da cabeça de quem usa, o desenho solto. Um por habilidade, sem repetir."""
    pack = json.loads((APP.parent / "petpacks.js").read_text(encoding="utf-8").split(" = ", 1)[1].rstrip(";\n"))["magias"]
    need = {f"poder-{el}" for el in petpower.POWERS} | set(petskills.SKILLS)
    for kind in ("icones", "glifos"):
        assert need <= set(pack[kind]["chaves"]), kind
        assert len(set(pack[kind]["chaves"])) == len(pack[kind]["chaves"]), kind


@pytest.mark.skipif(not shutil.which("node"), reason="sem o node")
def test_the_slot_reads_the_cooldown_and_the_charge_from_the_replay():
    js = APP.read_text(encoding="utf-8")
    code = (_piece(js, "const PET_ABILITY = {", "\n};") + "\n};\n" + _piece(js, "function petAbilitySpan", "// O desenho de cada uma")
            + _piece(js, "function petAbilityStarts", "function petAbilityLayer") + _piece(js, "function petSkillCast", "function petSkillBar"))
    script = code + """
const power = { slot: 'poder', on: true, cost: 1 }, tiro = { slot: 'habilidade', on: true, key: 'tiro', cost: 1, cd: 8 };
const furia = { ...tiro, key: 'furia', cost: 0, cd: 10 }, meteoro = { ...tiro, key: 'meteoro', cost: 2, cd: 10 };
const st = (s, charge, log, t, down) => { const v = petSkillState(s, charge, log, 0, t, down); return [v.st, Math.round(v.left * 10) / 10]; };
console.log(JSON.stringify([
  st(power, [1, .4], [], 2), st(power, [1, 1], [], 2), st(power, [2, .1, 1], [], 2.2),
  st(power, [2, 0, 1], [[2.8, 0, 'tiro', 1]], 2.2),      // a garra foi para o Tiro (mira desde 2,0): não é o poder
  st(power, [2, 0, 1], [[2.8, 1, 'tiro', 1]], 2.2),      // o Tiro era do amigo
  st(tiro, [0, 0], [], 1), st(tiro, [0, 1], [], 1),
  st(tiro, [0, 1], [[2.8, 0, 'tiro', 1]], 5), st(tiro, [0, 1], [[2.8, 0, 'tiro', 1]], 10.5),
  st(tiro, [0, 1], [[2.8, 1, 'tiro', 1]], 5), st(tiro, [0, 1], [[7.8, 0, 'tiro', 1]], 5),
  st(furia, [0, 0], [], 1), st(furia, [0, .5], [[2, 0, 'furia', 0, 6]], 5), st(furia, [0, .5], [[2, 0, 'furia', 0, 6]], 7),
  st(meteoro, [0, 1], [], 1), st(meteoro, [0, 1], [[4, 0, 'meteoro', 1, 3, []]], 9),
  st(tiro, [0, 1], [], 1, true), st({ slot: 'item' }, [0, 1], [], 1),
]));
"""
    out = json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True, timeout=30).stdout)
    assert out == [
        ["garra", 0], ["pronta", 0], ["ativa", 0], ["garra", 0], ["ativa", 0],
        ["garra", 0], ["pronta", 0], ["recarga", 5], ["pronta", 0], ["pronta", 0], ["pronta", 0],
        ["pronta", 0], ["ativa", 7], ["recarga", 5],
        ["garra", 0], ["recarga", 4], ["caido", 0], ["vazia", 0]]
