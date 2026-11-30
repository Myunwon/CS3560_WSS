from brain import MerchantBrain, SprintBrain, SurvivalBrain
from game import Game
from game_map import DIFFICULTIES, GameMap
from player import PLAYER_TYPES, Player
from vision import Binoculars, Cautious, FarSight, Focused, KeenEyed

VISIONS = {"focused": Focused, "cautious": Cautious, "keen-eyed": KeenEyed, "far-sight": FarSight}
BRAINS = {"survival": SurvivalBrain, "sprint": SprintBrain, "merchant": MerchantBrain}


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


def main():
    width, height = ask_int("Map width", 20), ask_int("Map height", 10)
    difficulty = ask("Difficulty", DIFFICULTIES, "medium")
    player_type = ask("Player", PLAYER_TYPES, "hiker")
    vision = VISIONS[ask("Vision", VISIONS, "keen-eyed")]()
    if ask("Binoculars", ("y", "n"), "n") == "y":
        vision = Binoculars(vision)
    brain = BRAINS[ask("Brain", BRAINS, "survival")]()
    print()
    Game(GameMap(width, height, difficulty), Player(*PLAYER_TYPES[player_type], vision, brain)).play()


if __name__ == "__main__":
    main()
