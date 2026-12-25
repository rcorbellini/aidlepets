"""O que cada talento faz contra os chefões, em todas as builds (24/12/2026, o dono: "o que mais me preocupa [são] os talentos
sem efeito em chefão, e isso pra todas as builds"). A análise: docs/bichinho-sugestoes/talentos-nos-chefoes.md.

A mesma luta, com a mesma sorte, com e sem cada peça do talento (um efeito do `mod` dele). Se ela sai idêntica (o dano, as
quedas, o que levou, a cura e os combos de todos), a peça não existe naquele lugar. As partes:

- `mapa`: cada peça de cada talento, pedra, variação e escolha única em cada lugar (a Arena, a defesa, o evento, o covil e a
  Reunião): em quantas lutas ela muda alguma coisa. "fora": nem chega à ficha que o chefão lê (`petfighter.as_brawler`);
  "0": chega, mas a ocasião dela não veio. A linha "a habilidade" é só o que os graus dele dão a ela (`petskills.FEED`). Os
  nós de atributo ficam (são pontos de força, valem em todo lugar).
- `pontos`: os pontos da árvore cheia de cada build pelo que fazem contra chefão (pede o `mapa` na mesma rodada).
- `peso`: o quanto cada talento vale contra os chefões: o dano, as quedas e o que levou, com ele ÷ sem ele.
- `campos`: os efeitos do jogo (`petpower.NO_MOD`) que não chegam à ficha do chefão, e quem os tem: os talentos, as escolhas,
  os lendários, os conjuntos e os únicos. Não luta: sai em segundos.

O bichinho é o da régua equilibrada (a árvore da build no nível, todo lendário, o conjunto fechado). Uma build nos três lugares
de chefão leva perto de um minuto com três processos; a Arena é a parte lenta.

    uv run python scripts/bichinho_talentos_chefoes.py campos
    uv run python scripts/bichinho_talentos_chefoes.py mapa pontos --builds arcano --lugares evento,covil,reuniao --procs 3
    uv run python scripts/bichinho_talentos_chefoes.py peso --builds tanque --lugares evento,covil,reuniao --sementes 4
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]

import arena_balance as AB  # noqa: E402
import bichinho_chefoes_habilidades as H  # noqa: E402
import bichinho_equilibrio as EQ  # noqa: E402
import bichinho_muro as MU  # noqa: E402
from cardline import petarena, petdefense, petgear, petpower, petreunion as R, petskills, pettalents, petunique  # noqa: E402

BUILDS = ("golpe", "arcano", "tanque", "suporte")
FIELDS = ("arena", "defesa", "evento", "covil", "reuniao")
BOSS_FIELDS = ("evento", "covil", "reuniao")
PLACES = tuple(p for p in petdefense.BOSSES if p in R.ROLE_OF)
WAVES = ("praca", "dunas", "geleira", "forte")  # a defesa: o descampado, a casca, o frio e o forte (o posto fixo)
ELEMENT = "mare"
_FEED = petskills.FEED
_SPEC_AT = pettalents.spec_at
_PATH_OF = dict(petpower.PATH_OF)
MUTE: list = [None, None]  # a peça calada nesta luta: (o talento ou a escolha, o efeito; None: todos os dele)
_KITS: dict = {}
_GRADES: dict = {}


def spec_of(build: str, level: int, element: str = ELEMENT) -> dict:
    """O bichinho da régua equilibrada (`bichinho_equilibrio.cell`): a árvore da build, todo lendário e o conjunto fechado."""
    return EQ.cell(build, element, level, None if build == "suporte" else "tipo")


def _spec_at(key: str, rank: int, variant: str | None = None) -> dict:
    out = _SPEC_AT(key, rank, variant)
    return {k: v for k, v in out.items() if MUTE[1] not in (k, None)} if key == MUTE[0] else out


def mute(key: str | None, piece: str | None) -> None:
    """Cala uma peça do talento (`pettalents.spec_at`) ou da escolha única (`petpower.PATH_OF`) nas próximas lutas."""
    MUTE[:] = key, piece
    pettalents.spec_at = _spec_at
    petpower.PATH_OF.update(_PATH_OF)
    if key in _PATH_OF:
        at, spec = _PATH_OF[key]
        petpower.PATH_OF[key] = at, dict(spec, mod={k: v for k, v in spec["mod"].items() if piece not in (k, None)})


NAMES = {  # as peças sem frase própria em `petpower._phrases`
    "haste": "a pressa: o ritmo do golpe", "crit_band": "a faixa do crítico mais larga", "far": "o alcance do golpe",
    "reach_band": "a faixa do alcance mais larga", "atirador": "escolhe o mais frágil, sem ser chamado", "caster": "a garra enche mais depressa",
    "spread": "o poder pega mais um alvo", "lives": "as vidas da casa (na luta, vida)"}


def phrase(piece: str, value: float) -> str:
    return ", ".join(petpower._phrases({piece: value})) or NAMES.get(piece) or "a ajuda ao amigo"


def cost(piece: str, value: float) -> bool:
    """A peça é o preço do talento (a vida menor da Sobrecarga, o ritmo menor da Muralha), e não o que ele promete."""
    return value < 1 if piece in petpower.MULT else value > 0 if piece == "every" else value < 0


def without(spec: dict, key: str) -> dict:
    """O mesmo bichinho sem o talento (ou a pedra); os nós de atributo dele continuam."""
    return dict(spec, talents=tuple(k for k in spec["talents"] if k != key))


def with_variant(spec: dict, key: str, variant: str) -> dict:
    tree = spec["talent_tree"]
    return dict(spec, talent_tree=tree | {"variants": tree["variants"] | {key: variant}})


def room(field: str, build: str, spec: dict, level: int) -> list[dict]:
    """Quem luta: ele sozinho no evento e no covil; com um de cada outra build na Reunião. O suporte sempre leva os três."""
    if field not in ("reuniao", "defesa") and build != "suporte":
        return [spec]
    return [spec] + [_KITS.setdefault((b, level), spec_of(b, level)) for b in BUILDS if b != build and b != "suporte"]


def lair_grade(build: str, level: int, place: str) -> int:
    """O grau do covil em que o dano por segundo da build é o que derruba a vida do grau (`petreunion.lair_ref`). Sai da ficha
    cheia, e não da que está em teste: o chefão tem de ser o mesmo com e sem o talento."""
    if (build, level, place) not in _GRADES:
        who = "golpe" if build == "suporte" else build
        dps = R.dps(R.brawler(*AB.make(**dict(spec_of(who, level), seed=11)), AB.NOW, place, False, "covil"))
        lo, hi = 1, 9_000
        while hi - lo > 1:
            mid = (lo + hi) // 2
            lo, hi = (mid, hi) if R.lair_ref(mid)["dps"] <= dps else (lo, mid)
        _GRADES[build, level, place] = lo
    return _GRADES[build, level, place]


def arena(specs: list[dict], k: int, hunt: bool, mine) -> dict:
    """Uma luta da Arena (`arena_balance.fight`) em que só a ficha do primeiro se faz com a peça calada."""
    now = AB.NOW + k * 3 * 3600
    team = [mine(lambda: petarena.fighter(*AB.make(**s), now)) if n == 0 else petarena.fighter(*AB.make(**s), now) for n, s in enumerate(specs)]
    winners, rp = petarena.brawl(team, petarena.pacts(team, k, (0, 1) if hunt else None), now, k, petarena.TIME, last=True, hunt=hunt)
    return {"winners": winners} | {key: rp[key] for key in ("time", "shots", "powers", "fx", "downs", "hp")}


def fights(job) -> list[dict]:
    """As lutas de um bichinho num lugar: o que se compara (`sig`) e o que se mede (o dano, as quedas, o que levou, o do time)."""
    field, build, spec, level, seeds, feed, hush = job
    petskills.FEED = _FEED
    mute(None, None)
    grades = {p: lair_grade(build, level, p) for p in PLACES} if field == "covil" else {}  # o chefão e os outros da sala são os
    out = []  # mesmos com e sem a peça: só a ficha dele (`mine`) se faz com ela calada

    def mine(make):
        petskills.FEED = _FEED if feed else {}
        mute(*hush)
        try:
            return make()
        finally:
            petskills.FEED = _FEED
            mute(None, None)
    if field == "arena":
        rivals = [_KITS.setdefault((b, level), spec_of(b, level)) for b in BUILDS[:3]]
        for k in range(seeds):
            for n, r in enumerate(rivals[:2]):  # os duelos, e a arena de seis (os alvos a mais, a Provocação, o amigo)
                res = arena([dict(spec, seed=11), dict(r, seed=500 + n)], 10 * k + n, True, mine)
                out.append({"sig": _sig(res), "dano": 1.0, "quedas": 0.0, "levou": 1.0, "time": 1.0})
            six = [dict(spec, seed=11)] + [dict(rivals[n % 3], seed=600 + n) for n in range(5)]
            out.append({"sig": _sig(arena(six, 100 + k, False, mine)), "dano": 1.0, "quedas": 0.0, "levou": 1.0, "time": 1.0})
        return out
    if field == "defesa":
        for place in WAVES:
            one = lambda n, s: MU.fighter(*AB.make(**dict(s, seed=11 + 20 * n)), AB.NOW, place)  # noqa: E731
            team = [mine(lambda: one(n, s)) if n == 0 else one(n, s) for n, s in enumerate(room(field, build, spec, level))]
            for lone in ([team[:1]] if build != "suporte" else []) + [team]:
                for k in range(seeds):
                    res = petdefense.simulate(place, int(level * (2.0 + .3 * len(lone))), lone, record=True, seed=f"talentos:{place}:{k}")
                    out.append({"sig": _sig(res), "dano": 1.0, "quedas": 0.0, "levou": 1.0, "time": 1.0})
        return out
    for place in PLACES:
        team, event, bros, me = [], None, None, 0
        for n, s in enumerate(room(field, build, spec, level)):
            made = AB.make(**dict(s, seed=11 + 20 * n))
            one = lambda: R.brawler(*made, AB.NOW, place, field == "evento", "covil" if field == "covil" else "chefoes")  # noqa: E731
            p = (mine(one) if n == 0 else one()) | {"awake": True, "auto_k": n % 3}
            team.append(p | ({"tame": R.tame(p)} if field == "reuniao" else {}))
        if field == "reuniao":
            bros, me = H.brothers(place, "reuniao")
        else:
            bros, me = H.brothers(place, "evento")
            ref = R.lair_ref(grades[place]) if field == "covil" else None
            event = R.solo_event(place, {"keys": []}, 1, False, ref)
        for k in range(seeds):
            res = R.fight([dict(p) for p in team], [me] * len(team), [False] * len(team), [dict(b) for b in bros], f"talentos:{field}:{place}:{k}", 1.0, event=event)
            him = res["pets"][0]
            out.append({"sig": _sig({"pets": res["pets"], "net": res["net"]}), "dano": sum(d * n for d, n in zip(him["dealt"], res["net"])),
                        "quedas": him["falls"], "levou": him["taken"], "time": sum(d * n for p in res["pets"] for d, n in zip(p["dealt"], res["net"])),
                        "quedas_time": sum(p["falls"] for p in res["pets"]), "place": place})
    return out


def _sig(res) -> str:
    """Tudo o que a luta devolveu, menos a ficha de quem entrou (o talento tirado muda a ficha, não a luta)."""
    def clean(x):
        if isinstance(x, dict):
            return {str(k): clean(v) for k, v in sorted(x.items(), key=lambda kv: str(kv[0])) if k not in ("mind", "hp_max", "posts", "team", "fighters", "talents")}
        if isinstance(x, (list, tuple)):
            return [clean(v) for v in x]
        return round(x, 6) if isinstance(x, float) else x if isinstance(x, (int, str, bool, type(None))) else str(type(x))
    return json.dumps(clean(res), sort_keys=True)


def cases(builds, level: int) -> list[tuple]:
    """(a build, o nome, o jeito, a ficha com ele, a ficha sem ele): os talentos e as pedras da árvore cheia, o talento de cada
    elemento, as variações e as escolhas únicas (só ela, contra nenhuma)."""
    out = []
    for b in builds:
        base = spec_of(b, level)
        for key in dict.fromkeys(base["talents"]):
            if petpower.TALENTS[key]["build"] == b and not petpower.TALENTS[key].get("element"):
                out.append((b, key, "pedra" if key in petskills.STONES else "talento", base, without(base, key)))
        if b == "arcano":
            for el, key in AB.ELEMENT_TALENT.items():
                mine = spec_of(b, level, el)
                out.append((b, key, "elemento", mine, without(mine, key)))
        for key, options in pettalents.VARIANTS.items():
            if petpower.TALENTS[key]["build"] == b and base["talents"].count(key) == 5:
                other = tuple(options)[1]
                out.append((b, f"{key}:{other}", "variação", with_variant(base, key, other), without(base, key)))
        bare = dict(base, paths=())
        open_ = pettalents.unlocked_paths(AB.make(**dict(base, seed=11))[1])  # uma escolha por caminho fechado
        for at, menu in petpower.PATHS.items():
            for key, spec in menu["options"].items():
                if at in open_ and spec.get("build", "golpe") == b:
                    out.append((b, key, "escolha", dict(base, paths=tuple(key if 10 * (i + 1) == at else None for i in range(6))), bare))
    return out


def label(key: str) -> str:
    name, _, variant = key.partition(":")
    if variant:
        return pettalents.VARIANTS[name][variant][0]
    return (petpower.TALENTS.get(name) or petpower.PATH_OF[name][1])["label"]


def pieces(key: str, spec: dict) -> dict:
    """Os efeitos do talento no grau em que ele está na ficha (ou os da escolha única)."""
    name, _, variant = key.partition(":")
    if name in _PATH_OF:
        return dict(_PATH_OF[name][1]["mod"])
    ranks = spec["talents"].count(name)
    return {k: v for k, v in _SPEC_AT(name, ranks, variant or spec["talent_tree"]["variants"].get(name)).items() if v != petpower.NO_MOD.get(k)}


def reaches(build: str, spec: dict, level: int, key: str, piece: str) -> bool:
    """A peça muda algum número da ficha que a luta de chefão lê (`petreunion.brawler`), sem contar a habilidade."""
    def sheet(*hush) -> str:
        petskills.FEED = {}
        mute(*hush)
        out = R.brawler(*AB.make(**dict(spec, seed=11)), AB.NOW, PLACES[0], False)
        petskills.FEED = _FEED
        mute(None, None)
        return json.dumps({k: v for k, v in out.items() if k != "mind"}, sort_keys=True, default=str)
    return sheet(None, None) != sheet(key.partition(":")[0], piece)


def part_mapa(pool, a) -> dict:
    todo, jobs, rows = cases(a.builds, a.nivel), [], []
    for b, key, kind, yes, _ in todo:
        name = key.partition(":")[0]
        for field in a.lugares:
            jobs.append((field, b, yes, a.nivel, a.sementes, False, (None, None)))
            jobs += [(field, b, yes, a.nivel, a.sementes, False, (name, piece)) for piece in pieces(key, yes)]
            if kind == "talento" and field in BOSS_FIELDS:  # só o que ele dá à habilidade: as peças dele caladas nos dois lados
                jobs += [(field, b, dict(yes, skill=k), a.nivel, 1, feed, (name, None)) for k in petskills.menu(b)
                         if any(f[0] == name for f in _FEED.get(k, ())) for feed in (True, False)]
    got = iter(pool.map(fights, jobs, chunksize=1))
    for b, key, kind, yes, _ in todo:
        name, mine = key.partition(":")[0], pieces(key, yes)
        cells, fed = {p: {} for p in mine}, {}
        for field in a.lugares:
            base = next(got)
            for piece in mine:
                cells[piece][field] = (sum(x["sig"] != y["sig"] for x, y in zip(base, next(got))), len(base))
            if kind == "talento" and field in BOSS_FIELDS:
                for k in petskills.menu(b):
                    if any(f[0] == name for f in _FEED.get(k, ())):
                        x, y = next(got), next(got)
                        fed.setdefault(k, {})[field] = (sum(p["sig"] != q["sig"] for p, q in zip(x, y)), len(x))
        for piece, value in mine.items():
            rows.append({"build": b, "key": key, "kind": kind, "piece": piece, "value": round(value, 4), "cost": cost(piece, value),
                         "ficha": reaches(b, yes, a.nivel, key, piece), "em": cells[piece]})
        rows += [{"build": b, "key": key, "kind": kind, "piece": f"habilidade:{k}", "value": None, "cost": False, "ficha": True, "em": v} for k, v in fed.items()]
    for b in a.builds:
        print(f"\n== {b}, nível {a.nivel}: as lutas em que cada peça muda alguma coisa (o preço do talento entre parênteses)")
        print(f"   {'':26}{'':42}" + "".join(f"{f:>9}" for f in a.lugares))
        last = None
        for r in (r for r in rows if r["build"] == b):
            if r["value"] is None:
                text = f"a habilidade {petskills.SKILLS[r['piece'].partition(':')[2]]['label']}"
            else:
                text = phrase(r["piece"], r["value"])
                text = f"({text})" if r["cost"] else text
            head = f"{label(r['key'])[:18]} [{r['kind'][:3]}]" if r["key"] != last else ""
            last = r["key"]
            print(f"   {head:26}{text[:41]:42}" + "".join(
                f"{'' if f not in r['em'] else 'fora' if f in BOSS_FIELDS and not r['ficha'] and not r['em'][f][0] else f'{r["em"][f][0]}/{r["em"][f][1]}':>9}" for f in a.lugares))
    return rows


def verdict(rows: list[dict]) -> str:
    """O que um talento faz contra chefão, pelas peças dele: "vale", "em parte", "só pela habilidade", "só cobra" ou "nada"."""
    works = lambda r: any(r["em"].get(f, (0,))[0] for f in BOSS_FIELDS)  # noqa: E731
    gains = [r for r in rows if not r["cost"] and r["value"] is not None]
    good = [r for r in gains if works(r)]
    if good:
        return "vale" if len(good) == len(gains) else "em parte"
    if any(works(r) for r in rows if r["cost"]):
        return "só cobra"
    return "só pela habilidade" if any(works(r) for r in rows if r["value"] is None) else "nada"


def part_pontos(a, rows: list[dict]) -> None:
    order = ("vale", "em parte", "só pela habilidade", "nada", "só cobra")
    print(f"\n== os pontos da árvore cheia no nível {a.nivel} (os graus e as pedras, sem os nós de atributo), pelo que fazem contra chefão")
    for b in a.builds:
        base, tally, names = spec_of(b, a.nivel), dict.fromkeys(order, 0), {o: [] for o in order}
        for key in dict.fromkeys(base["talents"]):
            mine = [r for r in rows if r["build"] == b and r["key"] == key]
            if mine:
                v = verdict(mine)
                tally[v] += petskills.STONE_COST if key in petskills.STONES else base["talents"].count(key)
                names[v].append(label(key))
        total = max(1, sum(tally.values()))
        print(f"   {b:8} {total} pontos: " + " · ".join(f"{o} {tally[o]} ({100 * tally[o] / total:.0f}%): {', '.join(names[o])}" for o in order if tally[o]))
        for kind in ("elemento", "variação", "escolha"):
            by: dict = {}
            for key in dict.fromkeys(r["key"] for r in rows if r["build"] == b and r["kind"] == kind):
                by.setdefault(verdict([r for r in rows if r["build"] == b and r["key"] == key]), []).append(label(key))
            if by:
                print(f"            {kind}: " + " · ".join(f"{o}: {', '.join(by[o])}" for o in order if o in by))


def part_peso(pool, a) -> dict:
    todo = cases(a.builds, a.nivel)
    fields = [f for f in a.lugares if f in BOSS_FIELDS]
    jobs = [(f, b, s, a.nivel, a.sementes, True, (None, None)) for b, _, _, yes, no in todo for f in fields for s in (yes, no)]
    got, out, last = iter(pool.map(fights, jobs, chunksize=1)), {}, None
    for b, key, kind, _, _ in todo:
        if b != last:
            last = b
            print(f"\n== {b}, nível {a.nivel}: o peso contra os chefões, com ÷ sem (o dano dele, o que levou e as quedas a mais por rodada; na sala e no suporte, o time)")
            print(f"   {'':34}" + "".join(f"{f:^32}" for f in fields))
        row = ""
        for f in fields:
            yes, no = next(got), next(got)
            r = {k: sum(x[k] for x in yes) / max(1e-9, sum(x[k] for x in no)) for k in ("dano", "levou", "time")}
            falls = {k: statistics.mean(x[k] for x in yes) - statistics.mean(x[k] for x in no) for k in ("quedas", "quedas_time")}
            out[f"{b}/{key}|{f}"] = {k: round(v, 4) for k, v in r.items()} | {k: round(v, 3) for k, v in falls.items()}
            if b == "suporte":  # o que ele faz aparece nos amigos: o dano e as quedas do time
                row += f"  time ×{r['time']:.2f} quedas {falls['quedas_time']:+.2f}      "
            else:
                row += f"  ×{r['dano']:.2f} levou ×{r['levou']:.2f} {falls['quedas']:+.2f}" + (f" time ×{r['time']:.2f}" if f == "reuniao" else "")
        print(f"   {label(key)[:22]:23}{kind:10}{row}")
    return out


def lost_fields(level: int = 400) -> list[str]:
    """Os efeitos do jogo que não mudam nenhum número da ficha que o chefão lê, em nenhuma build (cada um posto no primeiro
    talento da árvore e comparado com a ficha de sempre)."""
    def sheet(b: str) -> str:
        out = R.brawler(*AB.make(**dict(spec_of(b, level), seed=11)), AB.NOW, PLACES[0], False)
        return json.dumps({k: v for k, v in out.items() if k != "mind"}, sort_keys=True, default=str)
    usual, lost = {b: sheet(b) for b in BUILDS}, []
    first = {b: spec_of(b, level)["talents"][0] for b in BUILDS}
    for field, zero in petpower.NO_MOD.items():
        def put(key: str, rank: int, variant: str | None = None) -> dict:
            out = dict(_SPEC_AT(key, rank, variant))
            if key in first.values():
                out[field] = out.get(field, 1.0) * 1.3 if field in petpower.MULT else out.get(field, zero) + (1 if isinstance(zero, int) else .2)
            return out
        pettalents.spec_at = put
        try:
            if all(sheet(b) == usual[b] for b in BUILDS):
                lost.append(field)
        finally:
            pettalents.spec_at = _SPEC_AT
    return lost


def part_campos(a) -> dict:
    lost = lost_fields(a.nivel)
    owners = [("pedra" if k in petskills.STONES else "talento", petpower.TALENTS[k]["label"], petpower.TALENTS[k].get("build", ""), _SPEC_AT(k, 1 if k in petskills.STONES else 5)) for k in petskills.ORDER["golpe"]
              + petskills.ORDER["arcano"] + petskills.ORDER["tanque"][:8] + petskills.ORDER["suporte"] + tuple(AB.ELEMENT_TALENT.values()) if k in petpower.TALENTS]
    owners += [("escolha", o["label"], f"nível {at}", o["mod"]) for at, m in petpower.PATHS.items() for o in m["options"].values()]
    for kind, table in (("lendário", petgear.EFFECTS), ("relíquia", petgear.RELICS)):
        owners += [(kind, v["label"], v.get("build", ""), v["mod"]) for v in table.values() if v.get("mod")]
    owners += [("conjunto", f"{v['label']}, {n} peças", v["build"], mod) for v in petgear.SETS.values() for n, mod in v["bonus"].items()]
    for v in petunique.UNIQUES.values():
        owners += [("único", v["label"], v["build"], v["mod"]), ("único, contra chefão", v["label"], v["build"], v["ctx"].get("pvm", {})),
                   ("único, ressonância", v["label"], v["build"], v.get("res", {}))]
    print(f"\n== os {len(lost)} efeitos que não chegam à ficha do chefão, de {len(petpower.NO_MOD)}: {', '.join(lost)}")
    out = {"campos": lost, "quem": []}
    for kind, name, who, mod in owners:
        gains = {k: v for k, v in mod.items() if v != petpower.NO_MOD.get(k)}
        bad = [k for k in gains if k in lost]
        if bad:
            whole = all(k in lost or cost(k, v) for k, v in gains.items())
            out["quem"].append({"tipo": kind, "nome": name, "de": who, "perde": bad, "tudo": whole})
            print(f"   {kind:21}{name[:34]:35}{who:10}{'perde tudo ' if whole else 'perde parte'}  " + ", ".join(phrase(k, gains[k]) for k in bad))
    return out


def _start(opts: dict) -> None:
    import os
    os.nice(15)
    EQ._install(opts)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("partes", nargs="+", choices=("mapa", "peso", "pontos", "campos"))
    p.add_argument("--nivel", type=int, default=400)
    p.add_argument("--sementes", type=int, default=2)
    p.add_argument("--builds", default=",".join(BUILDS), type=lambda s: tuple(s.split(",")))
    p.add_argument("--lugares", default=",".join(FIELDS), type=lambda s: tuple(s.split(",")))
    p.add_argument("--procs", type=int, default=8)
    p.add_argument("--saida")
    a = p.parse_args()
    if "pontos" in a.partes and "mapa" not in a.partes:
        p.error("os pontos saem do mapa: peça os dois na mesma rodada")
    opts, out = {"lever": {}, "v2": True}, {}
    EQ._install(opts)
    if "campos" in a.partes:
        out["campos"] = part_campos(a)
    with ProcessPoolExecutor(a.procs, initializer=_start, initargs=(opts,)) as pool:
        if "mapa" in a.partes:
            out["mapa"] = part_mapa(pool, a)
        if "pontos" in a.partes:
            part_pontos(a, out["mapa"])
        if "peso" in a.partes:
            out["peso"] = part_peso(pool, a)
    if a.saida:
        Path(a.saida).write_text(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
