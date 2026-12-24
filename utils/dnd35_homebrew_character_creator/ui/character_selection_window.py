
import json
import math
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox

from models.character.dnd35homebrew.character import Dnd35HomebrewCharacter
from utils.dnd35_homebrew_character_creator.ui.character_editor_window import CharacterEditorWindow
from utils.dnd35_homebrew_character_creator.ui.character_recovery_window import CharacterRecoveryWindow
class CharacterSelectionWindow(tk.Toplevel):

    CHARACTERS_PER_PAGE = 10

    def __init__(self, master, character_directory):
        super().__init__(master)

        self.master = master
        self.character_directory = Path(character_directory)

        self.title("Select Character")
        self.geometry("750x500")
        self.configure(bg="#1e1e1e")

        self.characters = []
        self.current_page = 0

        self.create_widgets()
        self.load_character_list()

    def create_widgets(self):
        # Header
        tk.Label(
            self,
            text="Select a Character",
            font=("Helvetica", 18, "bold"),
            bg="#1e1e1e",
            fg="white"
        ).pack(pady=15)

        # Character table
        self.table_frame = tk.Frame(self, bg="#1e1e1e")
        self.table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        columns = ("name", "race", "class", "level", "ruleset")

        self.character_table = ttk.Treeview(
            self.table_frame,
            columns=columns,
            show="headings",
            height=10
        )

        self.character_table.heading("name", text="Name")
        self.character_table.heading("race", text="Race")
        self.character_table.heading("class", text="Class")
        self.character_table.heading("level", text="Level")
        self.character_table.heading("ruleset", text="Ruleset")

        self.character_table.column("name", width=180)
        self.character_table.column("race", width=100)
        self.character_table.column("class", width=130)
        self.character_table.column("level", width=60, anchor="center")
        self.character_table.column("ruleset", width=150)

        scrollbar = ttk.Scrollbar(
            self.table_frame,
            orient=tk.VERTICAL,
            command=self.character_table.yview
        )

        self.character_table.configure(yscrollcommand=scrollbar.set)

        self.character_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.character_table.bind(
            "<Double-1>",
            lambda event: self.load_selected_character()
        )

        # Page information
        self.page_label = tk.Label(
            self,
            text="Page 1 of 1",
            font=("Helvetica", 10),
            bg="#1e1e1e",
            fg="white"
        )
        self.page_label.pack(pady=5)

        # Navigation buttons
        self.navigation_frame = tk.Frame(self, bg="#1e1e1e")
        self.navigation_frame.pack(pady=10)

        self.previous_button = tk.Button(
            self.navigation_frame,
            text="Previous",
            command=self.previous_page,
            width=12
        )
        self.previous_button.pack(side=tk.LEFT, padx=5)

        self.next_button = tk.Button(
            self.navigation_frame,
            text="Next",
            command=self.next_page,
            width=12
        )
        self.next_button.pack(side=tk.LEFT, padx=5)

        # Bottom buttons
        self.button_frame = tk.Frame(self, bg="#1e1e1e")
        self.button_frame.pack(pady=10)

        self.load_button = tk.Button(
            self.button_frame,
            text="Load Character",
            command=self.load_selected_character,
            width=18,
            state=tk.DISABLED
        )
        self.load_button.pack(side=tk.LEFT, padx=5)

        self.delete_button = tk.Button(
            self.button_frame,
            text="Delete Character",
            command=self.delete_selected_character,
            width=18,
            state=tk.DISABLED,
            fg="white",
            bg="#8b2222",
            activebackground="#aa3333"
        )
        self.delete_button.pack(side=tk.LEFT, padx=5)

        tk.Button(
            self.button_frame,
            text="Cancel",
            command=self.destroy,
            width=12
        ).pack(side=tk.LEFT, padx=5)

        self.character_table.bind(
            "<<TreeviewSelect>>",
            self.on_character_selected
        )

    def load_character_list(self):
        """Read available character JSON files."""

        print("\n========== CHARACTER LOADER ==========")

        print("Looking in:", self.character_directory.resolve())
        print("Directory exists:", self.character_directory.exists())

        if self.character_directory.exists():
            print("Files found:", list(self.character_directory.iterdir()))
        else:
            print("WARNING: Character directory does not exist!")

        print("======================================\n")

        self.characters = []

        self.character_directory.mkdir(parents=True, exist_ok=True)

        json_files = list(self.character_directory.glob("*.json"))

        print(f"Found {len(json_files)} JSON character files.")

        for file_path in json_files:
            try:
                with file_path.open("r", encoding="utf-8") as file:
                    data = json.load(file)

                identity = data.get("identity", {})

                progression = data.get("class_progression", {})

                if isinstance(progression, dict):
                    class_names = [
                        name.title()
                        for name, level in progression.items()
                        if isinstance(level, int) and level > 0
                    ]
                    total_level = sum(
                        level for level in progression.values()
                        if isinstance(level, int) and level > 0
                    )
                else:
                    class_names = []
                    total_level = 0

                # Fall back to the older character_class field.
                if not class_names:
                    old_classes = data.get("character_class", [])
                    class_names = [
                        str(name).title()
                        for name in old_classes
                        if name and str(name).lower() != "none"
                    ]

                self.characters.append({
                    "path": file_path,
                    "name": data.get(
                        "name",
                        identity.get("name", file_path.stem)
                    ),
                    "race": identity.get("race") or "N/A",
                    "class": ", ".join(class_names) if class_names else "Generic",
                    "level": total_level if total_level else "N/A",
                    "ruleset": data.get("ruleset") or "Unknown"
                })

            except (json.JSONDecodeError, OSError, AttributeError) as error:
                print(f"Could not read {file_path.name}: {error}")

        # Sort alphabetically.
        self.characters.sort(key=lambda character: character["name"].lower())

        self.current_page = 0
        self.display_page()

    def display_page(self):
        """Display the characters belonging to the current page."""

        self.character_table.delete(
            *self.character_table.get_children()
        )

        start = self.current_page * self.CHARACTERS_PER_PAGE
        end = start + self.CHARACTERS_PER_PAGE

        page_characters = self.characters[start:end]

        for index, character in enumerate(page_characters, start=start):

            self.character_table.insert(
                "",
                tk.END,
                iid=str(index),
                values=(
                    character["name"],
                    character["race"],
                    character["class"],
                    character["level"],
                    character["ruleset"]
                )
            )

        total_characters = len(self.characters)

        total_pages = max(
            1,
            math.ceil(total_characters / self.CHARACTERS_PER_PAGE)
        )

        self.page_label.config(
            text=f"Page {self.current_page + 1} of {total_pages} "
                 f"({total_characters} characters)"
        )

        self.previous_button.config(
            state=tk.NORMAL if self.current_page > 0 else tk.DISABLED
        )

        self.next_button.config(
            state=tk.NORMAL if self.current_page < total_pages - 1 else tk.DISABLED
        )

        self.load_button.config(state=tk.DISABLED)

    def previous_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.display_page()

    def next_page(self):
        total_pages = max(
            1,
            math.ceil(len(self.characters) / self.CHARACTERS_PER_PAGE)
        )

        if self.current_page < total_pages - 1:
            self.current_page += 1
            self.display_page()

    def on_character_selected(self, event=None):

        selection = self.character_table.selection()
        has_selection = bool(selection)

        self.load_button.config(
            state=tk.NORMAL if has_selection else tk.DISABLED
        )

        self.delete_button.config(
            state=tk.NORMAL if has_selection else tk.DISABLED
        )

    def delete_selected_character(self):
        """Permanently delete the selected character's JSON file."""

        selection = self.character_table.selection()

        if not selection:
            return

        index = int(selection[0])
        character_data = self.characters[index]

        character_name = character_data["name"]
        file_path = Path(character_data["path"])

        # Confirm before permanently deleting.
        confirmed = messagebox.askyesno(
            "Delete Character",
            f"Are you sure you want to permanently delete "
            f"{character_name}?\n\n"
            "This action cannot be undone.",
            icon="warning"
        )

        if not confirmed:
            return

        try:

            if not file_path.exists():
                messagebox.showerror(
                    "Deletion Failed",
                    "The character file could not be found."
                )
                self.load_character_list()
                return

            file_path.unlink()

            messagebox.showinfo(
                "Character Deleted",
                f"{character_name} has been deleted."
            )

            # Reload the character list and refresh pagination.
            self.load_character_list()

        except OSError as error:

            messagebox.showerror(
                "Deletion Failed",
                f"Could not delete {character_name}:\n\n{error}"
            )

    def choose_ruleset(self, detected_ruleset):
        """Ask which character loader should be used."""

        dialog = tk.Toplevel(self)
        dialog.title("Choose Character Ruleset")
        dialog.geometry("400x270")
        dialog.resizable(False, False)
        dialog.configure(bg="#1e1e1e")
        dialog.transient(self)
        dialog.grab_set()

        result = {"ruleset": None}

        tk.Label(
            dialog,
            text="Choose a Ruleset",
            font=("Helvetica", 16, "bold"),
            bg="#1e1e1e",
            fg="white"
        ).pack(pady=(20, 10))

        tk.Label(
            dialog,
            text=f"Detected ruleset: {detected_ruleset}",
            bg="#1e1e1e",
            fg="#bbbbbb"
        ).pack(pady=5)

        tk.Label(
            dialog,
            text="Attempt to load this character as:",
            bg="#1e1e1e",
            fg="white"
        ).pack(pady=(15, 5))

        ruleset_options = [
            "Auto Detect",
            "D&D 3.5 Homebrew",
            "Character Recovery"
        ]

        ruleset_var = tk.StringVar(value="Auto Detect")

        ruleset_dropdown = ttk.Combobox(
            dialog,
            textvariable=ruleset_var,
            values=ruleset_options,
            state="readonly",
            width=28
        )
        ruleset_dropdown.pack(pady=5)

        def confirm():
            result["ruleset"] = ruleset_var.get()
            dialog.destroy()

        def cancel():
            dialog.destroy()

        button_frame = tk.Frame(dialog, bg="#1e1e1e")
        button_frame.pack(pady=20)

        tk.Button(
            button_frame,
            text="Continue",
            command=confirm,
            width=12
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="Cancel",
            command=cancel,
            width=12
        ).pack(side=tk.LEFT, padx=5)

        self.wait_window(dialog)

        return result["ruleset"]

    def load_selected_character(self):
        """Load a character using the selected or detected ruleset."""

        selection = self.character_table.selection()

        if not selection:
            return

        index = int(selection[0])
        character_data = self.characters[index]

        detected_ruleset = str(
            character_data.get("ruleset") or "Unknown"
        ).strip().lower()

        file_path = character_data["path"]

        # Ask the user which loader to attempt.
        selected_ruleset = self.choose_ruleset(detected_ruleset)

        if selected_ruleset is None:
            return

        dnd35_aliases = {
            "3.5e",
            "dnd35_homebrew",
            "3.5e homebrew",
            "d&d 3.5 homebrew",
        }

        # Determine which loader to use.
        if selected_ruleset == "Auto Detect":

            if detected_ruleset in dnd35_aliases:
                loader = "dnd35"

            else:
                loader = "recovery"

        elif selected_ruleset == "D&D 3.5 Homebrew":

            loader = "dnd35"

        elif selected_ruleset == "Character Recovery":

            loader = "recovery"

        else:
            return

        try:

            if loader == "dnd35":

                character = Dnd35HomebrewCharacter.from_json(
                    str(file_path)
                )

                CharacterEditorWindow(self.master, character)

            elif loader == "recovery":

                CharacterRecoveryWindow(
                    self.master,
                    file_path
                )

            # Only close the selection window after the new window opens.
            self.destroy()

        except Exception as error:

            messagebox.showerror(
                "Loading Error",
                f"Could not load this character using the selected loader:\n\n"
                f"{error}\n\n"
                f"You can try opening it with Character Recovery."
            )


