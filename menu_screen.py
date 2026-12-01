"""Title screen and the four set-up steps: character, vision, brain, world."""
import tkinter as tk

from brain import BRAINS
from game import GameSetup, new_seed
from game_map import DIFFICULTIES
from map_view import MapView
from player import PLAYER_TYPES
from vision import VISIONS, Binoculars
from widgets import (ACCENT, BG, BORDER, GOLD, GOOD, H1, H2, BODY, MUTED, PANEL, PANEL_HI,
                     PLAYER_COLORS, SMALL, SMALL_BOLD, STAT_COLORS, SUBTITLE, TERRAIN_COLORS,
                     TEXT, TITLE, Card, GameButton, StatBar, badge, slider)

CHARACTERS = {
    "hiker": "Balanced and steady, with equal strength, water and food.",
    "runner": "Strongest legs on the trail, but carries less water and food.",
    "camper": "Packs the most supplies, but tires out sooner.",
}
VISION_INFO = {
    "focused": "Sees the three squares straight ahead.",
    "cautious": "Sees one ahead, plus the squares just above and below.",
    "keen-eyed": "Sees two full columns ahead.",
    "far-sight": "Sees three columns ahead and every square around it.",
}
BRAIN_ICONS = {"survival": ("+", GOOD), "sprint": ("»", ACCENT), "merchant": ("$", GOLD)}
DIFFICULTY_INFO = {
    "easy": "Mostly plains and forest. Plenty of supplies.",
    "medium": "An even mix. Harsh regions are common.",
    "hard": "Mountains, deserts and swamps. Supplies are scarce.",
}
STEPS = [("Character", "Choose your explorer"), ("Vision", "How far can they see?"),
         ("Brain", "How do they think?"), ("World", "Pick the wilderness")]


