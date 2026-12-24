
import sys
import os
import tkinter as tk

# --------------------------------------------------
# PROJECT ROOT
# --------------------------------------------------

PROJECT_ROOT = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        ".."
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


# --------------------------------------------------
# CHARACTER SELECTION WINDOW
# --------------------------------------------------

from utils.generic_character_editor.character_selection_window import (
    GenericCharacterEditorWindow
)


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    root = tk.Tk()
    root.withdraw()

    GenericCharacterEditorWindow(root)

    root.mainloop()
