
from collections.abc import MutableMapping

from models.character.dnd35srd.skill_definitions import (
    MULTIAREA_SKILL_CATEGORIES,
    SKILL_KEY_ABILITIES,
    SKILL_USABLE_UNTRAINED,
    ALL_STANDARD_SKILLS
)


class CharacterSkills(MutableMapping):
    """
    Manages the skills belonging to an individual character.

    Supports dictionary-style operations for backwards compatibility.

    Stores skill ranks and custom ability assignments.
    Rules such as class skill costs and maximum ranks will be
    handled separately by the rules system.
    """

    def __init__(self, skills=None, custom_abilities=None):

        self._skills = {}
        self.custom_abilities = {}

        if custom_abilities:
            for skill, ability in custom_abilities.items():
                self.set_skill_ability(skill, ability)

        if skills:
            for skill, ranks in skills.items():
                self[skill] = ranks

    # ==================================================
    # NORMALIZATION
    # ==================================================

    @staticmethod
    def normalize_skill(skill):

        if not isinstance(skill, str):
            raise TypeError("Skill name must be a string.")

        return skill.strip().lower().replace(" ", "_")

    # ==================================================
    # DICTIONARY COMPATIBILITY
    # ==================================================

    def __getitem__(self, skill):

        skill = self.normalize_skill(skill)

        return self._skills[skill]

    def __setitem__(self, skill, ranks):

        skill = self.normalize_skill(skill)

        if isinstance(ranks, bool) or not isinstance(ranks, (int, float)):
            raise TypeError("Skill ranks must be a number.")

        if ranks < 0:
            raise ValueError("Skill ranks cannot be negative.")

        if ranks == 0:
            self._skills.pop(skill, None)
        else:
            self._skills[skill] = ranks

    def __delitem__(self, skill):

        skill = self.normalize_skill(skill)

        del self._skills[skill]

    def __iter__(self):

        return iter(self._skills)

    def __len__(self):

        return len(self._skills)

    def __contains__(self, skill):

        skill = self.normalize_skill(skill)

        return skill in self._skills

    def __repr__(self):

        return f"CharacterSkills({self._skills})"

    # ==================================================
    # SKILL RANK MANAGEMENT
    # ==================================================

    def add_ranks(self, skill, ranks=1):

        skill = self.normalize_skill(skill)

        if isinstance(ranks, bool) or not isinstance(ranks, (int, float)):
            raise TypeError("Ranks must be a number.")

        if ranks <= 0:
            raise ValueError("Ranks added must be positive.")

        self[skill] = self.get_ranks(skill) + ranks

    def remove_ranks(self, skill, ranks=1):

        skill = self.normalize_skill(skill)

        if isinstance(ranks, bool) or not isinstance(ranks, (int, float)):
            raise TypeError("Ranks must be a number.")

        if ranks <= 0:
            raise ValueError("Ranks removed must be positive.")

        current = self.get_ranks(skill)

        if ranks > current:
            raise ValueError(
                "Cannot remove more ranks than the character has."
            )

        self[skill] = current - ranks

    def get_ranks(self, skill):

        skill = self.normalize_skill(skill)

        return self._skills.get(skill, 0)

    def set_ranks(self, skill, ranks):

        self[skill] = ranks

    def clear_skill(self, skill):

        skill = self.normalize_skill(skill)

        self._skills.pop(skill, None)

    # ==================================================
    # SKILL DEFINITIONS
    # ==================================================

    def get_base_skill(self, skill):
        """
        Resolves multi-area skills to their base category.

        Example:
            knowledge_arcana -> knowledge
            craft_alchemy -> craft
        """

        skill = self.normalize_skill(skill)

        for category in MULTIAREA_SKILL_CATEGORIES:

            if skill.startswith(category + "_"):
                return category

        return skill

    def get_ability(self, skill):

        skill = self.normalize_skill(skill)

        if skill in self.custom_abilities:
            return self.custom_abilities[skill]

        base_skill = self.get_base_skill(skill)

        return SKILL_KEY_ABILITIES.get(base_skill)

    def set_skill_ability(self, skill, ability):

        skill = self.normalize_skill(skill)
        ability = self.normalize_skill(ability)

        valid_abilities = {
            "strength",
            "dexterity",
            "constitution",
            "intelligence",
            "wisdom",
            "charisma"
        }

        if ability not in valid_abilities:
            raise ValueError(f"Invalid ability: {ability}")

        self.custom_abilities[skill] = ability

    def is_usable_untrained(self, skill):

        skill = self.normalize_skill(skill)
        base_skill = self.get_base_skill(skill)

        return SKILL_USABLE_UNTRAINED.get(base_skill, False)

    def is_standard_skill(self, skill):

        skill = self.normalize_skill(skill)

        return skill in ALL_STANDARD_SKILLS

    # ==================================================
    # SKILL MODIFIERS
    # ==================================================

    def get_ability_modifier(self, skill, character):

        ability = self.get_ability(skill)

        if ability is None:
            raise ValueError(
                f"No ability has been assigned to skill '{skill}'."
            )

        ability_score = getattr(character, ability, None)

        if ability_score is None or ability_score < 0:
            raise ValueError(
                f"Character has no valid {ability} score."
            )

        return (ability_score - 10) // 2

    def get_modifier(self, skill, character):
        """
        Returns skill ranks + governing ability modifier.

        Does not yet include bonuses or penalties from other sources.
        """

        skill = self.normalize_skill(skill)

        ranks = self.get_ranks(skill)

        if ranks == 0 and not self.is_usable_untrained(skill):
            return None

        ability_modifier = self.get_ability_modifier(
            skill,
            character
        )

        return ranks + ability_modifier

    # ==================================================
    # SERIALIZATION
    # ==================================================

    def to_dict(self):

        return {
            "skills": self._skills.copy(),
            "custom_abilities": self.custom_abilities.copy()
        }

    @classmethod
    def from_dict(cls, data):

        if not isinstance(data, dict):
            raise TypeError("Skill data must be a dictionary.")

        # New serialized format
        if "skills" in data or "custom_abilities" in data:

            return cls(
                skills=data.get("skills", {}),
                custom_abilities=data.get("custom_abilities", {})
            )

        # Legacy format: plain dictionary of skill ranks
        return cls(skills=data)