class MenuScreen(tk.Frame):
    def __init__(self, parent, on_start):
        super().__init__(parent, bg=BG)
        self.on_start, self.setup, self.step = on_start, GameSetup(), 0
        self.show_title()

    def _clear(self):
        for child in self.winfo_children():
            child.destroy()

    # ---------- title ----------

    def show_title(self):
        self._clear()
        box = tk.Frame(self, bg=BG)
        box.place(relx=0.5, rely=0.46, anchor="center")
        strip = tk.Canvas(box, width=9 * 34, height=34, bg=BG, highlightthickness=0)
        for i, name in enumerate(["plains", "forest", "forest", "mountain", "desert", "desert",
                                  "swamp", "plains", "plains"]):
            strip.create_rectangle(i * 34, 0, i * 34 + 31, 31, fill=TERRAIN_COLORS[name],
                                   outline="")
        strip.create_oval(6, 6, 25, 25, fill=ACCENT, outline="white", width=2)
        strip.create_rectangle(8 * 34 - 2, -1, 9 * 34 - 1, 33, outline=ACCENT, width=2)
        strip.pack(pady=(0, 24))
        tk.Label(box, text="WILDERNESS", bg=BG, fg=TEXT, font=TITLE).pack()
        tk.Label(box, text="SURVIVAL  SYSTEM", bg=BG, fg=ACCENT, font=SUBTITLE).pack()
        tk.Label(box, text="Pick an explorer, give it a brain, and watch it try to cross "
                           "the wilderness from west to east.",
                 bg=BG, fg=MUTED, font=BODY).pack(pady=(14, 30))
        GameButton(box, "New Expedition", lambda: self.show_step(0), kind="primary",
                   padx=36, pady=12).pack()
        GameButton(box, "Quit", self.winfo_toplevel().destroy, kind="ghost").pack(pady=(10, 0))

    # ---------- the set-up steps ----------

    def show_step(self, n):
        self.step = n
        self._clear()
        header = tk.Frame(self, bg=BG, padx=40, pady=22)
        header.pack(side="top", fill="x")
        self._progress(header)
        tk.Label(header, text=STEPS[n][1], bg=BG, fg=TEXT, font=H1).pack(anchor="w", pady=(18, 0))

        footer = tk.Frame(self, bg=BG, padx=40, pady=22)
        footer.pack(side="bottom", fill="x")
        GameButton(footer, "←  Back", self._back, kind="ghost").pack(side="left")
        last = n == len(STEPS) - 1
        GameButton(footer, "Start Expedition  →" if last else "Next  →", self._next,
                   kind="primary").pack(side="right")
        self.summary = tk.Label(footer, bg=BG, fg=MUTED, font=SMALL)
        self.summary.pack(side="right", padx=20)
        self._update_summary()

        body = tk.Frame(self, bg=BG, padx=32)
        body.pack(fill="both", expand=True)
        (self._character, self._vision, self._brain, self._world)[n](body)

    def _progress(self, parent):
        row = tk.Frame(parent, bg=BG)
        row.pack(anchor="w")
        for i, (name, _) in enumerate(STEPS):
            done, now = i < self.step, i == self.step
            color = ACCENT if now else GOOD if done else BORDER
            dot = tk.Canvas(row, width=26, height=26, bg=BG, highlightthickness=0)
            dot.create_oval(1, 1, 25, 25, fill=color, outline="")
            dot.create_text(13, 13, text="✓" if done else str(i + 1), font=SMALL_BOLD,
                            fill=BG if (now or done) else MUTED)
            dot.pack(side="left")
            tk.Label(row, text=name.upper(), bg=BG, fg=TEXT if now else MUTED,
                     font=SMALL_BOLD).pack(side="left", padx=(6, 0))
            if i < len(STEPS) - 1:
                line = tk.Canvas(row, width=50, height=26, bg=BG, highlightthickness=0)
                line.create_line(8, 13, 42, 13, fill=GOOD if done else BORDER, width=2)
                line.pack(side="left")

    def _update_summary(self):
        s = self.setup
        vision = s.vision.title() + (" + Binoculars" if s.binoculars else "")
        self.summary.config(text=f"{s.player_type.title()}  ·  {vision}  ·  {s.brain.title()} "
                                 f"brain  ·  {s.difficulty.title()} {s.width}×{s.height}")

    def _pick(self, field, value):
        setattr(self.setup, field, value)
        self.show_step(self.step)

    def _next(self):
        if self.step == len(STEPS) - 1:
            self._read_seed()
            self.on_start(self.setup)
        else:
            self.show_step(self.step + 1)

    def _back(self):
        if self.step == 0:
            self.show_title()
        else:
            self.show_step(self.step - 1)

    @staticmethod
    def _card_row(body, count):
        row = tk.Frame(body, bg=BG)
        row.pack(fill="x", pady=(10, 0))
        for col in range(count):
            row.columnconfigure(col, weight=1, uniform="cards")
        return row

    def _character(self, body):
        row = self._card_row(body, len(PLAYER_TYPES))
        for col, (name, stats) in enumerate(PLAYER_TYPES.items()):
            def bars(parent, bg, stats=stats):
                for kind, value in zip(STAT_COLORS, stats):
                    bar = StatBar(parent, kind, STAT_COLORS[kind], width=220, bg=bg)
                    bar.set(value, 50, label=str(value), warn=False)
                    bar.pack(anchor="w", pady=(8, 0))

            Card(row, name.title(), CHARACTERS[name],
                 lambda n=name: self._pick("player_type", n),
                 selected=self.setup.player_type == name, extra=bars,
                 art=lambda p, bg, n=name: badge(p, n[0].upper(), PLAYER_COLORS[n], bg, 56),
                 ).grid(row=0, column=col, sticky="nsew", padx=8)

    def _vision(self, body):
        row = self._card_row(body, len(VISIONS))
        for col, name in enumerate(VISIONS):
            Card(row, name.title(), VISION_INFO[name], lambda n=name: self._pick("vision", n),
                 selected=self.setup.vision == name, wrap=190,
                 art=self._sight_diagram(name)).grid(row=0, column=col, sticky="nsew", padx=8)
        on = self.setup.binoculars
        extra = tk.Frame(body, bg=BG)
        extra.pack(fill="x", pady=(16, 0), padx=8)
        Card(extra, f"Binoculars  ·  {'ON' if on else 'OFF'}",
             "Click to toggle. Lets any vision see one more column to the east.",
             lambda: self._pick("binoculars", not on), selected=on, wrap=600).pack(fill="x")

    def _sight_diagram(self, name):
        vision = VISIONS[name]()
        if self.setup.binoculars:
            vision = Binoculars(vision)
        seen = set(vision.offsets)

        def draw(parent, bg):
            cols, rows, s = range(-1, 5), range(-1, 2), 20
            c = tk.Canvas(parent, width=len(cols) * s, height=len(rows) * s, bg=bg,
                          highlightthickness=0)
            for j, dy in enumerate(rows):
                for i, dx in enumerate(cols):
                    fill = (ACCENT if (dx, dy) == (0, 0)
                            else TERRAIN_COLORS["plains"] if (dx, dy) in seen else BORDER)
                    c.create_rectangle(i * s, j * s, i * s + s - 3, j * s + s - 3, fill=fill,
                                       outline="")
            return c
        return draw

    def _brain(self, body):
        row = self._card_row(body, len(BRAINS))
        for col, (name, cls) in enumerate(BRAINS.items()):
            def facts(parent, bg, cls=cls, name=name):
                lines = [f"Looks for food or water below {cls.low:.0%}",
                         f"Trades {cls.bid} gold when supplies drop below {cls.trade_below:.0%}"]
                if name == "merchant":
                    lines.insert(0, "Chases any gold it can see")
                for line in lines:
                    tk.Label(parent, text="•  " + line, bg=bg, fg=TEXT, font=SMALL,
                             wraplength=240, justify="left").pack(anchor="w", pady=(6, 0))

            symbol, color = BRAIN_ICONS[name]
            Card(row, name.title(), " ".join(cls.__doc__.split()),
                 lambda n=name: self._pick("brain", n), selected=self.setup.brain == name,
                 art=lambda p, bg, sym=symbol, c=color: badge(p, sym, c, bg, 56), extra=facts,
                 ).grid(row=0, column=col, sticky="nsew", padx=8)

    def _world(self, body):
        left = tk.Frame(body, bg=BG, padx=8)
        left.pack(side="left", fill="y", pady=(10, 0))
        for name in DIFFICULTIES:
            Card(left, name.title(), DIFFICULTY_INFO[name], lambda n=name: self._pick("difficulty", n),
                 selected=self.setup.difficulty == name, wrap=300).pack(fill="x", pady=(0, 8))
        slider(left, "Width", 8, 40, self.setup.width,
               lambda v: self._set_size("width", v)).pack(fill="x", pady=(12, 4))
        slider(left, "Height", 5, 20, self.setup.height,
               lambda v: self._set_size("height", v)).pack(fill="x", pady=4)

        seed_row = tk.Frame(left, bg=BG)
        seed_row.pack(fill="x", pady=(12, 0))
        tk.Label(seed_row, text="SEED", bg=BG, fg=MUTED, font=SMALL_BOLD).pack(side="left")
        GameButton(seed_row, "Reroll", self._reroll, font=SMALL_BOLD, padx=12,
                   pady=5).pack(side="right")
        self.seed_box = tk.Entry(seed_row, width=9, font=H2, bg=PANEL_HI, fg=TEXT,
                                 insertbackground=TEXT, relief="flat", highlightthickness=1,
                                 highlightbackground=BORDER, highlightcolor=ACCENT)
        self.seed_box.insert(0, str(self.setup.seed))
        self.seed_box.pack(side="right", padx=8, ipady=3)
        self.seed_box.bind("<Return>", lambda e: self._read_seed())
        self.seed_box.bind("<FocusOut>", lambda e: self._read_seed())

        right = tk.Frame(body, bg=PANEL, padx=12, pady=10)
        right.pack(side="left", fill="both", expand=True, padx=(24, 8), pady=(10, 0))
        tk.Label(right, text="MAP PREVIEW", bg=PANEL, fg=MUTED, font=SMALL_BOLD).pack(anchor="w")
        self.preview = MapView(right)
        self.preview.config(bg=PANEL)
        self.preview.pack(fill="both", expand=True)
        self.preview.load(self.setup.build_map())

    def _set_size(self, field, value):
        if getattr(self.setup, field) != value:
            setattr(self.setup, field, value)
            self.preview.load(self.setup.build_map())
            self._update_summary()

    def _read_seed(self):
        if self.step != len(STEPS) - 1 or not self.seed_box.winfo_exists():
            return
        text = self.seed_box.get().strip()
        if text.isdigit() and int(text) != self.setup.seed:
            self.setup.seed = int(text)
            self.preview.load(self.setup.build_map())
        self.seed_box.delete(0, "end")
        self.seed_box.insert(0, str(self.setup.seed))

    def _reroll(self):
        self.setup.seed = new_seed()
        self.seed_box.delete(0, "end")
        self.seed_box.insert(0, str(self.setup.seed))
        self.preview.load(self.setup.build_map())
