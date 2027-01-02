"""O contrato entre a ficha do servidor (`sprite.rig`), a pintura de cada espécie, o esqueleto dela e os movimentos da página."""
import json
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from cardline import pet, petart, petcuia

WEB = Path(petart.__file__).parent / "web"
STAGES = ("filhote", "jovem", "adulto", "veterano")
HELPERS = {"quadrupede-feira"}  # quem não é bichinho de ninguém: tem uma idade só e não entra na conta das espécies (o cachorrinho das compras)


@lru_cache(1)
def models():
    return json.loads((WEB / "petmodels.js").read_text().split(" = ", 1)[1].rstrip(";\n"))


@lru_cache(None)
def layers(species, stage):
    """As camadas de uma idade: a pele, os ossos de cada pixel, a pele de trás e os ossos dela."""
    spec = models()[species]
    age = spec["idades"][stage]
    (x, y), w, h = age["q"], age["w"], age["h"]
    with Image.open(WEB / spec["src"].lstrip("/")) as im:
        art = np.array(im.convert("RGBA"))[y:y + 4 * h, x:x + w]
    return [art[i * h:(i + 1) * h] for i in range(4)]


def everyone():
    return [(species, stage) for species, spec in models().items() for stage in spec["idades"]]


def test_every_species_has_a_painting_for_each_age():
    due = {petart.species_key(body, element) for body in (*petart.BODIES, petcuia.BODY) for element in petart.TONES}
    assert set(models()) == due | HELPERS and len(due) == 63
    assert all(set(models()[species]["idades"]) == set(STAGES) for species in due) and all(set(models()[species]["idades"]) == {"adulto"} for species in HELPERS)
    looks = set()
    for species, stage in everyone():
        skin, bones, back, under = layers(species, stage)
        assert set(np.unique(skin[..., 3])) == {0, 255} and set(np.unique(back[..., 3])) <= {0, 255}, (species, stage)
        assert tuple(bones[0, 0, :3]) == (8, 16, 24), f"{species} {stage}: a marca que diz se o navegador lê a pintura sem mexer nela"
        looks.add(skin.tobytes())
    assert len(looks) == 63 * 4 + len(HELPERS)  # cada idade é uma pintura


def test_the_skeleton_holds_every_pixel():
    for species, stage in everyone():
        age, (skin, bones, back, under) = models()[species]["idades"][stage], layers(species, stage)
        names, where = [b[0] for b in age["ossos"]], (species, stage)
        assert names[0] == "body" and len(set(names)) == len(names), where
        assert all(b[1] < i for i, b in enumerate(age["ossos"])), f"{where}: o osso do pai vem antes"
        drawn = skin[..., 3] > 0
        one, two, share = (bones[drawn][:, c].astype(int) for c in range(3))
        one, two = one // 8 - 1, two // 8 - 1  # -1: sem segundo osso
        assert one.min() >= 0 and max(one.max(), two.max()) < len(names) and (two[share < 255] >= 0).all(), where
        assert (under[back[..., 3] > 0][:, 0] >= 8).all(), where
        x0, y0, x1, y1 = age["caixa"]
        ys, xs = np.nonzero(drawn)
        assert (x0, y0, x1, y1) == (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1), where
        assert abs(age["pe"][1] - y1) <= 1.5 and x0 < age["pe"][0] < x1, f"{where}: o pé é o chão dele"
        assert 1 <= len(age["olhos"]) <= 2 and all(x0 < e[0] < x1 and y0 < e[1] < y1 for e in age["olhos"]), where


def test_he_grows_with_age_and_stays_close_to_his_kind():
    for species, spec in models().items():
        if species in HELPERS:
            continue
        area = [int((layers(species, stage)[0][..., 3] > 0).sum()) for stage in STAGES]
        assert area == sorted(area) and area[3] > 1.6 * area[0], (species, area)
        assert spec["corpo"] == species.split("-")[0] and spec["elemento"] == species.split("-")[1]


def test_the_pack_comes_from_the_source(tmp_path):
    """Mudou uma pintura ou um osso? Monte o pacote de novo (docs/pets-producao.md)."""
    import importlib.util
    import sys

    root = WEB.parents[1]
    sys.path.insert(0, str(root / "scripts"))
    spec = importlib.util.spec_from_file_location("pacotes_pintados", root / "scripts" / "pacotes_pintados.py")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    made = tool.companions(tmp_path)
    for species, plan in made.items():
        with Image.open(tmp_path / plan.pop("src").lstrip("/")) as a, Image.open(WEB / models()[species]["src"].lstrip("/")) as b:
            assert a.convert("RGBA").tobytes() == b.convert("RGBA").tobytes(), species
        assert plan == {k: models()[species][k] for k in plan}, species


