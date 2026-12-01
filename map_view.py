"""A canvas that draws a GameMap scaled to fill its space, plus the explorer and its trail."""
import tkinter as tk

from widgets import (ACCENT, BG, INK, ITEM_COLORS, MUTED, SMALL_BOLD, TARGET, TERRAIN_COLORS,
                     fade)


class MapView(tk.Canvas):
    def __init__(self, parent, labels=True, **kw):
        super().__init__(parent, bg=BG, highlightthickness=0, **kw)
        self.labels, self.caption = labels, ""
        self.map, self.history, self.frame, self.vision, self.s = None, None, 0, None, None
        self.bind("<Configure>", lambda e: self.redraw())

    def load(self, game_map):
        """Show a new map. Call this before playing, because playing removes items from it."""
        self.map, self.history, self.frame = game_map, None, 0
        cells = [((x, y), c) for y, row in enumerate(game_map.grid) for x, c in enumerate(row)]
        self.items = {pos: c.items[0] for pos, c in cells if c.items}
        self.traders = [pos for pos, c in cells if c.trader]
        self.redraw()

    def show(self, history, frame, vision):
        """Draw the board as it was after turn `frame`."""
        self.history, self.frame, self.vision = history, frame, vision
        self._draw_dynamic()

    def redraw(self):
        self.delete("all")
        if self.map is None or self.winfo_width() < 20:
            return
        self._layout()
        self._draw_terrain()
        self._draw_dynamic()

    # ---------- geometry ----------

    def _layout(self):
        m, w, h = self.map, self.winfo_width(), self.winfo_height()
        top, pad = (24 if self.labels else 4), 4
        self.s = max(4, min((w - 2 * pad) // m.width, (h - top - pad) // m.height))
        self.gap = 2 if self.s >= 14 else 1
        self.x0 = (w - self.s * m.width) // 2
        self.y0 = top + (h - top - pad - self.s * m.height) // 2

    def _corner(self, x, y):
        return self.x0 + x * self.s, self.y0 + y * self.s

    def _center(self, x, y):
        x1, y1 = self._corner(x, y)
        half = (self.s - self.gap) / 2
        return x1 + half, y1 + half

    # ---------- drawing ----------

    def _draw_terrain(self):
        m, s, e = self.map, self.s, self.s - self.gap
        for y, row in enumerate(m.grid):
            for x, c in enumerate(row):
                color = TERRAIN_COLORS[c.terrain.name]
                x1, y1 = self._corner(x, y)
                self.create_rectangle(x1, y1, x1 + e, y1 + e, outline="",
                                      fill=fade(color, 0.35) if x == 0 else color)
        if self.labels:
            right, bottom = self.x0 + s * m.width - self.gap, self.y0 + s * m.height - self.gap
            self.create_text(self.x0, self.y0 - 12, text="START", anchor="w", fill=MUTED,
                             font=SMALL_BOLD)
            self.create_text(right, self.y0 - 12, text="GOAL", anchor="e", fill=ACCENT,
                             font=SMALL_BOLD)
            self.create_text((self.x0 + right) / 2, self.y0 - 12, text=self.caption, fill=MUTED,
                             font=SMALL_BOLD)
            self.create_rectangle(right - e - 2, self.y0 - 2, right + 2, bottom + 2,
                                  outline=ACCENT, width=2)

    def _draw_dynamic(self):
        self.delete("dyn")
        if self.s is None:
            return
        history, i = self.history or [], self.frame
        gone = {pos for r in history[1:i + 1] for pos in r.taken}
        for pos, item in self.items.items():
            if pos not in gone:
                self._marker(pos, item.kind, item.repeating)
        for pos in self.traders:
            self._marker(pos, "trader", True)
        if not history:
            return

        record, e = history[i], self.s - self.gap
        if self.vision:  # what the explorer could see when it made this turn's decision
            seen_from = history[i - 1].pos if i else record.pos
            for x, y in self.vision.visible(seen_from, self.map):
                x1, y1 = self._corner(x, y)
                box = (x1 + 1, y1 + 1, x1 + e - 1, y1 + e - 1)
                self.create_rectangle(*box, outline=INK, tags="dyn")
                self.create_rectangle(*box, outline="white", dash=(4, 3), tags="dyn")
        if record.target:
            x1, y1 = self._corner(*record.target)
            self.create_rectangle(x1, y1, x1 + e, y1 + e, outline=TARGET, width=3, tags="dyn")

        points = [v for r in history[:i + 1] for v in self._center(*r.pos)]
        if len(points) > 2:
            width = max(2, self.s // 10)
            for color, w in (("white", width + 2), (INK, width)):
                self.create_line(*points, fill=color, width=w, capstyle="round",
                                 joinstyle="round", tags="dyn")
        cx, cy = self._center(*record.pos)
        r = max(4, self.s * 0.32)
        self.create_oval(cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2, fill="white",
                         outline="", tags="dyn")
        self.create_oval(cx - r, cy - r, cx + r, cy + r, fill=ACCENT, outline=INK,
                         width=max(1.5, self.s / 16), tags="dyn")

    def _marker(self, pos, kind, repeating):
        s = self.s
        cx, cy = self._center(*pos)
        rad = s * 0.36
        ring = max(1.5, s / 14) if repeating else 0
        shape = self.create_rectangle if kind == "trader" else self.create_oval
        shape(cx - rad, cy - rad, cx + rad, cy + rad, fill=ITEM_COLORS[kind],
              outline="white" if ring else "", width=ring or 1, tags="dyn")
        if s >= 12:
            self.create_text(cx, cy, text=kind[0].upper(), fill="white", tags="dyn",
                             font=("Segoe UI Semibold", max(7, min(16, int(s * 0.3)))))
