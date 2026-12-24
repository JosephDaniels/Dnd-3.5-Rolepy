import sys
import os
import tkinter as tk

# Add repo root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from utils.dnd35_homebrew_character_creator.ui.new_character_window import NewCharacterWindow

class Dnd35CharacterCreatorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("D&D 3.5 Character Creator")
        self.geometry("600x400")
        self.configure(bg="#121212")

        tk.Label(self, text="D&D 3.5e Character Creator", font=("Helvetica", 18), bg="#121212", fg="white").pack(pady=20)
        tk.Button(self, text="New Character", command=self.create_new_character, width=20, height=2).pack(pady=10)
        tk.Button(self, text="Load Character", command=self.load_character, width=20, height=2).pack(pady=10)
        tk.Button(self, text="Exit", command=self.quit, width=20, height=2).pack(pady=10)

    def create_new_character(self):
        NewCharacterWindow(self)

    import tkinter as tk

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

            self.characters = []

            self.character_directory.mkdir(parents=True, exist_ok=True)

            for file_path in self.character_directory.glob("*.json"):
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
                        "race": identity.get("race", "Unknown"),
                        "class": ", ".join(class_names) if class_names else "Unclassed",
                        "level": total_level,
                        "ruleset": data.get("ruleset", "Unknown")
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

            self.load_button.config(
                state=tk.NORMAL if selection else tk.DISABLED
            )

        def load_selected_character(self):
            """Load the selected character into the character editor."""

            selection = self.character_table.selection()

            if not selection:
                return

            index = int(selection[0])
            character_data = self.characters[index]

            try:
                character = Dnd35HomebrewCharacter.from_json(
                    str(character_data["path"])
                )

                self.destroy()

                CharacterEditorWindow(self.master, character)

            except Exception as error:
                messagebox.showerror(
                    "Loading Error",
                    f"Could not load character:\n\n{error}"
                )


if __name__ == "__main__":
    app = Dnd35CharacterCreatorApp()
    app.mainloop()
