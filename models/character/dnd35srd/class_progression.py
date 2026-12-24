class ClassProgression:

    def __init__(self):
        # Stores class names and their current levels.
        # Example: {"barbarian": 3, "fighter": 2}
        self.levels = {}

    # ----------------------------------
    # CLASS LEVEL MANAGEMENT
    # ----------------------------------

    @staticmethod
    def _normalize_class_name(class_name):
        if not isinstance(class_name, str):
            raise TypeError("Class name must be a string.")

        class_name = class_name.lower().strip()

        if not class_name:
            raise ValueError("Class name cannot be empty.")

        return class_name
    def add_class(self, class_name, levels=1):
        """Add a class or increase its existing level."""

        if not isinstance(levels, int) or levels < 1:
            raise ValueError("Levels must be a positive integer.")

        class_name = class_name.lower().strip()

        if not class_name:
            raise ValueError("Class name cannot be empty.")

        self.levels[class_name] = (
            self.levels.get(class_name, 0) + levels
        )

    def remove_class(self, class_name):
        """Remove a class entirely."""

        class_name = class_name.lower().strip()
        self.levels.pop(class_name, None)

    def get_level(self, class_name):
        """Get the character's level in a particular class."""

        class_name = class_name.lower().strip()
        return self.levels.get(class_name, 0)

    def set_level(self, class_name, level):
        """Set a class to a specific level."""

        if not isinstance(level, int) or level < 0:
            raise ValueError("Level must be a non-negative integer.")

        class_name = class_name.lower().strip()

        if not class_name:
            raise ValueError("Class name cannot be empty.")

        if level == 0:
            self.levels.pop(class_name, None)
        else:
            self.levels[class_name] = level

    # ----------------------------------
    # CHARACTER LEVEL
    # ----------------------------------

    def total_level(self):
        """Calculate total character level across all classes."""

        return sum(self.levels.values())

    def get_classes(self):
        """Return all classes and their levels."""

        return self.levels.copy()

    # ----------------------------------
    # DICTIONARY COMPATIBILITY
    # ----------------------------------

    def get(self, class_name, default=None):
        return self.levels.get(class_name, default)

    def items(self):
        return self.levels.items()

    def values(self):
        return self.levels.values()

    def keys(self):
        return self.levels.keys()

    def __getitem__(self, class_name):
        class_name = self._normalize_class_name(class_name)
        return self.levels[class_name]

    def __setitem__(self, class_name, level):
        self.set_level(class_name, level)

    def __contains__(self, class_name):
        return class_name in self.levels

    def __len__(self):
        return len(self.levels)

    def __repr__(self):
        return f"CharacterProgression({self.levels})"

    # --------------------------------------------------
    # SERIALIZATION
    # --------------------------------------------------

    def to_dict(self):
        """Convert class progression into JSON-compatible data."""
        return self.levels.copy()

    @classmethod
    def from_dict(cls, data):
        """Rebuild class progression from saved data."""

        if not isinstance(data, dict):
            raise TypeError("Class progression data must be a dictionary.")

        progression = cls()

        for class_name, level in data.items():
            progression.set_level(class_name, level)

        return progression

def test_1():
    from models.character.dnd35srd.class_progression import ClassProgression

    progression = ClassProgression()
    progression.add_class("Test Class", 1)

    print(progression["Test Class"])
    print(progression["test class"])
    print(progression["TEST CLASS"])

if __name__ == "__main__":
    test_1()