def handle_roll_prompt(action_tag, character):
    if action_tag == "combat":
        mod = character.initiative_mod if hasattr(character, "initiative_mod") else 0
        return f"⚔️ Roll Initiative! `!roll 1d20 + {mod}`"

    elif action_tag == "perception":
        mod = character.perception_mod if hasattr(character, "perception_mod") else 0
        return f"👁️ Roll Perception! `!roll 1d20 + {mod}`"

    elif action_tag == "social":
        mod = character.intimidate_mod if hasattr(character, "intimidate_mod") else 0
        return f"🗣️ Roll Intimidate or Diplomacy! `
