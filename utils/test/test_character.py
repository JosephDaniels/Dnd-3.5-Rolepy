from models.character.dnd35homebrew.character import Dnd35HomebrewCharacter
from models.character.dnd35homebrew.relationship import Relationship, IntimacyLevel

# Create a new character
c = Dnd35HomebrewCharacter(name="Test Hero")

# Assign basic identity details
c.identity.first_name = "Test"
c.identity.last_name = "Hero"
c.discord_username = "@testuser"
c.world = "ilymnia"
c.hometown = "Kettleblight"
c.backstory = "Raised by goblins, trained by monks. A mystery wrapped in a punch."
c.tags = ["fighter", "mysterious", "goblin-raised"]

# Assign stats
c.strength = 16
c.dexterity = 14
c.constitution = 15
c.intelligence = 12
c.wisdom = 10
c.charisma = 8

# Add some feats and special abilities
c.feats = ["Power Attack", "Cleave"]
c.special_abilities = ["Darkvision", "Unarmed Strike"]

# Test relationships
rel = Relationship(npc_id="corva")
rel.affinity = 55
rel.intimacy_level = IntimacyLevel.EMOTIONAL_OPENNESS
rel.attracted = True
c.relationships["corva"] = rel

# Test reputation
c.reputation_tracker.adjust("Thieves Guild", 40, "Did a favor for the boss")
c.reputation_tracker.adjust("City Guard", -20, "Got caught sneaking around")

# Save the character
c.save_to_json()

# Load it back
loaded = Dnd35HomebrewCharacter.from_json("character_sheets/test_hero.json")

# Output validation results
print("✅ Character loaded. Verifying attributes...")
print("Name:", loaded.name)
print("Discord:", loaded.discord_username)
print("World:", loaded.world)
print("Hometown:", loaded.hometown)
print("Backstory:", loaded.backstory)
print("Tags:", loaded.tags)
print("STR:", loaded.strength, "DEX:", loaded.dexterity)
print("Relationship with Corva:", loaded.relationships["corva"].describe())
print("Reputation:")
print(loaded.reputation_tracker.describe())
