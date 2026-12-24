
import json
import tkinter as tk

from pathlib import Path
from tkinter import ttk, messagebox


class CharacterRecoveryWindow(tk.Toplevel):

    def __init__(self, master, file_path):
        super().__init__(master)

        self.file_path = Path(file_path)

        self.title(f"Character Recovery: {self.file_path.stem}")
        self.geometry("850x700")
        self.minsize(650, 500)
        self.configure(bg="#1e1e1e")

        self.create_widgets()
        self.load_file()

    def create_widgets(self):

        tk.Label(
            self,
            text="Character Recovery",
            font=("Helvetica", 18, "bold"),
            bg="#1e1e1e",
            fg="white"
        ).pack(pady=(15, 5))

        tk.Label(
            self,
            text="Repair character data, correct the ruleset, and save the file.",
            font=("Helvetica", 10),
            bg="#1e1e1e",
            fg="#bbbbbb"
        ).pack(pady=(0, 10))

        self.file_label = tk.Label(
            self,
            text=str(self.file_path),
            font=("Consolas", 9),
            bg="#1e1e1e",
            fg="#aaaaaa"
        )
        self.file_label.pack(pady=5)

        editor_frame = tk.Frame(self, bg="#1e1e1e")
        editor_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        self.json_editor = tk.Text(
            editor_frame,
            wrap=tk.NONE,
            font=("Consolas", 10),
            bg="#252526",
            fg="#d4d4d4",
            insertbackground="white",
            undo=True
        )

        vertical_scrollbar = ttk.Scrollbar(
            editor_frame,
            orient=tk.VERTICAL,
            command=self.json_editor.yview
        )

        horizontal_scrollbar = ttk.Scrollbar(
            editor_frame,
            orient=tk.HORIZONTAL,
            command=self.json_editor.xview
        )

        self.json_editor.configure(
            yscrollcommand=vertical_scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set
        )

        self.json_editor.grid(row=0, column=0, sticky="nsew")
        vertical_scrollbar.grid(row=0, column=1, sticky="ns")
        horizontal_scrollbar.grid(row=1, column=0, sticky="ew")

        editor_frame.rowconfigure(0, weight=1)
        editor_frame.columnconfigure(0, weight=1)

        button_frame = tk.Frame(self, bg="#1e1e1e")
        button_frame.pack(pady=12)

        tk.Button(
            button_frame,
            text="Reload File",
            command=self.load_file,
            width=15
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="Validate JSON",
            command=self.validate_json,
            width=15
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="Save Changes",
            command=self.save_file,
            width=15,
            bg="#286b38",
            fg="white",
            activebackground="#358747"
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="Close",
            command=self.destroy,
            width=12
        ).pack(side=tk.LEFT, padx=5)

    def load_file(self):

        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)

            formatted_json = json.dumps(
                data,
                indent=4,
                ensure_ascii=False
            )

            self.json_editor.delete("1.0", tk.END)
            self.json_editor.insert("1.0", formatted_json)

        except (OSError, json.JSONDecodeError) as error:

            messagebox.showerror(
                "Load Error",
                f"Could not read character file:\n\n{error}",
                parent=self
            )

    def get_json_data(self):

        raw_text = self.json_editor.get("1.0", tk.END)

        try:
            data = json.loads(raw_text)

        except json.JSONDecodeError as error:

            messagebox.showerror(
                "Invalid JSON",
                f"JSON error on line {error.lineno}:\n\n{error.msg}",
                parent=self
            )

            return None

        if not isinstance(data, dict):

            messagebox.showerror(
                "Invalid Character",
                "The character file must contain a JSON object.",
                parent=self
            )

            return None

        return data

    def validate_json(self):

        data = self.get_json_data()

        if data is None:
            return

        ruleset = data.get("ruleset", "Missing")
        name = data.get("name", "Unnamed Character")

        messagebox.showinfo(
            "Validation Successful",
            f"JSON structure is valid.\n\n"
            f"Character: {name}\n"
            f"Ruleset: {ruleset}",
            parent=self
        )

    def save_file(self):

        data = self.get_json_data()

        if data is None:
            return

        temporary_path = self.file_path.with_suffix(
            self.file_path.suffix + ".tmp"
        )

        try:
            with temporary_path.open("w", encoding="utf-8") as file:
                json.dump(
                    data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

            temporary_path.replace(self.file_path)

            messagebox.showinfo(
                "Character Saved",
                "The character file has been updated successfully.",
                parent=self
            )

        except OSError as error:

            if temporary_path.exists():
                temporary_path.unlink()

            messagebox.showerror(
                "Save Error",
                f"Could not save character:\n\n{error}",
                parent=self
            )
