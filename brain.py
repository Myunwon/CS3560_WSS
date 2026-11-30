from abc import ABC, abstractmethod

from traders import Offer

EAST = [(1, -1), (1, 0), (1, 1)]


class Brain(ABC):
    trade_below, bid = 0.5, 3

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


class SurvivalBrain(Brain):
    """Fixes low food or water first, then heads east."""
    low = 0.5

    def make_move(self, p, m):
        need = min(("food", "water"), key=p.frac)
        if p.frac(need) < self.low:
            if any(i.kind == need and i.repeating for i in m.cell(p.x, p.y).items):
                return None
            path = p.vision.closest(need, p.pos, m)
            if path:
                return self._toward(p, m, path)
        return self._east(p, m)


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
                return self._toward(p, m, path)
        path = p.vision.closest("gold", p.pos, m)
        if path:
            return self._toward(p, m, path)
        return super().make_move(p, m)
