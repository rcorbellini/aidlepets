"""O texto de entrada já chega em inglês. As duas versões usam os mesmos campos e dados do jogo."""

import json
import re
from pathlib import Path

from cardline import pet, petshowcase

WEB = Path("cardline/web")


def catalog(name):
    source = (WEB / "messages.js").read_text().split(f"const {name} = ", 1)[1]

    def unique(pairs):
        result = dict(pairs)
        assert len(result) == len(pairs), f"Chave repetida em {name}"
        return result

    return json.JSONDecoder(object_pairs_hook=unique).raw_decode(source)[0]


def test_the_two_languages_have_the_same_fields_and_cover_the_page():
    messages = catalog("UI_MESSAGES")
    for key, (english, portuguese) in messages.items():
        assert english.strip() and portuguese.strip(), key
        assert set(re.findall(r"{\w+}", english)) == set(re.findall(r"{\w+}", portuguese)), key
    for path in (WEB / "index.html", WEB / "naoencontrada.html", WEB / "privacidade.html"):
        page = path.read_text()
        for key, text in re.findall(r'data-i18n="([^"]+)">([^<]*)<', page):
            assert messages[key][0] == text, key
        for attr, text, key in re.findall(r'(aria-label|title|content)="([^"]*)" data-i18n-\1="([^"]+)"', page):
            assert messages[key][0] == text, (attr, key)
    for name in ("app.js", "landing.js", "petnatal.js", "petranch.js"):
        source = (WEB / name).read_text()
        keys = re.findall(r"\bui\('([^']+)'(?=[,)])", source)
        for info, label in re.findall(r"localInfoBtn\('([^']+)', '([^']+)'\)", source):
            keys.extend((info, label))
        keys.extend(re.findall(r'data-i18n(?:-[a-z-]+)?="([a-zA-Z0-9.]+)"', source))
        assert not set(keys).difference(messages), name


def test_the_game_labels_cover_the_showcase_and_care_catalogs():
    labels = catalog("GAME_LABELS")
    for line in pet.SAY.values():
        assert set(re.findall(r"{\w+}", line)) == set(re.findall(r"{\w+}", labels[line]))
    for items in (pet.ELEMENTS, pet.PLACES, pet.PERSONAS, pet.ITEMS, pet.PETTING, pet.PLAYS, pet.SCOLDS):
        for item in items.values():
            assert item["label"] in labels or item["label"] == "Arena"
    for items in (pet.ITEMS, pet.PETTING, pet.PLAYS, pet.SCOLDS):
        for item in items.values():
            assert item["text"] in labels
    for _, stage, _ in pet.STAGES:
        assert stage in labels
    messages = catalog("UI_MESSAGES")
    for event in petshowcase.week():
        assert event["label"] in labels and event["day"] in labels
        assert messages["week." + event["key"]][1] == event["text"]


def test_every_goal_and_life_milestone_has_a_translation():
    from cardline import petgoals

    messages, labels = catalog("UI_MESSAGES"), catalog("GAME_LABELS")
    for key in petgoals.DAILY.keys() | petgoals.WEEKLY.keys():
        assert "goal." + key in messages
    for label in petgoals.LIFE.values():
        assert label in labels


def test_the_identity_and_training_labels_match_the_game():
    from cardline import petbirth, petbrain, petidentity, petsignature

    labels = catalog("GAME_LABELS")
    for key, title, low, high, _, description in petidentity.AXES:
        for text in (title, low, high, description, *petsignature.AXIS_MOTTOS[key]):
            assert text in labels
    for title, description, effects, _ in petbirth.TRAITS.values():
        assert title in labels and description in labels
        for _, text in effects.values():
            assert text in labels
    assert set(petbrain.LABELS.values()) <= labels.keys()
    for effect in petbrain.drive_text(dict.fromkeys(petbrain.DRIVE_TEXT, .05) | {"power": 1}):
        key = re.sub(r"[+-]?\d+%", "{percent}", effect)
        assert key in labels and key.count("{percent}") == labels[key].count("{percent}")


def test_the_album_covers_species_milestones_and_rare_forms():
    from cardline import petart, petdex, petgear

    labels = catalog("GAME_LABELS")
    for items in (petart.BODIES, petgear.OF_ELEMENT, pet.FORMS, pet.STYLES):
        assert set(items.values()) <= labels.keys()
    assert {petart.petcuia.LABEL, "sem elemento"} <= labels.keys()
    for _, _, _, text in petdex.MILESTONES:
        assert text in labels
    for form in pet.RARE_FORMS.values():
        assert form["label"] in labels and form["text"] in labels
    for element in pet.ELEMENTS.values():
        assert element["text"] in labels


