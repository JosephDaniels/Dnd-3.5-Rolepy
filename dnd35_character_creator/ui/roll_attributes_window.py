import sys
import os
import tkinter as tk
from tkinter import messagebox
import random

# Fix imports for repo-relative structure
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

from dnd35_character_creator.ui.appearance_window import AppearanceWindow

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
        self.values = [self.roll_4d6_drop_lowest() for _ in range(6)]
        self.available = self.values[:]  # pool of values still available to assign
        self.refresh_ui()

    def refresh_ui(self):
        """Rebuild the rolled-values display and recreate the dropdowns from the current available pool."""
        # Update the visual list of remaining values (keep original roll order)
        for widget in self.values_frame.winfo_children():
            widget.destroy()
        for val in self.available:
            tk.Label(
                self.values_frame,
                text=str(val),
                font=("Helvetica", 12),
                width=4,
                bg="#2e2e2e",
                fg="white"
            ).pack(side=tk.LEFT, padx=4)

        # Recreate every dropdown
        for stat, (var, old_dropdown) in list(self.stat_vars.items()):
            current = var.get()

            # Destroy the old dropdown widget
            old_dropdown.destroy()

            # Options = remaining available values (same order as the top display)
            # plus the value currently assigned to this stat (if any)
            options = list(self.available)
            if current and current.isdigit():
                current_int = int(current)
                if current_int not in options:
                    options.insert(0, current_int)  # show current selection at the top of its own list

            # Build the menu choices as strings, in the same order
            choices = [str(o) for o in options]
            if not choices:
                choices = [""]

            # Create a brand new OptionMenu
            row = old_dropdown.master
            new_dropdown = tk.OptionMenu(
                row,
                var,
                *choices,
                command=lambda value, s=stat: self.on_dropdown_select(s, value)
            )
            new_dropdown.config(width=6)
            new_dropdown.pack(side=tk.LEFT)

            # Add a "Remove" command at the bottom of the menu
            menu = new_dropdown["menu"]
            menu.add_separator()
            menu.add_command(label="Remove", command=lambda s=stat: self.remove_value(s))

            # Store the new dropdown
            self.stat_vars[stat] = (var, new_dropdown)

            # Restore the current selection if it was valid
            if current and current in choices:
                var.set(current)
            else:
                var.set("")

    def on_dropdown_select(self, stat, value):
        """Called when the user picks a number from the dropdown."""
        if value == "" or value == "Remove":
            return
        self.assign_value(stat, int(value))

    def remove_value(self, stat):
        """Unassign the current value for this stat and return it to the pool."""
        var, _ = self.stat_vars[stat]
        old = var.get()
        if old and str(old).isdigit():
            old_int = int(old)
            if old_int not in self.available:
                self.available.append(old_int)
        var.set("")
        self.refresh_ui()

    def assign_value(self, stat, value):
        """Assign a rolled value to a stat and remove it from the available pool."""
        var, _ = self.stat_vars[stat]
        old = var.get()

        # Return the previous value to the pool (if any)
        if old and str(old).isdigit():
            old_int = int(old)
            if old_int not in self.available:
                self.available.append(old_int)

        # Take the new value out of the pool
        if value in self.available:
            self.available.remove(value)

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
