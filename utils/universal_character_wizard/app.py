import sys
import os
import tkinter as tk

from tkinter import messagebox

# --------------------------------------------------
# PROJECT ROOT
# --------------------------------------------------

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# --------------------------------------------------
# RULESET WINDOWS
# --------------------------------------------------

from utils.dnd35_homebrew_character_creator.ui.new_character_window import NewCharacterWindow
from utils.dnd35_homebrew_character_creator.ui.ruleset_selection_window import RulesetSelectionWindow
from utils.dnd35_homebrew_character_creator.ui.character_selection_window import CharacterSelectionWindow


from utils.dnd35_homebrew_character_creator.ui.new_character_window import NewCharacterWindow
from utils.dnd35_homebrew_character_creator.ui.ruleset_selection_window import RulesetSelectionWindow
from utils.dnd35_homebrew_character_creator.ui.character_selection_window import CharacterSelectionWindow


class Dnd35CharacterCreatorApp(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title("D&D 3.5 Homebrew Character Creator")
        self.geometry("600x400")
        self.configure(bg="#121212")

        tk.Label(
            self,
            text="D&D 3.5e Homebrew Character Creator",
            font=("Helvetica", 18),
            bg="#121212",
            fg="white"
        ).pack(pady=20)

        tk.Button(
            self,
            text="New Character",
            command=self.create_new_character,
            width=20,
            height=2
        ).pack(pady=10)

        tk.Button(
            self,
            text="Exit",
            command=self.quit,
            width=20,
            height=2
        ).pack(pady=10)

    def create_new_character(self):
        RulesetSelectionWindow(
            self,
            on_select=self.open_character_creator
        )

    def open_character_creator(self, ruleset):

        if ruleset == "generic":
            GenericCharacterWindow(
                self,
                creator_name=getattr(self, "current_user_name", None),
                creator_id=getattr(self, "current_user_id", None)
            )

        elif ruleset == "dnd35_homebrew":
            NewCharacterWindow(self)

        else:
            print(f"Selected ruleset: {ruleset}")

            messagebox.showinfo(
                "Coming Soon",
                f"The {ruleset} character creator hasn't been implemented yet."
            )

    def load_character(self):
        """Open the character selection window."""

        character_directory = os.path.join(
            PROJECT_ROOT,
            "data",
            "character_sheets"
        )

        CharacterSelectionWindow(
            self,
            character_directory
        )


if __name__ == "__main__":
    app = Dnd35CharacterCreatorApp()
    app.mainloop()
