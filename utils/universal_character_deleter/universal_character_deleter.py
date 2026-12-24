import os
import json
import tkinter as tk
from tkinter import ttk, messagebox


class UniversalCharacterDeleter(tk.Toplevel):

    def __init__(self, master):
        super().__init__(master)

        self.title("Universal Character Deleter")
        self.geometry("750x650")
        self.minsize(600, 500)
        self.configure(bg="#1e1e1e")

        # --------------------------------------------------
        # PROJECT PATHS
        # --------------------------------------------------

        self.project_root = os.path.abspath(
            os.path.join(
                os.path.dirname(__file__),
                "..",
                ".."
            )
        )

        self.character_root = os.path.join(
            self.project_root,
            "data",
            "character_sheets"
        )

        self.character_directories = {
            "Generic": "generic",
            "D&D 3.5 SRD": "dnd35srd",
            "D&D 3.5 Homebrew": "dnd35homebrew",
            "Legacy": "legacy"
        }

        self.current_category = None
        self.characters = {}

        self.create_widgets()
        self.load_character_list()

    # ==================================================
    # INTERFACE
    # ==================================================

    def create_widgets(self):

        main_frame = tk.Frame(
            self,
            bg="#1e1e1e",
            padx=15,
            pady=15
        )
        main_frame.pack(fill="both", expand=True)

        tk.Label(
            main_frame,
            text="Universal Character Deleter",
            font=("Helvetica", 18, "bold"),
            bg="#1e1e1e",
            fg="#ff4444"
        ).pack(pady=(0, 15))

        # CATEGORY SELECTION

        tk.Label(
            main_frame,
            text="Character Category",
            font=("Helvetica", 11, "bold"),
            bg="#1e1e1e",
            fg="white"
        ).pack(anchor="w")

        self.category_var = tk.StringVar(value="Generic")

        self.category_menu = ttk.Combobox(
            main_frame,
            textvariable=self.category_var,
            values=list(self.character_directories.keys()),
            state="readonly",
            font=("Helvetica", 11)
        )
        self.category_menu.pack(fill="x", pady=(5, 15))

        self.category_menu.bind(
            "<<ComboboxSelected>>",
            self.on_category_changed
        )

        # CHARACTER LIST

        selection_frame = tk.LabelFrame(
            main_frame,
            text="Saved Characters",
            font=("Helvetica", 11, "bold"),
            bg="#1e1e1e",
            fg="white",
            padx=10,
            pady=10
        )
        selection_frame.pack(fill="both", expand=True)

        self.character_listbox = tk.Listbox(
            selection_frame,
            font=("Helvetica", 11),
            bg="#2b2b2b",
            fg="white",
            selectbackground="#8b0000",
            selectforeground="white",
            activestyle="none"
        )
        self.character_listbox.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar = ttk.Scrollbar(
            selection_frame,
            orient="vertical",
            command=self.character_listbox.yview
        )
        scrollbar.pack(side="right", fill="y")

        self.character_listbox.configure(
            yscrollcommand=scrollbar.set
        )

        self.character_listbox.bind(
            "<<ListboxSelect>>",
            self.on_character_selected
        )

        # CHARACTER INFORMATION

        self.info_frame = tk.LabelFrame(
            main_frame,
            text="Character Information",
            font=("Helvetica", 11, "bold"),
            bg="#1e1e1e",
            fg="white",
            padx=10,
            pady=10
        )
        self.info_frame.pack(fill="both", expand=True, pady=10)

        self.info_label = tk.Label(
            self.info_frame,
            text="Select a character to view its information.",
            font=("Helvetica", 10),
            bg="#1e1e1e",
            fg="#cccccc",
            justify="left",
            anchor="nw",
            wraplength=680
        )
        self.info_label.pack(fill="both", expand=True)

        # BUTTONS

        button_frame = tk.Frame(
            main_frame,
            bg="#1e1e1e"
        )
        button_frame.pack(fill="x", pady=5)

        tk.Button(
            button_frame,
            text="Refresh List",
            command=self.load_character_list,
            width=15
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Delete Character",
            command=self.delete_selected_character,
            width=18,
            bg="#8b2222",
            fg="white",
            activebackground="#aa3333",
            activeforeground="white"
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Close",
            command=self.destroy,
            width=15
        ).pack(side="right", padx=5)

    # ==================================================
    # CATEGORY
    # ==================================================

    def on_category_changed(self, event=None):

        self.load_character_list()

    def get_character_directory(self):

        folder = self.character_directories.get(
            self.category_var.get()
        )

        if not folder:
            return None

        return os.path.join(
            self.character_root,
            folder
        )

    # ==================================================
    # LOAD CHARACTER LIST
    # ==================================================

    def load_character_list(self):

        self.character_listbox.delete(0, tk.END)
        self.characters.clear()

        self.info_label.configure(
            text="Select a character to view its information."
        )

        directory = self.get_character_directory()

        if not directory:
            return

        os.makedirs(directory, exist_ok=True)

        for filename in sorted(os.listdir(directory)):

            if not filename.lower().endswith(".json"):
                continue

            file_path = os.path.join(
                directory,
                filename
            )

            if not os.path.isfile(file_path):
                continue

            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    data = json.load(file)

            except (OSError, json.JSONDecodeError):
                data = {}

            display_name = (
                    data.get("name")
                    or data.get("full_name")
                    or data.get("display_name")
                    or os.path.splitext(filename)[0].replace("_", " ")
            )

            list_name = str(display_name)

            # Avoid collisions when two files share a display name.
            if list_name in self.characters:
                list_name = f"{list_name} ({filename})"

            self.characters[list_name] = file_path

            self.character_listbox.insert(
                tk.END,
                list_name
            )

        if not self.characters:
            self.info_label.configure(
                text="No saved characters found in this category."
            )

    # ==================================================
    # CHARACTER SELECTION
    # ==================================================

    def on_character_selected(self, event=None):

        selection = self.character_listbox.curselection()

        if not selection:
            return

        display_name = self.character_listbox.get(
            selection[0]
        )

        file_path = self.characters.get(display_name)

        if not file_path:
            return

        try:
            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)

        except (OSError, json.JSONDecodeError) as error:
            messagebox.showerror(
                "Read Failed",
                f"Could not read character file:\n\n{error}",
                parent=self
            )
            return

        information = (
            f"Character Name: {data.get('name', 'Unknown')}\n"
            f"Full Name: {data.get('full_name', 'Unknown')}\n"
            f"First Name: {data.get('first_name', '')}\n"
            f"Middle Name: {data.get('middle_name', '')}\n"
            f"Last Name: {data.get('last_name', '')}\n"
            f"Age: {data.get('age', 'Unknown')}\n"
            f"Gender: {data.get('gender', 'Unknown')}\n"
            f"Creator: {data.get('creator_name', 'Unknown')}\n"
            f"Campaign: {data.get('campaign', 'None')}\n\n"
            f"File: {os.path.basename(file_path)}"
        )

        self.info_label.configure(
            text=information
        )

    # ==================================================
    # DELETE CHARACTER
    # ==================================================

    def delete_selected_character(self):

        selection = self.character_listbox.curselection()

        if not selection:
            messagebox.showwarning(
                "No Character Selected",
                "Please select a character to delete.",
                parent=self
            )
            return

        display_name = self.character_listbox.get(
            selection[0]
        )

        file_path = self.characters.get(display_name)

        if not file_path or not os.path.isfile(file_path):
            messagebox.showerror(
                "Delete Failed",
                "Could not locate the selected character file.",
                parent=self
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            (
                f"Are you absolutely sure you want to delete "
                f"{display_name}?\n\n"
                "This action cannot be undone."
            ),
            icon="warning",
            parent=self
        )

        if not confirm:
            return

        try:
            os.remove(file_path)

        except OSError as error:
            messagebox.showerror(
                "Delete Failed",
                f"Could not delete character:\n\n{error}",
                parent=self
            )
            return

        messagebox.showinfo(
            "Character Deleted",
            f"{display_name} has been deleted.",
            parent=self
        )

        self.load_character_list()