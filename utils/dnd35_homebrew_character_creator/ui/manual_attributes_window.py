import sys
import os
import tkinter as tk
from tkinter import messagebox

# Ensure access to repo-wide modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

from utils.dnd35_homebrew_character_creator.ui.appearance_window import AppearanceWindow


class Manual_Attributes_Window(tk.Toplevel):
    """Let the user type a number for each of the six ability scores."""

    STATS = ["Strength", "Dexterity", "Constitution", "Intelligence", "Wisdom", "Charisma"]
    MIN_SCORE = 1
    MAX_SCORE = 30

    def __init__(self, master, character):
        super().__init__(master)
        self.master = master
        self.character = character
        self.title("Manual Attribute Entry")
        self.geometry("420x380")
        self.configure(bg="#1e1e1e")

        self.stat_vars = {}

        tk.Label(
            self,
            text="Enter a value for each ability score.",
            bg="#1e1e1e",
            fg="white",
            font=("Helvetica", 12),
        ).pack(pady=(15, 5))

        tk.Label(
            self,
            text=f"Allowed range: {self.MIN_SCORE}–{self.MAX_SCORE}",
            bg="#1e1e1e",
            fg="#aaaaaa",
        ).pack(pady=(0, 10))

        for stat in self.STATS:
            frame = tk.Frame(self, bg="#1e1e1e")
            frame.pack(pady=4, padx=20, fill=tk.X)

            tk.Label(
                frame,
                text=stat + ":",
                width=14,
                anchor="w",
                bg="#1e1e1e",
                fg="white",
            ).pack(side=tk.LEFT)

            var = tk.StringVar(value="10")
            self.stat_vars[stat] = var
            entry = tk.Entry(frame, textvariable=var, width=6, justify="center")
            entry.pack(side=tk.LEFT, padx=6)

        tk.Button(self, text="Confirm", command=self.confirm, width=16).pack(pady=20)

    def confirm(self):
        values = {}
        for stat, var in self.stat_vars.items():
            raw = var.get().strip()
            if not raw.lstrip("-").isdigit():
                messagebox.showerror("Invalid", f"{stat} must be a whole number.")
                return
            score = int(raw)
            if not (self.MIN_SCORE <= score <= self.MAX_SCORE):
                messagebox.showerror(
                    "Out of range",
                    f"{stat} must be between {self.MIN_SCORE} and {self.MAX_SCORE}.",
                )
                return
            values[stat] = score

        for stat, score in values.items():
            setattr(self.character, stat.lower(), score)

        self.destroy()
        AppearanceWindow(self.master, self.character)
