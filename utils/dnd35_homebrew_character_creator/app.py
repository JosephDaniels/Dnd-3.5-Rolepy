
import tkinter as tk

from utils.dnd35_homebrew_character_creator.ui.new_character_window import NewCharacterWindow


def main():
    root = tk.Tk()
    root.withdraw()

    NewCharacterWindow(root)

    root.mainloop()


if __name__ == "__main__":
    main()
