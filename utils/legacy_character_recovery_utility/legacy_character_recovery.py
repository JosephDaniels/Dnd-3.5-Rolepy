
import json
import os
import tkinter as tk

from pathlib import Path
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

try:
    from .legacy_text_parser import LegacyTextParser
except ImportError:
    from legacy_text_parser import LegacyTextParser


class LegacyCharacterRecoveryWindow(tk.Toplevel):

    CHARACTER_TYPES = {
        "Generic": "generic",
        "D&D 3.5 SRD": "dnd35srd",
        "D&D 3.5 Homebrew": "dnd35homebrew"
    }

    RULESET_MAP = {
        "generic": "Generic",
        "dnd35srd": "D&D 3.5 SRD",
        "dnd35_srd": "D&D 3.5 SRD",
        "dnd35homebrew": "D&D 3.5 Homebrew",
        "dnd35_homebrew": "D&D 3.5 Homebrew",
        "dnd35": "D&D 3.5 Homebrew",
        "dnd_3_5": "D&D 3.5 Homebrew"
    }

    def __init__(self, master):
        super().__init__(master)

        self.title("Generic Legacy Character Recovery Utility")
        self.geometry("1100x750")
        self.minsize(800, 550)
        self.configure(bg="#1e1e1e")

        self.project_root = Path(__file__).resolve().parents[2]

        self.character_root = (
            self.project_root
            / "data"
            / "character_sheets"
        )

        self.legacy_folder = self.character_root / "legacy"
        self.legacy_folder.mkdir(parents=True, exist_ok=True)

        self.flag_file = (
            Path(__file__).resolve().parent
            / "recovery_flags.json"
        )

        self.recovery_flags = set()
        self.load_recovery_flags()

        self.file_path = None
        self.character_files = []

        self.create_widgets()
        self.scan_character_files()

    # --------------------------------------------------
    # RECOVERY FLAGS
    # --------------------------------------------------

    def load_recovery_flags(self):

        if not self.flag_file.exists():
            self.recovery_flags = set()
            return

        try:
            with self.flag_file.open("r", encoding="utf-8") as file:
                flags = json.load(file)

            if isinstance(flags, list):
                self.recovery_flags = set(flags)
            else:
                self.recovery_flags = set()

        except (OSError, json.JSONDecodeError):
            self.recovery_flags = set()

    def save_recovery_flags(self):

        temporary_path = self.flag_file.with_suffix(".tmp")

        try:
            with temporary_path.open("w", encoding="utf-8") as file:
                json.dump(
                    sorted(self.recovery_flags),
                    file,
                    indent=4
                )

                file.flush()
                os.fsync(file.fileno())

            temporary_path.replace(self.flag_file)

        except OSError as error:

            if temporary_path.exists():
                temporary_path.unlink()

            messagebox.showerror(
                "Flag Save Failed",
                f"Could not save recovery flags:\n\n{error}",
                parent=self
            )

    def toggle_recovery_flag(self):

        selection = self.file_listbox.curselection()

        if not selection:
            messagebox.showwarning(
                "No Character Selected",
                "Select a character first.",
                parent=self
            )
            return

        file_path = self.character_files[selection[0]]
        flag_key = str(file_path.resolve())

        if flag_key in self.recovery_flags:
            self.recovery_flags.remove(flag_key)
            message = "Character removed from recovery flags."
        else:
            self.recovery_flags.add(flag_key)
            message = "Character flagged for recovery."

        self.save_recovery_flags()

        self.scan_character_files()

        if file_path in self.character_files:
            index = self.character_files.index(file_path)
            self.file_listbox.selection_set(index)
            self.file_listbox.see(index)

        self.file_label.configure(text=message)

    # --------------------------------------------------
    # INTERFACE
    # --------------------------------------------------

    def create_widgets(self):

        tk.Label(
            self,
            text="Legacy Character Recovery",
            font=("Helvetica", 18, "bold"),
            bg="#1e1e1e",
            fg="white"
        ).pack(pady=(15, 5))

        tk.Label(
            self,
            text="Convert, inspect, and recover legacy character files.",
            font=("Helvetica", 10),
            bg="#1e1e1e",
            fg="#bbbbbb"
        ).pack(pady=(0, 10))

        content_frame = tk.Frame(self, bg="#1e1e1e")
        content_frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=5
        )

        # LEFT: CHARACTER FILE LIST

        list_frame = tk.LabelFrame(
            content_frame,
            text="Legacy Character Files",
            font=("Helvetica", 10, "bold"),
            bg="#1e1e1e",
            fg="white",
            padx=8,
            pady=8
        )

        list_frame.pack(
            side="left",
            fill="y",
            padx=(0, 10)
        )

        self.file_listbox = tk.Listbox(
            list_frame,
            width=32,
            font=("Consolas", 9),
            bg="#252526",
            fg="#d4d4d4",
            selectbackground="#8b0000",
            selectforeground="white",
            activestyle="none"
        )

        self.file_listbox.pack(
            side="left",
            fill="both",
            expand=True
        )

        list_scrollbar = ttk.Scrollbar(
            list_frame,
            orient="vertical",
            command=self.file_listbox.yview
        )

        list_scrollbar.pack(side="right", fill="y")

        self.file_listbox.configure(
            yscrollcommand=list_scrollbar.set
        )

        self.file_listbox.bind(
            "<<ListboxSelect>>",
            self.on_file_selected
        )

        # RIGHT: EDITOR

        editor_container = tk.Frame(
            content_frame,
            bg="#1e1e1e"
        )

        editor_container.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.file_label = tk.Label(
            editor_container,
            text="No file selected.",
            font=("Consolas", 9),
            bg="#1e1e1e",
            fg="#aaaaaa",
            anchor="w"
        )

        self.file_label.pack(fill="x", pady=(0, 5))

        # CHARACTER TYPE

        type_frame = tk.LabelFrame(
            editor_container,
            text="Character Type",
            font=("Helvetica", 10, "bold"),
            bg="#1e1e1e",
            fg="white",
            padx=8,
            pady=8
        )

        type_frame.pack(fill="x", pady=(0, 8))

        self.character_type = tk.StringVar(value="Generic")

        ttk.Combobox(
            type_frame,
            textvariable=self.character_type,
            values=list(self.CHARACTER_TYPES.keys()),
            state="readonly",
            width=23
        ).pack(side="left", padx=5)

        tk.Button(
            type_frame,
            text="Auto Detect",
            command=self.detect_character_type
        ).pack(side="left", padx=5)

        self.detection_label = tk.Label(
            type_frame,
            text="Not detected",
            bg="#1e1e1e",
            fg="#bbbbbb"
        )

        self.detection_label.pack(side="left", padx=5)

        # JSON EDITOR

        editor_frame = tk.Frame(
            editor_container,
            bg="#1e1e1e"
        )

        editor_frame.pack(fill="both", expand=True)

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

        # BOTTOM BUTTONS

        button_frame = tk.Frame(self, bg="#1e1e1e")
        button_frame.pack(fill="x", padx=15, pady=12)

        tk.Button(
            button_frame,
            text="Refresh Files",
            command=self.scan_character_files,
            width=14
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Change Text to JSON",
            command=self.convert_text_to_json,
            width=18,
            bg="#285477",
            fg="white",
            activebackground="#3675a3"
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Browse External File",
            command=self.browse_file,
            width=17
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Validate JSON",
            command=self.validate_json,
            width=14
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Recover and Save",
            command=self.recover_and_save,
            width=17,
            bg="#286b38",
            fg="white",
            activebackground="#358747"
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Flag for Recovery",
            command=self.toggle_recovery_flag,
            width=16,
            bg="#795b20",
            fg="white",
            activebackground="#98732b"
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Close",
            command=self.destroy,
            width=12
        ).pack(side="right", padx=5)

    # --------------------------------------------------
    # SCAN LEGACY FOLDER
    # --------------------------------------------------

    def scan_character_files(self):

        self.file_listbox.delete(0, tk.END)
        self.character_files.clear()

        if not self.legacy_folder.is_dir():

            self.file_label.configure(
                text=f"Legacy folder not found: {self.legacy_folder}"
            )
            return

        for file_path in sorted(self.legacy_folder.rglob("*")):

            if not file_path.is_file():
                continue

            if file_path.suffix.lower() not in {".json", ".txt"}:
                continue

            self.character_files.append(file_path)

        for file_path in self.character_files:

            relative_path = file_path.relative_to(
                self.legacy_folder
            )

            flag_key = str(file_path.resolve())

            if flag_key in self.recovery_flags:
                display_name = f"[RECOVERY] {relative_path}"
            else:
                display_name = str(relative_path)

            self.file_listbox.insert(
                tk.END,
                display_name
            )

        self.file_path = None

        self.file_label.configure(
            text="No file selected."
        )

        self.json_editor.delete("1.0", tk.END)

        self.detection_label.configure(
            text="Not detected",
            fg="#bbbbbb"
        )

        if not self.character_files:

            self.file_label.configure(
                text="No legacy character files found."
            )

    # --------------------------------------------------
    # SELECT FILE
    # --------------------------------------------------

    def on_file_selected(self, event=None):

        selection = self.file_listbox.curselection()

        if not selection:
            return

        self.file_path = self.character_files[selection[0]]

        self.file_label.configure(
            text=str(self.file_path)
        )

        self.load_file()

    # --------------------------------------------------
    # BROWSE EXTERNAL FILE
    # --------------------------------------------------

    def browse_file(self):

        selected_file = filedialog.askopenfilename(
            title="Select Legacy Character File",
            filetypes=[
                ("Character Files", "*.json *.txt"),
                ("JSON Files", "*.json"),
                ("Text Files", "*.txt"),
                ("All Files", "*.*")
            ],
            parent=self
        )

        if not selected_file:
            return

        self.file_path = Path(selected_file)

        self.file_label.configure(
            text=str(self.file_path)
        )

        self.file_listbox.selection_clear(0, tk.END)

        self.load_file()

    # --------------------------------------------------
    # LOAD FILE
    # --------------------------------------------------

    def load_file(self):

        if not self.file_path:
            return

        try:
            with self.file_path.open(
                "r",
                encoding="utf-8-sig"
            ) as file:
                raw_text = file.read()

        except OSError as error:

            messagebox.showerror(
                "Load Error",
                f"Could not read character file:\n\n{error}",
                parent=self
            )
            return

        if not raw_text.strip():

            messagebox.showwarning(
                "Empty File",
                "This character file is empty.",
                parent=self
            )
            return

        try:

            data = json.loads(raw_text)

            if not isinstance(data, dict):
                raise ValueError(
                    "The character file must contain a JSON object."
                )

            self.detection_label.configure(
                text="JSON format",
                fg="#66cc66"
            )

        except json.JSONDecodeError:

            if self.file_path.suffix.lower() != ".txt":

                messagebox.showerror(
                    "Load Error",
                    "This file is not valid JSON.",
                    parent=self
                )
                return

            try:

                data = LegacyTextParser.parse_text(raw_text)

                self.detection_label.configure(
                    text="Legacy text format",
                    fg="#ffcc66"
                )

            except ValueError as error:

                messagebox.showerror(
                    "Legacy Text Error",
                    (
                        "Could not convert this legacy character file:\n\n"
                        f"{error}"
                    ),
                    parent=self
                )
                return

        except ValueError as error:

            messagebox.showerror(
                "Load Error",
                f"Invalid character data:\n\n{error}",
                parent=self
            )
            return

        formatted_text = json.dumps(
            data,
            indent=4,
            ensure_ascii=False
        )

        self.json_editor.delete("1.0", tk.END)
        self.json_editor.insert("1.0", formatted_text)

    # --------------------------------------------------
    # CONVERT TEXT TO JSON
    # --------------------------------------------------

    def convert_text_to_json(self):

        if not self.file_path:

            messagebox.showwarning(
                "No Character Selected",
                "Select a text character file first.",
                parent=self
            )
            return

        if self.file_path.suffix.lower() != ".txt":

            messagebox.showwarning(
                "Incorrect File Type",
                "Select a .txt file to convert.",
                parent=self
            )
            return

        try:

            data = LegacyTextParser.parse_file(self.file_path)

        except (OSError, ValueError) as error:

            messagebox.showerror(
                "Conversion Failed",
                f"Could not convert the legacy file:\n\n{error}",
                parent=self
            )
            return

        destination_path = self.file_path.with_suffix(".json")

        if destination_path.exists():

            messagebox.showwarning(
                "JSON Already Exists",
                (
                    f"A JSON file already exists:\n\n"
                    f"{destination_path.name}\n\n"
                    "No files were changed."
                ),
                parent=self
            )
            return

        temporary_path = destination_path.with_suffix(".json.tmp")

        try:

            with temporary_path.open(
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

                file.flush()
                os.fsync(file.fileno())

            temporary_path.replace(destination_path)

        except OSError as error:

            if temporary_path.exists():
                temporary_path.unlink()

            messagebox.showerror(
                "Conversion Failed",
                f"Could not save the JSON file:\n\n{error}",
                parent=self
            )
            return

        # Refresh the list.
        self.scan_character_files()

        messagebox.showinfo(
            "Conversion Complete",
            (
                f"{self.file_path.name} was converted successfully!\n\n"
                f"New file:\n{destination_path.name}\n\n"
                "The original text file has been preserved.\n\n"
                "Select the new JSON file from the list to inspect it."
            ),
            parent=self
        )

    # --------------------------------------------------
    # CHARACTER TYPE DETECTION
    # --------------------------------------------------

    def detect_character_type(self):

        data = self.get_json_data(show_errors=False)

        if data is None:

            self.detection_label.configure(
                text="Unable to detect",
                fg="#ffcc66"
            )
            return

        ruleset = str(
            data.get("ruleset", "")
        ).strip().lower()

        detected_type = self.RULESET_MAP.get(ruleset)

        if detected_type:

            self.character_type.set(detected_type)

            self.detection_label.configure(
                text=f"Detected: {detected_type}",
                fg="#66cc66"
            )

        else:

            self.detection_label.configure(
                text="Unknown. Choose manually.",
                fg="#ffcc66"
            )

    # --------------------------------------------------
    # JSON VALIDATION
    # --------------------------------------------------

    def get_json_data(self, show_errors=True):

        raw_text = self.json_editor.get(
            "1.0",
            tk.END
        )

        try:
            data = json.loads(raw_text)

        except json.JSONDecodeError as error:

            if show_errors:

                messagebox.showerror(
                    "Invalid JSON",
                    (
                        f"JSON error on line {error.lineno}:\n\n"
                        f"{error.msg}"
                    ),
                    parent=self
                )

            return None

        if not isinstance(data, dict):

            if show_errors:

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

        messagebox.showinfo(
            "Validation Successful",
            (
                "JSON structure is valid.\n\n"
                f"Character: {data.get('name', data.get('display_name', 'Unnamed Character'))}\n"
                f"Ruleset: {data.get('ruleset', 'Not specified')}\n"
                f"Destination: {self.character_type.get()}"
            ),
            parent=self
        )

    # --------------------------------------------------
    # RECOVER AND SAVE
    # --------------------------------------------------

    def recover_and_save(self):

        if not self.file_path:

            messagebox.showwarning(
                "No File Selected",
                "Please select a character file first.",
                parent=self
            )
            return

        data = self.get_json_data()

        if data is None:
            return

        data["date_modified"] = datetime.now().isoformat(
            timespec="seconds"
        )

        character_name = str(
            data.get("name")
            or data.get("full_name")
            or data.get("display_name")
            or self.file_path.stem
        ).strip()

        if not character_name:

            messagebox.showerror(
                "Missing Name",
                "The character needs a name before it can be saved.",
                parent=self
            )
            return

        filename = character_name.replace(" ", "_") + ".json"

        destination_path = self.legacy_folder / filename

        try:
            same_file = (
                self.file_path.resolve()
                == destination_path.resolve()
            )
        except OSError:
            same_file = False

        if destination_path.exists() and not same_file:

            overwrite = messagebox.askyesno(
                "File Already Exists",
                (
                    f"{filename} already exists.\n\n"
                    "Do you want to overwrite it?"
                ),
                icon="warning",
                parent=self
            )

            if not overwrite:
                return

        temporary_path = destination_path.with_suffix(".json.tmp")

        try:

            with temporary_path.open(
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

                file.flush()
                os.fsync(file.fileno())

            temporary_path.replace(destination_path)

        except OSError as error:

            if temporary_path.exists():
                temporary_path.unlink()

            messagebox.showerror(
                "Save Failed",
                f"Could not save recovered character:\n\n{error}",
                parent=self
            )
            return

        # Verify the saved file.

        try:

            with destination_path.open(
                "r",
                encoding="utf-8"
            ) as file:

                saved_data = json.load(file)

        except (OSError, json.JSONDecodeError) as error:

            messagebox.showerror(
                "Verification Failed",
                (
                    "The JSON file was saved, but could not "
                    "be reopened and verified.\n\n"
                    f"{error}\n\n"
                    "The original file has been preserved."
                ),
                parent=self
            )
            return

        if saved_data != data:

            messagebox.showerror(
                "Verification Failed",
                (
                    "The saved character does not match "
                    "the recovered data."
                ),
                parent=self
            )
            return

        messagebox.showinfo(
            "Character Saved",
            (
                f"{character_name} was successfully saved and verified!\n\n"
                f"Location:\n{destination_path}\n\n"
                "The original legacy file has been preserved."
            ),
            parent=self
        )

        self.scan_character_files()
