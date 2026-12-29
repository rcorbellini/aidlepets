"""A Praça mora no pacote comum, com as peças das seis intenções e os postos da defesa em volta da rosa dos ventos."""
import json
import re
from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "cardline/web"
PLAN = json.loads(next((WEB / "scenes/praca").glob("scene-*.json")).read_text())
ROSE = (292, 328)  # onde a rosa dos ventos está na pintura (376 × 600), no meio do largo


def test_square_has_the_pieces_of_its_six_intentions():
    """Beber na fonte, comer a laranja, examinar e oferecer a fruta, seguir a borboleta e brincar com a folha."""
    pieces = {asset["role"]: asset for asset in PLAN["assets"].values()}
    fruits = [p for p in pieces["fruittree"]["parts"] if p["role"] == "fruit"]
    assert len(fruits) >= 4 and len({p["file"] for p in fruits}) == len(fruits)  # cada laranja sai sozinha do pé
    marks = PLAN["marks"]
    assert len(marks["basin"]) == 1 and len(marks["crowns"]) == 4  # a borda da fonte e as copas de onde a folha sai
    assert len(marks["perches"]) == 2 * len(marks["butterflies"]) == 6  # cada borboleta tem a flor dela e a próxima
    fountain = next(name for name, asset in PLAN["assets"].items() if asset["role"] == "fountain")
    x, y = next([x, y] for name, x, y in PLAN["instances"] if name == fountain)
    bx, by = marks["basin"][0]
    k = PLAN["size"][0] // 376
    assert abs(bx - x) < 60 * k and y - 60 * k < by <= y + 10 * k


def test_square_fighters_keep_the_road_clear_and_the_boss_stands_on_the_compass():
    import shutil
    import subprocess

    import pytest

    node = shutil.which("node")
    if not node:
        pytest.skip("Precisa do Node para conferir os postos do canvas.")
    module = (WEB / "petsquare.js").read_text()
    app = (WEB / "app.js").read_text()
    block = app[app.index("const PET_PRACA_ROAD = ["):app.index("].map(", app.index("const PET_PRACA_ROAD = ["))]
    road = [(int(x), int(y)) for x, y in re.findall(r"\[(\d+), (\d+)\]", block)]
    road = [((x - 32) / 960, y * 300 / 1536) for x, y in road]  # do desenho reserva para a cena (a largura como fração)

    def road_x(foot: float) -> float:  # o meio do caminho na altura do pé
        return next(x0 + (x1 - x0) * (foot - y0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(road, road[1:]) if y0 <= foot <= y1)

    for width in (188, 280):
        script = f"""
const PET_S = 24, PET_FLOOR = {{bottom: 254}};
{module}
const places = siege => Array.from({{length: siege ? 16 : 4}}, (_, slot) =>
  petSquare.post({width}, {{slot, row: Math.floor(slot / 8)}}, siege));
console.log(JSON.stringify([places(false), places(true), petSquare.bossFoot]));
"""
        waves, event, foot = json.loads(subprocess.check_output([node, "-e", script], text=True))
        assert ROSE[0] < foot * 2 < ROSE[1]
        for x, y, aim in waves + event:
            assert 0 <= x <= width - 24 and 0 < y <= 254 and aim == width / 2
        # nas levas, o pé fica fora do caminho na altura dele: meio bichinho e meio monstrinho, com folga; no chefão de
        # evento, fora do meio, onde ele fica
        assert all(abs(x + 12 - road_x(y + 24) * width) > 18 for x, y, _ in waves)
        assert all(abs(x + 12 - width / 2) > 24 for x, _, _ in event)
        assert all(y >= foot - 5 for _, y, _ in event)
        assert len({tuple(pt[:2]) for pt in event}) == len(event)
