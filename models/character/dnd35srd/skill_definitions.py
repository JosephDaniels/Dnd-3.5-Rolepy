from collections.abc import MutableMapping

MULTIAREA_SKILL_CATEGORIES = ["craft", "knowledge", "profession", "perform"]

SKILL_KEY_ABILITIES = {  ## All skills and their related abilities
    "appraise": "intelligence",
    "balance": "dexterity",
    "bluff": "charisma",
    "climb": "strength",
    "concentration": "constitution",
    "craft": "intelligence",
    "decipher_script": "intelligence",
    "diplomacy": "charisma",
    "disable_device": "intelligence",
    "disguise": "charisma",
    "escape_artist": "dexterity",
    "forgery": "intelligence",
    "gather_information": "charisma",
    "handle_animal": "charisma",
    "heal": "wisdom",
    "hide": "dexterity",
    "intimidate": "charisma",
    "jump": "strength",
    "knowledge": "intelligence",
    "listen": "wisdom",
    "move_silently": "dexterity",
    "open_lock": "dexterity",
    "perform": "charisma",
    "profession": "wisdom",
    "ride": "dexterity",
    "search": "intelligence",
    "sense_motive": "wisdom",
    "sleight_of_hand": "dexterity",
    "spellcraft": "intelligence",
    "spot": "wisdom",
    "survival": "wisdom",
    "swim": "strength",
    "tumble": "dexterity",
    "use_magic_device": "charisma",
    "use_rope": "dexterity"
}

SKILL_USABLE_UNTRAINED = {
    ## all skills; are they usable untrained or not?
    ## True if usable untrained. False if not.
    "appraise": True,
    "balance": True,
    "bluff": True,
    "climb": True,
    "concentration": True,
    "craft": True,
    "decipher_script": False,
    "diplomacy": True,
    "disable_device": False,
    "disguise": True,
    "escape_artist": True,
    "forgery": True,
    "gather_information": True,
    "handle_animal": False,
    "heal": True,
    "hide": True,
    "intimidate": True,
    "jump": True,
    "knowledge": False,
    "listen": True,
    "move_silently": True,
    "open_lock": False,
    "perform": False,
    "profession": False,
    "ride": True,
    "search": True,
    "sense_motive": True,
    "sleight_of_hand": False,
    "spellcraft": False,
    "spot": True,
    "survival": True,
    "swim": True,
    "tumble": False,
    "use_magic_device": True,
    "use_rope": True
}

SKILL_CRAFT = [
    "alchemy",
    "weaponsmithing",
    "armoursmithing",
    "masonry",
    "carpentry",
    "poison",
    "trap",
    "culinary",
    "musical_composition",
    "written_composition"
]

SKILL_KNOWLEDGE = [
    "arcana",
    "engineering",
    "dungeoneering",
    "geography",
    "history",
    "local",
    "nature",
    "nobility",
    "religion",
    "the_planes"
]

SKILL_PERFORM = [
    "act",
    "comedy",
    "dance",
    "keyboard",
    "oratory",
    "percussion",
    "stringed",
    "wind",
    "sing"
]

SKILL_PROFESSION = [
    "academic",
    "apothecary",
    "celebrity",
    "military",
    "criminal",
    "doctor",
    "entrepreneur",
    "investigator",
    "scavenger",
    "religious",
    "transporter",
    "engineer",
    "alchemist",
    "monster_hunter"
]

SKILL_SPEAK_LANGUAGE = [
    "abyssal",  ## Demon and evil creatures written in Infernal
    "aquan",  ## Water based creatures written in elven
    "auran",  ## Air based creatures written in draconic
    "celestial",  ## Good outsiders written in celestial
    "common",  # English
    "draconic",  # Kobolds, Troglodytes, Lizardfolk and Dragons
    "druidic",  # Druids ONLY!!!
    "dwarven",
    "elven",
    "giant",  # Ogres and giants
    "gnome",
    "goblin",  # Goblins, hobgoblins and bugbears
    "gnoll",
    "halfling",
    "ignan",  # Fire based creatures written in infernal
    "orcish",  # Written in Orcish
    "sylvan",  # Dryads, brownies, leprechauns written in elven
    "terran",  # Xorns and earth based creatures written in dwarven
    "undercommon"  # Drow written in elven
]

