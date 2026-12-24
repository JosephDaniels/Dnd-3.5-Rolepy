from models.character.dnd35homebrew.relationship import Relationship, PromiscuityLevel

# Create a new relationship
rel = Relationship(npc_id="corva_blackfang")

# Simulate the player being attractive to the NPC
rel.attracted = True
rel.promiscuity_level = PromiscuityLevel.ADVENTUROUS

# Show initial relationship state
print("Initial:", rel.describe())

# Increase affinity gradually
rel.adjust_affinity(30)
print("+30 Affinity:", rel.describe())

rel.adjust_affinity(25)
print("+25 More Affinity:", rel.describe())

# Increase mood
rel.adjust_mood(15)
print("+15 Mood:", rel.describe())

# Add a milestone and a flag
rel.add_milestone("Helped Corva escape the guards")
rel.add_flag("curious")

# Check flirt potential and intimacy status
print("Romantic Potential:", rel.is_romantic_potential())
print("Can Initiate Intimacy:", rel.can_initiate_intimacy())

# Simulate cooling down over time
for _ in range(5):
    rel.cool_down()
print("After Cool Down:", rel.describe())