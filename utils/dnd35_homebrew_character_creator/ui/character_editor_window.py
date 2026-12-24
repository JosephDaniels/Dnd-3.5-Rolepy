
import tkinter as tk
from tkinter import messagebox, ttk


class CharacterEditorWindow(tk.Toplevel):

    def __init__(self, master, character):
        super().__init__(master)

        self.character = character
        self.identity = getattr(character, "identity", None)

        self.title(f"Editing {getattr(character, 'name', 'Character')}")
        self.geometry("850x700")
        self.minsize(700, 550)

        self.fields = {}
        self.attributes = {}
        self.metadata_fields = {}

        self.ruleset_options = {
            "Generic": "generic",
            "D&D 3.5 Homebrew": "3.5e homebrew",
        }

        self.create_interface()

    # ----------------------------------
    # SAFE VALUE ACCESS
    # ----------------------------------

    def get_identity_value(self, attribute, default=""):
        if self.identity is None:
            return default

        value = getattr(self.identity, attribute, default)

        return default if value is None else value

    def create_string_field(self, label, value):
        if isinstance(value, (list, tuple)):
            value = ", ".join(str(item) for item in value)

        variable = tk.StringVar(value=str(value))
        self.fields[label] = variable

        return variable

    # ----------------------------------
    # MAIN INTERFACE
    # ----------------------------------

    def create_interface(self):

        notebook = ttk.Notebook(self)
        notebook.pack(expand=True, fill="both", padx=10, pady=10)

        identity_tab = ttk.Frame(notebook)
        stats_tab = ttk.Frame(notebook)
        backstory_tab = ttk.Frame(notebook)
        meta_tab = ttk.Frame(notebook)

        notebook.add(identity_tab, text="Identity")
        notebook.add(stats_tab, text="Attributes")
        notebook.add(backstory_tab, text="Backstory")
        notebook.add(meta_tab, text="Game & Metadata")

        self.create_identity_tab(identity_tab)
        self.create_attributes_tab(stats_tab)
        self.create_backstory_tab(backstory_tab)
        self.create_metadata_tab(meta_tab)

        button_frame = ttk.Frame(self)
        button_frame.pack(pady=10)

        ttk.Button(
            button_frame,
            text="Save",
            command=self.save_character
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            button_frame,
            text="Exit Without Saving",
            command=self.destroy
        ).pack(side=tk.LEFT, padx=5)

    # ----------------------------------
    # FIELD BUILDER
    # ----------------------------------

    def add_fields_to(self, tab, field_names):

        for row, (label, attribute) in enumerate(field_names):

            value = self.get_identity_value(attribute)

            if attribute == "name":
                value = getattr(self.character, "name", value)

            variable = self.create_string_field(label, value)

            ttk.Label(
                tab,
                text=label
            ).grid(
                row=row,
                column=0,
                sticky="e",
                padx=8,
                pady=4
            )

            ttk.Entry(
                tab,
                textvariable=variable,
                width=40
            ).grid(
                row=row,
                column=1,
                sticky="w",
                padx=8,
                pady=4
            )

    # ----------------------------------
    # IDENTITY TAB
    # ----------------------------------

    def create_identity_tab(self, tab):

        fields = [
            ("Name", "name"),
            ("Race", "race"),
            ("Age", "age"),
            ("Gender", "gender"),
            ("Eye Colour", "eye_colour"),
            ("Hair Colour", "hair_colour"),
            ("Skin Colour", "skin_colour"),
            ("Height", "height"),
            ("Weight", "weight"),
            ("Build", "build"),
            ("Alignment", "alignment"),
            ("Background", "background"),
        ]

        self.add_fields_to(tab, fields)

        row = len(fields)

        ttk.Label(
            tab,
            text="Character Class"
        ).grid(row=row, column=0, sticky="e", padx=8, pady=4)

        class_progression = getattr(
            self.character,
            "class_progression",
            None
        )

        classes = getattr(class_progression, "levels", {}) or {}

        if not classes:
            classes = getattr(self.character, "classes", {}) or {}

        if isinstance(classes, dict):
            class_display = ", ".join(
                f"{name} {level}"
                for name, level in classes.items()
            )
        elif isinstance(classes, list):
            class_display = ", ".join(str(item) for item in classes)
        else:
            class_display = str(classes) if classes else ""

        self.create_string_field("Class", class_display)

        ttk.Entry(
            tab,
            textvariable=self.fields["Class"],
            width=40
        ).grid(row=row, column=1, sticky="w", padx=8, pady=4)

    # ----------------------------------
    # ATTRIBUTES TAB
    # ----------------------------------

    def create_attributes_tab(self, tab):

        default_attributes = [
            "strength",
            "dexterity",
            "constitution",
            "intelligence",
            "wisdom",
            "charisma",
        ]

        ttk.Label(
            tab,
            text="Character Attributes",
            font=("Arial", 11, "bold")
        ).grid(row=0, column=0, columnspan=2, pady=10)

        row = 1

        for attribute in default_attributes:

            if not hasattr(self.character, attribute):
                continue

            value = getattr(self.character, attribute)

            if not isinstance(value, (int, float)):
                continue

            variable = tk.IntVar(value=int(value))

            ttk.Label(
                tab,
                text=attribute.capitalize()
            ).grid(row=row, column=0, sticky="e", padx=8, pady=4)

            tk.Spinbox(
                tab,
                from_=0,
                to=1000,
                width=8,
                textvariable=variable
            ).grid(row=row, column=1, sticky="w", padx=8, pady=4)

            self.attributes[attribute] = variable

            row += 1

        if not self.attributes:
            ttk.Label(
                tab,
                text="No standard attributes found for this character."
            ).grid(row=row, column=0, columnspan=2, pady=10)

    # ----------------------------------
    # BACKSTORY TAB
    # ----------------------------------

    def create_backstory_tab(self, tab):

        fields = [
            ("Personality Traits", "personality_traits"),
            ("Ideals", "ideals"),
            ("Bonds", "bonds"),
            ("Flaws", "flaws"),
            ("Homeland", "homeland"),
            ("Faith", "faith"),
            ("Occupation", "occupation"),
            ("Languages Spoken", "languages_spoken"),
            ("Notable Marks", "notable_marks"),
            ("Description", "description"),
            ("Public History", "public_history"),
            ("Private History", "private_history"),
        ]

        self.add_fields_to(tab, fields)

    # ----------------------------------
    # GAME AND METADATA TAB
    # ----------------------------------

    def create_metadata_tab(self, tab):

        current_ruleset = getattr(
            self.character,
            "ruleset",
            "generic"
        )

        current_ruleset = str(current_ruleset).strip()

        reverse_options = {
            value: label
            for label, value in self.ruleset_options.items()
        }

        current_label = reverse_options.get(
            current_ruleset,
            current_ruleset
        )

        ttk.Label(
            tab,
            text="Ruleset"
        ).grid(row=0, column=0, sticky="e", padx=8, pady=6)

        self.ruleset_var = tk.StringVar(value=current_label)

        self.ruleset_dropdown = ttk.Combobox(
            tab,
            textvariable=self.ruleset_var,
            values=list(self.ruleset_options.keys()),
            state="readonly",
            width=35
        )

        self.ruleset_dropdown.grid(
            row=0,
            column=1,
            sticky="w",
            padx=8,
            pady=6
        )

        metadata_options = [
            ("Campaign", "campaign"),
            ("Creator Name", "creator_name"),
            ("Discord Username", "discord_username"),
        ]

        for row, (label, attribute) in enumerate(metadata_options, start=1):

            if not hasattr(self.character, attribute):
                continue

            value = getattr(self.character, attribute, "")

            variable = tk.StringVar(
                value=str(value or "")
            )

            ttk.Label(
                tab,
                text=label
            ).grid(row=row, column=0, sticky="e", padx=8, pady=5)

            ttk.Entry(
                tab,
                textvariable=variable,
                width=38
            ).grid(row=row, column=1, sticky="w", padx=8, pady=5)

            self.metadata_fields[attribute] = variable

        # Character ID: display only
        character_id = getattr(
            self.character,
            "character_id",
            "Unavailable"
        )

        ttk.Label(
            tab,
            text="Character ID"
        ).grid(row=5, column=0, sticky="e", padx=8, pady=5)

        ttk.Label(
            tab,
            text=str(character_id)
        ).grid(row=5, column=1, sticky="w", padx=8, pady=5)

    # ----------------------------------
    # SAVE CHARACTER
    # ----------------------------------

    def save_character(self):

        try:

            if self.identity is None:
                raise ValueError(
                    "This character does not have an identity object."
                )

            # Name
            name = self.fields["Name"].get().strip()

            if not name:
                raise ValueError("Character name cannot be empty.")

            self.character.name = name
            self.identity.name = name

            # Identity fields
            identity_mapping = {
                "Race": "race",
                "Gender": "gender",
                "Eye Colour": "eye_colour",
                "Hair Colour": "hair_colour",
                "Skin Colour": "skin_colour",
                "Height": "height",
                "Weight": "weight",
                "Build": "build",
                "Alignment": "alignment",
                "Background": "background",
                "Homeland": "homeland",
                "Faith": "faith",
                "Occupation": "occupation",
                "Notable Marks": "notable_marks",
                "Description": "description",
                "Public History": "public_history",
                "Private History": "private_history",
            }

            for label, attribute in identity_mapping.items():
                setattr(
                    self.identity,
                    attribute,
                    self.fields[label].get().strip()
                )

            # Age
            age_text = self.fields["Age"].get().strip()

            if age_text:
                if not age_text.isdigit():
                    raise ValueError(
                        "Age must be a non-negative whole number."
                    )

                self.identity.age = int(age_text)
            else:
                self.identity.age = None

            # List fields
            list_fields = [
                "Personality Traits",
                "Ideals",
                "Bonds",
                "Flaws",
                "Languages Spoken",
            ]

            for label in list_fields:

                attribute = {
                    "Personality Traits": "personality_traits",
                    "Ideals": "ideals",
                    "Bonds": "bonds",
                    "Flaws": "flaws",
                    "Languages Spoken": "languages_spoken",
                }[label]

                setattr(
                    self.identity,
                    attribute,
                    [
                        item.strip()
                        for item in self.fields[label].get().split(",")
                        if item.strip()
                    ]
                )

            # Attributes
            for attribute, variable in self.attributes.items():
                setattr(
                    self.character,
                    attribute,
                    int(variable.get())
                )

            # Class information
            class_text = self.fields["Class"].get().strip()

            progression = getattr(
                self.character,
                "class_progression",
                None
            )

            if progression is not None and hasattr(progression, "levels"):
                new_classes = {}

                for entry in class_text.split(","):
                    entry = entry.strip()

                    if not entry:
                        continue

                    parts = entry.rsplit(" ", 1)

                    if len(parts) != 2 or not parts[1].isdigit():
                        raise ValueError(
                            "Classes must use the format: Fighter 2, Wizard 1"
                        )

                    new_classes[parts[0].lower()] = int(parts[1])

                progression.levels = new_classes

            elif hasattr(self.character, "character_class"):
                self.character.character_class = [
                    item.strip()
                    for item in class_text.split(",")
                    if item.strip()
                ]

            # Ruleset
            selected_ruleset = self.ruleset_var.get()

            if selected_ruleset in self.ruleset_options:
                self.character.ruleset = self.ruleset_options[selected_ruleset]
            else:
                self.character.ruleset = selected_ruleset

            # Metadata
            for attribute, variable in self.metadata_fields.items():
                setattr(
                    self.character,
                    attribute,
                    variable.get().strip()
                )

            # Save
            self.character.save_to_json()

            messagebox.showinfo(
                "Success",
                f"{self.character.name} saved successfully."
            )

            self.destroy()

        except Exception as error:

            messagebox.showerror(
                "Save Error",
                f"Failed to save character:\n\n{error}"
            )