def test_the_rig_says_only_what_is_his():
    rig = lambda **kw: petart.sprite(12, "raio", kw.pop("stage", "adulto"), poses=("idle",), body="bolota", **kw)["rig"]  # noqa: E731
    plain = rig()
    assert set(plain) == {"model", "stage", "rarity", "iris", "tone"} and plain["model"] == "bolota-raio"
    assert plain == rig(gear={"kind": "elmo", "shape": 1, "rarity": "lendario", "colors": ["#121212"] * 4})  # o corpo do bichinho fica à vista com qualquer equipamento
    assert rig(element2="raio") == rig(element2="neutro") == plain  # a afinidade é o segundo elemento, nunca o dele
    assert rig(element2="sombra")["element2"] == "sombra"
    assert rig(form="forca", form2="defesa")["forms"] == ["forca", "defesa"]
    assert rig(stage="jovem", style="selvagem", rare="orbes").keys() == plain.keys()  # o estilo e a forma rara são de adulto
    assert rig(style="selvagem", rare="orbes") == plain | {"style": "selvagem", "rare": "orbes"}
    assert rig(quirks={"side": 1})  == plain  # o lado sozinho não é jeito nenhum
    assert rig(quirks={"side": 1, "tooth": True})["quirks"] == {"side": 1, "tooth": True}
    assert rig(marks={"scar": 2, "medal": None})["marks"] == {"scar": 2}
    shiny = rig(shiny=True)
    assert shiny["shiny"] and abs(shiny["tone"][0] - plain["tone"][0]) >= 140
    epic = rig(rarity="epico")
    assert epic["iris"] == petart.GLOWS["epico"][0] != rig(rarity="raro")["iris"]
    tones = {tuple(petart.sprite(seed, "raio", "adulto", poses=("idle",), body="bolota")["rig"]["tone"]) for seed in range(40)}
    assert len(tones) == 40 and all(abs(t[0]) <= 9 for t in tones)  # cada um no seu tom, sem trocar de cor
    assert petart.sprite(3, "mare", "adulto", poses=("idle",), body=petcuia.BODY)["rig"]["model"] == "anfibio-mare"


