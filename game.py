import random
from dataclasses import dataclass, field

from brain import BRAINS
from game_map import GameMap
from player import PLAYER_TYPES, Player
from vision import VISIONS, Binoculars


@dataclass
class TurnRecord:
    """A snapshot of one turn: what the player did, why, and where it ended up."""
    turn: int
    action: str  # "start", "moved" or "rested"
    pos: tuple
    terrain: str
    strength: int
    water: int
    food: int
    gold: int
    reason: str
    target: tuple = None  # the square the brain was heading for, if any
    notes: list = field(default_factory=list)
    taken: list = field(default_factory=list)  # squares whose items were used up this turn
    outcome: str = None  # set on the final turn

    def summary(self):
        return (f"turn {self.turn:3}: {self.action:<6} at {self.pos} {self.terrain:<8} "
                f"strength {self.strength:2} water {self.water:2} food {self.food:2} "
                f"gold {self.gold:2} {', '.join(self.notes)}").rstrip()


class Game:
    def __init__(self, game_map, player):
        self.map, self.player = game_map, player
        player.y = game_map.height // 2  # start on the west edge
        self.turn, self.max_turns, self.outcome = 0, game_map.width * game_map.height * 4, None
        self.history = [self._record("start", "starting on the west edge")]

    @property
    def done(self):
        return self.outcome is not None

    def step(self):
        """Play one turn and return a TurnRecord of what happened."""
        if self.done:
            raise RuntimeError("the game is already over")
        m, p, turn = self.map, self.player, self.turn
        step = p.brain.make_move(p, m)
        here = m.cell(p.x, p.y).terrain
        notes, taken = [], []
        if step:
            x, y = p.x + step[0], p.y + step[1]
            if m.in_bounds(x, y) and p.can_enter(m.cell(x, y).terrain):
                p.enter(x, y, m.cell(x, y).terrain)
            else:
                step = None
        if not step:
            p.rest(here)
        cell = m.cell(p.x, p.y)
        for item in cell.items:
            if item.collect(p, turn):
                notes.append(f"took {item.amount} {item.kind}")
                if item.taken:
                    taken.append(p.pos)
        cell.items = [i for i in cell.items if not i.taken]
        if cell.trader and cell.trader.quit_turn != turn:
            notes.extend(self._trade(cell.trader, turn))

        self.turn += 1
        if p.x == m.width - 1:
            self.outcome = "reached the east edge"
        elif p.water == 0 or p.food == 0:
            self.outcome = "ran out of " + ("water" if p.water == 0 else "food")
        elif self.turn >= self.max_turns:
            self.outcome = "ran out of turns"
        record = self._record("moved" if step else "rested", p.brain.reason, p.brain.target,
                              notes, taken)
        self.history.append(record)
        return record

    def _trade(self, trader, turn):
        p = self.player
        offer = p.brain.trade_offer(p)
        if not offer:
            return []
        name = type(trader).__name__
        before = {k: getattr(p, k) for k in ("gold", "water", "food")}
        if not p.trade(trader, offer, turn):
            return [f"{name} turned down the trade"]
        change = {k: getattr(p, k) - v for k, v in before.items()}
        gave = " ".join(f"{-n} {k}" for k, n in change.items() if n < 0) or "nothing"
        got = " ".join(f"{n} {k}" for k, n in change.items() if n > 0) or "nothing"
        return [f"traded {gave} for {got} with {name}"]

    def _record(self, action, reason, target=None, notes=(), taken=()):
        p = self.player
        return TurnRecord(self.turn, action, p.pos, self.map.cell(p.x, p.y).terrain.name,
                          p.strength, p.water, p.food, p.gold, reason, target,
                          list(notes), list(taken), self.outcome)

    def play(self):
        """Console version: play to the end, printing every turn."""
        while not self.done:
            print(self.step().summary())
        print(f"\nThe player {self.outcome} after {self.turn} turns.\n")
        self.render()

    def render(self):
        trail = {r.pos for r in self.history}
        for y, row in enumerate(self.map.grid):
            print("".join("*" if (x, y) in trail else c.terrain.name[0].upper()
                          for x, c in enumerate(row)))
        print("\nP plains, F forest, M mountain, D desert, S swamp, * the player's trail")


def new_seed():
    return random.randrange(1, 10 ** 6)


@dataclass
class GameSetup:
    """Everything picked before an expedition starts. The same setup always plays the same way."""
    player_type: str = "hiker"
    vision: str = "keen-eyed"
    binoculars: bool = False
    brain: str = "survival"
    difficulty: str = "medium"
    width: int = 20
    height: int = 10
    seed: int = field(default_factory=new_seed)

    def build_map(self):
        return GameMap(self.width, self.height, self.difficulty, self.seed)

    def build_game(self):
        vision = VISIONS[self.vision]()
        if self.binoculars:
            vision = Binoculars(vision)
        player = Player(*PLAYER_TYPES[self.player_type], vision, BRAINS[self.brain]())
        return Game(self.build_map(), player)
