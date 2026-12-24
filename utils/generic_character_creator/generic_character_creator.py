
import os
import tkinter as tk
from tkinter import messagebox

from models.character.generic_character import Character


class GenericCharacterWindow(tk.Toplevel):

    def __init__(self, master, creator_name=None, creator_id=None):
        super().__init__(master)

        self.creator_name = creator_name
        self.creator_id = creator_id

        self.character = None
        self.current_page = 1

        self.title("Generic Character Creator")
        self.geometry("650x750")
        self.minsize(500, 550)
        self.configure(bg="#1e1e1e")

        self.entries = {}
        self.text_boxes = {}
        self.page_frame = None

        self.create_page()

    # --------------------------------------------------
    # PAGE MANAGEMENT
    # --------------------------------------------------

    def create_page(self):

        if self.page_frame:
            self.page_frame.destroy()

        self.page_frame = tk.Frame(
            self,
            bg="#1e1e1e",
            padx=30,
            pady=20
        )
        self.page_frame.pack(
            fill="both",
            expand=True
        )

        self.entries = {}
        self.text_boxes = {}

        if self.current_page == 1:
            self.create_basic_information_page()
        else:
            self.create_character_details_page()

        self.create_navigation()

    # --------------------------------------------------
    # BASIC INFORMATION
    # --------------------------------------------------

    def create_basic_information_page(self):

        container = self.page_frame

        self.create_title(
            container,
            "Basic Information"
        )

        self.add_entry(container, "First Name", "first_name")
        self.add_entry(container, "Middle Name (Optional)", "middle_name")
        self.add_entry(container, "Last Name", "last_name")
        self.add_entry(container, "Character Name", "name")

        tk.Label(
            container,
            text="The character name is what this character goes by.",
            bg="#1e1e1e",
            fg="#aaaaaa",
            font=("Helvetica", 9),
            wraplength=500
        ).pack(anchor="w", pady=10)

    # --------------------------------------------------
    # CHARACTER DETAILS
    # --------------------------------------------------

    def create_character_details_page(self):

        container = self.page_frame

        self.create_title(
            container,
            "Character Details"
        )

        canvas = tk.Canvas(
            container,
            bg="#1e1e1e",
            highlightthickness=0
        )

        scrollbar = tk.Scrollbar(
            container,
            orient="vertical",
            command=canvas.yview
        )

        details_frame = tk.Frame(
            canvas,
            bg="#1e1e1e"
        )

        window_id = canvas.create_window(
            (0, 0),
            window=details_frame,
            anchor="nw"
        )

        def update_scroll(event=None):
            canvas.configure(
                scrollregion=canvas.bbox("all")
            )

        def resize_frame(event):
            canvas.itemconfigure(
                window_id,
                width=event.width
            )

        details_frame.bind("<Configure>", update_scroll)
        canvas.bind("<Configure>", resize_frame)

        canvas.configure(
            yscrollcommand=scrollbar.set
        )

        canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        # ALIASES

        self.create_section(details_frame, "Aliases")

        self.add_text_box(
            details_frame,
            "Alternative Names (one per line)",
            "aliases",
            height=3
        )

        # PERSONAL DETAILS

        self.create_section(details_frame, "Personal Details")

        self.add_entry(details_frame, "Age", "age")
        self.add_entry(details_frame, "Gender", "gender")

        # APPEARANCE

        self.create_section(details_frame, "Appearance")

        self.add_text_box(
            details_frame,
            "Physical Description",
            "description",
            height=3
        )

        self.add_entry(details_frame, "Hair Colour", "hair_colour")
        self.add_entry(details_frame, "Eye Colour", "eye_colour")
        self.add_entry(details_frame, "Skin Colour", "skin_colour")
        self.add_entry(details_frame, "Height", "height")
        self.add_entry(details_frame, "Weight", "weight")
        self.add_entry(details_frame, "Build", "build")

        self.add_text_box(
            details_frame,
            "Notable Marks",
            "notable_marks",
            height=3
        )

        # PERSONALITY AND BACKGROUND

        self.create_section(details_frame, "Personality and Background")

        self.add_text_box(
            details_frame,
            "Personality",
            "personality",
            height=3
        )

        self.add_text_box(
            details_frame,
            "History",
            "history",
            height=5
        )

        # CAMPAIGN INFORMATION

        self.create_section(details_frame, "Additional Information")

        self.add_entry(details_frame, "Campaign", "campaign")
        self.add_entry(details_frame, "Tags (comma-separated)", "tags")

        # Keep the form scrollable with the mouse wheel.
        canvas.bind_all(
            "<MouseWheel>",
            lambda event: canvas.yview_scroll(
                -1 if event.delta > 0 else 1,
                "units"
            )
        )

    # --------------------------------------------------
    # NAVIGATION
    # --------------------------------------------------

    def create_navigation(self):
        # Remove the previous navigation bar before creating a new one.
        if hasattr(self, "button_frame") and self.button_frame.winfo_exists():
            self.button_frame.destroy()

        self.button_frame = tk.Frame(self, bg="#1e1e1e")
        self.button_frame.pack(side="bottom", fill="x", pady=10)

        tk.Button(
            self.button_frame,
            text="Save and Finish",
            command=self.save_and_finish
        ).pack(side="left", padx=10)

        tk.Button(
            self.button_frame,
            text="Continue",
            command=self.continue_page,
            state="normal" if self.current_page == 1 else "disabled"
        ).pack(side="left", padx=10)

        tk.Button(
            self.button_frame,
            text="Exit",
            command=self.destroy
        ).pack(side="right", padx=10)

    def continue_page(self):

        if self.current_page == 1:

            if not self.collect_basic_information():
                return

            self.current_page = 2
            self.create_page()

    # --------------------------------------------------
    # FORM HELPERS
    # --------------------------------------------------

    def create_title(self, parent, title):

        tk.Label(
            parent,
            text=title,
            font=("Helvetica", 20, "bold"),
            bg="#1e1e1e",
            fg="white"
        ).pack(
            anchor="w",
            pady=(0, 20)
        )

    def create_section(self, parent, title):

        tk.Label(
            parent,
            text=title,
            font=("Helvetica", 13, "bold"),
            bg="#1e1e1e",
            fg="#ff4444",
            anchor="w"
        ).pack(
            fill="x",
            pady=(15, 6)
        )

    def add_entry(self, parent, label, key):

        tk.Label(
            parent,
            text=label,
            bg="#1e1e1e",
            fg="white",
            anchor="w"
        ).pack(
            fill="x",
            pady=(5, 2)
        )

        entry = tk.Entry(
            parent,
            font=("Helvetica", 11),
            bg="#333333",
            fg="white",
            insertbackground="white"
        )

        entry.pack(
            fill="x",
            pady=(0, 6)
        )

        self.entries[key] = entry

    def add_text_box(self, parent, label, key, height=4):

        tk.Label(
            parent,
            text=label,
            bg="#1e1e1e",
            fg="white",
            anchor="w"
        ).pack(
            fill="x",
            pady=(5, 2)
        )

        text_box = tk.Text(
            parent,
            height=height,
            font=("Helvetica", 10),
            wrap="word",
            bg="#333333",
            fg="white",
            insertbackground="white"
        )

        text_box.pack(
            fill="x",
            pady=(0, 6)
        )

        self.text_boxes[key] = text_box

    # --------------------------------------------------
    # BASIC INFORMATION
    # --------------------------------------------------

    def collect_basic_information(self):

        first_name = self.entries["first_name"].get().strip()
        middle_name = self.entries["middle_name"].get().strip()
        last_name = self.entries["last_name"].get().strip()
        name = self.entries["name"].get().strip()

        if not first_name:
            messagebox.showwarning(
                "Missing Information",
                "Please enter a first name.",
                parent=self
            )
            return False

        if not last_name:
            messagebox.showwarning(
                "Missing Information",
                "Please enter a last name.",
                parent=self
            )
            return False

        if not name:
            messagebox.showwarning(
                "Missing Information",
                "Please enter a character name.",
                parent=self
            )
            return False

        full_name = " ".join(
            part for part in (
                first_name,
                middle_name,
                last_name
            ) if part
        )

        if self.character is None:

            self.character = Character(
                name=name,
                first_name=first_name,
                middle_name=middle_name,
                last_name=last_name,
                full_name=full_name,
                creator_name=self.creator_name or "",
                owner_id=self.creator_id
            )

        else:

            self.character.name = name
            self.character.first_name = first_name
            self.character.middle_name = middle_name
            self.character.last_name = last_name
            self.character.full_name = full_name

        return True

    # --------------------------------------------------
    # CHARACTER DETAILS
    # --------------------------------------------------

    def collect_character_details(self):

        if self.character is None:
            return False

        age_text = self.entries["age"].get().strip()

        if age_text:

            try:
                age = int(age_text)

                if age < 0:
                    raise ValueError

            except ValueError:
                messagebox.showwarning(
                    "Invalid Age",
                    "Age must be a non-negative whole number.",
                    parent=self
                )
                return False

            self.character.age = age

        else:
            self.character.age = None

        aliases = self.text_boxes["aliases"].get(
            "1.0", "end-1c"
        )

        self.character.aliases = [
            alias.strip()
            for alias in aliases.splitlines()
            if alias.strip()
        ]

        self.character.gender = self.entries["gender"].get().strip()

        self.character.description = self.text_boxes["description"].get(
            "1.0", "end-1c"
        ).strip()

        self.character.hair_colour = self.entries["hair_colour"].get().strip()
        self.character.eye_colour = self.entries["eye_colour"].get().strip()
        self.character.skin_colour = self.entries["skin_colour"].get().strip()
        self.character.height = self.entries["height"].get().strip()
        self.character.weight = self.entries["weight"].get().strip()
        self.character.build = self.entries["build"].get().strip()

        self.character.notable_marks = self.text_boxes["notable_marks"].get(
            "1.0", "end-1c"
        ).strip()

        self.character.personality = self.text_boxes["personality"].get(
            "1.0", "end-1c"
        ).strip()

        self.character.history = self.text_boxes["history"].get(
            "1.0", "end-1c"
        ).strip()

        self.character.campaign = self.entries["campaign"].get().strip()

        tags = self.entries["tags"].get().strip()

        self.character.tags = [
            tag.strip()
            for tag in tags.split(",")
            if tag.strip()
        ]

        return True

    # --------------------------------------------------
    # SAVE AND FINISH
    # --------------------------------------------------

    def save_and_finish(self):

        if self.current_page == 1:

            if not self.collect_basic_information():
                return

        else:

            if not self.collect_character_details():
                return

        if not self.save_character():
            return

        messagebox.showinfo(
            "Character Created",
            f"{self.character.name} has been created successfully!",
            parent=self
        )

        self.destroy()

    # --------------------------------------------------
    # SAVE CHARACTER
    # --------------------------------------------------

    def save_character(self):

        full_name = self.character.full_name

        invalid_characters = '<>:"/\\|?*'

        if any(char in full_name for char in invalid_characters):

            messagebox.showerror(
                "Invalid Character Name",
                "The character's full name contains characters "
                "that cannot be used in a filename:\n\n"
                '< > : " / \\ | ? *',
                parent=self
            )

            return False

        repo_root = os.path.abspath(
            os.path.join(
                os.path.dirname(__file__),
                "..",
                ".."
            )
        )

        save_directory = os.path.join(
            repo_root,
            "data",
            "character_sheets",
            "generic"
        )

        os.makedirs(save_directory, exist_ok=True)

        file_name = full_name.replace(" ", "_")

        base_file_name = file_name
        counter = 2

        file_path = os.path.join(
            save_directory,
            f"{file_name}.json"
        )

        while os.path.exists(file_path):

            file_name = f"{base_file_name}_{counter}"

            file_path = os.path.join(
                save_directory,
                f"{file_name}.json"
            )

            counter += 1

        try:
            self.character.save_to_json(file_path)

        except (OSError, TypeError, ValueError) as error:

            messagebox.showerror(
                "Save Failed",
                f"Could not save the character:\n\n{error}",
                parent=self
            )

            return False

        return True
