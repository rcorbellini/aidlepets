"""Quem tira vida ataca à vista (o dono, 25/12/2026: "hoje também me incomodam que eles não atacam mas dao dano")."""
import shutil
import subprocess
from pathlib import Path

import pytest


def test_the_monsters_strike_in_plain_sight_at_the_second_of_the_bite():
    node = shutil.which("node")
    if not node:
        pytest.skip("O teste do ataque dos monstrinhos usa Node.")
    web = Path(__file__).resolve().parents[1] / "cardline/web"
    subprocess.run([node, str(Path(__file__).with_suffix(".cjs")), str(web)], check=True)
