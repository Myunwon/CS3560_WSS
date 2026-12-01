"""The GUI's look: colors, fonts, and a few game-style widgets shared by every screen."""
import tkinter as tk
from tkinter import font as tkfont

BG = "#161A15"
PANEL = "#20261E"
PANEL_HI = "#2B3328"
BORDER = "#3B4537"
TEXT = "#F2EFE6"
MUTED = "#A3A893"
ACCENT = "#F2B544"
ACCENT_HI = "#FFC960"
GOOD = "#8BC34A"
DANGER = "#E8625A"
GOLD = "#E8C25A"
INK = "#141413"
TARGET = "#FF5A5A"

# Same terrain and item colors as the HTML map generator.
TERRAIN_COLORS = {"plains": "#97C459", "forest": "#3B6D11", "mountain": "#888780",
                  "desert": "#FAC775", "swamp": "#7F77DD"}
ITEM_COLORS = {"food": "#D85A30", "water": "#185FA5", "gold": "#854F0B", "trader": "#993556"}
STAT_COLORS = {"strength": "#8BC34A", "water": "#4A90D9", "food": "#E07A4F"}
PLAYER_COLORS = {"hiker": "#8BC34A", "runner": "#F2B544", "camper": "#4A90D9"}

TITLE = ("Segoe UI Black", 40)
SUBTITLE = ("Segoe UI Black", 18)
H1 = ("Segoe UI Semibold", 20)
H2 = ("Segoe UI Semibold", 13)
BODY = ("Segoe UI", 11)
SMALL = ("Segoe UI", 9)
SMALL_BOLD = ("Segoe UI Semibold", 9)
MONO = ("Consolas", 9)


def fade(color, amount, toward=BG):
    """Mix a hex color toward another (Tk canvases have no opacity)."""
    a = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(toward[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * amount):02x}" for x, y in zip(a, b))


class GameButton(tk.Label):
    """A flat button that lights up on hover.

    kind: "primary" (amber), "normal", "ghost" (on the background) or "subtle" (on a panel).
    """
    STYLES = {"primary": (ACCENT, INK, ACCENT_HI),
              "normal": (PANEL_HI, TEXT, BORDER),
              "ghost": (BG, MUTED, PANEL_HI),
              "subtle": (PANEL, MUTED, PANEL_HI)}

    def __init__(self, parent, text, command, kind="normal", font=H2, padx=18, pady=8, **kw):
        self.colors = self.STYLES[kind]
        super().__init__(parent, text=text, bg=self.colors[0], fg=self.colors[1], font=font,
                         padx=padx, pady=pady, cursor="hand2", **kw)
        self.command = command
        self.bind("<Enter>", lambda e: self.config(bg=self.colors[2]))
        self.bind("<Leave>", lambda e: self.config(bg=self.colors[0]))
        self.bind("<Button-1>", lambda e: self.command())

    def set_style(self, kind):
        self.colors = self.STYLES[kind]
        self.config(bg=self.colors[0], fg=self.colors[1])


# Playback icons as (shape, x offset) pairs, drawn with polygons because Windows fonts
# turn characters like ⏮ ▶ ⏸ into boxed emoji.
ICONS = {
    "start": [("bar", -1.2), ("left", 0.5)],
    "back": [("left", 0)],
    "play": [("right", 0.2)],
    "pause": [("bar", -0.6), ("bar", 0.6)],
    "step": [("right", -0.5), ("bar", 1.2)],
    "end": [("right", -1.3), ("right", 0.5), ("bar", 1.85)],
}


class IconButton(tk.Canvas):
    """A GameButton look-alike with a drawn playback icon and optional text."""

    def __init__(self, parent, icon, command, text="", kind="normal", height=38, font=H2,
                 fit_text=None):
        self.colors, self.command, self.font = GameButton.STYLES[kind], command, font
        self.u = height * 0.16
        self.cx = height * 0.55 if text else height / 2 + 4
        longest = max(text, fit_text or "", key=len)
        width = (self.cx + 2.8 * self.u + tkfont.Font(font=font).measure(longest) + height * 0.45
                 if text else height + 8)
        super().__init__(parent, width=int(width), height=height, bg=self.colors[0],
                         highlightthickness=0, cursor="hand2")
        self.bind("<Enter>", lambda e: self.config(bg=self.colors[2]))
        self.bind("<Leave>", lambda e: self.config(bg=self.colors[0]))
        self.bind("<Button-1>", lambda e: self.command())
        self.set(icon, text)

    def set(self, icon, text=""):
        self.delete("all")
        u, cx, cy, fg = self.u, self.cx, int(self["height"]) / 2, self.colors[1]
        for shape, dx in ICONS[icon]:
            x = cx + dx * u
            if shape == "bar":
                self.create_rectangle(x - u * 0.35, cy - u * 1.15, x + u * 0.35, cy + u * 1.15,
                                      fill=fg, outline="")
            else:
                d = 1 if shape == "right" else -1
                self.create_polygon(x - d * u, cy - u * 1.2, x - d * u, cy + u * 1.2, x + d * u,
                                    cy, fill=fg, outline="")
        if text:
            self.create_text(cx + 2.8 * u, cy, text=text, anchor="w", fill=fg, font=self.font)


