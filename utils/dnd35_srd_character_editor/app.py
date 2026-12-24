
import sys
import os
import tkinter as tk

# --------------------------------------------------
# PROJECT ROOT
# --------------------------------------------------

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# --------------------------------------------------
# UI IMPORTS
# --------------------------------------------------

from utils.dnd35_homebrew_character_creator.ui.character_selection_window import (
    CharacterSelectionWindow
)


class CharacterEditorApp(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title("Character Editor")
        self.geometry("600x400")
        self.configure(bg="#121212")

        tk.Label(
            self,
            text="Character Editor",
            font=("Helvetica", 22, "bold"),
            bg="#121212",
            fg="white"
        ).pack(pady=30)

        tk.Label(
            self,
            text="Load and edit an existing character.",
            font=("Helvetica", 11),
            bg="#121212",
            fg="#cccccc"
        ).pack(pady=5)

        tk.Button(
            self,
            text="Load Character",
            command=self.load_character,
            width=22,
            height=2
        ).pack(pady=20)

        tk.Button(
            self,
            text="Exit",
            command=self.destroy,
            width=22,
            height=2
        ).pack(pady=10)

    def load_character(self):
        """Open the existing character selection window."""

        character_directory = os.path.join(
            PROJECT_ROOT,
            "data",
            "character_sheets"
        )

        if not os.path.isdir(character_directory):
            tk.messagebox.showerror(
                "Missing Directory",
                f"Character directory not found:\n{character_directory}"
            )
            return

        CharacterSelectionWindow(
            self,
            character_directory
        )


if __name__ == "__main__":
    app = CharacterEditorApp()
    app.mainloop()
