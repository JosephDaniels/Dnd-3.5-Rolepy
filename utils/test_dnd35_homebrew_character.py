
import os
import json
import tempfile
import traceback
from datetime import date

from models.character.dnd35homebrew.character import Dnd35HomebrewCharacter
from models.character.dnd35srd.class_progression import ClassProgression
from models.character.dnd35srd.character_skills import CharacterSkills

import sys
from pathlib import Path

# Find the project root (one directory above utility)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Add the project root to Python's import path
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# ============================================================
# TEST CONFIGURATION
# ============================================================

PASS = 0
FAIL = 0
BLOCKED = 0

RESULTS = []

print("\n" + "=" * 65)
print("D&D 3.5 HOMEBREW CHARACTER DIAGNOSTIC")
print("=" * 65)


def run_test(name, function):
    global PASS, FAIL, BLOCKED

    print(f"\nTEST: {name}")

    try:
        function()
        PASS += 1
        RESULTS.append(("PASS", name))
        print(f"  PASS: {name}")

    except Exception as error:
        FAIL += 1
        RESULTS.append(("FAIL", name, str(error)))
        print(f"  FAIL: {name}")
        print(f"  {type(error).__name__}: {error}")
        traceback.print_exc()


def run_blocked(name, reason):
    global BLOCKED

    BLOCKED += 1
    RESULTS.append(("BLOCKED", name, reason))
    print(f"\n  BLOCKED: {name}")
    print(f"  Reason: {reason}")


# ============================================================
# TEST FIXTURE
# ============================================================

character = None
constructor_worked = False


def create_diagnostic_character():
    """
    Create an isolated instance for testing methods even if
    the normal constructor is broken.

    This does NOT count as a successful construction test.
    """

    global character

    character = Dnd35HomebrewCharacter.__new__(
        Dnd35HomebrewCharacter
    )

    character.name = "Diagnostic Test Character"
    character.character_id = "diagnostic-test-id"

    character.ruleset = "3.5e Homebrew"
    character.hardcore = False

    character.class_progression = ClassProgression()
    character.skills = CharacterSkills()

    character.strength = 14
    character.dexterity = 12
    character.constitution = 16
    character.intelligence = 10
    character.wisdom = 13
    character.charisma = 8

    character.special_abilities = []

    character.position = {"x": 0, "y": 0}
    character.world = "ilymnia"

    character.journal = []
    character.experience_points = 0

    character.tags = []
    character.playable = True
    character.is_public = False

    character.hunger = 0
    character.thirst = 0

    character.discord_username = ""
    character.hometown = None

    character.date_created = str(date.today())
    character.date_modified = str(date.today())

    return character


# ============================================================
# TEST 1: IMPORT
# ============================================================

def assert_class_exists():
    assert Dnd35HomebrewCharacter is not None
    assert callable(Dnd35HomebrewCharacter)

run_test(
    "Import Homebrew Character",
    lambda: (
        assert_class_exists()
    )
)


# ============================================================
# TEST 2: CONSTRUCTION
# ============================================================

def test_construction():
    global character, constructor_worked

    character = Dnd35HomebrewCharacter("Test Character")
    constructor_worked = True

    assert character.name == "Test Character"


run_test("Character Construction", test_construction)


# ============================================================
# CREATE FALLBACK INSTANCE IF NEEDED
# ============================================================

if not constructor_worked:
    print("\nUsing diagnostic instance for independent method tests.")
    create_diagnostic_character()


# ============================================================
# TEST 3: IDENTITY AND METADATA
# ============================================================

def test_identity():
    assert character.name
    assert character.character_id
    assert character.ruleset == "3.5e Homebrew"
    assert isinstance(character.hardcore, bool)


def test_metadata():
    assert isinstance(character.tags, list)
    assert isinstance(character.playable, bool)
    assert isinstance(character.is_public, bool)
    assert isinstance(character.discord_username, str)


run_test("Identity and Ruleset", test_identity)
run_test("Character Metadata", test_metadata)


# ============================================================
# TEST 4: ABILITIES
# ============================================================

def test_abilities():
    abilities = [
        "strength",
        "dexterity",
        "constitution",
        "intelligence",
        "wisdom",
        "charisma"
    ]

    for ability in abilities:
        assert isinstance(getattr(character, ability), int)

    character.strength = 15
    assert character.strength == 15


run_test("Ability Scores", test_abilities)


# ============================================================
# TEST 5: CLASS PROGRESSION
# ============================================================

def test_class_progression():
    character.class_progression.add_class("Barbarian", 3)
    character.class_progression.add_class("Fighter", 2)

    assert character.class_progression.get_level("barbarian") == 3
    assert character.class_progression.get_level("fighter") == 2

    assert character.total_level() == 5


run_test("Class Progression", test_class_progression)


# ============================================================
# TEST 6: SKILLS
# ============================================================

def test_skills():
    character.skills.add_ranks("hide", 4)
    character.skills.add_ranks("climb", 3)

    assert character.skills.get_ranks("hide") == 4
    assert character.skills.get_ranks("climb") == 3

    character.skills["hide"] = 5

    assert character.skills["hide"] == 5
    assert character.skills.get_ability("hide") == "dexterity"


run_test("Character Skills", test_skills)


# ============================================================
# TEST 7: CHARACTER STATUS
# ============================================================

def test_status():
    status = character.get_status()

    assert isinstance(status, str)
    assert "Level" in status
    assert "STR" in status
    assert "CHA" in status


run_test("Character Status", test_status)


