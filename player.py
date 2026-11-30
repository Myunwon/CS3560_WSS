import math
from dataclasses import dataclass
from typing import Any

PLAYER_TYPES = {"hiker": (40, 40, 40), "runner": (50, 30, 30), "camper": (30, 50, 50)}

@dataclass
class Player:
    max_strength: int
    max_water: int
    max_food: int
    vision: Any
    brain: Any
    x: int = 0
    y: int = 0
    gold: int = 0

    def __post_init__(self):
        self.strength, self.water, self.food = self.max_strength, self.max_water, self.max_food

    @property
    def pos(self):
        return self.x, self.y

    def frac(self, kind):
        return getattr(self, kind) / getattr(self, "max_" + kind)

    def gain(self, kind, n):
        value = getattr(self, kind) + n
        cap = getattr(self, "max_" + kind, None)
        setattr(self, kind, value if cap is None else min(cap, value))

    def can_enter(self, t):
        return self.strength >= t.move and self.water >= t.water and self.food >= t.food

    def enter(self, x, y, t):
        self.x, self.y = x, y
        self.strength -= t.move
        self.water -= t.water
        self.food -= t.food

    def rest(self, t):
        self.gain("strength", 2)
        self.water = max(0, self.water - math.ceil(t.water / 2))
        self.food = max(0, self.food - math.ceil(t.food / 2))

    def trade(self, trader, offer, turn):
        """Haggle: take any counter that still gives at least half of what was wanted."""
        for _ in range(6):
            verdict, deal = trader.respond(offer, turn)
            if verdict == "accept":
                for k, v in deal.give.items():
                    self.gain(k, -v)
                for k, v in deal.get.items():
                    self.gain(k, v)
                return True
            if verdict == "reject":
                return False
            if sum(deal.get.values()) * 2 < sum(offer.get.values()):
                break
            offer = deal
        trader.reset()
        return False
