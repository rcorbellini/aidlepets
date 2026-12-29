"""O mapa dos talentos na página (23/12/2026): o rascunho põe os pontos antes de gravar, então as travas de `petTalentModel` (app.js)
repetem as do servidor. Aqui as duas se comparam em árvores sorteadas: o que a página oferece, o servidor aceita, e só isso."""

import json
import random
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from cardline import petpower, petskills, pettalents
from test_pet_talentos_v2_migracao import chave, tree  # noqa: F401  (o fixture)

APP = Path(__file__).resolve().parents[1] / "cardline" / "web" / "app.js"


def _js(name: str, path: Path = APP) -> str:
    return re.search(rf"^function {name}\(.*?^}}", path.read_text(encoding="utf-8"), re.S | re.M).group(0)


def _translations() -> str:
    # O catálogo é maior que o limite da linha de comando do Node.
    return f"""
require('vm').runInThisContext(require('fs').readFileSync({json.dumps(str(APP.parent / 'messages.js'))}, 'utf8'));
let uiLocale = 'en';
{_js('ui', APP.parent / 'i18n.js')}
{_js('gameText', APP.parent / 'i18n.js')}
"""


def _options(state: dict, level: int) -> dict:
    """O próximo passo de cada talento pelo servidor: (tipo, número) quando dá para comprar, ou None."""
    out = {}
    for branch in pettalents.view(state, level, "folha")["branches"]:
        for t in branch["talents"]:
            gate = next((g for g in t["gates"] if g["can_buy"]), None)
            out[t["key"]] = (["gate", gate["stage"]] if gate else ["degree", t["next"]["rank"]] if t["next"] and t["next"]["can_buy"] else None)
    return out


@pytest.mark.skipif(not shutil.which("node"), reason="sem o node")
def test_the_draft_offers_exactly_what_the_server_accepts(chave):
    chave.liga()
    rng, cases = random.Random(7), []
    for i in range(12):
        level = rng.choice([20, 60, 150, 400])
        state = {"talents": [], "paths": {}, "stats": {}, "talent_tree": tree(version=6, gates={})}
        steps, states, first = [], [], None
        cut = rng.randrange(0, pettalents.earned(level))  # o que já estava gravado; o resto é o rascunho
        # quase sempre num galho só, para as pedras e a trava de outro galho aparecerem
        home = rng.choice(["golpe", "tanque", "arcano", "suporte"])
        for n in range(pettalents.earned(level)):
            can = {k: v for k, v in _options(state, level).items() if v}
            if n == cut:
                first = pettalents.view(state, level, "folha"), pettalents.lean(state)
            if not can:
                break
            mine = [k for k in can if petpower.TALENTS[k]["build"] == home]
            stones = [k for k in can if k in petskills.STONES]
            key = rng.choice(stones if stones and first and rng.random() < .5 else mine if mine and rng.random() < .8 else sorted(can))
            kind, num = can[key]
            build = petpower.TALENTS[key]["build"]
            if kind == "gate":
                pick = pettalents.ATTRIBUTES[build][0][0]
                pettalents.buy_gate(state, level, "folha", f"{key}:{num}:{pick}")
            else:
                pick = next(iter(pettalents.VARIANTS.get(key, {})), None) if num == 5 else None
                pettalents.buy_talent(state, level, "folha", f"{key}:{num}" + (f":{pick}" if pick else ""))
            if first:
                steps.append({"key": key, "kind": kind, "n": num, "pick": pick})
                states.append(_options(state, level))
        if first:
            cases.append({"tree": first[0], "lean": first[1], "steps": steps, "states": states})
    assert sum(len(c["steps"]) for c in cases) > 60
    assert any(s["key"] in petskills.STONES for c in cases for s in c["steps"])
    script = f"""
{_translations()}
const PET_ROMAN = ['', 'I', 'II', 'III', 'IV', 'V'], PET = {{}}, nint = String;
{_js('petTalentRoute')}
{_js('petTalentModel')}
const cases = JSON.parse(require('fs').readFileSync(0, 'utf8')), bad = [];
cases.forEach((c, i) => {{
  const p = {{ id: 1, talents: {{ tree: c.tree, ability: {{ build: c.lean }} }} }};
  c.steps.forEach((_, j) => {{
    PET.talentDraft = {{ id: 1, steps: c.steps.slice(0, j + 1) }};
    const M = petTalentModel(p);
    if (M.draft.length !== j + 1) return bad.push([i, j, 'o rascunho perdeu um passo', c.steps[j]]);
    for (const [key, want] of Object.entries(c.states[j])) {{
      const x = M.by.get(key), s = M.why(x) ? null : M.next(x), got = s && [s.kind, s.n];
      if (JSON.stringify(got) !== JSON.stringify(want)) bad.push([i, j, key, got, want]);
    }}
  }});
}});
console.log(JSON.stringify(bad.slice(0, 5)));
"""
    out = subprocess.run(["node", "-e", script], input=json.dumps(cases), capture_output=True, text=True, check=True, timeout=60)
    assert json.loads(out.stdout) == []


