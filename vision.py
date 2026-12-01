from dataclasses import dataclass


@dataclass
class Path:
    moves: list
    move_cost: int
    water_cost: int
    food_cost: int
    target: tuple = None  # the square this path ends on


def _sign(n):
    return (n > 0) - (n < 0)


class Vision:
    offsets = []  # (dx, dy) squares seen; east is +dx, south is +dy

    def _visible(self, pos, game_map):
        for dx, dy in self.offsets:
            x, y = pos[0] + dx, pos[1] + dy
            if game_map.in_bounds(x, y):
                yield x, y

    def visible(self, pos, game_map):
        """List of the in-bounds squares this vision sees from `pos`."""
        return list(self._visible(pos, game_map))

    @staticmethod
    def path_to(pos, target, game_map):
        (x, y), moves, cost = pos, [], [0, 0, 0]
        while (x, y) != target:
            dx, dy = _sign(target[0] - x), _sign(target[1] - y)
            x, y = x + dx, y + dy
            moves.append((dx, dy))
            t = game_map.cell(x, y).terrain
            cost = [cost[0] + t.move, cost[1] + t.water, cost[2] + t.food]
        return Path(moves, *cost, target)

    @staticmethod
    def _has(cell, kind):
        if kind == "trader":
            return cell.trader is not None
        return any(i.kind == kind and not i.taken for i in cell.items)

    def closest(self, kind, pos, game_map, rank=0):
        """Path to the closest square with `kind` (food/water/gold/trader)."""
        options = []
        for x, y in self._visible(pos, game_map):
            if self._has(game_map.cell(x, y), kind):
                p = self.path_to(pos, (x, y), game_map)
                options.append((len(p.moves), p.move_cost, -x, p))
        options.sort(key=lambda o: o[:3])
        return options[rank][3] if len(options) > rank else None

    def second_closest(self, kind, pos, game_map):
        return self.closest(kind, pos, game_map, rank=1)

    def easiest_path(self, pos, game_map):
        paths = [self.path_to(pos, t, game_map) for t in self._visible(pos, game_map)]
        return min(paths, key=lambda p: (p.move_cost, len(p.moves)), default=None)


class Focused(Vision):
    offsets = [(1, -1), (1, 0), (1, 1)]


class Cautious(Vision):
    offsets = [(0, -1), (0, 1), (1, 0)]


class KeenEyed(Vision):
    offsets = [(dx, dy) for dx in (1, 2) for dy in (-1, 0, 1)]


class FarSight(Vision):
    offsets = [(dx, dy) for dx in (1, 2, 3) for dy in (-1, 0, 1)] + [(0, -1), (0, 1), (-1, 0)]


class Binoculars(Vision):
    """Wraps any vision and sees one more square east."""

    def __init__(self, inner):
        far = max(dx for dx, _ in inner.offsets)
        self.offsets = inner.offsets + [(far + 1, dy) for dx, dy in inner.offsets if dx == far]


VISIONS = {"focused": Focused, "cautious": Cautious, "keen-eyed": KeenEyed, "far-sight": FarSight}
