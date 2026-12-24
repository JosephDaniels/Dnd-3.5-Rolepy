
import os
import sys
import json
import csv
from datetime import datetime

# Ensure the project root is available when this file runs directly.
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from models.character.generic_character import Character
from models.character.dnd35srd.class_progression import ClassProgression
from models.character.dnd35srd.character_skills import CharacterSkills
from models.character.dnd35srd.character_feats import CharacterFeats


"""
D&D 3.5e SRD Character

A standard D&D 3.5e character implementation.

Generic character information is inherited from Character.
Ruleset-specific functionality belongs in this class.

Class progression tables are loaded from CSV files when needed.
They are not stored on the character.
"""


class Dnd35SRDCharacter(Character):

    def __init__(self, name=""):
        super().__init__(name)

        # RULESET
        self.ruleset = "D&D 3.5e SRD"

        # CHARACTER DETAILS
        self.race = ""
        self.subrace = ""
        self.alignment = ""
        self.deity = ""
        self.size = "Medium"

        # Personal Information
        self.gender = ""
        self.age = None

        # Physical Measurements
        self.height = None
        self.weight = None

        # Physical Appearance
        self.eye_color = ""
        self.hair_color = ""
        self.skin_color = ""
        self.physical_description = ""
        self.distinguishing_features = ""

        # Background Information
        self.homeland = ""
        self.hometown = ""
        self.background = ""
        self.personality = ""
        self.beliefs = ""
        self.affiliations = []
        self.titles = []

        # Movement
        self.base_speed = 30
        self.movement_modes = {
            "land": 30,
            "fly": 0,
            "swim": 0,
            "climb": 0,
            "burrow": 0
        }

        # Languages
        self.languages = []

        # ABILITY SCORES
        self.strength = 10
        self.dexterity = 10
        self.constitution = 10
        self.intelligence = 10
        self.wisdom = 10
        self.charisma = 10

        # GAME PROGRESSION
        self.class_progression = ClassProgression()
        self.experience_points = 0

        # SKILLS AND FEATS
        self.skills = CharacterSkills()
        self.feats = CharacterFeats()
        self.special_abilities = []

        # COMBAT
        self.hit_points = 0
        self.maximum_hit_points = 0
        self.temporary_hit_points = 0
        self.nonlethal_damage = 0

        self.armor_class = 10
        self.armor_bonus = 0
        self.shield_bonus = 0
        self.natural_armor_bonus = 0
        self.deflection_bonus = 0
        self.miscellaneous_ac_bonus = 0

        self.initiative_bonus = 0
        self.grapple_bonus = 0

        # MAGIC
        self.spellcasting = {}

        # POSSESSIONS
        self.inventory = []
        self.equipment = {}

        # CHARACTER STATUS
        self.conditions = []
        self.is_alive = True
        self.is_dead = False

        # CHARACTER HISTORY
        self.biography = ""
        self.journal = []

        # WORLD INFORMATION
        self.position = {"x": 0, "y": 0}
        self.world = None


    # --------------------------------------------------
    # CHARACTER SHEET DISPLAY
    # --------------------------------------------------

    @staticmethod
    def _format_modifier(value):
        """Format an ability modifier with its sign."""
        return f"{value:+d}"

    def get_character_sheet(self):
        """Generate a readable D&D 3.5e character sheet."""

        lines = []

        def section(title):
            lines.append("")
            lines.append("=" * 60)
            lines.append(title.upper())
            lines.append("=" * 60)

        def field(label, value):
            if value is not None and value != "":
                lines.append(f"{label:<24}: {value}")

        # CHARACTER IDENTITY
        section("Character Information")

        field("Name", self.name)
        field("Ruleset", self.ruleset)
        field("Race", self.race)
        field("Subrace", self.subrace)
        field("Class", ", ".join(
            f"{name.title()} {level}"
            for name, level in self.class_progression.items()
        ) or "Unclassed")
        field("Total Level", self.total_level())
        field("Experience", self.experience_points)
        field("Alignment", self.alignment)
        field("Deity", self.deity)
        field("Size", self.size)

        # PERSONAL INFORMATION
        section("Personal Information")

        field("Gender", self.gender)
        field("Age", self.age)
        field("Height", self.height)
        field("Weight", self.weight)

        # APPEARANCE
        section("Physical Appearance")

        field("Eyes", self.eye_color)
        field("Hair", self.hair_color)
        field("Skin", self.skin_color)
        field("Description", self.physical_description)
        field("Distinguishing Features", self.distinguishing_features)

        # ABILITY SCORES
        section("Ability Scores")

        abilities = [
            ("Strength", self.strength),
            ("Dexterity", self.dexterity),
            ("Constitution", self.constitution),
            ("Intelligence", self.intelligence),
            ("Wisdom", self.wisdom),
            ("Charisma", self.charisma)
        ]

        for name, score in abilities:
            modifier = self.get_ability_modifier(score)
            lines.append(
                f"{name:<24}: {score:>3} "
                f"({self._format_modifier(modifier)})"
            )

        # COMBAT
        section("Combat Statistics")

        field("Hit Points", self.hit_points)
        field("Maximum HP", self.maximum_hit_points)
        field("Temporary HP", self.temporary_hit_points)
        field("Nonlethal Damage", self.nonlethal_damage)
        field("Armor Class", self.armor_class)
        field("Armor Bonus", self.armor_bonus)
        field("Shield Bonus", self.shield_bonus)
        field("Natural Armor", self.natural_armor_bonus)
        field("Deflection Bonus", self.deflection_bonus)
        field("Miscellaneous AC", self.miscellaneous_ac_bonus)
        field("Initiative Bonus", self.initiative_bonus)
        field("Grapple Bonus", self.grapple_bonus)

        # ATTACK
        section("Attack Statistics")

        try:
            field("Base Attack Bonus", self.get_base_attack_bonus())
            field(
                "Attack Bonuses",
                ", ".join(
                    self._format_modifier(value)
                    for value in self.get_attack_bonuses()
                )
            )
        except (FileNotFoundError, ValueError):
            field("Base Attack Bonus", "Progression unavailable")

        # SAVING THROWS
        section("Saving Throws")

        for save_name in ("fortitude", "reflex", "will"):
            try:
                save = self.get_saving_throw(save_name)
                field(
                    save_name.title(),
                    self._format_modifier(save["total_bonus"])
                )
            except (FileNotFoundError, ValueError):
                field(save_name.title(), "Progression unavailable")

        # MOVEMENT
        section("Movement")

        field("Base Speed", f"{self.base_speed} ft.")

        for mode, speed in self.movement_modes.items():
            if mode != "land" and speed:
                field(mode.title(), f"{speed} ft.")

        # SKILLS
        section("Skills")

        if len(self.skills):

            for skill_name in sorted(self.skills):

                ranks = self.skills.get_ranks(skill_name)
                ability = self.skills.get_ability(skill_name)

                ability_modifier = self.skills.get_ability_modifier(
                    skill_name,
                    self
                )

                total_modifier = self.skills.get_modifier(
                    skill_name,
                    self
                )

                if total_modifier is None:
                    total_modifier = "Untrained"

                ability_name = ability[:3].upper() if ability else "???"

                lines.append(
                    f"{skill_name.replace('_', ' ').title():<24}: "
                    f"{ranks:g} ranks, "
                    f"{ability_name} "
                    f"({ability_modifier:+d}), "
                    f"Total: "
                    f"{total_modifier if isinstance(total_modifier, str) else f'{total_modifier:+d}'}"
                )

        else:
            lines.append("No skills recorded.")

        # FEATS
        section("Feats")

        if len(self.feats):
            for feat in self.feats:
                if isinstance(feat, dict):
                    name = feat.get("name", "Unknown Feat")
                    selection = feat.get("selection")

                    if selection:
                        name += f" ({selection})"

                    lines.append(f"- {name}")
                else:
                    lines.append(f"- {feat}")
        else:
            lines.append("None")

        # SPECIAL ABILITIES
        section("Special Abilities")

        if self.special_abilities:
            for ability in self.special_abilities:
                lines.append(f"- {ability}")
        else:
            lines.append("None")

        # LANGUAGES
        section("Languages")

        lines.append(", ".join(self.languages) if self.languages else "None")

        # POSSESSIONS
        section("Equipment and Inventory")

        field("Equipment", self.equipment)

        if self.inventory:
            for item in self.inventory:
                lines.append(f"- {item}")
        else:
            lines.append("Inventory empty")

        # BACKGROUND
        section("Background")

        field("Homeland", self.homeland)
        field("Hometown", self.hometown)
        field("Background", self.background)
        field("Personality", self.personality)
        field("Beliefs", self.beliefs)

        if self.affiliations:
            field("Affiliations", ", ".join(self.affiliations))

        if self.titles:
            field("Titles", ", ".join(self.titles))

        field("Biography", self.biography)

        # STATUS
        section("Character Status")

        field("Alive", self.is_alive)
        field("Dead", self.is_dead)
        field("Conditions", ", ".join(self.conditions) or "None")

        lines.append("")
        lines.append("=" * 60)

        return "\n".join(lines)

    def print_character_sheet(self):
        """Print the character sheet to the console."""
        print(self.get_character_sheet())

    def export_character_sheet(self, filepath=None):
        """Export the readable character sheet to a text file."""

        if filepath is None:
            if not self.name:
                raise ValueError(
                    "Character must have a name before exporting."
                )

            filename = (
                self.name.lower().replace(" ", "_") + "_sheet.txt"
            )

            folder = os.path.join(
                PROJECT_ROOT,
                "data",
                "character_sheets"
            )

            os.makedirs(folder, exist_ok=True)
            filepath = os.path.join(folder, filename)

        with open(filepath, "w", encoding="utf-8") as file:
            file.write(self.get_character_sheet())

        print(f"Exported character sheet to {filepath}")

        return filepath


    # --------------------------------------------------
    # CHARACTER PROGRESSION
    # --------------------------------------------------

    def total_level(self):
        """Return the combined level of all character classes."""
        return self.class_progression.total_level()

    def get_class_level(self, class_name):
        """Return the character's level in a particular class."""
        return self.class_progression.get_level(class_name)

    def get_status(self):
        """Return a short summary of the character."""
        return (
            f"Level {self.total_level()} | "
            f"STR {self.strength}, DEX {self.dexterity}, "
            f"CON {self.constitution}, INT {self.intelligence}, "
            f"WIS {self.wisdom}, CHA {self.charisma}"
        )

    # --------------------------------------------------
    # ABILITY SCORES
    # --------------------------------------------------

    @staticmethod
    def get_ability_modifier(score):
        """Calculate an ability modifier from an ability score."""
        return (score - 10) // 2

    def get_ability_modifiers(self):
        """Return all six ability modifiers."""
        return {
            "strength": self.get_ability_modifier(self.strength),
            "dexterity": self.get_ability_modifier(self.dexterity),
            "constitution": self.get_ability_modifier(self.constitution),
            "intelligence": self.get_ability_modifier(self.intelligence),
            "wisdom": self.get_ability_modifier(self.wisdom),
            "charisma": self.get_ability_modifier(self.charisma)
        }

    # --------------------------------------------------
    # CLASS PROGRESSION TABLES
    # --------------------------------------------------

    def _load_progression_table(self, class_name, filepath):
        """
        Load a class progression table from CSV.

        The table is not stored on the character.
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(
                f"Class progression file not found: {filepath}"
            )

        table = []

        with open(filepath, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            for row in reader:
                table.append({
                    "level": int(row["level"]),
                    "base_attack_bonus": row["base_attack_bonus"],
                    "fort": int(row["base_fortitude"]),
                    "ref": int(row["base_reflex"]),
                    "will": int(row["base_will"]),
                    "special": [
                        ability.strip()
                        for ability in row["special"].split(",")
                        if ability.strip()
                    ] if row.get("special") else []
                })

        return table

    @staticmethod
    def _parse_base_attack_bonus(value):
        """
        Convert a class progression BAB entry into an integer.

        For entries such as '+6/+1', the first value is the
        character's base attack bonus for that class level.
        """
        if not value:
            return 0

        first_attack = str(value).split("/")[0].strip()
        return int(first_attack.replace("+", ""))

    def _get_progression_folder(self):
        """Return the folder containing D&D class progression CSV files."""
        return os.path.join(
            PROJECT_ROOT,
            "data",
            "dnd_classes"
        )

    def _get_class_progression_file(self, class_name):
        """Build the expected CSV filename for a class."""
        filename = (
            "dnd35srd_character_class_progression_"
            f"{class_name.lower().replace(' ', '_')}.csv"
        )

        return os.path.join(
            self._get_progression_folder(),
            filename
        )

    # --------------------------------------------------
    # BASE ATTACK BONUS
    # --------------------------------------------------

    def get_base_attack_bonus(self):
        """Calculate total base attack bonus from all classes."""
        total_bonus = 0

        for class_name, class_level in self.class_progression.items():

            filepath = self._get_class_progression_file(class_name)
            table = self._load_progression_table(class_name, filepath)

            if class_level < 1 or class_level > len(table):
                raise ValueError(
                    f"Invalid level {class_level} for {class_name}"
                )

            level_data = table[class_level - 1]

            total_bonus += self._parse_base_attack_bonus(
                level_data["base_attack_bonus"]
            )

        return total_bonus

    def get_attack_bonuses(self):
        """
        Return iterative melee or ranged attack bonuses.

        Additional attacks are gained for every full 5 points
        of base attack bonus above +1.
        """
        bab = self.get_base_attack_bonus()

        if bab <= 0:
            return [bab]

        return [
            bab - (5 * index)
            for index in range((bab - 1) // 5 + 1)
        ]

    # --------------------------------------------------
    # SAVING THROWS
    # --------------------------------------------------

    def get_base_save_bonus(self, save_type):
        """
        Calculate base saving throw bonus from all classes.

        Supports multiclass characters.
        """
        save_type = save_type.lower()

        save_columns = {
            "fortitude": "fort",
            "fort": "fort",
            "reflex": "ref",
            "ref": "ref",
            "will": "will"
        }

        if save_type not in save_columns:
            raise ValueError(f"Unknown saving throw: {save_type}")

        column = save_columns[save_type]
        total_bonus = 0

        for class_name, class_level in self.class_progression.items():

            filepath = self._get_class_progression_file(class_name)
            table = self._load_progression_table(class_name, filepath)

            if class_level < 1 or class_level > len(table):
                raise ValueError(
                    f"Invalid level {class_level} for {class_name}"
                )

            level_data = table[class_level - 1]
            total_bonus += level_data[column]

        return total_bonus

    def get_saving_throw(self, save_type):
        """
        Calculate complete saving throw bonus:

        Base save + relevant ability modifier.
        """
        save_type = save_type.lower()

        abilities = {
            "fortitude": "constitution",
            "fort": "constitution",
            "reflex": "dexterity",
            "ref": "dexterity",
            "will": "wisdom"
        }

        if save_type not in abilities:
            raise ValueError(f"Unknown saving throw: {save_type}")

        ability_name = abilities[save_type]
        ability_score = getattr(self, ability_name)

        base_bonus = self.get_base_save_bonus(save_type)
        ability_modifier = self.get_ability_modifier(ability_score)

        return {
            "save_type": save_type,
            "base_bonus": base_bonus,
            "ability_name": ability_name,
            "ability_score": ability_score,
            "ability_modifier": ability_modifier,
            "total_bonus": base_bonus + ability_modifier
        }

    # --------------------------------------------------
    # LEVELING UP
    # --------------------------------------------------

    def add_class_level(self, class_name, filepath=None):
        """
        Add one level in a class.

        Loads progression data from CSV.
        The progression table is not stored on the character.
        """
        if filepath is None:
            filepath = self._get_class_progression_file(class_name)

        table = self._load_progression_table(class_name, filepath)

        current_level = self.class_progression.get(class_name, 0)

        if current_level >= len(table):
            print(
                f"⚠️ No more levels available in {class_name} progression."
            )
            return

        level_data = table[current_level]

        self.special_abilities.extend([
            ability
            for ability in level_data["special"]
            if ability not in self.special_abilities
        ])

        self.class_progression[class_name] = current_level + 1

        print(
            f"{self.name} gained a level in {class_name} "
            f"(now {self.class_progression[class_name]})"
        )

        if level_data["special"]:
            print(f"  Gained: {', '.join(level_data['special'])}")

    # --------------------------------------------------
    # JSON SAVE AND LOAD
    # --------------------------------------------------

    def save_to_json(self):
        """Save the character sheet to the character_sheets folder."""
        if not self.name:
            raise ValueError("Character must have a name before saving.")

        self.date_modified = datetime.now().isoformat()

        filename = self.name.lower().replace(" ", "_") + ".json"

        folder = os.path.join(
            PROJECT_ROOT,
            "data",
            "character_sheets"
        )

        os.makedirs(folder, exist_ok=True)

        filepath = os.path.join(folder, filename)

        data = self.__dict__.copy()

        data["class_progression"] = self.class_progression.to_dict()
        data["skills"] = self.skills.to_dict()
        data["feats"] = self.feats.to_dict()

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

        print(f"Saved character to {filepath}")

    @classmethod
    def from_json(cls, filename):
        """Load a character sheet and reconstruct its components."""
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)

        character = cls()

        for key, value in data.items():

            if key == "class_progression":
                character.class_progression = ClassProgression.from_dict(
                    value
                )

            elif key == "skills":
                character.skills = CharacterSkills.from_dict(value)

            elif key == "feats":
                character.feats = CharacterFeats.from_dict(value)

            else:
                setattr(character, key, value)

        return character


if __name__ == "__main__":
    print("Dnd35SRDCharacter module loaded successfully.")
