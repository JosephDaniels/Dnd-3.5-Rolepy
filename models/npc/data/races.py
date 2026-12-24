"""Race list and basic race data for NPC generation."""

RACES = [
    "Human",
    "Half-Elf",
    "Elf",
    "Dwarf",
    "Half-Orc",
    "Gnome",
    "Halfling",
]

# Normalized keys for lookups
RACE_KEYS = [r.lower().replace("-", " ") for r in RACES]
