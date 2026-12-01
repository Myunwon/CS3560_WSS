import unittest

from brain import SurvivalBrain
from game import Game
from game_map import GameMap
from items import FoodBonus
from player import Player
from terrain import TERRAINS
from traders import GreedyTrader, ImpatientTrader, Offer
from vision import Focused, KeenEyed


def make_player():
    return Player(40, 40, 40, Focused(), None)


class WSSTests(unittest.TestCase):
    def test_enter_pays_terrain_costs(self):
        p = make_player()
        p.enter(1, 0, TERRAINS["mountain"])
        self.assertEqual((p.strength, p.water, p.food), (36, 38, 38))

    def test_cannot_enter_when_too_costly(self):
        p = make_player()
        p.water = 2
        self.assertFalse(p.can_enter(TERRAINS["desert"]))

    def test_rest_regains_strength_and_halves_costs(self):
        p = make_player()
        p.strength = 10
        p.rest(TERRAINS["desert"])
        self.assertEqual((p.strength, p.water, p.food), (12, 38, 39))

    def test_values_never_exceed_maximum(self):
        p = make_player()
        FoodBonus(10).collect(p, 0)
        self.assertEqual(p.food, 40)

    def test_repeating_item_once_per_turn(self):
        item, p = FoodBonus(4, repeating=True), make_player()
        p.food = 10
        self.assertTrue(item.collect(p, 0))
        self.assertFalse(item.collect(p, 0))
        self.assertTrue(item.collect(p, 1))

    def test_greedy_trader_counters_then_accepts(self):
        p, t = make_player(), GreedyTrader()
        p.gold, p.water = 3, 10
        self.assertTrue(p.trade(t, Offer({"gold": 3}, {"water": 3}), 0))
        self.assertEqual((p.gold, p.water), (0, 12))

    def test_impatient_trader_quits(self):
        t = ImpatientTrader()
        offer = Offer({"gold": 10}, {"water": 20})
        verdicts = [t.respond(offer, 5)[0] for _ in range(3)]
        self.assertEqual(verdicts[-1], "reject")
        self.assertEqual(t.quit_turn, 5)

    def test_west_column_is_empty_plains(self):
        m = GameMap(10, 6, "hard")
        for y in range(6):
            cell = m.cell(0, y)
            self.assertEqual((cell.terrain.name, cell.items, cell.trader), ("plains", [], None))

    def test_same_seed_builds_same_map(self):
        a, b = GameMap(12, 6, "medium", seed=42), GameMap(12, 6, "medium", seed=42)
        self.assertEqual([[c.terrain.name for c in row] for row in a.grid],
                         [[c.terrain.name for c in row] for row in b.grid])

    def test_step_records_turn_and_reason(self):
        game = Game(GameMap(12, 6, "easy", seed=1), Player(40, 40, 40, KeenEyed(), SurvivalBrain()))
        record = game.step()
        self.assertEqual((record.turn, len(game.history)), (1, 2))
        self.assertTrue(record.reason)

    def test_game_runs_to_an_outcome(self):
        game = Game(GameMap(12, 6, "hard", seed=3), Player(40, 40, 40, KeenEyed(), SurvivalBrain()))
        while not game.done:
            game.step()
        self.assertEqual(game.history[-1].outcome, game.outcome)


if __name__ == "__main__":
    unittest.main()
