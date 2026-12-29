"""O Monstrodex (17/11/2026, o dono: "e o álbum dos monstrinhos, como funciona? Poderíamos ter algo como um Pokédex"). A
proposta está em `docs/bichinho-feira-rancho-dex.md`.

- **As espécies:** o corpo (`petart.BODIES`, 9) e o elemento (os 6 da roda e o sem elemento) dão 63 espécies. Cada uma
  é **vista** (um bichinho dela numa conta que você vê) ou **criada** (um bichinho seu, de qualquer tempo).
- **A pesquisa de cada espécie** (1 a 5, como o Pokémon Legends: Arceus): criar (1), chegar a jovem (2), a adulto (3),
  a veterano (4) e ter uma forma rara ou um brilhante dela (5).
- **Os marcos da conta**, pelas espécies criadas, pagos uma vez (`pet_mats`, chave `dex:<marco>`): 25% dá cristais de
  memória; 50%, cápsulas; 75%, um lugar a mais de item no rancho; 100%, o amuleto brilhante, o dobro da chance de
  brilhante no gacha.
- **As formas raras** continuam no álbum de sempre (`pet.album`), embaixo.
"""

from __future__ import annotations

import json
import sqlite3
import zlib

from . import feed, pet, petart, petgear, petstories

ELEMENTS = ("brasa", "mare", "folha", "raio", "sombra", "rocha", "neutro")  # a roda (pet.WHEEL) e o sem elemento
MILESTONES = ((25, "cristal", 10, "10 cristais de memória"), (50, "capsulas", 5, "5 cápsulas da máquina do rancho"),
              (75, "vaga", 1, "um lugar a mais de item no rancho"), (100, "amuleto", 1, "o amuleto brilhante: o dobro da chance de brilhante"))
STAGE_RANK = {"filhote": 1, "jovem": 2, "adulto": 3, "veterano": 4}


def species_key(body: str, element: str, variants: bool = False) -> str:
    if body == petart.petcuia.BODY and not variants:
        body = "anfibio"
    return f"{body}:{element}"


def total() -> int:
    return len(petart.BODIES) * len(ELEMENTS)


def _source(row: sqlite3.Row, state: dict) -> str:
    """Só a origem, sem o texto do diário nem os dados das cartas ou dos pais."""
    if row["run_id"] is not None:
        return "cartas"
    if state.get("parents"):
        return "fusao"
    if row["origin"]:
        return row["origin"]
    # Antes da chocadeira, a origem de alguns ovos só ficou no diário.
    born = row["birth"] or ""
    if " nasceu de um ovo selvagem da expedição" in born:
        return "expedicao"
    if " nasceu de um ovo do rancho" in born:
        return "rancho"
    if " nasceu da Reunião dos Filhos" in born:
        return "reuniao"
    if any(f" nasceu de um ovo {pet.petdefense.boss_the(boss, before='de')}" in born
           for boss in pet.petdefense.BOSSES.values()):
        return "covil"
    return "desconhecida"


def _specimen(row: sqlite3.Row, state: dict, body: str, nature: str, photos: set) -> dict:
    """A ficha atual ou a última do salão, com as afinidades comprovadas do próprio bichinho."""
    stage = pet.stage_of(state["xp"])[0]
    shiny = bool(state.get("shiny"))
    second = state.get("element2")
    affinities = set(state.get("dex_affinities", ()))
    affinities.update(affinity or "neutro" for element, affinity in photos if element == nature)
    current = second or "neutro"
    others = [el for el in ELEMENTS if el in affinities and el not in (nature, current)]
    awakened = nature != "neutro" and bool(state.get("dex_awakened") or row["awakened"] or ("neutro", None) in photos)
    rig = petart.rig(row["seed"], body, nature, stage, state.get("form"), state.get("form2"), state.get("style"),
                     second, shiny, state.get("rarity", "comum"), state.get("quirks"), pet.marks(state),
                     pet.RARE_FORMS.get(state.get("rare_form"), {}).get("look"))
    return {"id": row["id"], "name": row["name"], "born": row["born_at"], "source": _source(row, state),
            "stage": stage, "shiny": shiny, "affinities": [current, *others], "awakened": awakened, "rig": rig}


