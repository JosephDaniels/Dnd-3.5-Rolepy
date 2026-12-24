
from models.character.dnd35homebrew.character import Dnd35HomebrewCharacter

import sys
from pathlib import Path

# Find the project root (one directory above utility)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Add the project root to Python's import path
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
# Create a test Barbarian
char = Dnd35HomebrewCharacter("Test Barbarian")

char.class_progression = {
    "barbarian": 1
}

char.constitution = 16
char.dexterity = 12
char.wisdom = 10

print(f"\nTesting saving throws for {char.name}")
print("--------------------------------")

for save in ["fortitude", "reflex", "will"]:

    result = char.get_saving_throw(save)

    print(
        f"{save.title()}: "
        f"Base {result['base_bonus']:+} | "
        f"{result['ability_name'].title()} "
        f"{result['ability_modifier']:+} | "
        f"TOTAL {result['total_bonus']:+}"
    )
