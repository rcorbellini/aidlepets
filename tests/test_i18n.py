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
    for name in ("app.js", "landing.js", "petnatal.js"):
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
