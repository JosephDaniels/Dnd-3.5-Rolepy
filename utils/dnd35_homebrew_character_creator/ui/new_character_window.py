import sys
import os
import tkinter as tk
from tkinter import messagebox

# Add repo root to sys.path for clean imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

from utils.dnd35_homebrew_character_creator.ui.class_race_gender_window import ClassRaceGenderWindow

try:
    from models.npc.name_generator import generate_name
except Exception:
    generate_name = None


class NewCharacterWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.title("New Character Setup")
        self.geometry("450x250")
        self.configure(bg="#1e1e1e")

        self.character_data = {
            "full_name": tk.StringVar()
        }

        self.container = tk.Frame(self, bg="#1e1e1e")
        self.container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        self.prompt_label = tk.Label(
            self.container,
            text="What is your full name, adventurer? (First, Middle, Last)",
            font=("Helvetica", 12),
            bg="#1e1e1e",
            fg="white"
        )
        self.prompt_label.pack(pady=(0, 10))

        self.input_widget = tk.Entry(self.container, textvariable=self.character_data["full_name"], width=40)
        self.input_widget.pack()

        if generate_name:
            tk.Button(self.container, text="Generate Random Name", command=self.fill_random_name).pack(pady=5)

        self.next_button = tk.Button(self.container, text="Next", command=self.advance)
        self.next_button.pack(pady=20)

    def fill_random_name(self):
        if generate_name:
            self.character_data["full_name"].set(generate_name(include_title=False))

    def advance(self):
        name = self.character_data["full_name"].get().strip()
        if not name:
            messagebox.showerror("Error", "You must provide a full name.")
            return

        self.destroy()
        ClassRaceGenderWindow(self.master, name)
