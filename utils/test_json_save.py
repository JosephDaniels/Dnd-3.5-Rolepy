
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from models.character.dnd35homebrew.character import Dnd35HomebrewCharacter

character = Dnd35HomebrewCharacter("Test Character")

save_directory = PROJECT_ROOT / "data" / "character_sheets"
save_directory.mkdir(parents=True, exist_ok=True)

saved_path = save_directory / "save_test.json"

result = character.save_to_json(str(saved_path))

print("Saved character to:", result)
print("File exists:", saved_path.exists())
