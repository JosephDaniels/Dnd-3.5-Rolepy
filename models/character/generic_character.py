
import json
import os
import tempfile
import uuid

from datetime import date, datetime


class Character:
    """
    Generic character profile.

    Represents a fictional character without requiring
    any particular game system, ruleset, or mechanics.
    """

    def __init__(self, **kwargs):

        # --------------------------------------------------
        # UNIQUE IDENTIFICATION
        # --------------------------------------------------

        self.character_id = kwargs.get(
            "character_id",
            str(uuid.uuid4())
        )

        # --------------------------------------------------
        # BASIC INFORMATION
        # --------------------------------------------------

        self.name = kwargs.get("name", "")

        self.first_name = kwargs.get("first_name", "")
        self.middle_name = kwargs.get("middle_name", "")
        self.last_name = kwargs.get("last_name", "")

        self.full_name = kwargs.get("full_name", "")

        # Alternative names, nicknames, titles, etc.
        aliases = kwargs.get("aliases") or []

        if isinstance(aliases, str):
            aliases = [aliases]

        self.aliases = list(aliases)

        # --------------------------------------------------
        # PERSONAL DETAILS
        # --------------------------------------------------

        self.age = kwargs.get("age")
        self.gender = kwargs.get("gender", "")

        # --------------------------------------------------
        # PHYSICAL APPEARANCE
        # --------------------------------------------------

        self.description = kwargs.get("description", "")

        self.hair_colour = kwargs.get("hair_colour", "")
        self.eye_colour = kwargs.get("eye_colour", "")
        self.skin_colour = kwargs.get("skin_colour", "")

        self.height = kwargs.get("height")
        self.weight = kwargs.get("weight")
        self.build = kwargs.get("build", "")

        self.notable_marks = kwargs.get("notable_marks", "")

        # --------------------------------------------------
        # PERSONALITY AND BACKGROUND
        # --------------------------------------------------

        self.personality = kwargs.get("personality", "")
        self.history = kwargs.get("history", "")

        # --------------------------------------------------
        # CAMPAIGN INFORMATION
        # --------------------------------------------------

        self.campaign = kwargs.get("campaign")
        self.tags = list(kwargs.get("tags") or [])

        # --------------------------------------------------
        # AVAILABILITY AND PRIVACY
        # --------------------------------------------------

        self.playable = kwargs.get("playable", True)
        self.is_public = kwargs.get("is_public", False)
        self.adoptable = kwargs.get("adoptable", False)

        # --------------------------------------------------
        # CREATOR AND OWNERSHIP
        # --------------------------------------------------

        self.creator_name = kwargs.get("creator_name", "")
        self.discord_username = kwargs.get("discord_username", "")
        self.owner_id = kwargs.get("owner_id")

        # --------------------------------------------------
        # DATES
        # --------------------------------------------------

        self.date_created = kwargs.get(
            "date_created",
            str(date.today())
        )

        self.date_modified = kwargs.get(
            "date_modified",
            self.current_timestamp()
        )

        self.last_login = kwargs.get(
            "last_login",
            self.current_timestamp()
        )

    # --------------------------------------------------
    # TIMESTAMP
    # --------------------------------------------------

    @staticmethod
    def current_timestamp():
        """Return the current local timestamp with timezone information."""

        return datetime.now().astimezone().isoformat(
            timespec="seconds"
        )

    # --------------------------------------------------
    # SERIALIZATION
    # --------------------------------------------------

    def to_dict(self):
        """Convert the character into JSON-compatible data."""

        return {
            "character_id": self.character_id,

            # Basic information
            "name": self.name,
            "first_name": self.first_name,
            "middle_name": self.middle_name,
            "last_name": self.last_name,
            "full_name": self.full_name,
            "aliases": list(self.aliases),

            # Personal details
            "age": self.age,
            "gender": self.gender,

            # Appearance
            "description": self.description,
            "hair_colour": self.hair_colour,
            "eye_colour": self.eye_colour,
            "skin_colour": self.skin_colour,
            "height": self.height,
            "weight": self.weight,
            "build": self.build,
            "notable_marks": self.notable_marks,

            # Personality and background
            "personality": self.personality,
            "history": self.history,

            # Campaign
            "campaign": self.campaign,
            "tags": list(self.tags),

            # Availability
            "playable": self.playable,
            "is_public": self.is_public,
            "adoptable": self.adoptable,

            # Ownership
            "creator_name": self.creator_name,
            "discord_username": self.discord_username,
            "owner_id": self.owner_id,

            # Dates
            "date_created": self.date_created,
            "date_modified": self.date_modified,
            "last_login": self.last_login
        }

    @classmethod
    def from_dict(cls, data):
        """Reconstruct a character from saved dictionary data."""

        if not isinstance(data, dict):
            raise TypeError("Character data must be a dictionary.")

        return cls(**data)

    # --------------------------------------------------
    # SAVE
    # --------------------------------------------------

    def save_to_json(self, filepath):
        """
        Save the character safely.

        Writes to a temporary file first, then replaces the
        original file only after the new JSON is complete.
        """

        directory = os.path.dirname(
            os.path.abspath(filepath)
        )

        os.makedirs(directory, exist_ok=True)

        new_modified_time = self.current_timestamp()

        character_data = self.to_dict()

        # Update the serialized timestamp without changing
        # the in-memory object until the save succeeds.
        character_data["date_modified"] = new_modified_time

        temporary_path = None

        try:

            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=directory,
                suffix=".tmp",
                delete=False
            ) as temporary_file:

                temporary_path = temporary_file.name

                json.dump(
                    character_data,
                    temporary_file,
                    indent=4,
                    ensure_ascii=False
                )

                temporary_file.flush()
                os.fsync(temporary_file.fileno())

            # Replace the original file only after writing succeeds.
            os.replace(
                temporary_path,
                filepath
            )

            # Update the in-memory timestamp after successful save.
            self.date_modified = new_modified_time

        except Exception:

            if temporary_path and os.path.exists(temporary_path):
                os.remove(temporary_path)

            raise

    # --------------------------------------------------
    # LOAD
    # --------------------------------------------------

    @classmethod
    def load_from_json(cls, filepath):
        """Load a character from a JSON file."""

        with open(filepath, "r", encoding="utf-8") as file:
            data = json.load(file)

        return cls.from_dict(data)

    # --------------------------------------------------
    # PROPERTIES
    # --------------------------------------------------

    @property
    def display_name(self):
        return self.name

    @property
    def character_name(self):
        return self.name

    @character_name.setter
    def character_name(self, value):
        self.name = value
