"""A areia da Arena em pé: a luta usa quase toda ela, e ninguém pisa na corda nem sai da tela (o dono, 29/12/2026: "na batalha
real fica todo mundo embolado")."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]


@pytest.mark.skipif(not shutil.which("node"), reason="sem o node")
def test_the_arena_fight_fits_the_screen_and_the_painted_rope():
    lines = (ROOT / "cardline/web/app.js").read_text(encoding="utf-8").splitlines()
    code = "\n".join(next(x for x in lines if x.startswith(name)) for name in ("const petMidY", "const petArenaRingAt"))
    said = subprocess.run(["node", "-e", f"const PET_H = 300;\n{code}\nconsole.log(JSON.stringify(petArenaRingAt(188)))"],
                          check=True, capture_output=True, text=True, timeout=10).stdout
    ring = json.loads(said)
    left, right, low = ring["x"] - ring["w"] / 2, ring["x"] + ring["w"] / 2, ring["y"] + ring["h"] / 2
    assert left >= 18 and right <= 188 - 18  # a metade do corpo mais largo, com o número do dano, cabe de cada lado
    pieces = json.loads((ROOT / "docs/cenas/arena/receita.json").read_text(encoding="utf-8"))["pieces"].values()
    rope = [(x / 2, y / 2) for x, y in (p["foot"] for p in pieces if p["role"] == "rope")]
    assert len(rope) > 10 and all(y > low for x, y in rope)  # quem luta mais embaixo ainda está do lado de dentro
    assert all(((x - ring["x"]) / ring["rx"]) ** 2 + ((y - ring["y"]) / ring["ry"]) ** 2 > 1 for x, y in rope)  # a sonda para na corda
    assert (ring["h"] / 30) / (ring["w"] / 100) == pytest.approx(1.46, abs=.03)  # o alcance no chão tem a forma de sempre
