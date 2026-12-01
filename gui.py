"""Starts the GUI and switches between the menu and the game."""
import tkinter as tk

from game_screen import GameScreen
from menu_screen import MenuScreen
from widgets import BG


class App:
    def __init__(self, root):
        root.title("Wilderness Survival System")
        root.configure(bg=BG)
        root.geometry("1280x800")
        root.minsize(1100, 680)
        self.menu = MenuScreen(root, on_start=self.start_game)
        self.game = GameScreen(root, on_menu=self.show_title, on_change_setup=self.change_setup)
        self.menu.pack(fill="both", expand=True)

    def start_game(self, setup):
        self.menu.pack_forget()
        self.game.pack(fill="both", expand=True)
        self.game.start(setup)

    def _back_to_menu(self):
        self.game.pause()
        self.game.pack_forget()
        self.menu.pack(fill="both", expand=True)

    def show_title(self):
        self._back_to_menu()
        self.menu.show_title()

    def change_setup(self):
        self._back_to_menu()
        self.menu.show_step(0)  # keeps the previous picks selected


def run_gui():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    run_gui()
