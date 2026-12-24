import os
import json
import csv
import uuid
from datetime import date, datetime
from character.identity import CharacterIdentity
from character.physical_status import PhysicalStatus
from character.mental_status import MentalStatus
from character.relationship import Relationship
from character.reputation import ReputationTracker

class Character:
    def __init__(self, name=""):
        self.character_id = str(uuid.uuid4())
        self.name = name
        self.identity = CharacterIdentity()

        self.classes = {}
        # class_progressions is NOT stored on the character.
        # Progression tables are looked up from CSV files when needed.

        self.strength = -1
        self.dexterity = -1
        self.constitution = -1
        self.intelligence = -1
        self.wisdom = -1
        self.charisma = -1

        self.physical_status = PhysicalStatus()
        self.mental_status = MentalStatus()

        self.inventory = {}
        self.equipment = {}

        self.body_slots = {
            "eyes": [], "face": [], "hat": [], "neck": [], "shoulders": [], "chest": [],
            "upper_undergarment": [], "top": [], "arms": [], "left_wrist": [], "right_wrist": [],
            "left_hand": [], "right_hand": [], "midsection": [], "waist": [],
            "bottoms": [], "crotch": [], "left_thigh": [], "right_thigh": [],
            "knees": [], "left_ankle": [], "right_ankle": [], "left_foot": [], "right_foot": [],
            "rings": [], "piercings": []
        }

        self.feats = []
        self.special_abilities = []
        self.xp = 0
        self.ruleset = "3.5e"

        self.hunger = 0
        self.thirst = 0

        self.journal = []
        self.relationships: dict[str, Relationship] = {}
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
        return sum(self.classes.values())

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

        for class_name, class_level in self.classes.items():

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

        current_level = self.classes.get(class_name, 0)
        if current_level >= len(table):
            print(f"⚠️ No more levels available in {class_name} progression.")
            return

        level_data = table[current_level]
        self.special_abilities.extend([s for s in level_data["special"] if s not in self.special_abilities])
        self.classes[class_name] = current_level + 1

        print(f"🍠 {self.name} gained a level in {class_name} (now {self.classes[class_name]})")
        print(f"  → Gained: {', '.join(level_data['special'])}")

    def save_to_json(self):
        if not self.name:
            raise ValueError("Character must have a name before saving.")

        self.date_modified = datetime.now().isoformat()
        filename = self.name.lower().replace(" ", "_") + ".json"

        # Resolve path relative to this file (character/character.py → project root)
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        folder = os.path.join(project_root, "data", "character_sheets")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, filename)

        data = self.__dict__.copy()
        data["identity"] = self.identity.to_dict()
        data["physical_status"] = self.physical_status.__dict__
        data["mental_status"] = self.mental_status.__dict__
        data["reputation_tracker"] = {
            "reputations": {
                k: v.__dict__ for k, v in self.reputation_tracker.reputations.items()
            }
        }
        data["relationships"] = {
            k: {
                **v.__dict__,
                "intimacy_level": v.intimacy_level.name,
                "promiscuity_level": v.promiscuity_level.name
            } for k, v in self.relationships.items()
        }

        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

        print(f"Saved character to {path}")
    @classmethod
    def from_json(cls, filename):
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)

        data = cls.upgrade_schema(data)

        character = cls()
        for key, value in data.items():
            if key == "identity":
                continue
            elif key == "mental_status" and isinstance(value, dict):
                ms = MentalStatus()
                ms.__dict__.update(value)
                character.mental_status = ms
            elif key == "physical_status" and isinstance(value, dict):
                ps = PhysicalStatus()
                ps.__dict__.update(value)
                character.physical_status = ps
            elif key == "reputation_tracker" and isinstance(value, dict):
                from character.reputation import Reputation, ReputationTracker
                character.reputation_tracker = ReputationTracker()
                for k, v in value.get("reputations", {}).items():
                    rep = Reputation(
                        faction_name=v.get("faction_name", k),
                        score=v.get("score", 0),
                        standing=v.get("standing", "Neutral"),
                        notes=v.get("notes", [])
                    )
                    character.reputation_tracker.reputations[k] = rep
            elif key == "relationships" and isinstance(value, dict):
                from character.relationship import Relationship, IntimacyLevel, PromiscuityLevel
                character.relationships = {}
                for rel_id, rel_data in value.items():
                    rel = Relationship(
                        npc_id=rel_data.get("npc_id", rel_id),
                        affinity=rel_data.get("affinity", 0),
                        mood=rel_data.get("mood", 0),
                        state=rel_data.get("state", "Neutral"),
                        attracted=rel_data.get("attracted", False),
                        intimacy_level=IntimacyLevel[rel_data.get("intimacy_level", "NONE")],
                        promiscuity_level=PromiscuityLevel[rel_data.get("promiscuity_level", "ROMANTIC")],
                        style=rel_data.get("style", "Unknown"),
                        orientation=rel_data.get("orientation", "Unknown"),
                        preferences=rel_data.get("preferences", {}),
                        flags=rel_data.get("flags", []),
                        milestones=rel_data.get("milestones", []),
                        history=rel_data.get("history", [])
                    )
                    character.relationships[rel_id] = rel
            else:
                setattr(character, key, value)
        if isinstance(data.get("identity"), dict):
            character.identity = CharacterIdentity.from_dict(data["identity"])

        return character

    @staticmethod
    def upgrade_schema(data):
        defaults = Character().__dict__.copy()
        defaults.pop('identity')
        defaults.pop('physical_status')
        defaults.pop('mental_status')
        for key, value in defaults.items():
            if key not in data:
                data[key] = value
        if "journal" not in data:
            data["journal"] = []
        return data


if __name__ == "__main__":
    try:
        rynn = Character.from_json("character_sheets/rynn_delon_dragonwhisper.json")
        rynn.save_to_json()
        print("✅ Rynn upgraded and saved.")
    except Exception as e:
        print(f"❌ Failed to upgrade: {e}")