def test_the_map_translates_every_place_boss_and_set_bonus():
    from cardline import petdefense, petgear

    labels = catalog("GAME_LABELS")
    messages = catalog("UI_MESSAGES")
    for key, place in pet.PLACES.items():
        assert place["text"] in labels
        assert "map.type." + petdefense.map_type(key) in messages
    for boss in petdefense.BOSSES.values():
        assert boss["label"] in labels
    for monster in petdefense.MONSTERS.values():
        if monster.get("region"):
            assert monster["label"] in labels
    assert set(pet.WEATHERS.values()) <= labels.keys()
    assert {kind["label"] for kind in petgear.KINDS.values()} <= labels.keys()
    for gear_set in petgear.SETS.values():
        for bonus in gear_set["bonus"].values():
            assert petgear.mod_text(bonus) in labels


def test_reunion_text_matches_the_announced_event(tmp_path):
    from cardline import db, petdefense, petreunion

    labels, messages = catalog("GAME_LABELS"), catalog("UI_MESSAGES")
    start = petreunion.next_start(1_800_000_000.0)
    con = db.connect(tmp_path / "reuniao.db")
    card = petreunion.view(con, None, start - 3600)
    con.close()
    assert {b["role"] for b in card["bros"]} == set(petreunion.ROLES)
    for target in card["focus_options"]:
        assert target["label"] in labels and target["text"] in labels
    assert set(petdefense.ANSWERS.values()) <= labels.keys()
    assert card["prize"]["each"] in labels and card["prize"]["all"] in labels
    # A hora muda nas sessões avulsas. O restante da explicação acompanha os prêmios do servidor.
    end = petreunion._hhmm(petreunion.spec(start)["end"])
    assert messages["reunion.queenPrize"][1].format(time=end) == f'A Rainha das Doze: {card["prize"]["queen"]}.'


def test_market_catalogs_cover_all_four_stalls_and_their_unlocks():
    from cardline import petgear, petlook, petshop

    labels, messages = catalog("GAME_LABELS"), catalog("UI_MESSAGES")
    for key, stall in pet.STALLS.items():
        assert {stall["label"], stall["text"]} <= labels.keys()
        assert set(petshop.UNLOCKS[key].values()) <= labels.keys()
        assert set(petshop.PRIZES[key]) <= labels.keys()
        if material := petshop.MATERIAL[key]:
            assert material[2] in labels
    for key, (name, _, _) in petshop.POTIONS.items():
        assert name in labels and "shop." + key in messages
    for look in petlook.LOOKS.values():
        assert look["label"] in labels
        if look.get("source"):
            assert look["source"] in labels
    for kind in petgear.KINDS.values():
        assert {kind["part"], *kind["shapes"]} <= labels.keys()
    for materials in petgear.MATERIALS.values():
        assert all(material[0] in labels for material in materials)
    for effect in petgear.EFFECTS.values():
        assert {effect["label"], effect["text"]} <= labels.keys()
    for gear_set in petgear.SETS.values():
        assert "Conjunto " + gear_set["label"] in labels
    for _, label, source, use in pet.RESOURCES:
        assert {label, source, use} <= labels.keys()


def test_the_guide_index_and_event_calendar_match_the_server():
    from cardline import petagenda, petmanual

    messages, labels = catalog("UI_MESSAGES"), catalog("GAME_LABELS")
    for section in petmanual.SECTIONS:
        for field in ("title", "summary"):
            assert messages[f"guide.{section['key']}.{field}"][1] == section[field]
    assert set(petagenda.KINDS.values()) <= labels.keys()
    assert petagenda.EXPERIMENTAL in labels
    assert {label for _, label in pet.BONDS} <= labels.keys()


def test_lair_covers_every_mechanic_weapon_and_relic_at_each_star_level():
    from cardline import petarms, petgear, petlair

    labels = catalog("GAME_LABELS")
    for specs in (petlair.AFFIXES, petlair.bosses(), petarms.ARMS, petgear.RELICS):
        for spec in specs.values():
            assert {spec["label"], spec["text"]} <= labels.keys()
    for element in petlair.WHEEL_LABELS.values():
        assert f"Imune {element}" in labels
    for key in petgear.RELICS:
        for stars in range(2, petgear.STARS_MAX + 1):
            indexes = iter(range(10))
            pattern = re.sub(r"\d+(?:,\d+)?", lambda _: "{n%d}" % next(indexes), petgear.relic_text(key, stars))
            assert set(re.findall(r"{n\d+}", pattern)) == set(re.findall(r"{n\d+}", labels[pattern]))