SCRIPT = """
const models = %s, poses = %s, T = petBones, bad = [], say = {};
for (const [species, spec] of Object.entries(models)) for (const [stage, F] of Object.entries(spec.idades)) {
  const bones = F.ossos.map(([name, from, ax, ay, bx, by, z]) => ({ name, from, a: [ax, ay], b: [bx, by], z }));
  const kin = petMoves.body(F.corpo || spec.corpo, bones, F.pe, F.caixa, F.lado);
  for (const act of [...Object.keys(petMoves.ACTS)]) {
    const A = petMoves.find(F.corpo || spec.corpo, act), seen = new Set();
    for (let k = 0; k < A.n; k++) {
      const P = petMoves.pose(kin, act, k), list = T.solve(bones, P.pose, F.pe);
      if (list.some(m => m.some(v => !Number.isFinite(v)))) { bad.push([species, stage, act, k, 'conta']); break; }
      const [x0, y0, x1, y1] = F.caixa, far = [[x0, y0], [x1, y0], [x0, y1], [x1, y1]].map(p => T.apply(list[0], ...p));
      if (far.some(([x, y]) => x - F.pe[0] + T.PX < 1 || x - F.pe[0] + T.PX > T.W - 1 || y - F.pe[1] + T.PY < 1)) bad.push([species, stage, act, k, 'fora da folha']);
      seen.add(JSON.stringify(list.map(m => m.map(v => Math.round(v * 20)))) + P.eyes + P.mouth);
    }
    if (A.n > 1 && seen.size < 2) bad.push([species, stage, act, 0, 'parado']);
    if (['attack', 'critical', 'power'].includes(act)) {
      const hit = petMoves.pose(kin, act, A.hit), back = petMoves.pose(kin, act, 0);
      if (!(A.hit > 0 && A.hit < A.n - 1)) bad.push([species, stage, act, A.hit, 'sem preparação ou sem volta']);
      if (act !== 'power' && hit.dx <= back.dx + 2) bad.push([species, stage, act, A.hit, 'golpe sem bote']);
    }
  }
}
console.log(JSON.stringify({ bad: bad.slice(0, 20), n: bad.length, acts: Object.keys(petMoves.ACTS), missing: poses.filter(p => p !== 'blink' && !petMoves.ACTS[p]) }));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="sem o node")
def test_every_pose_moves_the_skeleton_of_every_species():
    code = "".join((WEB / f"{name}.js").read_text() for name in ("petbones", "petmoves"))
    out = subprocess.run(["node", "-"], input=code + SCRIPT % (json.dumps(models()), json.dumps(petart.POSES)), capture_output=True, text=True,
                         check=True, timeout=120).stdout
    got = json.loads(out)
    assert not got["missing"] and not got["bad"], (got["n"], got["bad"])
    assert {"walk", "run", "attack", "critical", "power", "hurt", "dodge", "eat", "drink", "sleep", "victory", "defeat"} <= set(got["acts"])


@pytest.mark.skipif(not shutil.which("node"), reason="sem o node")
def test_the_page_shows_everything_his_sheet_says(tmp_path):
    """Os 63 corpos montados pelo código da página: tudo o que a ficha traz aparece no desenho, e nada sai cortado."""
    packs = json.loads((WEB / "petpacks.js").read_text().split(" = ", 1)[1].rstrip(";\n"))
    sizes = {}
    big = [next(name for name in models() if name.startswith(body)) for body in sorted({name.split("-")[0] for name in models()})]
    for src in [spec["src"] for spec in models().values()] + [models()[name]["idades"]["adulto"][kind] for name in big for kind in ("pintura", "partes")] + [packs["raros"]["src"], packs["emblemas"]["src"]]:
        with Image.open(WEB / src.lstrip("/")) as im:
            sizes[src] = im.size
            (tmp_path / f"{Path(src).name}.raw").write_bytes(im.convert("RGBA").tobytes())
    (tmp_path / "lista.json").write_text(json.dumps({
        "sizes": sizes, "big": big, "rares": [(f["element"], f["look"]) for f in pet.RARE_FORMS.values()], "irises": petart.IRIS, "odds": petart.ODD_EYES,
        "forms": list(pet.FORMS)}))
    subprocess.run(["node", str(Path(__file__).with_suffix(".cjs")), str(WEB), str(tmp_path)], check=True, timeout=300)


def test_the_whole_painting_has_the_same_body_and_bones():
    """A ficha usa a pintura inteira (o dono, 29/12/2026): 8 pixels por pixel da cena, com os olhos embaixo. A silhueta e o osso de cada pedaço
    são os da cena, senão ele se desmancha ao se mexer."""
    for species, stage in everyone():
        age, art = models()[species]["idades"][stage], layers(species, stage)
        with Image.open(WEB / age["pintura"].lstrip("/")) as im, Image.open(WEB / age["partes"].lstrip("/")) as parts:
            assert im.size == (age["w"] * 8, age["h"] * 16) and parts.size == (age["w"] * 8, age["h"] * 8), (species, stage)
            alpha, bone = np.array(im.convert("RGBA"))[..., 3], np.array(parts.convert("RGB"))[..., 0]
        skin, small = alpha[: age["h"] * 8] > 128, art[0][..., 3] > 0
        body, own = small.repeat(8, 0).repeat(8, 1), (art[1][..., 0] >> 3).repeat(8, 0).repeat(8, 1)
        assert (skin & body).sum() / body.sum() > .9 and (skin & body).sum() / skin.sum() > .7, f"{species} {stage}: a silhueta da pintura não é a da cena"
        assert bone.max() <= len(age["ossos"]) and (bone[skin] > 0).mean() > .999, f"{species} {stage}: há pintura sem osso"
        both = skin & body
        assert (bone[both] == own[both]).mean() > .85, f"{species} {stage}: os ossos da pintura não são os da cena"
        assert (alpha[age["h"] * 8:] > 128).any() == bool(age["olhos"]), f"{species} {stage}: a pintura ficou sem os olhos"


def test_the_closed_mouth_sits_on_the_face():
    """`riso` é a boca fechada que a página carimba: um traço curto, inteiro, na cabeça e embaixo dos olhos."""
    seen = 0
    for species, stage in everyone():
        age = models()[species]["idades"][stage]
        if "riso" not in age:
            continue
        x, y, rows, tone = age["riso"]
        seen += 1
        skin = layers(species, stage)[0][..., 3] > 0
        assert 3 <= len(rows[0]) <= 8 and len(rows) <= 3 and len(tone) == 7, (species, stage)
        assert all(any(row[c] == "d" for row in rows) for c in range(len(rows[0]))), f"{species} {stage}: a boca está partida"
        assert all(skin[y + r, x + c] for r, row in enumerate(rows) for c, ch in enumerate(row) if ch == "d"), f"{species} {stage}: a boca saiu do rosto"
        assert y > min(eye[1] for eye in age["olhos"]), (species, stage)
    assert seen > 100
