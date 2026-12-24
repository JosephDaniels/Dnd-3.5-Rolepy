
import os
import tempfile
import time

from models.character.generic_character import Character


def test_generic_character():

    with tempfile.TemporaryDirectory() as folder:

        filepath = os.path.join(
            folder,
            "test_character.json"
        )

        character = Character(
            name="Test Character",
            creator_name="Test Creator",
            campaign="Test Campaign"
        )

        original_id = character.character_id
        original_created = character.date_created

        character.save_to_json(filepath)

        first_modified = character.date_modified

        print("Initial save successful.")

        time.sleep(1)

        character.campaign = "Updated Campaign"

        character.save_to_json(filepath)

        second_modified = character.date_modified

        assert second_modified != first_modified
        assert character.character_id == original_id
        assert character.date_created == original_created

        loaded = Character.load_from_json(filepath)

        assert loaded.character_id == original_id
        assert loaded.date_created == original_created
        assert loaded.date_modified == second_modified
        assert loaded.campaign == "Updated Campaign"
        assert loaded.creator_name == "Test Creator"

        print("Modification timestamp updated.")
        print("Character ID preserved.")
        print("Creation date preserved.")
        print("Character data survived reload.")
        print("ALL TESTS PASSED!")


if __name__ == "__main__":
    test_generic_character()
