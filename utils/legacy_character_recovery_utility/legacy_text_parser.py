
import ast


class LegacyTextParser:
    """
    Parses legacy character files using the old key = value format.

    Example:
        display_name = dork the daring
        age = 42
        gender = man
        height = 5"9
    """

    @staticmethod
    def convert_value(value):
        """
        Convert recognizable values into Python data types.

        Integers become integers.
        Decimal numbers become floats.
        True/False become booleans.
        Everything else remains a string.
        """

        value = value.strip()

        if not value:
            return ""

        # Boolean values
        lowered = value.lower()

        if lowered == "true":
            return True

        if lowered == "false":
            return False

        # Numeric values
        try:
            return ast.literal_eval(value)
        except (ValueError, SyntaxError):
            return value

    @classmethod
    def parse_text(cls, text):
        """
        Convert legacy key = value text into a dictionary.

        Returns:
            dict: Successfully parsed character data.

        Raises:
            ValueError: If malformed lines are found.
        """

        character_data = {}
        errors = []

        for line_number, line in enumerate(text.splitlines(), start=1):

            line = line.strip()

            # Ignore blank lines
            if not line:
                continue

            # Ignore comment lines
            if line.startswith("#"):
                continue

            if "=" not in line:
                errors.append(
                    f"Line {line_number}: Missing '=' separator: {line}"
                )
                continue

            key, value = line.split("=", 1)

            key = key.strip()
            value = value.strip()

            if not key:
                errors.append(
                    f"Line {line_number}: Missing field name."
                )
                continue

            character_data[key] = cls.convert_value(value)

        if errors:
            raise ValueError(
                "Some lines could not be parsed:\n\n"
                + "\n".join(errors)
            )

        if not character_data:
            raise ValueError("No character data was found.")

        return character_data

    @classmethod
    def parse_file(cls, file_path):
        """
        Read and parse a legacy text character file.
        """

        with open(file_path, "r", encoding="utf-8-sig") as file:
            text = file.read()

        return cls.parse_text(text)