class Card(tk.Frame):
    """A clickable choice tile, outlined in amber when it is the current pick.

    art and extra are optional functions (parent, bg) that add widgets above and below the text.
    """

    def __init__(self, parent, title, body, on_click, selected=False, art=None, extra=None,
                 wrap=230):
        bg, border = (PANEL_HI, ACCENT) if selected else (PANEL, BORDER)
        super().__init__(parent, bg=bg, highlightthickness=2, highlightbackground=border,
                         highlightcolor=border, cursor="hand2")
        inner = tk.Frame(self, bg=bg, padx=16, pady=14)
        inner.pack(fill="both", expand=True)
        if art:
            art(inner, bg).pack(anchor="w", pady=(0, 10))
        head = tk.Frame(inner, bg=bg)
        head.pack(fill="x")
        tk.Label(head, text=title, bg=bg, fg=TEXT, font=H2).pack(side="left")
        if selected:
            tk.Label(head, text="SELECTED", bg=bg, fg=ACCENT, font=SMALL_BOLD).pack(side="right")
        tk.Label(inner, text=body, bg=bg, fg=MUTED, font=BODY, wraplength=wrap,
                 justify="left").pack(anchor="w", pady=(4, 0))
        if extra:
            extra(inner, bg)
        self._bind_click(self, on_click)

    def _bind_click(self, widget, on_click):
        widget.bind("<Button-1>", lambda e: on_click())
        for child in widget.winfo_children():
            self._bind_click(child, on_click)


class StatBar(tk.Canvas):
    """A HUD meter: name and value above a colored bar that turns red when low."""

    def __init__(self, parent, name, color, width=170, bg=PANEL):
        super().__init__(parent, width=width, height=32, bg=bg, highlightthickness=0)
        self.name, self.color, self.bar_w = name, color, width

    def set(self, value, maximum, label=None, warn=True):
        self.delete("all")
        frac = value / maximum if maximum else 0
        low = warn and frac < 0.25
        color = DANGER if low else self.color
        self.create_text(0, 8, text=self.name.upper(), anchor="w", fill=MUTED, font=SMALL_BOLD)
        self.create_text(self.bar_w, 8, text=label or f"{value}/{maximum}", anchor="e",
                         fill=DANGER if low else TEXT, font=SMALL_BOLD)
        self.create_rectangle(0, 20, self.bar_w, 29, fill=BORDER, outline="")
        if frac > 0:
            self.create_rectangle(0, 20, max(3, self.bar_w * frac), 29, fill=color, outline="")


def draw_badge(canvas, text, color, size):
    canvas.delete("all")
    canvas.create_oval(2, 2, size - 2, size - 2, fill=color, outline="")
    canvas.create_text(size / 2, size / 2, text=text, fill=INK,
                       font=("Segoe UI Black", int(size * 0.34)))


def badge(parent, text, color, bg, size=48):
    """A round colored icon with a letter or symbol in it."""
    canvas = tk.Canvas(parent, width=size, height=size, bg=bg, highlightthickness=0)
    draw_badge(canvas, text, color, size)
    return canvas


def slider(parent, label, lo, hi, value, on_change, bg=BG, length=200, unit=""):
    """A labeled horizontal slider that calls on_change(int) as it moves."""
    row = tk.Frame(parent, bg=bg)
    tk.Label(row, text=label.upper(), bg=bg, fg=MUTED, font=SMALL_BOLD).pack(side="left")
    shown = tk.Label(row, text=f"{value}{unit}", bg=bg, fg=TEXT, font=H2, width=4, anchor="e")
    var = tk.IntVar(value=value)

    def moved(v):
        shown.config(text=f"{v}{unit}")
        on_change(int(v))

    scale = tk.Scale(row, from_=lo, to=hi, orient="horizontal", variable=var, showvalue=False,
                     length=length, width=10, sliderlength=18, bd=0, highlightthickness=0,
                     sliderrelief="flat", bg=ACCENT, activebackground=ACCENT_HI,
                     troughcolor=PANEL_HI, command=moved)
    scale.var = var  # keep the variable alive
    shown.pack(side="right")
    scale.pack(side="right", padx=(10, 0))
    return row


def legend(parent, bg):
    """Two-column key for everything drawn on the map."""
    def box(color):
        return lambda c: c.create_rectangle(1, 1, 13, 13, fill=color, outline="")

    def dot(color, square=False):
        shape = "create_rectangle" if square else "create_oval"
        return lambda c: getattr(c, shape)(1, 1, 13, 13, fill=color, outline="")

    def repeating(c):
        c.create_oval(0, 0, 14, 14, fill="#888780", outline="")
        c.create_oval(2, 2, 12, 12, fill="#888780", outline="white", width=2)

    def player(c):
        c.create_oval(0, 0, 14, 14, fill="white", outline="")
        c.create_oval(2, 2, 12, 12, fill=ACCENT, outline=INK, width=1.5)

    def vision(c):
        c.create_rectangle(1, 1, 13, 13, outline=INK)
        c.create_rectangle(1, 1, 13, 13, outline="white", dash=(3, 3))

    entries = [(box(c), n.title()) for n, c in TERRAIN_COLORS.items()]
    entries += [(dot(ITEM_COLORS["food"]), "Food (F)"), (dot(ITEM_COLORS["water"]), "Water (W)"),
                (dot(ITEM_COLORS["gold"]), "Gold (G)"), (dot(ITEM_COLORS["trader"], True), "Trader (T)"),
                (repeating, "Repeating bonus"), (player, "Explorer"),
                (vision, "What it saw"),
                (lambda c: c.create_rectangle(2, 2, 12, 12, outline=TARGET, width=3), "Its target")]
    frame = tk.Frame(parent, bg=bg)
    for i, (draw, text) in enumerate(entries):
        cell = tk.Frame(frame, bg=bg)
        cell.grid(row=i // 2, column=i % 2, sticky="w", padx=(0, 14), pady=2)
        swatch = tk.Canvas(cell, width=14, height=14, bg=bg, highlightthickness=0)
        draw(swatch)
        swatch.pack(side="left")
        tk.Label(cell, text=text, bg=bg, fg=TEXT, font=SMALL).pack(side="left", padx=(6, 0))
    return frame
