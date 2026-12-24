
from models.character.dnd35srd.character_skills import CharacterSkills
from models.character.dnd35srd.class_progression import ClassProgression

import sys
from pathlib import Path

# Find the project root (one directory above utility)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Add the project root to Python's import path
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

print("=" * 45)
print("CHARACTER COMPONENT INTEGRATION TEST")
print("=" * 45)


# ==================================================
# TEST 1: CLASS PROGRESSION
# ==================================================

print("\nTEST 1: CLASS PROGRESSION")

progression = ClassProgression()

progression.add_class("Barbarian", 3)
progression.add_class("Fighter", 2)

print("Classes:", progression.get_classes())
print("Barbarian level:", progression.get_level("barbarian"))
print("Fighter level:", progression.get_level("fighter"))
print("Total level:", progression.total_level())

assert progression.get_level("barbarian") == 3
assert progression.get_level("fighter") == 2
assert progression.total_level() == 5

print("PASS: Class progression")


# ==================================================
# TEST 2: CHARACTER SKILLS
# ==================================================

print("\nTEST 2: CHARACTER SKILLS")

skills = CharacterSkills()

skills.add_ranks("hide", 4)
skills.add_ranks("knowledge_arcana", 3)
skills.add_ranks("climb", 2)

print("Skills:", dict(skills))
print("Hide ranks:", skills.get_ranks("hide"))
print("Knowledge Arcana ranks:", skills.get_ranks("knowledge_arcana"))

assert skills.get_ranks("hide") == 4
assert skills.get_ranks("knowledge_arcana") == 3

print("PASS: Character skills")


# ==================================================
# TEST 3: DICTIONARY COMPATIBILITY
# ==================================================

print("\nTEST 3: DICTIONARY COMPATIBILITY")

skills["hide"] = 5

assert skills["hide"] == 5
assert skills.get("hide") == 5
assert "hide" in skills

print("Skills:", dict(skills))
print("PASS: Dictionary compatibility")


# ==================================================
# TEST 4: SKILL DEFINITIONS
# ==================================================

print("\nTEST 4: SKILL DEFINITIONS")

assert skills.get_ability("hide") == "dexterity"
assert skills.get_ability("knowledge_arcana") == "intelligence"

assert skills.is_usable_untrained("hide") is True
assert skills.is_usable_untrained("knowledge_arcana") is False

print("Hide ability:", skills.get_ability("hide"))
print("Knowledge Arcana ability:", skills.get_ability("knowledge_arcana"))

print("PASS: Skill definitions")


# ==================================================
# TEST 5: SKILL SERIALIZATION
# ==================================================

print("\nTEST 5: SKILL SERIALIZATION")

saved_skills = skills.to_dict()
loaded_skills = CharacterSkills.from_dict(saved_skills)

assert loaded_skills.get_ranks("hide") == 5
assert loaded_skills.get_ranks("knowledge_arcana") == 3

print("Saved:", saved_skills)
print("Loaded:", loaded_skills)

print("PASS: Skill serialization")


# ==================================================
# TEST 6: PROGRESSION SERIALIZATION
# ==================================================

print("\nTEST 6: PROGRESSION SERIALIZATION")

# This test requires to_dict() and from_dict()
# to exist in CharacterProgression.

saved_progression = progression.to_dict()
loaded_progression = ClassProgression.from_dict(saved_progression)

assert loaded_progression.get_level("barbarian") == 3
assert loaded_progression.get_level("fighter") == 2
assert loaded_progression.total_level() == 5

print("Saved:", saved_progression)
print("Loaded:", loaded_progression)

print("PASS: Progression serialization")


print("\n" + "=" * 45)
print("ALL TESTS PASSED!")
print("=" * 45)

