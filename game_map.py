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
    def __init__(self, width, height, difficulty, seed=None):
        d = DIFFICULTIES[difficulty]
        self.width, self.height, self.seed = width, height, seed
        self.rng = rng = random.Random(seed)  # the same seed always builds the same map
        regions = [(rng.randrange(width), rng.randrange(height),
                    TERRAINS[rng.choices(NAMES, d["weights"])[0]])
                   for _ in range(max(1, width * height // 15))]

        def terrain_at(x, y):
            if x == 0:
                return TERRAINS["plains"]
            return min(regions, key=lambda s: (s[0] - x) ** 2 + (s[1] - y) ** 2)[2]

        self.grid = [[Cell(terrain_at(x, y)) for x in range(width)] for y in range(height)]
        for row in self.grid:
            for cell in row[1:]:
                self._populate(cell, d)

    def _populate(self, cell, d):
        rng = self.rng
        if rng.random() < d["traders"]:
            cell.trader = rng.choice((FairTrader, GreedyTrader, ImpatientTrader))()
        elif rng.random() < d["items"]:
            kind, odds = rng.choice(((FoodBonus, 0.3), (WaterBonus, 0.4), (GoldBonus, 0)))
            repeating = rng.random() < odds
            amount = 4 if repeating else 5 if kind is GoldBonus else 10
            cell.items.append(kind(amount, repeating))

    def in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def cell(self, x, y):
        return self.grid[y][x]
