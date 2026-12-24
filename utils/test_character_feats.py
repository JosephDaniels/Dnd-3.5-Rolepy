from models.character.dnd35srd.character_feats import CharacterFeats

import sys
from pathlib import Path

# Find the project root (one directory above utility)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Add the project root to Python's import path
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
def run_test(name, function):
    try:
        function()
        print(f"PASS: {name}")
        return True

    except Exception as error:
        print(f"FAIL: {name}")
        print(f"    {type(error).__name__}: {error}")
        return False


def test_construction():
    feats = CharacterFeats()

    assert len(feats) == 0
    assert feats.feats == []
    assert feats.custom_data == {}


def test_add_feat():
    feats = CharacterFeats()

    result = feats.add_feat("Power Attack")

    assert result["name"] == "Power Attack"
    assert feats.has_feat("Power Attack")


def test_add_feat_with_details():
    feats = CharacterFeats()

    feats.add_feat(
        "Dodge",
        feat_type="General",
        description="Gain a dodge bonus to AC.",
        prerequisites=["Dexterity 13"],
        source="D&D 3.5e SRD",
        bonus=True,
        level_acquired=1
    )

    feat = feats.get_feat("Dodge")

    assert feat["feat_type"] == "General"
    assert feat["description"] == "Gain a dodge bonus to AC."
    assert feat["prerequisites"] == ["Dexterity 13"]
    assert feat["bonus"] is True
    assert feat["level_acquired"] == 1


def test_add_feat_dictionary():
    feats = CharacterFeats()

    feats.add_feat({
        "name": "Toughness",
        "feat_type": "General",
        "effects": {"hit_points": 3}
    })

    feat = feats.get_feat("Toughness")

    assert feat["effects"]["hit_points"] == 3
    assert feat["source"] == ""


def test_invalid_feat():
    feats = CharacterFeats()

    try:
        feats.add_feat("")
    except ValueError:
        return

    raise AssertionError("Empty feat name should fail.")


def test_invalid_feat_type():
    feats = CharacterFeats()

    try:
        feats.add_feat(123)
    except TypeError:
        return

    raise AssertionError("Invalid feat type should fail.")


def test_duplicate_feat():
    feats = CharacterFeats()

    feats.add_feat("Power Attack")

    try:
        feats.add_feat("Power Attack")
    except ValueError:
        return

    raise AssertionError("Duplicate feat should fail.")


def test_different_feat_selections():
    feats = CharacterFeats()

    feats.add_feat("Skill Focus", selection="Hide")
    feats.add_feat("Skill Focus", selection="Listen")

    assert feats.count() == 2
    assert feats.has_feat("Skill Focus", "Hide")
    assert feats.has_feat("Skill Focus", "Listen")


def test_get_feat():
    feats = CharacterFeats()

    feats.add_feat("Dodge")

    assert feats.get_feat("Dodge") is not None
    assert feats.get_feat("Power Attack") is None


def test_get_feats():
    feats = CharacterFeats()

    feats.add_feat("Dodge", feat_type="General")
    feats.add_feat("Weapon Focus", feat_type="Combat")
    feats.add_feat("Power Attack", feat_type="General", bonus=True)

    general = feats.get_feats(feat_type="General")
    combat = feats.get_feats(feat_type="Combat")
    bonus = feats.get_feats(bonus=True)

    assert len(general) == 2
    assert len(combat) == 1
    assert len(bonus) == 1


def test_get_feats_by_source():
    feats = CharacterFeats()

    feats.add_feat("Dodge", source="SRD")
    feats.add_feat("Power Attack", source="Homebrew")

    results = feats.get_feats(source="SRD")

    assert len(results) == 1
    assert results[0]["name"] == "Dodge"


def test_remove_feat():
    feats = CharacterFeats()

    feats.add_feat("Dodge")

    assert feats.remove_feat("Dodge") is True
    assert feats.has_feat("Dodge") is False
    assert feats.remove_feat("Dodge") is False


def test_dictionary_access():
    feats = CharacterFeats()

    feats.add_feat("Dodge")

    assert feats["Dodge"]["name"] == "Dodge"
    assert "Dodge" in feats
    assert "Power Attack" not in feats


def test_iteration():
    feats = CharacterFeats()

    feats.add_feat("Dodge")
    feats.add_feat("Power Attack")

    names = [feat["name"] for feat in feats]

    assert names == ["Dodge", "Power Attack"]


def test_serialization():
    feats = CharacterFeats()

    feats.add_feat(
        "Power Attack",
        feat_type="Combat",
        effects={"attack_penalty": -3},
        bonus=True
    )

    data = feats.to_dict()

    assert "feats" in data
    assert "custom_data" in data
    assert data["feats"][0]["name"] == "Power Attack"


def test_deserialization():
    original = CharacterFeats()

    original.add_feat(
        "Dodge",
        selection=None,
        bonus=True
    )

    data = original.to_dict()
    restored = CharacterFeats.from_dict(data)

    assert isinstance(restored, CharacterFeats)
    assert restored.has_feat("Dodge")
    assert restored.get_feat("Dodge")["bonus"] is True


def test_legacy_list_deserialization():
    data = ["Dodge", "Power Attack"]

    feats = CharacterFeats.from_dict(data)

    assert feats.has_feat("Dodge")
    assert feats.has_feat("Power Attack")
    assert feats.count() == 2


def test_custom_data_serialization():
    feats = CharacterFeats()

    feats.custom_data["test"] = "example"

    restored = CharacterFeats.from_dict(feats.to_dict())

    assert restored.custom_data["test"] == "example"


# --------------------------------------------------
# TEST RUNNER
# --------------------------------------------------

tests = [
    ("Construction", test_construction),
    ("Add Feat", test_add_feat),
    ("Add Feat With Details", test_add_feat_with_details),
    ("Add Feat Dictionary", test_add_feat_dictionary),
    ("Invalid Feat", test_invalid_feat),
    ("Invalid Feat Type", test_invalid_feat_type),
    ("Duplicate Feat", test_duplicate_feat),
    ("Different Feat Selections", test_different_feat_selections),
    ("Get Feat", test_get_feat),
    ("Get Feats", test_get_feats),
    ("Get Feats By Source", test_get_feats_by_source),
    ("Remove Feat", test_remove_feat),
    ("Dictionary Access", test_dictionary_access),
    ("Iteration", test_iteration),
    ("Serialization", test_serialization),
    ("Deserialization", test_deserialization),
    ("Legacy List Deserialization", test_legacy_list_deserialization),
    ("Custom Data Serialization", test_custom_data_serialization)
]

passed = 0
failed = 0

print("\n========================================")
print("CHARACTER FEATS TEST SUITE")
print("========================================\n")

for name, function in tests:
    if run_test(name, function):
        passed += 1
    else:
        failed += 1

print("\n========================================")
print("TEST SUMMARY")
print("========================================")
print(f"Total tests: {len(tests)}")
print(f"Passed:      {passed}")
print(f"Failed:      {failed}")

if failed:
    print("\nSome tests failed.")
else:
    print("\nAll tests passed!")

print("========================================")