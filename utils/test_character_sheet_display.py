
import os
import tempfile

from models.character.dnd35srd.dnd35_srd_character import Dnd35SRDCharacter

import sys
from pathlib import Path

# Find the project root (one directory above utility)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Add the project root to Python's import path
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def test_character_sheet_display():

    character = Dnd35SRDCharacter("Test Character")

    character.race = "Human"
    character.alignment = "Neutral Good"
    character.strength = 16
    character.dexterity = 14
    character.constitution = 12
    character.intelligence = 13
    character.wisdom = 10
    character.charisma = 8

    character.experience_points = 1000
    character.hit_points = 18
    character.maximum_hit_points = 18

    character.languages = ["Common", "Dwarven"]
    character.feats.add_feat("Power Attack")

    character.skills.add_ranks("appraise", 2)
    character.skills.add_ranks("climb", 3)
    character.skills.add_ranks("knowledge_arcana", 5)

    character.special_abilities = [
        "Bonus Feat",
        "Bravery"
    ]

    character.inventory = [
        "Longsword",
        "Wooden Shield",
        "Backpack"
    ]

    character.background = "A former soldier."

    # Test generated sheet
    sheet = character.get_character_sheet()

    assert "Test Character" in sheet
    assert "Human" in sheet
    assert "Neutral Good" in sheet
    assert "Power Attack" in sheet
    assert "Longsword" in sheet
    assert "Bonus Feat" in sheet
    assert "Common" in sheet

    assert "Appraise" in sheet
    assert "2 ranks" in sheet
    assert "Knowledge Arcana" in sheet
    assert "Climb" in sheet
    assert "Total:" in sheet

    # Test printing
    print("\n")
    character.print_character_sheet()

    # Test text export
    with tempfile.TemporaryDirectory() as folder:

        filepath = os.path.join(folder, "test_sheet.txt")

        returned_path = character.export_character_sheet(filepath)

        assert os.path.exists(filepath)
        assert returned_path == filepath

        with open(filepath, "r", encoding="utf-8") as file:
            exported_sheet = file.read()

        assert exported_sheet == sheet

    print("\nAll character sheet display tests passed!")


if __name__ == "__main__":
    test_character_sheet_display()
