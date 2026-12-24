
from character.character import Character

# Create a test Barbarian
char = Character("Test Barbarian")

char.classes = {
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
