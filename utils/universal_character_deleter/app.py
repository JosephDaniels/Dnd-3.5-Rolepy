import tkinter as tk

from universal_character_deleter import UniversalCharacterDeleter


def main():
    root = tk.Tk()
    root.withdraw()

    UniversalCharacterDeleter(root)

    root.mainloop()


if __name__ == "__main__":
    main()