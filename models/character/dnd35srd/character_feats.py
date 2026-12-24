"""
D&D 3.5e Character Feats

Stores feats belonging to a character.

This component manages feat information and serialization.
Feat definitions and prerequisite validation belong in a
separate ruleset data system.
"""

from copy import deepcopy


class CharacterFeats:

    def __init__(self):
        self.feats = []
        self.custom_data = {}

    # --------------------------------------------------
    # FEAT MANAGEMENT
    # --------------------------------------------------

    def add_feat(
        self,
        feat,
        feat_type="General",
        description="",
        prerequisites=None,
        source="",
        effects=None,
        notes="",
        bonus=False,
        selection=None,
        level_acquired=None,
        allow_duplicate=False
    ):
        """
        Add a feat to the character.

        Accepts either a feat name or a dictionary containing
        feat information.

        Duplicate feats are rejected unless explicitly allowed.
        Different selections of the same feat are supported.
        """

        if isinstance(feat, str):
            feat_data = {
                "name": feat,
                "feat_type": feat_type,
                "description": description,
                "prerequisites": prerequisites or [],
                "source": source,
                "effects": effects or {},
                "notes": notes,
                "bonus": bonus,
                "selection": selection,
                "level_acquired": level_acquired
            }

        elif isinstance(feat, dict):
            feat_data = deepcopy(feat)

            feat_data.setdefault("feat_type", feat_type)
            feat_data.setdefault("description", description)
            feat_data.setdefault("prerequisites", prerequisites or [])
            feat_data.setdefault("source", source)
            feat_data.setdefault("effects", effects or {})
            feat_data.setdefault("notes", notes)
            feat_data.setdefault("bonus", bonus)
            feat_data.setdefault("selection", selection)
            feat_data.setdefault("level_acquired", level_acquired)

        else:
            raise TypeError("Feat must be a string or dictionary.")

        name = feat_data.get("name")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("A feat must have a valid name.")

        feat_data["name"] = name.strip()

        if not isinstance(feat_data["prerequisites"], list):
            raise TypeError("Feat prerequisites must be a list.")

        if not isinstance(feat_data["effects"], dict):
            raise TypeError("Feat effects must be a dictionary.")

        if not isinstance(feat_data["bonus"], bool):
            raise TypeError("Feat bonus must be a boolean.")

        if not allow_duplicate and self.has_feat(
            feat_data["name"],
            feat_data["selection"]
        ):
            raise ValueError(
                f"Character already has feat: {feat_data['name']}"
            )

        self.feats.append(feat_data)

        return feat_data

    def get_feat(self, name, selection=None):
        """Return a feat by name and optional selection."""

        for feat in self.feats:
            if feat["name"].lower() == name.lower():
                if feat.get("selection") == selection:
                    return feat

        return None

    def get_feats(self, feat_type=None, source=None, bonus=None):
        """
        Return feats, optionally filtered by type, source,
        or whether they are bonus feats.
        """

        results = self.feats

        if feat_type is not None:
            results = [
                feat for feat in results
                if feat["feat_type"].lower() == feat_type.lower()
            ]

        if source is not None:
            results = [
                feat for feat in results
                if feat["source"].lower() == source.lower()
            ]

        if bonus is not None:
            results = [
                feat for feat in results
                if feat["bonus"] is bonus
            ]

        return list(results)

    def has_feat(self, name, selection=None):
        """Check whether the character possesses a feat."""

        return self.get_feat(name, selection) is not None

    def remove_feat(self, name, selection=None):
        """Remove a feat. Returns True if something was removed."""

        feat = self.get_feat(name, selection)

        if feat is None:
            return False

        self.feats.remove(feat)

        return True

    def count(self):
        """Return the total number of feats."""

        return len(self.feats)

    # --------------------------------------------------
    # DICTIONARY ACCESS
    # --------------------------------------------------

    def __getitem__(self, name):
        feat = self.get_feat(name)

        if feat is None:
            raise KeyError(name)

        return feat

    def __contains__(self, name):
        if isinstance(name, str):
            return self.has_feat(name)

        return False

    def __iter__(self):
        return iter(self.feats)

    def __len__(self):
        return len(self.feats)

    def __repr__(self):
        names = [feat["name"] for feat in self.feats]

        return f"CharacterFeats({names})"

    # --------------------------------------------------
    # JSON SERIALIZATION
    # --------------------------------------------------

    def to_dict(self):
        """Convert the component into JSON-compatible data."""

        return {
            "feats": deepcopy(self.feats),
            "custom_data": deepcopy(self.custom_data)
        }

    @classmethod
    def from_dict(cls, data):
        """Reconstruct CharacterFeats from saved dictionary data."""

        character_feats = cls()

        # Support older saves containing a simple feat list.
        if isinstance(data, list):
            for feat in data:
                character_feats.add_feat(feat)

            return character_feats

        if not isinstance(data, dict):
            raise TypeError(
                "CharacterFeats data must be a dictionary or list."
            )

        for feat in data.get("feats", []):
            character_feats.add_feat(
                feat,
                allow_duplicate=True
            )

        character_feats.custom_data = deepcopy(
            data.get("custom_data", {})
        )

        return character_feats