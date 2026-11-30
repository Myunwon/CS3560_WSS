class Game:
    def __init__(self, game_map, player):
        self.map, self.player = game_map, player
        player.y = game_map.height // 2  # start on the west edge

    def play(self):
        m, p = self.map, self.player
        trail = {p.pos}
        outcome = "ran out of turns"
        for turn in range(m.width * m.height * 4):
            step = p.brain.make_move(p, m)
            here = m.cell(p.x, p.y).terrain
            notes = []
            if step:
                x, y = p.x + step[0], p.y + step[1]
                if m.in_bounds(x, y) and p.can_enter(m.cell(x, y).terrain):
                    p.enter(x, y, m.cell(x, y).terrain)
                    trail.add(p.pos)
                else:
                    step = None
            if not step:
                p.rest(here)
            cell = m.cell(p.x, p.y)
            for item in cell.items:
                if item.collect(p, turn):
                    notes.append("took " + item.kind)
            cell.items = [i for i in cell.items if not i.taken]
            if cell.trader and cell.trader.quit_turn != turn:
                offer = p.brain.trade_offer(p)
                if offer and p.trade(cell.trader, offer, turn):
                    notes.append("traded")
            print(f"turn {turn + 1:3}: {'moved' if step else 'rested':<5} at {p.pos} "
                  f"{cell.terrain.name:<8} strength {p.strength:2} water {p.water:2} "
                  f"food {p.food:2} gold {p.gold:2} {', '.join(notes)}")
            if p.x == m.width - 1:
                outcome = "reached the east edge"
                break
            if p.water == 0 or p.food == 0:
                outcome = "ran out of " + ("water" if p.water == 0 else "food")
                break
        print(f"\nThe player {outcome} after {turn + 1} turns.\n")
        self.render(trail)

    def render(self, trail):
        for y, row in enumerate(self.map.grid):
            print("".join("*" if (x, y) in trail else c.terrain.name[0].upper()
                          for x, c in enumerate(row)))
        print("\nP plains, F forest, M mountain, D desert, S swamp, * the player's trail")
