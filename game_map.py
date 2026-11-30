import random

from items import FoodBonus, GoldBonus, WaterBonus
from terrain import TERRAINS
from traders import FairTrader, GreedyTrader, ImpatientTrader

NAMES = ("plains", "forest", "mountain", "desert", "swamp")
DIFFICULTIES = {
    "easy": dict(weights=(5, 3, 1, 1, 1), items=0.18, traders=0.04),
    "medium": dict(weights=(3, 2, 2, 2, 2), items=0.12, traders=0.03),
    "hard": dict(weights=(1, 2, 3, 3, 3), items=0.07, traders=0.02),
}


class Cell:
    def __init__(self, terrain):
        self.terrain, self.items, self.trader = terrain, [], None


class GameMap:
    def __init__(self, width, height, difficulty):
        d = DIFFICULTIES[difficulty]
        self.width, self.height = width, height
        seeds = [(random.randrange(width), random.randrange(height),
                TERRAINS[random.choices(NAMES, d["weights"])[0]])
                 for _ in range(max(1, width * height // 15))]

        def terrain_at(x, y):
            if x == 0:
                return TERRAINS["plains"]
            return min(seeds, key=lambda s: (s[0] - x) ** 2 + (s[1] - y) ** 2)[2]

        self.grid = [[Cell(terrain_at(x, y)) for x in range(width)] for y in range(height)]
        for row in self.grid:
            for cell in row[1:]:
                self._populate(cell, d)

    @staticmethod
    def _populate(cell, d):
        if random.random() < d["traders"]:
            cell.trader = random.choice((FairTrader, GreedyTrader, ImpatientTrader))()
        elif random.random() < d["items"]:
            kind, odds = random.choice(((FoodBonus, 0.3), (WaterBonus, 0.4), (GoldBonus, 0)))
            repeating = random.random() < odds
            amount = 4 if repeating else 5 if kind is GoldBonus else 10
            cell.items.append(kind(amount, repeating))

    def in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def cell(self, x, y):
        return self.grid[y][x]
