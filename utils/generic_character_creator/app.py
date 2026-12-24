
import tkinter as tk

from generic_character_creator import GenericCharacterWindow


def main():
    root = tk.Tk()
    root.withdraw()

    GenericCharacterWindow(root)

    root.mainloop()


if __name__ == "__main__":
    main()
