import sys

from brain import BRAINS
from game import GameSetup
from game_map import DIFFICULTIES
from gui import run_gui
from player import PLAYER_TYPES
from vision import VISIONS


def ask(label, options, default):
    while True:
        answer = input(f"{label} ({'/'.join(options)}) [{default}]: ").strip().lower() or default
        if answer in options:
            return answer


def ask_int(label, default):
    while True:
        answer = input(f"{label} [{default}]: ").strip() or str(default)
        if answer.isdigit() and int(answer) >= 2:
            return int(answer)


def play_in_console():
    setup = GameSetup(
        width=ask_int("Map width", 20),
        height=ask_int("Map height", 10),
        difficulty=ask("Difficulty", DIFFICULTIES, "medium"),
        player_type=ask("Player", PLAYER_TYPES, "hiker"),
        vision=ask("Vision", VISIONS, "keen-eyed"),
        binoculars=ask("Binoculars", ("y", "n"), "n") == "y",
        brain=ask("Brain", BRAINS, "survival"),
    )
    print()
    setup.build_game().play()


def main():
    """Opens the GUI; run `python main.py --console` for the text version."""
    if "--console" in sys.argv:
        play_in_console()
    else:
        run_gui()


if __name__ == "__main__":
    main()
