
import tkinter as tk

from legacy_character_recovery import LegacyCharacterRecoveryWindow


def main():
    root = tk.Tk()
    root.withdraw()

    LegacyCharacterRecoveryWindow(root)

    root.mainloop()


if __name__ == "__main__":
    main()
