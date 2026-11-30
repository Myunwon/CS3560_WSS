from abc import ABC, abstractmethod


class Item(ABC):
    kind = ""

    def __init__(self, amount, repeating=False):
        self.amount, self.repeating = amount, repeating
        self.taken, self.last_turn = False, -1

    def available(self, turn):
        return self.last_turn != turn if self.repeating else not self.taken

    def collect(self, player, turn):
        if not self.available(turn):
            return False
        self.apply(player)
        self.last_turn = turn
        self.taken = not self.repeating
        return True

    @abstractmethod
    def apply(self, player):
        ...


class FoodBonus(Item):
    kind = "food"

    def apply(self, player):
        player.gain("food", self.amount)


class WaterBonus(Item):
    kind = "water"

    def apply(self, player):
        player.gain("water", self.amount)


class GoldBonus(Item):
    kind = "gold"

    def apply(self, player):
        player.gain("gold", self.amount)
