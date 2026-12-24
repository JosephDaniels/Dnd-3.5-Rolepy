
import os
import csv
import tempfile
import time

from models import character as srd_module

from models.character.dnd35srd.dnd35_srd_character import Dnd35SRDCharacter
from models.character.generic_character import Character
from models.character.dnd35srd.class_progression import ClassProgression
from models.character.dnd35srd.character_skills import CharacterSkills
from models.character.dnd35srd.character_feats import CharacterFeats

import sys
from pathlib import Path

# Find the project root (one directory above utility)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Add the project root to Python's import path
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# --------------------------------------------------
# TEST RESULTS
# --------------------------------------------------

results = []


def run_test(test_name, test_function):
    """Run one test and record its result without stopping the suite."""
    try:
        test_function()
        results.append((test_name, "PASS", None))
        print(f"✅ PASS: {test_name}")

    except Exception as error:
        results.append((test_name, "FAIL", str(error)))
        print(f"❌ FAIL: {test_name}")
        print(f"   {type(error).__name__}: {error}")


def assert_equal(actual, expected, message=""):
    assert actual == expected, (
        message or f"Expected {expected!r}, got {actual!r}"
    )


def create_character():
    return Dnd35SRDCharacter("Test Character")


def create_progression_csv(folder, class_name, rows):
    """Create a temporary class progression CSV."""
    filename = (
        "dnd35srd_character_class_progression_"
        f"{class_name.lower().replace(' ', '_')}.csv"
    )

    filepath = os.path.join(folder, filename)

    with open(filepath, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "level",
                "base_attack_bonus",
                "base_fortitude",
                "base_reflex",
                "base_will",
                "special"
            ]
        )

        writer.writeheader()
        writer.writerows(rows)

    return filepath


# --------------------------------------------------
# IMPORTS AND CONSTRUCTION
# --------------------------------------------------

def test_import():
    assert Dnd35SRDCharacter is not None


def test_inheritance():
    character = create_character()

    assert isinstance(character, Character)


def test_construction():
    character = create_character()

    assert_equal(character.name, "Test Character")
    assert_equal(character.ruleset, "D&D 3.5e SRD")
    assert character.character_id



def test_generic_character_fields():
    character = create_character()

    expected_fields = [
        "owner_id",
        "discord_username",
        "tags",
        "playable",
        "is_private",
        "adoptable",
        "campaign",
        "date_created",
        "date_modified",
        "last_login"
    ]

    missing_fields = [
        field for field in expected_fields
        if not hasattr(character, field)
    ]

    assert not missing_fields, (
        f"Missing inherited Character fields: {missing_fields}"
    )


def test_character_details():
    character = create_character()

    assert_equal(character.race, "")
    assert_equal(character.alignment, "")
    assert_equal(character.deity, "")
    assert_equal(character.size, "Medium")
    assert_equal(character.base_speed, 30)
    assert_equal(character.languages, [])


def test_ability_score_defaults():
    character = create_character()

    for ability in (
        "strength",
        "dexterity",
        "constitution",
        "intelligence",
        "wisdom",
        "charisma"
    ):
        assert_equal(getattr(character, ability), 10)


def test_ability_modifier_calculation():
    character = create_character()

    assert_equal(character.get_ability_modifier(10), 0)
    assert_equal(character.get_ability_modifier(12), 1)
    assert_equal(character.get_ability_modifier(14), 2)
    assert_equal(character.get_ability_modifier(8), -1)
    assert_equal(character.get_ability_modifier(7), -2)


def test_all_ability_modifiers():
    character = create_character()

    character.strength = 18
    character.dexterity = 14
    character.constitution = 12
    character.intelligence = 10
    character.wisdom = 8
    character.charisma = 6

    expected = {
        "strength": 4,
        "dexterity": 2,
        "constitution": 1,
        "intelligence": 0,
        "wisdom": -1,
        "charisma": -2
    }

    assert_equal(character.get_ability_modifiers(), expected)


# --------------------------------------------------
# CLASS PROGRESSION
# --------------------------------------------------

def test_class_progression_component():
    character = create_character()

    assert isinstance(character.class_progression, ClassProgression)


def test_skill_component():
    character = create_character()

    assert isinstance(character.skills, CharacterSkills)


def test_total_level():
    character = create_character()

    character.class_progression["fighter"] = 3
    character.class_progression["rogue"] = 2

    assert_equal(character.total_level(), 5)


def test_get_class_level():
    character = create_character()

    character.class_progression["fighter"] = 4

    assert_equal(character.get_class_level("fighter"), 4)


def test_status_summary():
    character = create_character()

    character.class_progression["fighter"] = 3
    character.strength = 16

    status = character.get_status()

    assert "Level 3" in status
    assert "STR 16" in status


