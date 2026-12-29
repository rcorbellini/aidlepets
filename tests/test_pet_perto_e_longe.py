"""O par do perto e do longe (29/12/2026, pedido do dono): o Olho de águia, do golpe, e o Corpo a corpo, do tanque.

Um alcança mais longe e anda mais devagar; o outro anda mais depressa e alcança menos. Aqui se confere o que cada um faz na ficha e
na luta, e que a página diz os dois lados. O equilíbrio é da régua (`scripts/bichinho_distancia.py`, docs/bichinho-sugestoes/perto-e-longe.md)."""
import json
import math

import pytest

from cardline import auth, db, pet, petarena, petdefense, petpower, petreunion, petskills, pettalents
from test_pet import T0, WELL

ROW = {"id": 1, "user_id": 1, "name": "A", "element": "folha", "seed": 7}
FOE = {"id": 2, "user_id": 2, "name": "B", "element": "folha", "seed": 8}


def state(key=None, rank=5):
    """Um bichinho com a árvore de hoje e só o talento `key`, no grau `rank`: a diferença entre dois deles é o talento."""
    return pet._fresh(dict.fromkeys(pet.STATS, 300), T0, 1) | WELL | {"talents": [key] * rank if key else [], "talent_tree": pettalents.new_tree()}


def sheets(st) -> dict[str, dict]:
    """A ficha dele nos três campos de luta."""
    return {"arena": petarena.fighter(ROW, st, [], T0), "defesa": petdefense.fighter(ROW, st, [], T0, True, "praca"),
            "chefão": petreunion.brawler(ROW, st, [], T0, "praca")}


def health(f) -> float:
    return f["hp_max"] if "hp_max" in f else f["hp"]


def apart(key, salt) -> float:
    """A distância média entre os dois numa luta da Arena, com os dois de pé e o talento num só."""
    a, b = petarena.fighter(ROW, state(key), [], T0), petarena.fighter(FOE, state(), [], T0)
    hard = {"hp": 10 ** 6, "hp_max": 10 ** 6}  # ninguém cai: o que se mede é onde ele escolhe lutar
    replay = petarena.brawl([a | hard, b | hard], [0, 1], T0, salt, limit=30.0)[1]

    def at(track, t):
        i = max(k for k, p in enumerate(track) if p[0] <= t)
        (t0, x0, y0), (t1, x1, y1) = track[i][:3], track[min(i + 1, len(track) - 1)][:3]
        u = (t - t0) / (t1 - t0) if t1 > t0 else 0.0
        return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u

    times = [6 + k / 2 for k in range(48)]  # depois da aproximação
    return sum(math.dist(at(replay["tracks"][0], t), at(replay["tracks"][1], t)) for t in times) / len(times)


def test_the_eagle_eye_reaches_much_farther_and_pays_with_steps_and_health():
    plain, wide, one = sheets(state()), sheets(state("aguia")), sheets(state("aguia", 1))
    for field, f in plain.items():
        w = wide[field]
        assert w["reach"] > f["reach"] * 1.4 and f["reach"] < one[field]["reach"] < w["reach"]  # a diferença se vê, e cada grau rende
        assert health(w) < health(f)
        if "speed" in f:
            assert w["speed"] < f["speed"]


def test_the_close_combat_walks_faster_and_reaches_less():
    plain, near, one = sheets(state()), sheets(state("corpo_a_corpo")), sheets(state("corpo_a_corpo", 1))
    for field, f in plain.items():
        n = near[field]
        assert n["reach"] < one[field]["reach"] < f["reach"]
        assert health(n) == health(f)  # o preço dele é só o alcance
        if "speed" in f:
            assert n["speed"] > one[field]["speed"] > f["speed"]


