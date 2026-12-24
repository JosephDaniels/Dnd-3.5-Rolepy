
import os
import tkinter as tk
from tkinter import messagebox


class GenericCharacterEditor(tk.Toplevel):

    def __init__(self, master, character, file_path):
        super().__init__(master)

        self.character = character
        self.file_path = file_path

        self.title("Generic Character Editor")
        self.geometry("700x750")
        self.minsize(600, 450)
        self.configure(bg="#1e1e1e")

        self.entries = {}
        self.text_boxes = {}
        self.checkboxes = {}

        self._wheel_bindtag = f"GenericEditorWheel_{id(self)}"

        self.create_layout()
        self.create_form()
        self.populate_fields()

        self.install_mousewheel_bindings(self.form_frame)
        self.install_mousewheel_bindings(self.canvas)

        self.after_idle(self.update_scroll_region)

    # --------------------------------------------------
    # MAIN LAYOUT
    # --------------------------------------------------

    def create_layout(self):

        self.canvas = tk.Canvas(
            self,
            bg="#1e1e1e",
            highlightthickness=0
        )

        self.scrollbar = tk.Scrollbar(
            self,
            orient="vertical",
            command=self.canvas.yview
        )

        self.canvas.configure(
            yscrollcommand=self.scrollbar.set
        )

        self.button_frame = tk.Frame(
            self,
            bg="#292929",
            height=75
        )

        self.button_frame.pack(
            side="bottom",
            fill="x"
        )

        self.button_frame.pack_propagate(False)

        tk.Button(
            self.button_frame,
            text="Delete Character",
            font=("Helvetica", 10, "bold"),
            command=self.delete_character,
            width=16,
            height=2,
            bg="#8b2222",
            fg="white",
            activebackground="#aa3333",
            activeforeground="white"
        ).pack(
            side="left",
            padx=10,
            pady=10
        )

        tk.Button(
            self.button_frame,
            text="Save Changes",
            font=("Helvetica", 11, "bold"),
            command=self.save_changes,
            width=18,
            height=2
        ).pack(
            side="left",
            padx=20,
            pady=10
        )

        tk.Button(
            self.button_frame,
            text="Save Without Changes",
            font=("Helvetica", 11),
            command=self.cancel_editing,
            width=20,
            height=2
        ).pack(
            side="right",
            padx=20,
            pady=10
        )

        self.scrollbar.pack(
            side="right",
            fill="y"
        )

        self.canvas.pack(
            side="top",
            fill="both",
            expand=True
        )

        self.form_frame = tk.Frame(
            self.canvas,
            bg="#1e1e1e",
            padx=20,
            pady=15
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.form_frame,
            anchor="nw"
        )

        self.form_frame.bind(
            "<Configure>",
            self.update_scroll_region
        )

        self.canvas.bind(
            "<Configure>",
            self.resize_form
        )

    # --------------------------------------------------
    # SCROLLING
    # --------------------------------------------------

    def resize_form(self, event):

        self.canvas.itemconfigure(
            self.canvas_window,
            width=event.width
        )

        self.update_scroll_region()

    def update_scroll_region(self, event=None):

        self.update_idletasks()

        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )

    def install_mousewheel_bindings(self, widget):

        tags = list(widget.bindtags())

        if self._wheel_bindtag not in tags:
            tags.insert(0, self._wheel_bindtag)
            widget.bindtags(tuple(tags))

        self.bind_class(
            self._wheel_bindtag,
            "<MouseWheel>",
            self.mousewheel_scroll
        )

        self.bind_class(
            self._wheel_bindtag,
            "<Button-4>",
            self.mousewheel_scroll
        )

        self.bind_class(
            self._wheel_bindtag,
            "<Button-5>",
            self.mousewheel_scroll
        )

        for child in widget.winfo_children():
            self.install_mousewheel_bindings(child)

    def mousewheel_scroll(self, event):

        if event.num == 4:
            direction = -1

        elif event.num == 5:
            direction = 1

        else:
            direction = -int(event.delta / 120)

            if direction == 0:
                direction = -1 if event.delta > 0 else 1

        self.canvas.yview_scroll(direction, "units")

        return "break"

    # --------------------------------------------------
    # FORM
    # --------------------------------------------------

    def create_form(self):

        container = self.form_frame

        # BASIC INFORMATION

        self.create_section(container, "Basic Information")

        self.create_entry(container, "Character Name", "name")
        self.create_entry(container, "First Name", "first_name")
        self.create_entry(container, "Middle Name", "middle_name")
        self.create_entry(container, "Last Name", "last_name")

        self.full_name_preview = tk.StringVar()

        tk.Label(
            container,
            text="Full Name",
            fg="white",
            bg="#1e1e1e",
            anchor="w"
        ).pack(fill="x")

        tk.Label(
            container,
            textvariable=self.full_name_preview,
            fg="#aaaaaa",
            bg="#1e1e1e",
            anchor="w"
        ).pack(fill="x", pady=(0, 8))

        for key in ("first_name", "middle_name", "last_name"):
            self.entries[key].bind(
                "<KeyRelease>",
                self.update_full_name_preview
            )

        # ALIASES

        self.create_section(container, "Aliases")

        self.create_text_box(
            container,
            "Alternative Names (one per line)",
            "aliases",
            height=4
        )

        # PERSONAL DETAILS

        self.create_section(container, "Personal Details")

        self.create_entry(container, "Age", "age")
        self.create_entry(container, "Gender", "gender")

        # APPEARANCE

        self.create_section(container, "Appearance")

        self.create_text_box(
            container,
            "Physical Description",
            "description",
            height=3
        )

        self.create_entry(container, "Hair Colour", "hair_colour")
        self.create_entry(container, "Eye Colour", "eye_colour")
        self.create_entry(container, "Skin Colour", "skin_colour")
        self.create_entry(container, "Height", "height")
        self.create_entry(container, "Weight", "weight")
        self.create_entry(container, "Build", "build")

        self.create_text_box(
            container,
            "Notable Marks",
            "notable_marks",
            height=3
        )

        # PERSONALITY AND BACKGROUND

        self.create_section(container, "Personality and Background")

        self.create_text_box(
            container,
            "Personality",
            "personality",
            height=3
        )

        self.create_text_box(
            container,
            "History / Background",
            "history",
            height=5
        )

        # CAMPAIGN AND TAGS

        self.create_section(container, "Additional Information")

        self.create_entry(container, "Campaign", "campaign")
        self.create_entry(
            container,
            "Tags (comma-separated)",
            "tags"
        )

        self.create_checkbox(container, "Playable", "playable")
        self.create_checkbox(container, "Private", "private")

        self.create_checkbox(
            container,
            "Available for Adoption",
            "adoptable"
        )

        tk.Frame(
            container,
            bg="#1e1e1e",
            height=30
        ).pack(fill="x")

    # --------------------------------------------------
    # UI HELPERS
    # --------------------------------------------------

    def create_section(self, parent, title):

        tk.Label(
            parent,
            text=title,
            font=("Helvetica", 13, "bold"),
            fg="#ff4444",
            bg="#1e1e1e",
            anchor="w"
        ).pack(fill="x", pady=(12, 5))

    def create_entry(self, parent, label, key):

        tk.Label(
            parent,
            text=label,
            fg="white",
            bg="#1e1e1e",
            anchor="w"
        ).pack(fill="x")

        entry = tk.Entry(
            parent,
            font=("Helvetica", 10)
        )

        entry.pack(fill="x", pady=(0, 7))

        self.entries[key] = entry

    def create_text_box(self, parent, label, key, height=4):

        tk.Label(
            parent,
            text=label,
            fg="white",
            bg="#1e1e1e",
            anchor="w"
        ).pack(fill="x")

        text_box = tk.Text(
            parent,
            height=height,
            font=("Helvetica", 10),
            wrap="word"
        )

        text_box.pack(fill="x", pady=(0, 7))

        self.text_boxes[key] = text_box

    def create_checkbox(self, parent, label, key):

        variable = tk.BooleanVar()

        tk.Checkbutton(
            parent,
            text=label,
            variable=variable,
            fg="white",
            bg="#1e1e1e",
            selectcolor="#333333",
            activebackground="#1e1e1e",
            activeforeground="white"
        ).pack(anchor="w")

        self.checkboxes[key] = variable

    # --------------------------------------------------
    # POPULATE FIELDS
    # --------------------------------------------------

    def populate_fields(self):

        character = self.character

        entry_fields = (
            "name",
            "first_name",
            "middle_name",
            "last_name",
            "gender",
            "hair_colour",
            "eye_colour",
            "skin_colour",
            "height",
            "weight",
            "build",
            "age",
            "campaign"
        )

        for key in entry_fields:

            value = getattr(character, key, "")

            self.entries[key].insert(
                0,
                "" if value is None else str(value)
            )

        self.update_full_name_preview()

        aliases = getattr(character, "aliases", []) or []

        self.text_boxes["aliases"].insert(
            "1.0",
            "\n".join(aliases)
        )

        text_fields = (
            "description",
            "notable_marks",
            "personality",
            "history"
        )

        for key in text_fields:

            value = getattr(character, key, "") or ""

            self.text_boxes[key].insert(
                "1.0",
                str(value)
            )

        self.entries["tags"].insert(
            0,
            ", ".join(character.tags or [])
        )

        self.checkboxes["playable"].set(
            bool(character.playable)
        )

        self.checkboxes["private"].set(
            not bool(character.is_public)
        )

        self.checkboxes["adoptable"].set(
            bool(character.adoptable)
        )

    # --------------------------------------------------
    # FULL NAME PREVIEW
    # --------------------------------------------------

    def update_full_name_preview(self, event=None):

        first = self.entries["first_name"].get().strip()
        middle = self.entries["middle_name"].get().strip()
        last = self.entries["last_name"].get().strip()

        full_name = " ".join(
            part for part in (first, middle, last) if part
        )

        self.full_name_preview.set(full_name)

    # --------------------------------------------------
    # CANCEL EDITING
    # --------------------------------------------------

    def cancel_editing(self):

        self.destroy()

    # --------------------------------------------------
    # DELETE CHARACTER
    # --------------------------------------------------

    def delete_character(self):

        character_name = self.character.display_name

        confirm = messagebox.askyesno(
            "Delete Character",
            (
                f"Are you sure you want to permanently delete "
                f"{character_name}?\n\n"
                "This action cannot be undone."
            ),
            parent=self
        )

        if not confirm:
            return

        try:
            os.remove(self.file_path)

        except FileNotFoundError:
            messagebox.showerror(
                "Delete Failed",
                "The character file could not be found.",
                parent=self
            )
            return

        except OSError as error:
            messagebox.showerror(
                "Delete Failed",
                f"Could not delete character:\n\n{error}",
                parent=self
            )
            return

        messagebox.showinfo(
            "Character Deleted",
            f"{character_name} has been deleted.",
            parent=self
        )

        self.destroy()

    # --------------------------------------------------
    # SAVE CHANGES
    # --------------------------------------------------

    def save_changes(self):

        character = self.character

        # BASIC INFORMATION

        character.name = self.entries["name"].get().strip()

        character.first_name = (
            self.entries["first_name"].get().strip()
        )

        character.middle_name = (
            self.entries["middle_name"].get().strip()
        )

        character.last_name = (
            self.entries["last_name"].get().strip()
        )

        if not character.first_name or not character.last_name:
            messagebox.showwarning(
                "Missing Information",
                "First Name and Last Name are required.",
                parent=self
            )
            return

        character.full_name = " ".join(
            part for part in (
                character.first_name,
                character.middle_name,
                character.last_name
            ) if part
        )

        # ALIASES

        aliases_text = self.text_boxes["aliases"].get(
            "1.0",
            "end-1c"
        )

        character.aliases = [
            alias.strip()
            for alias in aliases_text.splitlines()
            if alias.strip()
        ]

        # PERSONAL DETAILS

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
                return

            character.age = age

        else:
            character.age = None

        character.gender = self.entries["gender"].get().strip()

        # APPEARANCE

        character.description = self.text_boxes["description"].get(
            "1.0", "end-1c"
        ).strip()

        character.hair_colour = self.entries["hair_colour"].get().strip()
        character.eye_colour = self.entries["eye_colour"].get().strip()
        character.skin_colour = self.entries["skin_colour"].get().strip()
        character.height = self.entries["height"].get().strip()
        character.weight = self.entries["weight"].get().strip()
        character.build = self.entries["build"].get().strip()

        character.notable_marks = self.text_boxes["notable_marks"].get(
            "1.0", "end-1c"
        ).strip()

        # PERSONALITY AND BACKGROUND

        character.personality = self.text_boxes["personality"].get(
            "1.0", "end-1c"
        ).strip()

        character.history = self.text_boxes["history"].get(
            "1.0", "end-1c"
        ).strip()

        # CAMPAIGN AND TAGS

        character.campaign = self.entries["campaign"].get().strip()

        tags = self.entries["tags"].get().strip()

        character.tags = [
            tag.strip()
            for tag in tags.split(",")
            if tag.strip()
        ]

        # AVAILABILITY

        character.playable = self.checkboxes["playable"].get()
        character.is_public = not self.checkboxes["private"].get()
        character.adoptable = self.checkboxes["adoptable"].get()

        # SAVE TO FILE

        try:

            character.save_to_json(self.file_path)

        except (OSError, ValueError, TypeError) as error:

            messagebox.showerror(
                "Save Failed",
                f"Could not save character:\n\n{error}",
                parent=self
            )
            return

        messagebox.showinfo(
            "Character Saved",
            f"{character.display_name} has been updated!",
            parent=self
        )

        self.destroy()

    # --------------------------------------------------
    # CLEANUP
    # --------------------------------------------------

    def destroy(self):

        try:
            self.unbind_class(self._wheel_bindtag, "<MouseWheel>")
            self.unbind_class(self._wheel_bindtag, "<Button-4>")
            self.unbind_class(self._wheel_bindtag, "<Button-5>")
        except (AttributeError, tk.TclError):
            pass

        super().destroy()