# --------------------------------------------------
# PROGRESSION TABLE LOADING
# --------------------------------------------------

def test_load_progression_table():
    character = create_character()

    with tempfile.TemporaryDirectory() as folder:
        filepath = create_progression_csv(
            folder,
            "fighter",
            [
                {
                    "level": 1,
                    "base_attack_bonus": "+1",
                    "base_fortitude": 2,
                    "base_reflex": 0,
                    "base_will": 0,
                    "special": "Bonus Feat"
                }
            ]
        )

        table = character._load_progression_table(
            "fighter",
            filepath
        )

        assert_equal(len(table), 1)
        assert_equal(table[0]["level"], 1)
        assert_equal(table[0]["base_attack_bonus"], "+1")
        assert_equal(table[0]["fort"], 2)
        assert_equal(table[0]["ref"], 0)
        assert_equal(table[0]["will"], 0)
        assert_equal(table[0]["special"], ["Bonus Feat"])


def test_missing_progression_file():
    character = create_character()

    try:
        character._load_progression_table(
            "fighter",
            "this_file_does_not_exist.csv"
        )
    except FileNotFoundError:
        return

    raise AssertionError("Expected FileNotFoundError")


# --------------------------------------------------
# BASE ATTACK BONUS
# --------------------------------------------------

def test_base_attack_bonus():
    character = create_character()

    with tempfile.TemporaryDirectory() as folder:
        filepath = create_progression_csv(
            folder,
            "fighter",
            [
                {
                    "level": 1,
                    "base_attack_bonus": "+1",
                    "base_fortitude": 2,
                    "base_reflex": 0,
                    "base_will": 0,
                    "special": ""
                },
                {
                    "level": 2,
                    "base_attack_bonus": "+2",
                    "base_fortitude": 3,
                    "base_reflex": 0,
                    "base_will": 0,
                    "special": ""
                },
                {
                    "level": 3,
                    "base_attack_bonus": "+3",
                    "base_fortitude": 3,
                    "base_reflex": 1,
                    "base_will": 1,
                    "special": ""
                }
            ]
        )

        character.class_progression["fighter"] = 3

        character._get_class_progression_file = (
            lambda class_name: filepath
        )

        assert_equal(character.get_base_attack_bonus(), 3)


def test_multiclass_base_attack_bonus():
    character = create_character()

    with tempfile.TemporaryDirectory() as folder:
        fighter_file = create_progression_csv(
            folder,
            "fighter",
            [
                {
                    "level": 1,
                    "base_attack_bonus": "+1",
                    "base_fortitude": 2,
                    "base_reflex": 0,
                    "base_will": 0,
                    "special": ""
                }
            ]
        )

        rogue_file = create_progression_csv(
            folder,
            "rogue",
            [
                {
                    "level": 1,
                    "base_attack_bonus": "+0",
                    "base_fortitude": 0,
                    "base_reflex": 2,
                    "base_will": 0,
                    "special": ""
                }
            ]
        )

        files = {
            "fighter": fighter_file,
            "rogue": rogue_file
        }

        character.class_progression["fighter"] = 1
        character.class_progression["rogue"] = 1

        character._get_class_progression_file = (
            lambda class_name: files[class_name]
        )

        assert_equal(character.get_base_attack_bonus(), 1)


def test_attack_bonuses():
    character = create_character()

    # Test iterative attacks independently of CSV loading.
    character.get_base_attack_bonus = lambda: 11

    assert_equal(
        character.get_attack_bonuses(),
        [11, 6, 1]
    )


def test_zero_attack_bonus():
    character = create_character()

    character.get_base_attack_bonus = lambda: 0

    assert_equal(character.get_attack_bonuses(), [0])


# --------------------------------------------------
# SAVING THROWS
# --------------------------------------------------

def test_base_saving_throw():
    character = create_character()

    with tempfile.TemporaryDirectory() as folder:
        filepath = create_progression_csv(
            folder,
            "fighter",
            [
                {
                    "level": 1,
                    "base_attack_bonus": "+1",
                    "base_fortitude": 2,
                    "base_reflex": 0,
                    "base_will": 0,
                    "special": ""
                }
            ]
        )

        character.class_progression["fighter"] = 1

        character._get_class_progression_file = (
            lambda class_name: filepath
        )

        assert_equal(character.get_base_save_bonus("fortitude"), 2)
        assert_equal(character.get_base_save_bonus("reflex"), 0)
        assert_equal(character.get_base_save_bonus("will"), 0)


def test_saving_throw_ability_modifiers():
    character = create_character()

    character.constitution = 16
    character.dexterity = 14
    character.wisdom = 12

    character.get_base_save_bonus = lambda save_type: 2

    fortitude = character.get_saving_throw("fortitude")
    reflex = character.get_saving_throw("reflex")
    will = character.get_saving_throw("will")

    assert_equal(fortitude["total_bonus"], 5)
    assert_equal(reflex["total_bonus"], 4)
    assert_equal(will["total_bonus"], 3)


