import sys
import os
import tkinter as tk
from tkinter import messagebox
import random

# Fix imports for repo-relative structure
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

from utils.dnd35_homebrew_character_creator.ui.appearance_window import AppearanceWindow

class Roll_Attributes_Window(tk.Toplevel):
    def __init__(self, master, character):
        super().__init__(master)
        self.master = master
        self.character = character
        self.title("Roll for Attributes")
        self.geometry("400x400")
        self.configure(bg="#1e1e1e")

        self.stats = ["Strength", "Dexterity", "Constitution", "Intelligence", "Wisdom", "Charisma"]
        self.values = []
        self.available = []
        self.stat_vars = {}

        tk.Label(self, text="Rolled Values:", font=("Helvetica", 12), bg="#1e1e1e", fg="white").pack(pady=10)
        self.values_frame = tk.Frame(self, bg="#1e1e1e")
        self.values_frame.pack()

        self.assign_frame = tk.Frame(self, bg="#1e1e1e")
        self.assign_frame.pack(pady=10)

        self.roll_button = tk.Button(self, text="Roll Stats", command=self.roll_stats)
        self.roll_button.pack(pady=10)

        self.confirm_button = tk.Button(self, text="Confirm", command=self.confirm)
        self.confirm_button.pack(pady=10)

        for stat in self.stats:
            row = tk.Frame(self.assign_frame, bg="#1e1e1e")
            row.pack(pady=2)
            tk.Label(row, text=stat + ":", width=12, anchor="w", bg="#1e1e1e", fg="white").pack(side=tk.LEFT)
            var = tk.StringVar()
            dropdown = tk.OptionMenu(row, var, "")
            dropdown.config(width=4)
            dropdown.pack(side=tk.LEFT)
            self.stat_vars[stat] = (var, dropdown)

    def roll_stats(self):
        # Generate six new rolls.
        self.values = [self.roll_4d6_drop_lowest() for _ in range(6)]

        # Reset the available pool.
        self.available = self.values.copy()

        # Clear all previous assignments.
        for var, _ in self.stat_vars.values():
            var.set("")

        # Refresh the dropdowns.
        self.refresh_ui()

    def refresh_ui(self):
        """Refresh the rolled values and dropdown options."""

        # Clear the displayed rolled values.
        for widget in self.values_frame.winfo_children():
            widget.destroy()

        # Display all currently available values.
        for val in self.available:
            tk.Label(
                self.values_frame,
                text=str(val),
                font=("Helvetica", 12),
                width=4,
                bg="#2e2e2e",
                fg="white"
            ).pack(side=tk.LEFT, padx=4)

        # Update each dropdown.
        for stat, (var, dropdown) in self.stat_vars.items():

            current = var.get()

            # Available values plus this stat's current assignment.
            options = self.available.copy()

            if current and current.isdigit():
                options.append(int(current))

            # Remove the old menu entries.
            menu = dropdown["menu"]
            menu.delete(0, "end")

            # Add available values.
            for value in options:
                menu.add_command(
                    label=str(value),
                    command=lambda v=value, s=stat: self.assign_value(s, v)
                )

            # Add Remove option.
            menu.add_separator()
            menu.add_command(
                label="Remove",
                command=lambda s=stat: self.remove_value(s)
            )

    def on_dropdown_select(self, stat, value):
        """Called when the user picks a number from the dropdown."""
        if value == "" or value == "Remove":
            return
        self.assign_value(stat, int(value))

    def remove_value(self, stat):
        """Unassign a stat and return its value to the pool."""

        var, _ = self.stat_vars[stat]

        old = var.get()

        if old:
            self.available.append(int(old))

        var.set("")

        self.refresh_ui()

    def assign_value(self, stat, value):
        """Assign a rolled value to a stat."""

        var, _ = self.stat_vars[stat]

        old = var.get()

        # Return the old value to the pool.
        if old:
            self.available.append(int(old))

        # Remove the selected value from the pool.
        self.available.remove(value)

        # Assign the new value.
        var.set(str(value))

        self.refresh_ui()
    def roll_4d6_drop_lowest(self):
        rolls = sorted([random.randint(1, 6) for _ in range(4)])
        return sum(rolls[1:])

    def confirm(self):
        assigned_values = [var.get() for var, _ in self.stat_vars.values()]
        if "" in assigned_values:
            messagebox.showerror("Incomplete", "Please assign all values.")
            return

        for stat, (var, _) in self.stat_vars.items():
            setattr(self.character, stat.lower(), int(var.get()))

        self.destroy()
        AppearanceWindow(self.master, self.character)