def test_the_pair_changes_the_pace_of_the_hunt_in_the_defense():
    """O dono, 29/12/2026: "meu bicho não anda mais rápido [...] durante a defesa". A caça tem o passo próprio, e o talento ficava de fora."""
    plain, near, far = (petdefense.fighter(ROW, state(key), [], T0, True, "praca") for key in (None, "corpo_a_corpo", "aguia"))
    stride = lambda f: petdefense._hunt_step(f)[0]  # noqa: E731
    assert stride(near) > stride(plain) * 1.2 and stride(far) < stride(plain) * .8
    assert "steps" not in plain  # quem não tem nenhum dos dois segue com a mesma ficha e a mesma rodada
    assert petdefense.room_signature("praca", [near]) != petdefense.room_signature("praca", [near | {"steps": 1.0}])

    def walked(f) -> float:  # o caminho que ele faz numa rodada gravada, por segundo andado
        path = petdefense.simulate("praca", 20, [f], record=True, seed="passo")["hunter_paths"][0]
        moved = [(math.dist(a[1:3], b[1:3]), b[0] - a[0]) for a, b in zip(path, path[1:]) if a[1:3] != b[1:3]]
        return max(d / s for d, s in moved if s > 0)

    assert walked(near) > walked(plain) > walked(far)


def test_in_the_arena_the_pair_changes_where_the_pet_chooses_to_fight():
    """O dono, 29/12/2026: "o jogo incentiva várias build pra atacar de longe mas não de ir lá perto"."""
    salts = range(1, 9)
    far, plain, near = (sum(apart(key, s) for s in salts) / len(salts) for key in ("aguia", None, "corpo_a_corpo"))
    assert far > plain > near


def test_the_page_tells_both_sides_of_each_one():
    for key in ("aguia", "corpo_a_corpo"):
        for rank in (1, 5):
            said = pettalents.effect(key, rank)["total"]
            assert "alcançam" in said and "anda" in said, said
    assert "mais longe" in pettalents.effect("aguia", 5)["total"] and "mais devagar" in pettalents.effect("aguia", 5)["total"]
    assert "menos" in pettalents.effect("corpo_a_corpo", 5)["total"] and "mais rápido" in pettalents.effect("corpo_a_corpo", 5)["total"]


@pytest.mark.skipif(not petskills.ON, reason="a árvore v2 desligada")
def test_each_one_lives_in_its_own_branch():
    assert petpower.TALENTS["aguia"]["build"] == "golpe" and petpower.TALENTS["corpo_a_corpo"]["build"] == "tanque"
    assert "corpo_a_corpo" in petskills.ORDER["tanque"] and "aguia" in petskills.ORDER["golpe"]


def test_who_invested_in_close_combat_gets_one_free_respec(tmp_path):
    """O dono, 29/12/2026: "Quero uma free troca pra quem investiu nela"."""
    path = tmp_path / "data" / "cardline.db"
    con = db.connect(path)
    invested = auth.upsert_user(con, "a@teste.dev", "Ana").id
    other = auth.upsert_user(con, "b@teste.dev", "Bia").id
    for user, talents, retired in ((invested, ["corpo_a_corpo"], None), (invested, ["corpo_a_corpo"], None),
                                   (other, ["casca"], None), (other, ["corpo_a_corpo"], "2026-12-29")):
        con.execute("INSERT INTO pets(user_id, name, element, seed, born_at, retired_at, state, updated_at)"
                    " VALUES (?, 'A', 'folha', 1, '2026-12-29', ?, ?, '2026-12-29')", (user, retired, json.dumps({"talents": talents})))
    con.execute("PRAGMA user_version = 106")
    con.commit()
    con.close()

    def potions(con):
        return dict(con.execute("SELECT user_id, n FROM pet_mats WHERE key = 'esquecimento'").fetchall())

    con = db.connect(path)
    assert potions(con) == {invested: 1}  # um por conta; o talento de quem está no salão não conta
    con.execute("PRAGMA user_version = 106")
    con.commit()
    con.close()
    assert potions(db.connect(path)) == {invested: 1}  # rodar de novo não dá outro