def test_every_talent_has_its_own_drawing():
    """O talento sem desenho cai na estrela do Brilho (`petMagic.icon`): foi assim com as seis pedras-chave. A escolha única Fúria tem o
    nome da habilidade Fúria e um desenho dela (`petPathKey`)."""
    pack = json.loads((APP.parent / "petpacks.js").read_text(encoding="utf-8").split(" = ", 1)[1].rstrip(";\n"))["magias"]
    drawn = set(pack["icones"]["chaves"])
    assert set(petskills.STONES) | set(petskills.SKILLS) | {"furia-escolha"} <= drawn
    assert {k for k in petpower.TALENTS if pettalents.offered(k)} <= drawn
    picks = {key for tier in petpower.PATHS.values() for key in tier["options"]} | {key for old in petpower.LEGACY_PATHS.values() for key in old}
    assert {"furia-escolha" if key == "furia" else key for key in picks} <= drawn


@pytest.mark.skipif(not shutil.which("node"), reason="sem o node")
def test_talent_feedback_keeps_names_and_charges_in_the_selected_language():
    script = _translations() + "\n".join(_js(name) for name in (
        "petTalentName", "petTalentResult", "petCatalogText", "petArmState", "petSkillState",
    )) + """
const PET_ROMAN = ['', 'I', 'II', 'III', 'IV', 'V'], PET_ARM_FIRST = 3, nint = String;
const talent = { key: 'foco', label: 'Foco', gates: [{ opens: 'Grau III', options: [{ key: 'inteligencia', label: 'Inteligência', points: 3 }] }] };
const p = { id: 1, name: 'Foco', talents: { learned: [talent], ability: { unlocked: true, options: [{ key: 'meteoro', label: 'Meteoro' }] } } };
const result = { text: 'Foco aprendeu Foco II.', pose: 'happy' };
const power = { slot: 'poder', on: true, cost: 1 }, arm = { on: true, cost: .5, arm: 'trovao', cd: 15 };
const use = (action, arg) => petTalentResult(action, arg, p, p, result);
const show = (s, time, charge, down = false) => petCatalogText(petSkillState(s, [0, charge], [], 0, time, down).say);
const cases = [
  use('talento', 'foco:2'), use('atributo_talento', 'foco:1:inteligencia').text, use('habilidade', 'meteoro').text,
  show(power, 2, .4), show(power, 2, 1), show(arm, 1, 0), show(arm, 4, .25), show(arm, 4, .25, true),
  petCatalogText('o poder sai 1,9% mais forte'), gameText('Foco'), petTalentName(talent),
];
uiLocale = 'pt-BR';
console.log(JSON.stringify([...cases, use('talento', 'foco:2'), show(power, 2, .4), petCatalogText('o poder sai 1,9% mais forte')]));
"""
    out = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True, timeout=30)
    assert json.loads(out.stdout) == [
        {"text": "Foco learned Focus at rank II.", "pose": "happy"},
        "Foco gained +3 Intelligence in combat on the Focus path. Unlocked Rank III.", "Foco will fight with Meteor.",
        "Building grit · 40%.", "Ready for the next strike.", "Preparing. Ready in 2 s.", "Needs 25% more grit.",
        "Your pet is down. Available again when it gets up.", "powers hit 1.9% harder", "Focused", "Focus",
        {"text": "Foco aprendeu Foco II.", "pose": "happy"}, "Juntando garra: 40%.", "o poder sai 1,9% mais forte",
    ]