NON_MULTIAREA_SKILLS = [
    ## ALLL SKILLS EXCEPT CRAFT, PROFESSION, PERFORM AND KNOWLEDGE
    "appraise",
    "balance",
    "bluff",
    "climb",
    "concentration",
    "decipher_script",
    "diplomacy",
    "disable_device",
    "disguise",
    "escape_artist",
    "forgery",
    "gather_information",
    "handle_animal",
    "heal",
    "hide",
    "intimidate",
    "jump",
    "listen",
    "move_silently",
    "open_lock",
    "ride",
    "search",
    "sense_motive",
    "sleight_of_hand",
    "spellcraft",
    "spot",
    "survival",
    "swim",
    "tumble",
    "use_magic_device",
    "use_rope"
]

MULTIAREA_SKILLS = []

str = ""
for category in MULTIAREA_SKILL_CATEGORIES:
    if category == "craft":
        for skill in SKILL_CRAFT:
            str = "%s_%s" % (category, skill)
            MULTIAREA_SKILLS.append(str)
    if category == "knowledge":
        for skill in SKILL_KNOWLEDGE:
            str = "%s_%s" % (category, skill)
            MULTIAREA_SKILLS.append(str)
    if category == "perform":
        for skill in SKILL_PERFORM:
            str = "%s_%s" % (category, skill)
            MULTIAREA_SKILLS.append(str)
    if category == "profession":
        for skill in SKILL_PROFESSION:
            str = "%s_%s" % (category, skill)
            MULTIAREA_SKILLS.append(str)

ALL_STANDARD_SKILLS = NON_MULTIAREA_SKILLS + MULTIAREA_SKILLS


class CharacterSkills(MutableMapping):
    """
    Stores a character's skill ranks.

    Supports dictionary-style access for backwards compatibility,
    while providing methods for managing skills.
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

    # --------------------------------------------------
    # KEY NORMALIZATION
    # --------------------------------------------------

    @staticmethod
    def normalize_skill(skill):
        if not isinstance(skill, str):
            raise TypeError("Skill name must be a string.")

        return skill.strip().lower().replace(" ", "_")

    # --------------------------------------------------
    # DICTIONARY COMPATIBILITY
    # --------------------------------------------------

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

    # --------------------------------------------------
    # SKILL RANK MANAGEMENT
    # --------------------------------------------------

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
            raise ValueError("Cannot remove more ranks than the character has.")

        self[skill] = current - ranks

    def get_ranks(self, skill):
        skill = self.normalize_skill(skill)
        return self._skills.get(skill, 0)

    def clear_skill(self, skill):
        skill = self.normalize_skill(skill)
        self._skills.pop(skill, None)

    # --------------------------------------------------
    # SKILL DEFINITIONS
    # --------------------------------------------------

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

    # --------------------------------------------------
    # SKILL MODIFIERS
    # --------------------------------------------------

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

        Other bonuses and penalties will eventually be supplied
        by the modifier system.
        """

        skill = self.normalize_skill(skill)

        ranks = self.get_ranks(skill)

        if ranks == 0 and not self.is_usable_untrained(skill):
            return None

        ability_modifier = self.get_ability_modifier(skill, character)

        return ranks + ability_modifier

    # --------------------------------------------------
    # SERIALIZATION
    # --------------------------------------------------

    def to_dict(self):
        return {
            "skills": self._skills.copy(),
            "custom_abilities": self.custom_abilities.copy()
        }

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise TypeError("Skill data must be a dictionary.")

        # Support both the new format and an older plain
        # dictionary containing only skill ranks.
        if "skills" in data or "custom_abilities" in data:
            return cls(
                skills=data.get("skills", {}),
                custom_abilities=data.get("custom_abilities", {})
            )

        return cls(skills=data)

def test_1():
    print(ALL_STANDARD_SKILLS)



if __name__ == "__main__":
    test_1()