def test_active_defense_translates_teams_challenges_and_every_bestiary():
    from cardline import petbrain, petdefense, petpower, petskills

    labels, messages = catalog("GAME_LABELS"), catalog("UI_MESSAGES")
    for spec in petdefense.SPECIALS:
        for field in ("label", "text"):
            assert messages[f"defense.special.{spec['key']}.{field}"][1] == spec[field]
    for level in (1000, 2000, 4000, 6000):
        grade = petdefense.grade_view(level)
        assert grade["label"] in labels and (not grade["next"] or grade["next_label"] in labels)
    assert {petbrain.LABELS[m] for m in petbrain.MOODS} <= labels.keys()
    for element, power in petpower.POWERS.items():
        assert power["label"] in labels
        for other in petpower.POWERS:
            assert petpower.combo(element, other)["label"] in labels
    for place in petdefense.OF:
        assert pet.PLACES[place]["label"] in labels
        for monster in petdefense.bestiary(6000, place):
            assert monster["label"].removeprefix("Leva ") in labels
            text = monster["text"]
            if monster.get("boss"):
                tail = messages["defense.bossLives"][1].format(n=petdefense.BOSS_LIVES)
                assert text.endswith(" " + tail)
                text = text.removesuffix(" " + tail)
            assert text in labels
    assert set(petskills.IMMUNE.values()) <= labels.keys()
    for key in pet.WHEEL:
        row = {"name": "Brasa", "element": key}
        protected = next(b for b in petdefense.bestiary(6000, "praca", row, {}) if b["key"] == "protegido")
        assert messages["defense.protected"][1].format(name=row["name"], element=pet.ELEMENTS[key]["label"]) == protected["you"]


def test_defense_calls_and_rift_reactions_use_the_game_catalog():
    from cardline import petcall, petdefense, petrupture

    labels = catalog("GAME_LABELS")
    assert set(petrupture.REACTION_LABELS.values()) <= labels.keys()
    assert petcall.REFUND_RULE in labels
    for place in petdefense.OF:
        assert f"defende {pet._to(place)}" in labels
    for place, (_, reaction, _) in petrupture.REACTIONS.items():
        front = {"place": place, "reaction": reaction, "rare": next(iter(pet.RARE_OF.values()))}
        boss = petrupture._labels(front)["boss_label"]
        assert labels[boss] == "Corrupted " + labels[petdefense.BOSSES[place]["label"]]


def test_mind_covers_sleep_replays_and_expanded_activity():
    from cardline import petbehavior, petmind

    labels, messages = catalog("GAME_LABELS"), catalog("UI_MESSAGES")
    for source in (petmind.SITUATIONS, petmind.MOVE_LABELS, petmind.BOSS_LABELS,
                   petbehavior.STANCE_LABELS, petbehavior.CONTEXTS, petbehavior.ORIGINS):
        assert set(source.values()) <= labels.keys()
    assert {"O chefão", "A rodada da arena", "O desafio", "chefoes", "reprise"} <= labels.keys()
    assert {t[1] for t in petbehavior.TENDENCIES} <= labels.keys()
    for reason in petbehavior.REASONS.keys() - {"rede"}:
        assert f"mind.{reason}" in messages
    for row in petbehavior.INFLUENCE:
        assert row["label"] in labels
        assert messages["mind.influence." + row["key"]][1] == " ".join(row[k] for k in ("decides", "nature", "teach"))
    assert f"Hoje já foram {petmind.TEACH_DAY} ensinos: amanhã tem mais." in labels


def test_sparring_covers_the_skills_and_keeps_strikes_separate_from_roles():
    from cardline import petskills

    labels, messages = catalog("GAME_LABELS"), catalog("UI_MESSAGES")
    assert {skill["label"] for skill in petskills.SKILLS.values()} <= labels.keys()
    assert messages["spar.strike"] == ["Strike", "Golpe"]
    assert labels["Golpe"] == "Striker"
    assert messages["spar.hp"] == ["HP", "Vida"]
    assert labels["Vida"] == "Vitality"