def test_saving_throw_short_names():
    character = create_character()

    character.get_base_save_bonus = lambda save_type: 1

    assert_equal(
        character.get_saving_throw("fort")["ability_name"],
        "constitution"
    )

    assert_equal(
        character.get_saving_throw("ref")["ability_name"],
        "dexterity"
    )


def test_invalid_saving_throw():
    character = create_character()

    try:
        character.get_saving_throw("luck")
    except ValueError:
        return

    raise AssertionError("Expected ValueError for invalid saving throw")


# --------------------------------------------------
# LEVELING UP
# --------------------------------------------------

def test_add_class_level():
    character = create_character()

    with tempfile.TemporaryDirectory() as folder:
        filepath = create_progression_csv(
            folder,
            "fighter",
            [
                {
                    "level": 1,
                    "base_attack_bonus": "+1",
                    "base_fortitude": 2,
                    "base_reflex": 0,
                    "base_will": 0,
                    "special": "Bonus Feat"
                },
                {
                    "level": 2,
                    "base_attack_bonus": "+2",
                    "base_fortitude": 3,
                    "base_reflex": 0,
                    "base_will": 0,
                    "special": "Bravery"
                }
            ]
        )

        character.add_class_level("fighter", filepath)

        assert_equal(character.get_class_level("fighter"), 1)
        assert "Bonus Feat" in character.special_abilities


# --------------------------------------------------
# JSON SAVE AND LOAD
# --------------------------------------------------

def test_json_save_and_load():
    character = create_character()

    character.race = "Human"
    character.alignment = "Neutral Good"
    character.strength = 16
    character.experience_points = 1000
    character.class_progression["fighter"] = 2

    with tempfile.TemporaryDirectory() as folder:

        original_root = srd_module.PROJECT_ROOT
        srd_module.PROJECT_ROOT = folder

        try:
            character.save_to_json()

            filepath = os.path.join(
                folder,
                "data",
                "character_sheets",
                "test_character.json"
            )

            assert os.path.exists(filepath)

            loaded = Dnd35SRDCharacter.from_json(filepath)

            assert_equal(loaded.name, character.name)
            assert_equal(loaded.race, "Human")
            assert_equal(loaded.strength, 16)
            assert_equal(loaded.experience_points, 1000)
            assert_equal(loaded.total_level(), 2)

            assert isinstance(
                loaded.class_progression,
                ClassProgression
            )

            assert isinstance(
                loaded.skills,
                CharacterSkills
            )

        finally:
            srd_module.PROJECT_ROOT = original_root


def test_character_lifecycle():
    character = create_character()

    # Initial character creation
    character.race = "Human"
    character.alignment = "Neutral Good"
    character.strength = 16
    character.experience_points = 0

    with tempfile.TemporaryDirectory() as folder:

        original_root = srd_module.PROJECT_ROOT
        srd_module.PROJECT_ROOT = folder

        try:
            # STEP 1: Save the newly created character
            character.save_to_json()

            filepath = os.path.join(
                folder,
                "data",
                "character_sheets",
                "test_character.json"
            )

            assert os.path.exists(filepath)

            first_modified = character.date_modified

            # STEP 2: Load the newly created character
            loaded = Dnd35SRDCharacter.from_json(filepath)

            assert_equal(loaded.name, character.name)
            assert_equal(loaded.race, "Human")
            assert_equal(loaded.strength, 16)
            assert_equal(loaded.total_level(), 0)

            # STEP 3: Level up the character
            progression_filepath = create_progression_csv(
                folder,
                "fighter",
                [
                    {
                        "level": 1,
                        "base_attack_bonus": "+1",
                        "base_fortitude": 2,
                        "base_reflex": 0,
                        "base_will": 0,
                        "special": "Bonus Feat"
                    },
                    {
                        "level": 2,
                        "base_attack_bonus": "+2",
                        "base_fortitude": 3,
                        "base_reflex": 0,
                        "base_will": 0,
                        "special": "Bravery"
                    }
                ]
            )

            loaded.add_class_level("fighter", progression_filepath)
            loaded.add_class_level("fighter", progression_filepath)

            assert_equal(loaded.get_class_level("fighter"), 2)
            assert_equal(loaded.total_level(), 2)

            assert "Bonus Feat" in loaded.special_abilities
            assert "Bravery" in loaded.special_abilities

            # STEP 4: Add additional character data
            loaded.experience_points = 1000
            loaded.feats.add_feat(
                "Power Attack",
                feat_type="Combat"
            )

            assert loaded.feats.has_feat("Power Attack")

            # STEP 5: Save the updated character
            time.sleep(0.01)

            loaded.save_to_json()

            second_modified = loaded.date_modified

            assert first_modified != second_modified
            assert second_modified > first_modified

            # STEP 6: Load the updated character again
            final_character = Dnd35SRDCharacter.from_json(filepath)

            # Identity and character details
            assert_equal(final_character.name, character.name)
            assert_equal(final_character.race, "Human")
            assert_equal(final_character.alignment, "Neutral Good")
            assert_equal(final_character.strength, 16)

            # Class progression
            assert_equal(final_character.get_class_level("fighter"), 2)
            assert_equal(final_character.total_level(), 2)

            # Experience
            assert_equal(final_character.experience_points, 1000)

            # Special abilities
            assert "Bonus Feat" in final_character.special_abilities
            assert "Bravery" in final_character.special_abilities

            # Feats
            assert final_character.feats.has_feat("Power Attack")

            # Component reconstruction
            assert isinstance(
                final_character.class_progression,
                ClassProgression
            )

            assert isinstance(
                final_character.skills,
                CharacterSkills
            )

            assert isinstance(
                final_character.feats,
                CharacterFeats
            )

            # Timestamp preservation
            assert_equal(
                final_character.date_modified,
                second_modified
            )

        finally:
            srd_module.PROJECT_ROOT = original_root


