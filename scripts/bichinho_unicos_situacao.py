"""Onde cada item único ganha e onde perde: a régua do critério do dono para os lendários (a issue #14, 25/12/2026:
"lendários únicos não deveriam ser slot obrigatório; são para situações específicas e build"). Não toca no banco.

    PYTHONPATH=. python scripts/bichinho_unicos_situacao.py                      # os 20 de antes, em todas as situações
    PYTHONPATH=. python scripts/bichinho_unicos_situacao.py --novos --vestidos --bruto --elementos mare+folha,brasa+raio \
        --elementos-deles sombra+mare,folha+rocha      # os dez de 29/12/2026 no lugar da peça de sempre, contra rivais vestidos
    PYTHONPATH=. python scripts/bichinho_unicos_situacao.py --so raiz_antiga,capa_kraken --lutas 24
    PYTHONPATH=. python scripts/bichinho_unicos_situacao.py --partes duelo --niveis 120,400 --saida /tmp/u.json

O modelo é o da régua equilibrada (`bichinho_equilibrio`): o mesmo nível, as mesmas forças, a árvore da build, as seis peças
lendárias do conjunto do tipo dela e a pedra do elemento dele (então a ressonância está ligada). Duas diferenças: **todo item
entra sem efeito** (na régua equilibrada cada um sorteia um dos lendários antigos), e só o lugar do único muda. A base é o mesmo
bichinho com aquele lugar sem efeito, na mesma luta e com a mesma sorte: o que a tabela mostra é o efeito, e não o item.

As situações:
- `duelo`: um contra um contra cada build (nos elementos pedidos), em pontos de vitória a mais que a base;
- `muro`: os níveis a mais na defesa, sozinho, sem os degraus (`--levas` escolhe o jeito da leva: `nenhum`, `regenera`...);
- `defesa`: as rodadas perto do muro da base (3, 10, 25 e 60 níveis abaixo), nos `--lugares` e nas `--levas`: o muro, quantas
  passam, quantos monstrinhos escapam e o tempo;
- `seis` e `ciclo`: a arena com mais cinco (até sobrar um, e a de verdade, com volta e placar), em vezes a média da rodada;
- `chefoes`: o dano no chefão de evento (nivelado), em vezes a base, na média dos doze, e o melhor e o pior.

Um único bom ganha numa coluna e fica perto do zero, ou perde, nas outras. O que ganha em todas é melhoria geral, e não peça de
build. `--generico` põe na tabela os efeitos comuns dos épicos, para comparar: o único precisa fazer o que eles não fazem. Os dez de
29/12/2026 (`--novos`, `petunique.TRADES`) ganham num lugar e pagam nos outros de propósito: olhe a linha inteira.

`--troca` experimenta outro número numa peça sem mexer no catálogo, e `--extra` uma peça que ainda não existe, com as regras de
`petpower.NO_MOD` no número final.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import arena_balance as AB  # noqa: E402
import bichinho_equilibrio as EQ  # noqa: E402

from cardline import petdefense, petgear, petunique  # noqa: E402

FOES = ("tanque", "golpe", "arcano")
GENERIC = {"golpe": ("furia", "afiado", "corte", "mira"), "arcano": ("foco_arcano", "ressoar", "eco"), "tanque": ("couro", "espinho", "geada")}
HOJE = {  # os seis únicos de cada build que já existem: um por lugar do corpo (os óculos do arcano e as botas do golpe têm dois)
    "tanque": ("elmo_montanha", "viseira_abismo", "capa_kraken", "raiz_antiga", "bracadeiras_golem", "botas_carapaca"),
    "golpe": ("gorro_geleira", "oculos_grifo", "veu_lua", "colar_lascas", "punhos_magma", "sandalias_vento"),
    "arcano": ("coroa_cinzas", "olho_tempestade", "cachecol_musgo", "medalha_eclipse", "luvas_tremor", "sandalias_mare")}
OPTS: dict = {}


SKILL_OF = {"casca_tartaruga": "carapaca"}  # a peça que só faz sentido com uma habilidade (a base luta com a mesma)


def catalog(extra: dict | None, swap: dict | None) -> None:
    """As peças de `--extra` no catálogo e os números de `--troca`, só neste processo: o jogo não vê."""
    for key, (kind, build, mod) in (extra or {}).items():
        petunique.UNIQUES[key] = {"label": key, "kind": kind, "shape": 0, "element": "folha", "build": build, "k": 1,
                                  "colors": ("#000",) * 4, "lore": "", "mod": mod, "ctx": {}, "res": {}}
    for key, (ctx, mod) in ((k.partition("@")[0], (k.partition("@")[2], m)) for k, m in (swap or {}).items()):
        u = petunique.UNIQUES[key]
        petunique.UNIQUES[key] = u | ({"mod": u["mod"] | mod} if not ctx else {"res": mod} if ctx == "res" else {"ctx": u["ctx"] | {ctx: u["ctx"].get(ctx, {}) | mod}})


def install(opts: dict) -> None:
    EQ._install({"v2": True} | opts)  # a árvore que está no ar (a v2, com as pedras-chave), e não a de antes de 21/12/2026
    OPTS.update(opts)
    catalog(opts.get("extra"), opts.get("troca"))
    plain = AB.make

    def bare(seed: int, **kw):
        worn = kw.pop("worn", None)  # {tipo: efeito}: o único (ou o efeito comum) de cada lugar; o resto, sem efeito
        row, st, items = plain(seed, **kw)
        for it in items:
            if it["kind"] in petgear.KINDS:
                it["effect"] = (worn or {}).get(it["kind"], "nenhum")
        return row, st, items

    AB.make = bare


def build_cell(build: str, element: str, level: int, worn: dict | None = None) -> dict:
    """A célula da régua; em `worn`, o que ela veste (`{tipo: efeito}`) e, nas chaves `skill` e `second`, a habilidade e o
    segundo elemento (o elemento "a+b" também dá o par)."""
    worn = dict(worn or {})
    skill, second = worn.pop("skill", None), worn.pop("second", None)
    element, _, pair = element.partition("+")
    second = pair or second
    if build == "suporte":  # a régua equilibrada só tem as três builds do triângulo
        from cardline import petskills
        spec = dict(level=level, gear=(EQ.gear_level(level), "lendario"), gearset="bosque", **petskills.tree_kit(build, level, element))
        spec |= {"skill": skill} if skill else {}
    else:
        spec = EQ.cell(build, element, level, skill=skill)
    if second and second != element:
        spec["element2"] = second
    return dict(spec, worn=worn) if worn else spec


def full_dress(build: str) -> dict:
    """Os seis únicos de hoje da build, `{tipo: chave}`: a base de `--vestidos`."""
    return {petunique.UNIQUES[k]["kind"]: k for k in HOJE.get(build, ())}


def slot_of(key: str, build: str) -> str:
    return petunique.UNIQUES[key]["kind"] if key in petunique.UNIQUES else "amuleto"


def _duel(job):
    a, b, k = job
    specs = [b, a] if k % 2 else [a, b]
    r = AB.fight(specs, k)["winners"]
    mine, other = (1, 0) if k % 2 else (0, 1)
    return (mine in r) - (other in r)


def _wall(job):
    spec, leva, place = job
    import bichinho_muro as MU
    EQ._levas(leva)
    r, st, it = AB.make(**dict(spec, seed=7))
    return MU.wall(place, MU.fighter(r, st, it, AB.NOW, place))


def _six(job):
    """Uma rodada da arena de verdade (com volta e placar) ou até sobrar um: ele e mais cinco células sorteadas. Devolve os
    pontos dele em vezes a média da rodada (`ciclo`), ou se ele ficou por último, em vezes o esperado (`seis`), e os abates."""
    spec, others, k, level, mode, slot = job
    picks = list(others)
    picks.insert(slot, ("ele", spec))
    rec = EQ._arena((picks, k, level, mode, 700_000))
    if mode == "seis":
        return 6.0 * (rec["w"] == slot), sum(k_[0] == slot for k_ in rec["k"])
    return rec["p"][slot] / max(1e-9, statistics.mean(rec["p"])), sum(k_[0] == slot for k_ in rec["k"])


def relation(pair: str, place: str) -> str:
    """O que o par dele é para o elemento de um mapa (perto de três em cada quatro monstrinhos são do elemento do lugar)."""
    from cardline import pet
    home = (petdefense.BOSSES.get(place) or {}).get("element")
    one, _, two = pair.partition("+")
    if not home:
        return "a Praça (misturada)"
    if one == home:
        return "a casa dele (o protegido barra)"
    if two == home:
        return "a casa do segundo elemento"
    if two and pet.edge(two, home) > 0:
        return "o segundo vence o mapa"
    if pet.edge(one, home) > 0:
        return "o principal vence o mapa"
    return "o mapa vence o principal" if pet.edge(one, home) < 0 else "nem um nem outro"


BACKS = (3, 10, 25, 60)  # quantos níveis abaixo do muro da base cada rodada da defesa é jogada: onde a luta dura


def _field(job):
    """A defesa de verdade, perto do muro da base (o mesmo nível para a base e a peça): o muro dele, e por rodada se passou, quantos
    escaparam, o tempo, as quedas e os abates."""
    spec, plain, place, leva, seed = job
    import bichinho_muro as MU
    EQ._levas(leva)

    def tower(x):
        r, st, it = AB.make(**dict(x, seed=7 + seed))
        return MU.fighter(r, st, it, AB.NOW, place)

    wall, mine = MU.wall(place, tower(plain)), tower(spec)
    out = []
    for back in BACKS:
        r = petdefense.simulate(place, max(1, wall - back), [mine])
        out.append((r["passed"], r["leaks"], r["time"], r["kills"]))
    return wall, MU.wall(place, mine), out


def _boss(job):
    import bichinho_chefoes_habilidades as H
    from cardline import petreunion as R
    place, spec, seeds = job
    r, st, it = AB.make(**dict(spec, seed=11))
    p = R.brawler(r, st, it, AB.NOW, place, True) | {"awake": True, "auto_k": 0}
    got = H.run(place, "evento", [p], (0,), seeds)
    return got[0][0], got[1][0]


def base_of(build: str, worn: dict) -> str:
    """O nome da base de uma linha: a build e, quando a peça é de uma habilidade, a mesma habilidade sem a peça."""
    return f"base:{build}" + (f"/{worn['skill']}" if (worn or {}).get("skill") else "")


def measure(pool, rows, a) -> dict:
    """Cada linha é (o nome, a build, o que veste). Devolve, por linha e nível, as três partes, a base ao lado."""
    out: dict = {}
    for level in a.niveis:
        dressed = lambda b: full_dress(b) if a.vestidos else {}  # noqa: E731
        full = [(base_of(b, w), b, {**dressed(b), **a.junto, **({"skill": w["skill"]} if w.get("skill") else {})}) for b, w in
                {base_of(b, w): (b, w) for _, b, w in rows}.values()]
        full += [(n_, b, {**dressed(b), **a.junto, **(w or {})}) for n_, b, w in rows]
        if "duelo" in a.partes:
            jobs, keys = [], []
            for name, b, worn in full:
                for fi, foe in enumerate(a.contra):
                    for ei, e in enumerate(a.elementos):
                        for oi, o in enumerate(a.elementos_deles or (e,)):
                            for k in range(a.lutas):
                                seed = 1_000 * (fi + 1) + 97 * ei + 31 * oi + 7 * k + 5_000_000 * a.semente  # a mesma sorte para a base e o único
                                jobs.append((dict(build_cell(b, e, level, worn), seed=seed), dict(build_cell(foe, o, level, {**dressed(foe), **a.deles}), seed=seed + 1), k))
                                keys.append((name, foe, e))
            got = list(pool.map(_duel, jobs, chunksize=4))
            acc: dict = {}
            for key, w in zip(keys, got):
                acc.setdefault(key, []).append((w + 1) / 2)
            for (name, foe, e), ws in acc.items():
                got_ = out.setdefault(name, {}).setdefault(str(level), {})
                got_.setdefault("por", {}).setdefault(e, {})[foe] = round(statistics.mean(ws), 4)
                got_[f"duelo:{foe}"] = round(statistics.mean(w for (n_, f_, _), xs in acc.items() if (n_, f_) == (name, foe) for w in xs), 4)
        if "muro" in a.partes:
            jobs = [(build_cell(b, a.elementos[0], level, worn), leva, a.lugar) for _, b, worn in full for leva in a.levas]
            got = list(pool.map(_wall, jobs, chunksize=1))
            for i, (name, _, _) in enumerate(full):
                for j, leva in enumerate(a.levas):
                    out.setdefault(name, {}).setdefault(str(level), {})[f"muro:{leva}"] = got[i * len(a.levas) + j]
        if "defesa" in a.partes:
            plain = {name: w for name, _, w in full if name.startswith("base:")}
            spots = [(e, pl, lv, k) for e in a.elementos[:a.elementos_defesa] for pl in a.lugares for lv in a.levas for k in range(a.sementes)]
            jobs = [(build_cell(b, e, level, worn), build_cell(b, e, level, plain.get(base_of(b, worn))), pl, lv, k) for _, b, worn in full for e, pl, lv, k in spots]
            got = list(pool.map(_field, jobs, chunksize=1))
            for i, (name, _, _) in enumerate(full):
                xs = got[i * len(spots):(i + 1) * len(spots)]
                rounds = [o for x in xs for o in x[2]]
                by = out.setdefault(name, {}).setdefault(str(level), {}).setdefault("mapa", {})
                for (e, pl, _, _), x in zip(spots, xs):
                    by.setdefault(relation(e, pl), []).append((x[1] - x[0], statistics.mean(o[0] for o in x[2]), statistics.mean(o[1] for o in x[2])))
                out.setdefault(name, {}).setdefault(str(level), {})["defesa"] = {
                    "muro": round(statistics.mean(x[1] - x[0] for x in xs), 1), "passa": round(statistics.mean(o[0] for o in rounds), 3),
                    "escapam": round(statistics.mean(o[1] for o in rounds), 1), "tempo": round(statistics.mean(o[2] for o in rounds), 1)}
        for mode in [x for x in ("seis", "ciclo") if x in a.partes]:
            rng = random.Random(level * 1000 + a.semente)
            cells = EQ.cells(level)
            tables = [(rng.sample(cells, 5), rng.randrange(6)) for _ in range(a.rodadas)]
            jobs = [(build_cell(b, a.elementos[k % len(a.elementos)], level, worn), others, k, level, mode, slot)
                    for _, b, worn in full for k, (others, slot) in enumerate(tables)]
            got = list(pool.map(_six, jobs, chunksize=2))
            for i, (name, _, _) in enumerate(full):
                xs = got[i * a.rodadas:(i + 1) * a.rodadas]
                out.setdefault(name, {}).setdefault(str(level), {})[mode] = round(statistics.mean(x[0] for x in xs), 3)
                out[name][str(level)][mode + ":abates"] = round(statistics.mean(x[1] for x in xs), 3)
        if "chefoes" in a.partes:
            from cardline import petreunion as R
            places = [x for x in petdefense.BOSSES if x in R.ROLE_OF]
            jobs = [(x, build_cell(b, a.elementos[0], level, worn), a.sementes) for _, b, worn in full for x in places]
            got = list(pool.map(_boss, jobs, chunksize=2))
            for i, (name, _, _) in enumerate(full):
                out.setdefault(name, {}).setdefault(str(level), {})["chefoes"] = {x: round(got[i * len(places) + j][0], 1) for j, x in enumerate(places)}
                out[name][str(level)]["quedas"] = round(statistics.mean(got[i * len(places) + j][1] for j in range(len(places))), 2)
    return out


def report(rows, res, a) -> None:
    for level in a.niveis:
        lv = str(level)
        print(f"\n== nível {level}: o que cada peça muda no lugar dela, contra o mesmo bichinho sem o efeito")
        head = "".join(f"{'× ' + f:>11}" for f in a.contra) if "duelo" in a.partes else ""
        head += "".join(f"{'muro ' + x[:9]:>16}" for x in a.levas) if "muro" in a.partes else ""
        head += f"{'muro':>8}{'passa':>14}{'escapam':>16}{'tempo':>8}" if "defesa" in a.partes else ""
        group = [y for x in ("seis", "ciclo") if x in a.partes for y in (x, x + ":abates")]
        head += "".join(f"{x:>14}" for x in group)
        head += f"{'chefões':>10}{'quedas':>14}{'o melhor':>16}{'o pior':>16}" if "chefoes" in a.partes else ""
        print(f"   {'a peça':<43}{head}")
        for key in dict.fromkeys(base_of(b, w) for _, b, w in rows):
            b = key.split(":")[1]
            base = res[key][lv]
            line = "".join(f"{base['duelo:' + f]:>11.0%}" for f in a.contra) if "duelo" in a.partes else ""
            line += "".join(f"{base['muro:' + x]:>16}" for x in a.levas) if "muro" in a.partes else ""
            line += "".join(f"{base[x]:>14.2f}" for x in group)
            print(f"   {('(os seis de hoje) ' if a.vestidos else '(sem efeito) ') + b:<43}{line}")
            for name, bb, w in rows:
                if base_of(bb, w) != key:
                    continue
                got = res[name][lv]
                line = "".join(f"{got['duelo:' + f]:>11.0%}" if a.bruto else f"{100 * (got['duelo:' + f] - base['duelo:' + f]):>+11.0f}" for f in a.contra) if "duelo" in a.partes else ""
                line += "".join(f"{got['muro:' + x] - base['muro:' + x]:>+16}" for x in a.levas) if "muro" in a.partes else ""
                if "defesa" in a.partes:
                    d0, d1 = base["defesa"], got["defesa"]
                    line += f"{d1['muro']:>+8.1f}{d0['passa']:>8.0%} → {d1['passa']:<4.0%}{d0['escapam']:>8.1f} → {d1['escapam']:<5.1f}{d1['tempo'] / max(1e-9, d0['tempo']):>8.2f}"
                line += "".join(f"{got[x] - base[x]:>+14.2f}" for x in group)
                if "chefoes" in a.partes:
                    rel = {x: got["chefoes"][x] / max(1e-9, base["chefoes"][x]) for x in got["chefoes"]}
                    top, low = max(rel, key=rel.get), min(rel, key=rel.get)
                    line += f"{math.exp(statistics.mean(math.log(max(1e-6, v)) for v in rel.values())):>10.2f}{base['quedas']:>7.1f} → {got['quedas']:<4.1f}{top + f' {rel[top]:.2f}':>16}{low + f' {rel[low]:.2f}':>16}"
                print(f"   {name[:41]:<43}{line}")
                if a.por_elemento and "mapa" in got:
                    for rel_, xs in got["mapa"].items():
                        b0 = base["mapa"][rel_]
                        m_ = lambda ys, i: statistics.mean(y[i] for y in ys)  # noqa: E731
                        print(f"      {rel_:<40}muro {m_(xs, 0):>+5.1f}   passa {m_(b0, 1):>4.0%} → {m_(xs, 1):<4.0%}   escapam {m_(b0, 2):>5.1f} → {m_(xs, 2):<5.1f} ({len(xs)} mapas)")
                if a.por_elemento and "por" in got:
                    for e, w in got["por"].items():
                        print(f"      {e:<40}" + "".join(f"{100 * (w[f] - base['por'][e][f]):>+11.0f}" for f in a.contra)
                              + "   (base " + " · ".join(f"{base['por'][e][f]:.0%}" for f in a.contra) + ")")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--so", help="só estes únicos (as chaves, separadas por vírgula)")
    p.add_argument("--novos", action="store_true", help="os dez de 29/12/2026 (`petunique.TRADES`) no lugar dos vinte de antes")
    p.add_argument("--troca", default="", help="outro número numa peça, só nesta rodada: CHAVE:regra=valor+regra=valor (CHAVE@pvp: no contexto; CHAVE@res: a ressonância inteira), separadas por ;")
    p.add_argument("--deles", default="", help="o que quem ele enfrenta veste (as chaves dos únicos, separadas por vírgula)")
    p.add_argument("--junto", default="", help="o que ele veste além da peça medida (e a base também): as chaves dos únicos")
    p.add_argument("--vestidos", action="store_true", help="os dois lados com os seis únicos de hoje da build: a peça medida troca a do lugar dela (o que se ganha e o que se larga)")
    p.add_argument("--bruto", action="store_true", help="no duelo, a vitória inteira, e não a diferença para a base")
    p.add_argument("--habilidade", default="", help="a habilidade dele (e da base)")
    p.add_argument("--extra", default="", help="uma peça que ainda não existe, só nesta rodada: CHAVE:TIPO:BUILD:regra=valor+regra=valor, separadas por ;")
    p.add_argument("--por-elemento", action="store_true", help="no duelo, abre cada peça por elemento (ou por par)")
    p.add_argument("--conjuntos", default="", help="NOME@BUILD=peça+peça;...: cada conjunto inteiro numa linha, no lugar das peças soltas")
    p.add_argument("--pede", default="", help="a habilidade das peças da tabela (e da base delas)")
    p.add_argument("--generico", action="store_true", help="os efeitos comuns dos épicos também, para comparar")
    p.add_argument("--partes", default="duelo,muro,chefoes")
    p.add_argument("--contra", default=",".join(FOES))
    p.add_argument("--niveis", default="600")  # o late game (o dono, 28/12/2026: "Pode subir a régua do lategame pra 600"; era o 400)
    p.add_argument("--elementos", default="mare,brasa,folha", help="os elementos dele no duelo (o muro e os chefões usam o primeiro)")
    p.add_argument("--elementos-deles", default="", help="os elementos de quem ele enfrenta (vazio: o mesmo dele, sem a roda)")
    p.add_argument("--lutas", type=int, default=20)
    p.add_argument("--rodadas", type=int, default=120, help="as rodadas da arena de seis (`seis`, até sobrar um) e da com volta (`ciclo`)")
    p.add_argument("--levas", default="nenhum")
    p.add_argument("--lugar", default="praca")
    p.add_argument("--lugares", default="praca,bosque,geleira", help="os lugares da parte `defesa`")
    p.add_argument("--elementos-defesa", type=int, default=2, help="quantos dos elementos dele entram na parte `defesa`")
    p.add_argument("--sementes", type=int, default=1)
    p.add_argument("--semente", type=int, default=0)
    p.add_argument("--procs", type=int, default=14)
    p.add_argument("--saida")
    a = p.parse_args()
    a.partes, a.contra, a.levas, a.lugares = a.partes.split(","), a.contra.split(","), a.levas.split(","), a.lugares.split(",")
    a.niveis = [int(x) for x in a.niveis.split(",")]
    a.elementos, a.elementos_deles = a.elementos.split(","), [x for x in a.elementos_deles.split(",") if x]
    old = [k for k in petunique.UNIQUES if k not in petunique.TRADES]
    rules_of = lambda text: {r.split("=")[0]: float(r.split("=")[1]) for r in text.split("+")}  # noqa: E731
    extra, swap = {}, {}
    for spec in [x for x in a.extra.split(";") if x]:
        key, kind, build, rules = spec.split(":")
        extra[key] = (kind, build, rules_of(rules))
    for spec in [x for x in a.troca.split(";") if x]:
        key, rules = spec.split(":")
        swap[key] = rules_of(rules)
    catalog(extra, swap)
    EQ.OPTS["v2"] = True  # as células nascem aqui, no processo de cima: a árvore é a que está no ar
    keys = a.so.split(",") if a.so else list(petunique.TRADES) if a.novos else list(extra) if extra else old
    dress = lambda ks: {petunique.UNIQUES[k]["kind"]: k for k in ks.split(",") if k}  # noqa: E731
    a.deles, a.junto = dress(a.deles), dress(a.junto) | ({"skill": a.habilidade} if a.habilidade else {})
    assert all(k in petunique.UNIQUES for ks in HOJE.values() for k in ks)
    rows = []
    for k in keys:
        k, _, b = k.partition("@")  # CHAVE@BUILD: a peça noutra build
        u = petunique.UNIQUES[k]
        skill = SKILL_OF.get(k, a.pede)
        rows.append((u["label"] + (f" ({b})" if b else "") + (f" [{skill}]" if skill else ""), b or u["build"], {u["kind"]: k} | ({"skill": skill} if skill else {})))
    if a.conjuntos:  # NOME@BUILD=peça+peça+peça: o conjunto inteiro numa linha só, no lugar das peças soltas
        rows = []
        for spec in a.conjuntos.split(";"):
            name, _, ks = spec.partition("=")
            label, _, b = name.partition("@")
            rows.append((label, b, dress(ks.replace("+", ","))))
    if a.generico:
        rows += [(f"(épico) {petgear.EFFECTS[k]['label']}", b, {"amuleto": k}) for b, ks in GENERIC.items() for k in ks]
    t0 = time.time()
    with ProcessPoolExecutor(a.procs, initializer=install, initargs=({"skills": False, "extra": extra, "troca": swap},)) as pool:
        res = measure(pool, rows, a)
    report(rows, res, a)
    print(f"\n({time.time() - t0:.0f} s; {a.lutas} lutas por elemento e por adversário, elementos {', '.join(a.elementos)})")
    if a.saida:
        Path(a.saida).write_text(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