def _research(con: sqlite3.Connection, user_id: int, variants: bool, specimens: dict | None = None) -> dict[str, int]:
    """A pesquisa (1 a 5). Só a tela precisa das fichas. Os marcos continuam a contar cada espécie uma vez."""
    out: dict[str, int] = {}
    photos = {}
    sql = "SELECT element, state FROM pets WHERE user_id = ?"
    if specimens is not None:
        # A foto diária guarda o par de verdade, mesmo se o Elixir do Avesso os inverteu na luta.
        for pid, nature, affinity in con.execute(
            "SELECT DISTINCT pet_id, json_extract(data, '$.element'), json_extract(data, '$.element2')"
            " FROM pet_snapshots WHERE user_id = ? AND json_type(data, '$.element2') IS NOT NULL", (user_id,)
        ):
            photos.setdefault(pid, set()).add((nature, affinity))
        sql = """SELECT p.id, p.name, p.born_at, p.seed, p.element, p.state, p.run_id, e.origin,
                        (SELECT text FROM pet_events WHERE pet_id = p.id AND user_id = p.user_id AND kind = 'born'
                         ORDER BY id LIMIT 1) AS birth,
                        EXISTS (SELECT 1 FROM pet_events WHERE pet_id = p.id AND user_id = p.user_id AND kind = 'element'
                                AND text LIKE '% despertou para %: é a natureza dele, para sempre.') AS awakened
                 FROM pets p LEFT JOIN pet_eggs e ON e.pet_id = p.id AND e.user_id = p.user_id
                 WHERE p.user_id = ? ORDER BY p.id DESC"""
    for r in con.execute(sql, (user_id,)):
        st = json.loads(r["state"])
        body = st.get("body") or "bolota"
        nature = r["element"] if r["element"] in ELEMENTS else "neutro"
        key = species_key(body, nature, variants)
        rank = STAGE_RANK.get(pet.stage_of(st.get("xp", 0))[0], 1)
        if st.get("rare_form") or st.get("shiny"):
            rank = 5
        out[key] = max(out.get(key, 0), rank)
        if specimens is not None:
            st.setdefault("xp", 0)
            entry = _specimen(r, st, body, nature, photos.get(r["id"], set()))
            specimens.setdefault(species_key(body, nature), []).append(entry)
    return out


def research(con: sqlite3.Connection, user_id: int) -> dict[str, int]:
    return _research(con, user_id, variants=False)


def seen(con: sqlite3.Connection, viewer, *, variants: bool = False) -> set[str]:
    """As espécies vistas: as dos bichinhos vivos das contas que a pessoa pode ver."""
    ids = feed.visible(con, viewer) - {viewer.id}
    if not ids:
        return set()
    out = set()
    for r in con.execute(f"SELECT element, state FROM pets WHERE {pet.LIVE} AND user_id IN ({','.join('?' * len(ids))})", tuple(ids)):
        st = json.loads(r["state"])
        out.add(species_key(st.get("body") or "bolota", r["element"] if r["element"] in ELEMENTS else "neutro", variants))
    return out


def has(con: sqlite3.Connection, user_id: int, reward: str) -> bool:
    return bool(petgear.mats(con, user_id).get(f"dex:{reward}"))


def settle(con: sqlite3.Connection, row: sqlite3.Row, state: dict, now: float) -> bool:
    """Paga os marcos que a conta alcançou e ainda não recebeu (uma vez cada), com a linha no diário."""
    pct = 100 * len(research(con, row["user_id"])) / total()
    paid = False
    for need, reward, n, text in MILESTONES:
        if pct >= need and not has(con, row["user_id"], reward):
            petgear.give(con, row["user_id"], f"dex:{reward}", 1)
            if reward == "cristal":
                petgear.give(con, row["user_id"], "cristal", n, "dex")
            elif reward == "capsulas":
                state["capsules"] = state.get("capsules", 0) + n
            pet._event(con, row, "gear", f"O Monstrodex chegou a {need}% das espécies: {text}.", now)
            paid = True
    return paid


def view(con: sqlite3.Connection, viewer) -> dict:
    """O Monstrodex para a página: cada espécie (vista, criada, a pesquisa e o desenho das criadas), o total e os marcos."""
    specimens = {}
    mine = _research(con, viewer.id, variants=True, specimens=specimens)
    looked = seen(con, viewer, variants=True)
    variant = species_key(petart.petcuia.BODY, "mare", variants=True)
    cuia = mine.get(variant, 0)
    saw_cuia = variant in looked
    rows = []
    for body, body_label in petart.BODIES.items():
        for el in ELEMENTS:
            key = species_key(body, el)
            has_cuia = key == "anfibio:mare" and bool(cuia or saw_cuia)
            rank = max(mine.get(key, 0), cuia if has_cuia else 0)
            label = petart.petcuia.LABEL if has_cuia else body_label
            item = {"key": key, "body": label, "element": el, "of": petgear.OF_ELEMENT.get(el, "sem elemento"), "rank": rank,
                    "family": body_label, "specimens": specimens.get(key, []),
                    "seen": rank > 0 or key in looked or has_cuia}
            if item["seen"]:  # o nome só das que já apareceram
                item["name"] = petart.species_name(body, el)
            if rank:  # o desenho só das criadas
                item["story"], item["story_en"] = petstories.STORIES[key]
                item["sprite"] = petart.sprite(zlib.crc32(key.encode()), el, "adulto", poses=("idle",),
                                               body=petart.petcuia.BODY if cuia and has_cuia else body)
            rows.append(item)
    made = sum(row["rank"] > 0 for row in rows)
    return {"species": rows, "made": made, "seen": sum(r["seen"] for r in rows), "total": total(),
            "pct": round(100 * made / total()), "max_rank": 5,
            "milestones": [{"need": need, "text": text, "done": has(con, viewer.id, reward)} for need, reward, _, text in MILESTONES]}