def test_talent_names_choices_and_every_rank_effect_match_the_game():
    from cardline import petarena, petpower, petskills, pettalents

    labels, messages = catalog("GAME_LABELS"), catalog("UI_MESSAGES")
    assert messages["talent.focus"] == ["Focus", petpower.TALENTS["foco"]["label"]]
    assert labels["Foco"] == "Focused"  # o humor, usado na Mente
    assert set(petpower.BUILDS.values()) <= labels.keys()
    for group in petpower.PATHS.values():
        assert group["label"] in labels
    for item in [*(option for _, option in petpower.PATH_OF.values()), *petskills.SKILLS.values()]:
        assert {item["label"], item["text"]} <= labels.keys()
    for branch in pettalents.ATTRIBUTES.values():
        for _, label in branch:
            assert label in labels
    for _, amount, opens in pettalents.GATES.values():
        assert opens in labels
        for attr, label in pettalents.ATTRIBUTES["suporte"]:
            check_numeric_label(pettalents._node_text(attr, label, amount), labels)

    for key, spec in petpower.TALENTS.items():
        if not pettalents.offered(key):
            continue
        assert {spec["label"], pettalents.description(key)} <= labels.keys()
        variants = pettalents.VARIANTS.get(key, {})
        for name, text in variants.values():
            assert {name, text} <= labels.keys()
        for rank in range(1, 2 if key in petskills.STONES else 6):
            for pick in ([None, *variants] if rank == 5 else [None]):
                for text in pettalents.effect(key, rank, pick).values():
                    if text:
                        check_numeric_label(text, labels)

    source = (WEB / "app.js").read_text()
    table = source.split("const PET_REAL = {", 1)[1].split("};", 1)[0]
    fields = dict(re.findall(r"(\w+): \['([\w.]+)'", table))
    assert set().union(*petarena.TALENT_SHEET.values()) <= fields.keys()
    assert set(fields.values()) <= messages.keys()
    assert set(re.findall(r"'(talent\.\w+)'", source)) <= messages.keys()


def check_numeric_label(text, labels):
    # Em petCatalogText, cada número do texto ganha um campo na ordem em que aparece.
    numbers = iter(range(len(text)))
    key = re.sub(r"\d+(?:[,.]\d+)?", lambda _: "{n%d}" % next(numbers), text)
    assert key in labels, text
    assert sorted(re.findall(r"{n\d+}", key)) == sorted(re.findall(r"{n\d+}", labels[key])), text


def test_skill_bar_and_elemental_combos_cover_every_element_and_weapon():
    from cardline import petarms, petpower

    labels = catalog("GAME_LABELS")
    for arm in petarms.ARMS.values():
        assert {arm["label"], arm["skill"]} <= labels.keys()
    for element, power in petpower.POWERS.items():
        assert {power["label"], power["text"]} <= labels.keys()
        for partner in petpower.partners(element):
            assert {partner["element_label"], partner["label"], partner["text"]} <= labels.keys()


def test_inherited_talents_and_item_details_also_have_english_text():
    from cardline import petarms, petgear, petpower, petunique

    labels = catalog("GAME_LABELS")
    # A lembrança e a ficha de outro bichinho usam o texto de origem, inclusive de talentos antigos.
    for talent in petpower.TALENTS.values():
        assert talent["label"] in labels
        assert not talent["text"] or talent["text"] in labels
    for key, arm in petarms.ARMS.items():
        assert {arm["text"], *petarms.FIELDS[key].values()} <= labels.keys()
        check_numeric_label(petarms.value_text(key, arm["v"]), labels)
    for notch in petarms.NOTCHES.values():
        assert {notch["label"], notch["text"]} <= labels.keys()
    assert set(petarms.SKY.values()) <= labels.keys()
    for key in petunique.UNIQUES:
        item = petunique.describe(key, petgear.mod_text)
        assert {item["label"], item["lore"]} <= labels.keys()
        for context in item["contexts"]:
            assert context["label"] in labels
            check_numeric_label(context["text"], labels)
        for text in filter(None, (item["always"], item["res"])):  # quem só age num lugar vem sem o "sempre"
            check_numeric_label(text, labels)


def test_ranch_items_jobs_and_ideas_have_translations():
    from cardline import ideas, petranch

    labels = catalog("GAME_LABELS")
    assert set(ideas.STATUS.values()) <= labels.keys()
    assert set(petranch.KINDS.values()) <= labels.keys()
    for key, item in petranch.ITEMS.items():
        assert item["label"] in labels
        for level in range(1, len(petranch.LEVELS) + 1):
            check_numeric_label(petranch.describe(key, level), labels)
            for line in petranch.summary([(key, level)], "folha"):
                check_numeric_label(line, labels)
    for element in petranch.JOBS:
        for amount in (None, 1, 1.75):
            check_numeric_label(petranch.job_text(element, amount), labels)


def test_stat_help_and_the_next_steps_match_the_game():
    labels, messages = catalog("GAME_LABELS"), catalog("UI_MESSAGES")
    assert {f"stats.about.{key}" for key in pet.STATS} <= messages.keys()
    levels = {pet.level_of(xp) for _, _, xp in pet.STAGES}
    levels.update(place["min"] for place in pet.PLACES.values() if place.get("min"))
    for level in levels:
        for step in pet._road({"xp": pet.xp_for(max(1, level - 1))}):
            for item in step["items"]:
                assert item["label"] in labels and item["text"] in labels, item