# --------------------------------------------------
# TEST RUNNER
# --------------------------------------------------

def run_all_tests():
    tests = [
        ("Import", test_import),
        ("Character Inheritance", test_inheritance),
        ("Character Construction", test_construction),
        ("Generic Character Fields", test_generic_character_fields),

        ("Character Details", test_character_details),
        ("Ability Score Defaults", test_ability_score_defaults),
        ("Ability Modifier Calculation", test_ability_modifier_calculation),
        ("All Ability Modifiers", test_all_ability_modifiers),

        ("Class Progression Component", test_class_progression_component),
        ("Skill Component", test_skill_component),
        ("Total Level", test_total_level),
        ("Get Class Level", test_get_class_level),
        ("Status Summary", test_status_summary),

        ("Load Progression Table", test_load_progression_table),
        ("Missing Progression File", test_missing_progression_file),

        ("Base Attack Bonus", test_base_attack_bonus),
        ("Multiclass Base Attack Bonus", test_multiclass_base_attack_bonus),
        ("Attack Bonuses", test_attack_bonuses),
        ("Zero Attack Bonus", test_zero_attack_bonus),

        ("Base Saving Throw", test_base_saving_throw),
        ("Saving Throw Ability Modifiers", test_saving_throw_ability_modifiers),
        ("Saving Throw Short Names", test_saving_throw_short_names),
        ("Invalid Saving Throw", test_invalid_saving_throw),

        ("Add Class Level", test_add_class_level),

        ("JSON Save and Load", test_json_save_and_load),

        ("Character Feats Component", test_feats_component),
        ("Add Character Feat", test_add_character_feat),
        ("Character Feat Selection", test_character_feat_selection),
        ("Character Feat Serialization", test_character_feat_serialization),

        ("Character Lifecycle", test_character_lifecycle)
    ]

    print("\n" + "=" * 55)
    print("D&D 3.5e SRD CHARACTER TEST SUITE")
    print("=" * 55 + "\n")

    for test_name, test_function in tests:
        run_test(test_name, test_function)

    print("\n" + "=" * 55)
    print("TEST SUMMARY")
    print("=" * 55)

    passed = sum(1 for _, result, _ in results if result == "PASS")
    failed = sum(1 for _, result, _ in results if result == "FAIL")

    print(f"Total tests: {len(results)}")
    print(f"Passed:      {passed}")
    print(f"Failed:      {failed}")

    if failed:
        print("\nFAILED TESTS:")

        for name, result, error in results:
            if result == "FAIL":
                print(f"\n❌ {name}")
                print(f"   {error}")

    else:
        print("\n🎉 All tests passed!")

    print("=" * 55)

def test_feats_component():
    character = create_character()

    assert isinstance(character.feats, CharacterFeats)


def test_add_character_feat():
    character = create_character()

    character.feats.add_feat(
        "Power Attack",
        feat_type="Combat"
    )

    assert character.feats.has_feat("Power Attack")


def test_character_feat_selection():
    character = create_character()

    character.feats.add_feat(
        "Skill Focus",
        selection="Hide"
    )

    character.feats.add_feat(
        "Skill Focus",
        selection="Listen"
    )

    assert character.feats.count() == 2


def test_character_feat_serialization():
    character = create_character()

    character.feats.add_feat(
        "Dodge",
        bonus=True
    )

    data = character.feats.to_dict()
    restored = CharacterFeats.from_dict(data)

    assert restored.has_feat("Dodge")
    assert restored.get_feat("Dodge")["bonus"] is True


if __name__ == "__main__":
    run_all_tests()
