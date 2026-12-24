
import os
import tkinter as tk
from tkinter import ttk, messagebox

from models.character.generic_character import Character

from generic_character_editor import (
    GenericCharacterEditor
)

class GenericCharacterEditorWindow(tk.Toplevel):

    def __init__(self, master):
        super().__init__(master)

        self.title("Select a Generic Character")
        self.geometry("750x650")
        self.minsize(650, 500)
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

        self.character_directory = os.path.join(
            self.project_root,
            "data",
            "character_sheets",
            "generic"
        )

        os.makedirs(self.character_directory, exist_ok=True)

        # --------------------------------------------------
        # CHARACTER DATA
        # --------------------------------------------------

        self.characters = {}
        self.selected_character = None
        self.selected_file_path = None

        # --------------------------------------------------
        # BUILD WINDOW
        # --------------------------------------------------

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

        # --------------------------------------------------
        # HEADER
        # --------------------------------------------------

        tk.Label(
            main_frame,
            text="Generic Character Editor",
            font=("Helvetica", 18, "bold"),
            bg="#1e1e1e",
            fg="white"
        ).pack(pady=(0, 15))

        # --------------------------------------------------
        # CHARACTER SELECTION
        # --------------------------------------------------

        selection_frame = tk.LabelFrame(
            main_frame,
            text="Saved Characters",
            font=("Helvetica", 11, "bold"),
            bg="#1e1e1e",
            fg="white",
            padx=10,
            pady=10
        )
        selection_frame.pack(fill="x", pady=5)

        self.character_listbox = tk.Listbox(
            selection_frame,
            height=8,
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

        # --------------------------------------------------
        # BUTTONS
        # --------------------------------------------------

        button_frame = tk.Frame(
            main_frame,
            bg="#1e1e1e"
        )
        button_frame.pack(fill="x", pady=10)

        tk.Button(
            button_frame,
            text="Refresh List",
            command=self.load_character_list,
            width=15
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Load Character",
            command=self.load_selected_character,
            width=15
        ).pack(side="left", padx=5)

        # --------------------------------------------------
        # CHARACTER INFORMATION
        # --------------------------------------------------

        self.info_frame = tk.LabelFrame(
            main_frame,
            text="Character Information",
            font=("Helvetica", 11, "bold"),
            bg="#1e1e1e",
            fg="white",
            padx=10,
            pady=10
        )
        self.info_frame.pack(
            fill="both",
            expand=True,
            pady=10
        )

        self.info_label = tk.Label(
            self.info_frame,
            text="Select a character to view its information.",
            font=("Helvetica", 11),
            bg="#1e1e1e",
            fg="#cccccc",
            justify="left",
            anchor="nw"
        )
        self.info_label.pack(
            fill="both",
            expand=True,
            anchor="nw"
        )

    # ==================================================
    # LOAD CHARACTER LIST
    # ==================================================

    def load_character_list(self):

        self.character_listbox.delete(0, tk.END)
        self.characters.clear()

        if not os.path.isdir(self.character_directory):
            return

        for filename in sorted(os.listdir(self.character_directory)):

            if not filename.lower().endswith(".json"):
                continue

            file_path = os.path.join(
                self.character_directory,
                filename
            )

            display_name = os.path.splitext(filename)[0].replace(
                "_",
                " "
            )

            self.characters[display_name] = file_path

            self.character_listbox.insert(
                tk.END,
                display_name
            )

        if not self.characters:
            self.info_label.configure(
                text="No generic characters found."
            )

    # ==================================================
    # CHARACTER SELECTION
    # ==================================================

    def on_character_selected(self, event=None):

        selection = self.character_listbox.curselection()

        if not selection:
            return

        index = selection[0]
        display_name = self.character_listbox.get(index)

        file_path = self.characters.get(display_name)

        if not file_path:
            return

        self.info_label.configure(
            text=f"Selected character:\n\n{display_name}\n\n"
                 f"File:\n{file_path}"
        )

    # ==================================================
    # LOAD SELECTED CHARACTER
    # ==================================================

    def load_selected_character(self):

        selection = self.character_listbox.curselection()

        if not selection:
            messagebox.showwarning(
                "No Character Selected",
                "Please select a character first.",
                parent=self
            )
            return

        index = selection[0]
        display_name = self.character_listbox.get(index)

        file_path = self.characters.get(display_name)

        if not file_path:
            messagebox.showerror(
                "Load Failed",
                "Could not locate the selected character file.",
                parent=self
            )
            return

        try:

            character = Character.load_from_json(file_path)

            self.selected_character = character
            self.selected_file_path = file_path

            # Open the actual character editor.
            GenericCharacterEditor(
                self,
                character,
                file_path
            )

        except (OSError, ValueError, TypeError, KeyError) as error:

            messagebox.showerror(
                "Load Failed",
                f"Could not load character:\n\n{error}",
                parent=self
            )

    # ==================================================
    # DISPLAY CHARACTER INFORMATION
    # ==================================================

    def display_character_information(self, character):

        identity = character.identity

        information = (
            f"Name: {character.display_name}\n"
            f"Full Name: {identity.full_name}\n"
            f"Age: {identity.age}\n"
            f"Gender: {identity.gender}\n"
            f"Description: {identity.description}\n\n"
            f"Ruleset: {character.ruleset}\n"
            f"Campaign: {character.campaign}\n"
            f"Creator: {character.creator_name}\n"
            f"Character ID: {character.character_id}\n\n"
            f"File: {self.selected_file_path}"
        )

        self.info_label.configure(
            text=information
        )
