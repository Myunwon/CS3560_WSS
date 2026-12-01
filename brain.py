from abc import ABC, abstractmethod

from traders import Offer

EAST = [(1, -1), (1, 0), (1, 1)]


class Brain(ABC):
    trade_below, bid = 0.5, 3
    reason, target = "", None  # why the last move was chosen, and the square it aimed for

    @abstractmethod
    def make_move(self, player, game_map):
        """Return a (dx, dy) step, or None to rest."""

    def trade_offer(self, p):
        need = min(("water", "food"), key=p.frac)
        if p.frac(need) < self.trade_below and p.gold >= self.bid:
            return Offer({"gold": self.bid}, {need: self.bid})
        return None

    @staticmethod
    def _east(p, m):
        steps = [s for s in EAST
                if m.in_bounds(p.x + s[0], p.y + s[1])
                and p.can_enter(m.cell(p.x + s[0], p.y + s[1]).terrain)]
        return min(steps, key=lambda s: (m.cell(p.x + s[0], p.y + s[1]).terrain.move, abs(s[1])),
                default=None)

    def _toward(self, p, m, path):
        s = path.moves[0]
        if p.can_enter(m.cell(p.x + s[0], p.y + s[1]).terrain):
            return s
        return self._east(p, m)

    def _decide(self, step, reason, target=None):
        """Remember why this move was chosen so the GUI can show it."""
        self.reason, self.target = reason, target
        return step

    def _go_east(self, p, m, why="heading east"):
        step = self._east(p, m)
        if step is None:
            return self._decide(None, "can't afford any square to the east, so resting")
        return self._decide(step, why)

    def _head_to(self, p, m, path, why):
        step = self._toward(p, m, path)
        if step != path.moves[0]:
            why += (", but can't afford the next square so heading east" if step
                    else ", but can't afford any square so resting")
        return self._decide(step, why, path.target)


class SurvivalBrain(Brain):
    """Fixes low food or water first, then heads east."""
    low = 0.5

    def make_move(self, p, m):
        need = min(("food", "water"), key=p.frac)
        if p.frac(need) < self.low:
            low = f"{need} is low ({p.frac(need):.0%})"
            if any(i.kind == need and i.repeating for i in m.cell(p.x, p.y).items):
                return self._decide(None, f"{low}, so resting on a repeating {need} bonus")
            path = p.vision.closest(need, p.pos, m)
            if path:
                return self._head_to(p, m, path, f"{low}, heading to {need} at {path.target}")
            return self._go_east(p, m, f"{low} but none is in sight, so heading east")
        return self._go_east(p, m)


class SprintBrain(SurvivalBrain):
    """Rushes east; detours only when food or water is critical."""
    low, trade_below = 0.2, 0.2


class MerchantBrain(SurvivalBrain):
    """Collects gold, and trades it at traders when supplies are low."""
    low, trade_below, bid = 0.4, 0.6, 4

    def make_move(self, p, m):
        if min(p.frac("food"), p.frac("water")) < self.trade_below and p.gold >= self.bid:
            path = p.vision.closest("trader", p.pos, m)
            if path:
                return self._head_to(p, m, path, f"supplies are low and it has {p.gold} gold, "
                                                 f"heading to the trader at {path.target}")
        path = p.vision.closest("gold", p.pos, m)
        if path:
            return self._head_to(p, m, path, f"gold in sight, heading to {path.target}")
        return super().make_move(p, m)


BRAINS = {"survival": SurvivalBrain, "sprint": SprintBrain, "merchant": MerchantBrain}
