
import os
import tempfile
import time

from models.character.generic_character import Character


def test_character_defaults():
    """Test that a new character receives sensible defaults."""

    character = Character()

    assert character.character_id
    assert character.name == ""
    assert character.full_name == ""
    assert character.age is None
    assert character.gender == ""

    assert character.description == ""
    assert character.hair_colour == ""
    assert character.eye_colour == ""
    assert character.skin_colour == ""

    assert character.personality == ""
    assert character.history == ""

    assert character.tags == []
    assert character.playable is True
    assert character.is_public is False
    assert character.adoptable is False

    print("PASSED: Default character values.")


def test_character_serialization():
    """Test that all character fields survive saving and loading."""

    with tempfile.TemporaryDirectory() as folder:

        filepath = os.path.join(folder, "test_character.json")

        character = Character(
            name="Stray",
            full_name="Stray Nightshade",
            age=28,
            gender="Female",

            description="A mysterious travelling magician.",
            hair_colour="Black with red streaks",
            eye_colour="Red",
            skin_colour="Pale",
            height="5'8",
            weight="150 lbs",
            build="Athletic",
            notable_marks="A small scar above the left eyebrow.",

            personality="Clever, sarcastic, and curious.",
            history="A wandering magician with a mysterious past.",

            campaign="The Forgotten Kingdom",
            tags=["Magician", "Vampire", "Traveller"],

            playable=True,
            is_public=True,
            adoptable=False,

            creator_name="Test Creator",
            discord_username="TestUser",
            owner_id="123456789"
        )

        original_id = character.character_id
        original_created = character.date_created

        character.save_to_json(filepath)

        assert os.path.exists(filepath)

        first_modified = character.date_modified

        print("PASSED: Initial character save.")

        # Allow the timestamp to advance by one second.
        time.sleep(1.1)

        character.personality = "Quiet, observant, and sarcastic."

        character.save_to_json(filepath)

        second_modified = character.date_modified

        assert second_modified != first_modified

        print("PASSED: Modification timestamp updated.")

        loaded = Character.load_from_json(filepath)

        # Identification
        assert loaded.character_id == original_id

        # Basic information
        assert loaded.name == "Stray"
        assert loaded.full_name == "Stray Nightshade"
        assert loaded.age == 28
        assert loaded.gender == "Female"

        # Appearance
        assert loaded.description == "A mysterious travelling magician."
        assert loaded.hair_colour == "Black with red streaks"
        assert loaded.eye_colour == "Red"
        assert loaded.skin_colour == "Pale"
        assert loaded.height == "5'8"
        assert loaded.weight == "150 lbs"
        assert loaded.build == "Athletic"
        assert loaded.notable_marks == "A small scar above the left eyebrow."

        # Personality and background
        assert loaded.personality == "Quiet, observant, and sarcastic."
        assert loaded.history == "A wandering magician with a mysterious past."

        # Campaign information
        assert loaded.campaign == "The Forgotten Kingdom"
        assert loaded.tags == ["Magician", "Vampire", "Traveller"]

        # Availability
        assert loaded.playable is True
        assert loaded.is_public is True
        assert loaded.adoptable is False

        # Ownership
        assert loaded.creator_name == "Test Creator"
        assert loaded.discord_username == "TestUser"
        assert loaded.owner_id == "123456789"

        # Dates
        assert loaded.date_created == original_created
        assert loaded.date_modified == second_modified

        print("PASSED: Character ID preserved.")
        print("PASSED: Basic information preserved.")
        print("PASSED: Appearance information preserved.")
        print("PASSED: Personality and history preserved.")
        print("PASSED: Campaign information preserved.")
        print("PASSED: Availability settings preserved.")
        print("PASSED: Ownership information preserved.")
        print("PASSED: Creation date preserved.")
        print("PASSED: Character successfully reloaded.")


def test_character_aliases():
    """Test character name convenience properties."""

    character = Character(name="Original Name")

    assert character.display_name == "Original Name"
    assert character.character_name == "Original Name"

    character.character_name = "Updated Name"

    assert character.name == "Updated Name"
    assert character.display_name == "Updated Name"

    print("PASSED: Character name properties.")


def run_all_tests():

    print("\n===================================")
    print(" GENERIC CHARACTER MODEL TESTS")
    print("===================================\n")

    test_character_defaults()
    test_character_serialization()
    test_character_aliases()

    print("\n===================================")
    print(" ALL TESTS PASSED!")
    print("===================================\n")


if __name__ == "__main__":
    run_all_tests()
