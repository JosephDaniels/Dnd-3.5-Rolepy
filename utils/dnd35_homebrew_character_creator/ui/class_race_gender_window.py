import os
import tkinter as tk
from tkinter import ttk, messagebox

from models.character.races import * ## Include import character relevant CONSTANTS!! blinge

import sys
# Add the project root (the folder containing 'src') to sys.path
current_file = os.path.abspath(__file__)
project_root = os.path.abspath(os.path.join(current_file, "../../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
from models.character import Dnd35HomebrewCharacter

from ui.roll_or_pointbuy import Roll_or_Point_Buy_Prompt

class ClassRaceGenderWindow(tk.Toplevel):
    def __init__(self, master, full_name):
        super().__init__(master)
        self.master = master
        self.full_name = full_name
        self.title("Choose Class, Race, and Gender")
        self.geometry("450x300")
        self.configure(bg="#1e1e1e")

        self.class_var = tk.StringVar()
        self.race_var = tk.StringVar()
        self.gender_var = tk.StringVar()

        tk.Label(self, text="Choose your class:", bg="#1e1e1e", fg="white").pack(pady=(10, 0))
        print("Class values:", self.class_combo["values"])
        if not self.class_combo["values"]:
            raise RuntimeError("No classes loaded. Check the class data path.")
        self.class_combo = ttk.Combobox(self, textvariable=self.class_var, values=self.get_class_names(), state="readonly")
        self.class_combo.current(0)
        self.class_combo.pack()

        tk.Label(self, text="Choose your race:", bg="#1e1e1e", fg="white").pack(pady=(10, 0))
        race_display = sorted(r.title() for r in ALL_CHARACTER_RACES)
        self.race_combo = ttk.Combobox(
            self,
            textvariable=self.race_var,
            values=race_display,
            state="readonly",
            width=30)
        self.race_combo.current(0)
        self.race_combo.pack()

        tk.Label(self, text="Choose your gender:", bg="#1e1e1e", fg="white").pack(pady=(10, 0))
        self.gender_combo = ttk.Combobox(self, textvariable=self.gender_var, values=["Male", "Female", "Nonbinary", "Agender", "Transgender Female", "Transgender Male"], state="readonly")
        self.gender_combo.current(0)
        self.gender_combo.pack()

        tk.Button(self, text="Continue", command=self.finish).pack(pady=20)

    def get_class_names(self):
        class_dir = os.path.join(project_root, "data", "dnd_classes")
        classes = []
        if os.path.exists(class_dir):
            for file in os.listdir(class_dir):
                if file.endswith(".csv") and "progression" in file:
                    name = file.replace("dnd35srd_character_class_progression_", "").replace(".csv", "").title()
                    classes.append(name)
        return sorted(classes)

    def finish(self):
        class_name = self.class_var.get()
        race = self.race_var.get()
        gender = self.gender_var.get()

        if not class_name:
            messagebox.showerror("Error", "Please choose a class.")
            return

        char = Dnd35HomebrewCharacter(self.full_name)
        # Ensure identity exists and has the fields we need
        if not hasattr(char, "identity") or char.identity is None:
            from models.character.shared.identity import CharacterIdentity
            char.identity = CharacterIdentity()

        char.identity.full_name = self.full_name
        char.identity.name = self.full_name
        char.identity.race = race
        char.identity.gender = gender
        char.name = self.full_name

        class_key = class_name.lower()
        try:
            filepath = os.path.join(project_root, "data", "dnd_classes", f"dnd35srd_character_class_progression_{class_key}.csv")
            # Progression is loaded from the CSV on demand — not stored on the character
            char.add_class_level(class_name, filepath)
        except Exception as e:
            messagebox.showerror("Error", f"Could not load class progression: {e}")
            return

        self.destroy()
        Roll_or_Point_Buy_Prompt(self.master, char) ## Finish Line Pass the baton
