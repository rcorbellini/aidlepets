"""O dano da habilidade do talento separado do golpe e do arcano (23/12/2026, o dono: "Professor Apito poderia separar os danos que
conseguiu com a skill do talento"): no treinador, no combate de cada ciclo da Arena e no resultado da Noite."""

import json

import pytest

from cardline import pet, petarena, petnoite, petskills

NOW = 1_800_000_000


def combatant(i, key=None, **kit):
    row = {"id": i + 1, "user_id": i + 1, "name": "Arena", "element": "neutro", "seed": i + 1}
    f = petarena.fighter(row, pet._fresh(dict.fromkeys(pet.STATS, 60), NOW, i + 1), [], NOW)
    f["every"] = 3  # a garra barata: o Leque solta mais de um poder no tempo dele
    if key:
        spec = petskills.SKILLS[key]
        f["skill"] = {k: v for k, v in spec.items() if k not in ("text", "ref", "label", "build")} | {
            "key": key, "garra": max(0, round(spec["cost"] * f["every"]))}
    return f | {"spot": (30 + i * 10, 16), "reach": 60, "dex": 5000, "hp_max": 200_000} | kit


def fights(key):  # sempre no especial: algumas sementes, até a habilidade ferir alguém
    for salt in range(40):
        _, replay = petarena.brawl([combatant(0, key, decide="sempre"), combatant(1), combatant(2)], [0, 1, 1], NOW, salt, limit=30)
        if any(len(s) > 5 for s in replay["shots"]):
            return replay
    raise AssertionError(f"{key} não feriu ninguém em 40 lutas")


@pytest.mark.parametrize("key", ["furia", "tiro", "cambalhota", "leque", "meteoro", "avatar", "investida", "carapaca"])
def test_every_damaging_skill_signs_its_own_damage(key):
    replay = fights(key)
    signed = [s for s in replay["shots"] if len(s) > 5]
    assert {s[5] for s in signed} == {key} and {s[1] for s in signed} == {0}  # só ela, e só de quem a tem
    mine, other, _ = petarena.combat(replay, 3)
    assert mine["skill"]["uses"] >= 1 and "skill" not in other
    assert sum(mine["skill"]["dealt"].values()) == pytest.approx(sum(s[3] for s in signed), abs=1)
    assert all(v <= mine["dealt"][k] + .1 for k, v in mine["skill"]["dealt"].items())  # uma parte do dano, nunca dano a mais


def test_the_uses_count_the_skill_and_not_each_of_its_lines():
    lines = [[1.0, 0, "leque", 0, 7.0], [2.0, 0, "leque", 3], [3.0, 0, "leque", 1], [9.0, 0, "carapaca", 0], [13.0, 0, "carapaca", 2, 50],
             [14.0, 1, "tiro", 1], [20.0, 0, "leque", 0]]
    assert petarena.skill_uses({"skills": lines}, 0) == 3 and petarena.skill_uses({"skills": lines}, 0, 10.0) == 2


def test_the_coach_splits_the_skill_out_of_the_strike_and_the_power():
    replay = {"time": 10.0, "powers": [[2.0, 0]], "fx": [], "downs": [], "hp_max": [100, 100], "skills": [[1.0, 0, "furia", 0, 6.0]],
              "shots": [[1.0, 0, 1, 10, 0], [2.0, 0, 1, 30, 1, "furia"], [2.0, 0, 1, 50, 2], [3.0, 0, 1, 7, 2, "furia"], [4.0, 0, 1, 5, 4]]}
    end = petarena.tally(replay, "ataque", 10.0)
    assert (end["dano"], end["golpe"], end["arcano"], end["efeito"]) == (102, 40, 57, 5)  # os números de sempre não mudam
    assert (end["habilidade"], end["habilidade_golpe"], end["habilidade_usos"]) == (37, 30, 1)
    assert petarena.tally(replay, "ataque", 1.5)["habilidade"] == 0  # a medida anda com a luta
    assert "habilidade" not in petarena.tally(replay, "defesa", 10.0)  # na defesa a medida é outra (o que ela segurou)


def test_the_night_shows_each_damage_in_one_bar_only():
    a = petnoite._blank() | {"dano": 100.0, "por_tipo": {"golpe": 60.0, "poder": 40.0}, "habilidade": {"golpe": 25.0, "poder": 10.0},
                             "usos": 2, "poderes": 4, "vivo": 10.0}
    out = petnoite._sheet(a, None)
    assert out["por_tipo"] == {"golpe": 35, "habilidade": 35, "poder": 30} and out["usos"] == 2 and out["por_poder"] == 10
    old = petnoite._sheet(petnoite._blank() | {"dano": 60.0, "por_tipo": {"golpe": 60.0}}, None)  # os ciclos de antes, sem a separação
    assert old["por_tipo"] == {"golpe": 60} and json.dumps(old)


def coached(key, salt, **kit):  # o treino de defesa: ele não bate, e o treinador avança
    me = combatant(0, key, decide="sempre", passive=True, **kit)
    return petarena.brawl([me, combatant(1, puppet=True, endless=True)], [0, 1], NOW, salt, limit=30)[1]


@pytest.mark.parametrize("key", petskills.MENU["tanque"])
def test_the_tank_skill_works_in_the_defense_drill(key):
    replay = coached(key, 1)
    end = petarena.tally(replay, "defesa", 30.0)
    assert end["habilidade_usos"] >= 1 and end["habilidade_segurado"] > 0
    assert all(len(s) > 5 or s[4] == 9 for s in replay["shots"] if s[1] == 0 and s[2] == 1)  # bater, ele continua sem bater
    assert petarena.tally(replay, "defesa", .2)["habilidade_segurado"] == 0  # a medida anda com a luta


@pytest.mark.parametrize("key", [k for k in petskills.SKILLS if k not in petskills.MENU["tanque"]])
def test_the_other_skills_stay_out_of_the_defense_drill(key):
    replay = coached(key, 1)
    assert "skills" not in replay and "held" not in replay and not [s for s in replay["shots"] if s[1] == 0 and s[2] == 1 and s[4] != 9]


def test_only_the_drill_logs_what_the_skill_held():
    assert "held" not in fights("carapaca")


def test_the_blow_the_shell_stops_whole_is_a_hit_and_not_a_dodge():
    replay = {"time": 10.0, "powers": [], "fx": [], "downs": [], "hp_max": [100, 100], "skills": [[1.0, 0, "carapaca", 0], [5.0, 0, "carapaca", 1, 30]],
              "held": [[2.0, 0, 20.0, 1], [3.0, 0, 10.0, 0]],
              "shots": [[1.0, 1, 0, 0, 3], [3.0, 1, 0, 5, 0], [4.0, 0, 1, 2, 9], [5.0, 0, 1, 4, 9, "carapaca"]]}
    end = petarena.tally(replay, "defesa", 10.0)
    assert (end["golpes"], end["acertos"], end["erros"], end["esquiva_pct"]) == (3, 2, 1, .333)
    assert (end["habilidade_usos"], end["habilidade_segurado"], end["habilidade_dano"], end["devolvido"]) == (1, 30, 4, 2)
