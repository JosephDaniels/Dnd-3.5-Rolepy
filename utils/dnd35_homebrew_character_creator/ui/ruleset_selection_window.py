
import tkinter as tk
from tkinter import ttk



class RulesetSelectionWindow(tk.Toplevel):
    """
    Allows the user to select which ruleset to use
    when creating a new character.
    """

    RULESETS = {
        "Generic Character": {
            "description": "A system-independent character.",
            "value": "generic"
        },
        "World of Darkness": {
            "description": "A character using World of Darkness rules.",
            "value": "world_of_darkness"
        },
        "Brain Rot": {
            "description": "A survivor in the Brain Rot setting.",
            "value": "brain_rot"
        },
        "D&D 3.5 SRD": {
            "description": "A character using standard D&D 3.5 rules.",
            "value": "dnd35_srd"
        },
        "D&D 3.5 Homebrew": {
            "description": "A character using your expanded homebrew rules.",
            "value": "dnd35_homebrew"
        }
    }

    def __init__(self, master, on_select):
        super().__init__(master)

        self.on_select = on_select
        self.selected_ruleset = tk.StringVar(
            value="dnd35_homebrew"
        )

        self.title("Choose Character Ruleset")
        self.geometry("500x600")
        self.resizable(False, False)
        self.configure(bg="#1e1e1e")

        self.create_widgets()

        self.transient(master)
        self.grab_set()

    def create_widgets(self):
        tk.Label(
            self,
            text="Create a New Character",
            font=("Helvetica", 18, "bold"),
            bg="#1e1e1e",
            fg="white"
        ).pack(pady=(20, 5))

        tk.Label(
            self,
            text="Choose the ruleset for your new character.",
            font=("Helvetica", 10),
            bg="#1e1e1e",
            fg="#cccccc"
        ).pack(pady=(0, 15))

        self.options_frame = tk.Frame(
            self,
            bg="#1e1e1e"
        )
        self.options_frame.pack(
            fill=tk.BOTH,
            expand=True,
            padx=25
        )

        for display_name, details in self.RULESETS.items():
            option_frame = tk.Frame(
                self.options_frame,
                bg="#2b2b2b",
                padx=10,
                pady=8
            )
            option_frame.pack(
                fill=tk.X,
                pady=5
            )

            tk.Radiobutton(
                option_frame,
                text=display_name,
                variable=self.selected_ruleset,
                value=details["value"],
                font=("Helvetica", 11, "bold"),
                bg="#2b2b2b",
                fg="white",
                selectcolor="#444444",
                activebackground="#2b2b2b",
                activeforeground="white"
            ).pack(anchor="w")

            tk.Label(
                option_frame,
                text=details["description"],
                font=("Helvetica", 9),
                bg="#2b2b2b",
                fg="#bbbbbb"
            ).pack(anchor="w", padx=25)

        button_frame = tk.Frame(
            self,
            bg="#1e1e1e"
        )
        button_frame.pack(pady=15)

        tk.Button(
            button_frame,
            text="Continue",
            width=15,
            command=self.confirm_selection
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="Cancel",
            width=15,
            command=self.destroy
        ).pack(side=tk.LEFT, padx=5)

    def confirm_selection(self):
        ruleset = self.selected_ruleset.get()

        if not ruleset:
            return

        self.destroy()
        self.on_select(ruleset)