# ============================================================
# TEST 8: SPECIAL ABILITIES
# ============================================================

def test_special_abilities():
    assert isinstance(character.special_abilities, list)

    character.special_abilities.append("Test Ability")

    assert "Test Ability" in character.special_abilities


run_test("Special Abilities", test_special_abilities)


# ============================================================
# TEST 9: SAVING THROW CALCULATIONS
# ============================================================


def test_saving_throws():
    # Set the ability scores this test expects.
    character.constitution = 16
    character.dexterity = 12
    character.wisdom = 13

    # Isolate the calculation from external CSV files.
    character.class_progression = ClassProgression()
    character.class_progression.add_class("Fighter", 1)

    original_loader = character._load_progression_table

    def fake_progression_table(class_name, filepath):
        return [
            {
                "level": 1,
                "base_attack_bonus": "1",
                "fort": 2,
                "ref": 0,
                "will": 0,
                "special": []
            }
        ]

    try:
        character._load_progression_table = fake_progression_table

        fortitude = character.get_saving_throw("fortitude")
        reflex = character.get_saving_throw("reflex")
        will = character.get_saving_throw("will")

        assert fortitude["base_bonus"] == 2
        assert reflex["base_bonus"] == 0
        assert will["base_bonus"] == 0

        assert fortitude["total_bonus"] == 5
        assert reflex["total_bonus"] == 1
        assert will["total_bonus"] == 1

    finally:
        # Restore the real method, even if an assertion fails.
        character._load_progression_table = original_loader


# ============================================================
# TEST 10: INVALID SAVING THROW
# ============================================================

def test_invalid_save():
    try:
        character.get_saving_throw("invalid")
    except ValueError:
        return

    raise AssertionError("Invalid saving throw was accepted")


run_test("Invalid Saving Throw Rejection", test_invalid_save)


# ============================================================
# TEST 11: CLASS LEVEL ADDITION
# ============================================================

def test_add_class_level():
    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".csv",
        newline="",
        encoding="utf-8",
        delete=False
    ) as file:

        file.write(
            "level,base_attack_bonus,base_fortitude,"
            "base_reflex,base_will,special\n"
        )
        file.write("1,1,2,0,0,Test Feature\n")
        file.write("2,2,3,0,0,Second Feature\n")

        filepath = file.name

    try:
        character.class_progression = ClassProgression()
        character.special_abilities = []

        character.add_class_level("Test Class", filepath)

        assert character.class_progression.get_level("Test Class") == 1
        assert "Test Feature" in character.special_abilities

    finally:
        os.remove(filepath)


run_test("Adding Class Levels From CSV", test_add_class_level)


# ============================================================
# TEST 12: OBJECT INITIALIZATION
# ============================================================

def test_component_objects():
    assert isinstance(character.class_progression, ClassProgression)
    assert isinstance(character.skills, CharacterSkills)


if constructor_worked:
    run_test("Component Object Types", test_component_objects)
else:
    run_blocked(
        "Component Object Types",
        "Normal constructor failed. Diagnostic instance used."
    )



# ============================================================
# TEST 13: JSON SAVE
# ============================================================

saved_path = None


def test_json_save():
    global saved_path

    character.name = "diagnostic_test_character"

    save_directory = PROJECT_ROOT / "data" / "character_sheets"
    save_directory.mkdir(parents=True, exist_ok=True)

    saved_path = save_directory / "diagnostic_test_character.json"

    print(f"  Saving to: {saved_path}")

    result = character.save_to_json(str(saved_path))

    print(f"  Save method returned: {result}")
    print(f"  File exists: {saved_path.exists()}")

    assert saved_path.exists(), (
        f"File was not created: {saved_path}"
    )

    with open(saved_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    assert isinstance(data, dict)
    assert data.get("name") == character.name


run_test("JSON Saving", test_json_save)




# ============================================================
# TEST 14: JSON LOADING
# ============================================================

def test_json_loading():
    assert saved_path is not None

    loaded = Dnd35HomebrewCharacter.from_json(saved_path)

    assert loaded.name == character.name
    assert isinstance(loaded.class_progression, ClassProgression)
    assert isinstance(loaded.skills, CharacterSkills)


if saved_path is not None and Path(saved_path).exists():
    run_test("JSON Loading and Object Reconstruction", test_json_loading)
else:
    run_blocked(
        "JSON Loading and Object Reconstruction",
        "JSON saving failed."
    )


# ============================================================
# CLEANUP
# ============================================================

if saved_path and os.path.exists(saved_path):
    os.remove(saved_path)


# ============================================================
# FINAL REPORT
# ============================================================

print("\n" + "=" * 65)
print("DIAGNOSTIC RESULTS")
print("=" * 65)

print(f"\nPASSED:  {PASS}")
print(f"FAILED:  {FAIL}")
print(f"BLOCKED: {BLOCKED}")

print("\nFAILURE DETAILS")

for result in RESULTS:
    if result[0] == "FAIL":
        print(f"\n[FAIL] {result[1]}")
        print(f"       {result[2]}")

print("\nBLOCKED TESTS")

for result in RESULTS:
    if result[0] == "BLOCKED":
        print(f"\n[BLOCKED] {result[1]}")
        print(f"          {result[2]}")

print("\n" + "=" * 65)

if FAIL == 0 and BLOCKED == 0:
    print("ALL DIAGNOSTIC TESTS PASSED!")
else:
    print("DIAGNOSTIC FINISHED WITH ISSUES.")
    print("Review every failure before considering the character ready.")

print("=" * 65)
