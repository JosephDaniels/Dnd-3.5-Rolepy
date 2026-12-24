import os
import sys
import csv
import uuid
from datetime import date, datetime

# Ensure the project root is available when this file runs directly.
PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from models.character.dnd35srd.class_progression import ClassProgression
from models.character.dnd35srd.character_skills import CharacterSkills
from models.character.shared.identity import CharacterIdentity
from models.character.physical_status import PhysicalStatus
from models.character.dnd35homebrew.mental_status import MentalStatus
from models.character.dnd35homebrew.reputation import ReputationTracker

"""
This is for creating DnD 3.5e Homebrew characters.

It loosely follows Dnd 3.5e SRD with a lot of improvements and changes from yours truly.

Feel free to browse, use and edit as you see fit.
"""



class Dnd35HomebrewCharacter:
    def __init__(self, name=""):

        # CORE IDENTITY
        self.character_id = str(uuid.uuid4())
        self.name = name
        self.identity = CharacterIdentity()

        # Game Rules and Progression
        self.ruleset = "3.5e Homebrew"
        self.hardcore = False
        self.class_progression = ClassProgression()
        self.skills = CharacterSkills()
        # self.feats = FeatManager() UNFINISHED

        # Abilities
        self.strength = -1
        self.dexterity = -1
        self.constitution = -1
        self.intelligence = -1
        self.wisdom = -1
        self.charisma = -1

        # Combat UNFINISHED
        # self.attacks = AttackManager()
        # self.defenses = DefenseManager()
        # self.combat = CombatStats()
        self.special_abilities = []
        # self.special_abilities = AbilityManager()

        # Magic UNFINISHED
        # self.spellcasting = Spellcasting()

        # Health Information
        self.is_alive = None
        self.is_dead = None
        # self.health = HealthManager()
        # self.conditions = ConditionManager()
        self.physical_status = PhysicalStatus()
        self.mental_status = MentalStatus()
        # self.needs = CharacterNeeds()

        # please note, class_progressions is NOT stored on the character.
        # Progression tables are looked up from CSV files when needed in the game system.

        # Possessions
        # self.inventory = Inventory()

        ## self.equipment = {} Will be the stuff below in an object

        self.body_slots = {
            "eyes": [], "face": [], "hat": [], "neck": [], "shoulders": [], "chest": [],
            "upper_undergarment": [], "top": [], "arms": [], "left_wrist": [], "right_wrist": [],
            "left_hand": [], "right_hand": [], "midsection": [], "waist": [],
            "bottoms": [], "crotch": [], "left_thigh": [], "right_thigh": [],
            "knees": [], "left_ankle": [], "right_ankle": [], "left_foot": [], "right_foot": [],
            "rings": [], "piercings": []
        }

        # Social simulation
        self.relationships = {}
        # self.reputation = ReputationTracker()
        # self.personality = Personality() Do next!

        # Character history
        # self.biography = Biography()
        self.journal = []
        # self.experience = ExperienceTracker()
        self.experience_points = 0

        # World information
        self.position = {"x": 0, "y": 0}
        self.world = "ilymnia"

        # Universal calculation system
        # self.modifiers = ModifierManager()

        # Game Master Metadata
        self.tags = []
        self.playable = True
        self.is_public = False

        self.hunger = 0
        self.thirst = 0

        self.journal = []
        self.reputation_tracker = ReputationTracker()

        self.position = {"x": 0, "y": 0}

        self.world = "ilymnia"
        self.discord_username = ""

        self.is_public = False
        self.playable = True
        self.tags = []
        self.hometown = None
        self.last_login = datetime.now().isoformat()

        self.date_created = str(date.today())
        self.date_modified = str(date.today())

    def total_level(self):
        return sum(self.class_progression.values())

    def get_status(self):
        return (
            f"Level {self.total_level()} | "
            f"STR {self.strength}, DEX {self.dexterity}, CON {self.constitution}, "
            f"INT {self.intelligence}, WIS {self.wisdom}, CHA {self.charisma}"
        )

    def _load_progression_table(self, class_name, filepath):
        """Load a class progression table from CSV. Does not store it on the character."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Class progression file not found: {filepath}")

        table = []
        with open(filepath, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                table.append({
                    "level": int(row["level"]),
                    "base_attack_bonus": row["base_attack_bonus"],
                    "fort": int(row["base_fortitude"]),
                    "ref": int(row["base_reflex"]),
                    "will": int(row["base_will"]),
                    "special": [s.strip() for s in row["special"].split(",")] if row["special"] else []
                })
        return table


    def get_base_save_bonus(self, save_type):
        """
        Calculate base saving throw bonus from all character classes.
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

        project_root = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..")
        )

        progression_folder = os.path.join(
            project_root, "data", "dnd_classes"
        )

        for class_name, class_level in self.class_progression.items():

            filename = (
                f"dnd35srd_character_class_progression_"
                f"{class_name.lower().replace(' ', '_')}.csv"
            )

            filepath = os.path.join(progression_folder, filename)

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

        abilities = {
            "fortitude": "constitution",
            "fort": "constitution",
            "reflex": "dexterity",
            "ref": "dexterity",
            "will": "wisdom"
        }

        save_type = save_type.lower()

        if save_type not in abilities:
            raise ValueError(f"Unknown saving throw: {save_type}")

        ability_name = abilities[save_type]
        ability_score = getattr(self, ability_name)

        base_bonus = self.get_base_save_bonus(save_type)
        ability_mod = (ability_score - 10) // 2

        return {
            "save_type": save_type,
            "base_bonus": base_bonus,
            "ability_name": ability_name,
            "ability_score": ability_score,
            "ability_modifier": ability_mod,
            "total_bonus": base_bonus + ability_mod
        }


    def add_class_level(self, class_name, filepath):
        """Add one level in a class. Loads progression data from the CSV (not stored on the character)."""
        table = self._load_progression_table(class_name, filepath)

        current_level = self.class_progression.get(class_name, 0)
        if current_level >= len(table):
            print(f"⚠️ No more levels available in {class_name} progression.")
            return

        level_data = table[current_level]
        self.special_abilities.extend([s for s in level_data["special"] if s not in self.special_abilities])
        self.class_progression[class_name] = current_level + 1

        print(f"🍠 {self.name} gained a level in {class_name} (now {self.class_progression[class_name]})")
        print(f"  → Gained: {', '.join(level_data['special'])}")

    def save_to_json(self, filepath=None):
        """Save the character to a JSON file."""

        import json

        self.date_modified = date.today()

        if filepath is None:
            project_root = os.path.abspath(
                os.path.join(os.path.dirname(__file__), "..", "..")
            )

            character_directory = os.path.join(
                project_root, "data", "character_sheets"
            )

            os.makedirs(character_directory, exist_ok=True)

            filename = (
                    self.name.lower().replace(" ", "_") + ".json"
            )

            filepath = os.path.join(character_directory, filename)

        else:
            os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)

        data = {
            key: value
            for key, value in self.__dict__.items()
            if key not in {
                "class_progression",
                "skills",
                "identity",
                "physical_status",
                "mental_status",
                "reputation_tracker",
                "relationships"
            }
        }

        data["class_progression"] = self.class_progression.to_dict()
        data["skills"] = self.skills.to_dict()
        data["identity"] = self.identity.to_dict()
        data["physical_status"] = self.physical_status.__dict__
        data["mental_status"] = self.mental_status.__dict__
        data["reputation_tracker"] = self.reputation_tracker.reputations
        data["relationships"] = self.relationships

        with open(filepath, "w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False,
                default=str
            )

        return filepath

    @classmethod
    def from_json(cls, filepath):
        """Load a D&D 3.5 Homebrew character from a JSON file."""
        import json

        with open(filepath, "r", encoding="utf-8") as file:
            data = json.load(file)

        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data):
        """Reconstruct a D&D 3.5 Homebrew character from saved JSON."""

        from models.character.dnd35srd.class_progression import ClassProgression
        from models.character.dnd35srd.character_skills import CharacterSkills
        from models.character.shared.identity import CharacterIdentity

        data = data.copy()

        # Create the character using its normal constructor.
        name = data.get("name", "Unnamed Character")
        character = cls(name)

        # Restore ordinary saved attributes.
        for key, value in data.items():

            if key in ("class_progression", "skills", "identity"):
                continue

            # Restore all ordinary saved attributes, including fields
            # that may not yet be initialized by the constructor.
            setattr(character, key, value)

        # Restore identity.
        identity_data = data.get("identity")

        if isinstance(identity_data, dict):
            character.identity = CharacterIdentity(**identity_data)

        # Restore class progression.
        progression_data = data.get("class_progression")

        if isinstance(progression_data, dict):
            progression = ClassProgression()

            # Support the dictionary representation used by the class.
            if hasattr(progression, "from_dict"):
                progression = ClassProgression.from_dict(progression_data)
            else:
                progression.__dict__.update(progression_data)

            character.class_progression = progression

        # Restore skills.
        skills_data = data.get("skills")

        if isinstance(skills_data, dict):
            skills = CharacterSkills()

            if hasattr(skills, "from_dict"):
                skills = CharacterSkills.from_dict(skills_data)
            else:
                skills.__dict__.update(skills_data)

            character.skills = skills

        return character

    @staticmethod
    def upgrade_schema(data):
        defaults = Dnd35HomebrewCharacter().__dict__.copy()

        defaults.pop("identity", None)
        defaults.pop("physical_status", None)
        defaults.pop("mental_status", None)

        for key, value in defaults.items():
            if key not in data:

                # Convert objects into their saved dictionary format.
                if hasattr(value, "to_dict"):
                    data[key] = value.to_dict()

                else:
                    data[key] = value

        if "journal" not in data:
            data["journal"] = []

        return data


def test_1():
    try:
        rynn = Dnd35HomebrewCharacter.from_json("character_sheets/rynn_delon_dragonwhisper.json")
        rynn.save_to_json()
        print("✅ Rynn upgraded and saved.")
    except Exception as e:
        print(f"❌ Failed to upgrade: {e}")

if __name__ == "__main__":
    test_1()

