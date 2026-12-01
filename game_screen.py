"""The in-game screen: a big map, a HUD on top, and playback controls along the bottom."""
import tkinter as tk

from game import new_seed
from map_view import MapView
from widgets import (ACCENT, BG, BODY, DANGER, GOLD, GOOD, H1, H2, INK, MONO, MUTED,
                     PANEL, PLAYER_COLORS, SMALL, SMALL_BOLD, STAT_COLORS, TEXT, GameButton,
                     IconButton, StatBar, draw_badge, legend, slider)


class GameScreen(tk.Frame):
    def __init__(self, parent, on_menu, on_change_setup):
        super().__init__(parent, bg=BG)
        self.on_menu, self.on_change_setup = on_menu, on_change_setup
        self.setup = self.game = self.after_id = None
        self.frame, self.speed, self.overlay_closed = 0, 6, False

        self._build_hud()
        self._build_bottom()
        middle = tk.Frame(self, bg=BG)
        middle.pack(fill="both", expand=True)
        self.map_view = MapView(middle)
        self.map_view.pack(side="left", fill="both", expand=True, padx=12, pady=8)
        self._build_drawer(middle)
        self._build_overlay(middle)

        root = self.winfo_toplevel()
        for key, action in (("<Right>", self.step_once), ("<Left>", self.back),
                            ("<space>", self.toggle_play), ("<End>", self.skip_to_end),
                            ("<Home>", self.rewind), ("<l>", self.toggle_drawer)):
            root.bind(key, lambda e, a=action: self.winfo_ismapped() and a())

    # ---------- layout ----------

    def _build_hud(self):
        hud = tk.Frame(self, bg=PANEL, padx=16, pady=10)
        hud.pack(side="top", fill="x")
        # Right side first, so a narrow window squeezes the left side instead.
        GameButton(hud, "Menu", self.on_menu, kind="subtle", font=SMALL_BOLD,
                   padx=12).pack(side="right")
        turn = tk.Frame(hud, bg=PANEL)
        turn.pack(side="right", padx=(0, 16))
        tk.Label(turn, text="TURN", bg=PANEL, fg=MUTED, font=SMALL_BOLD).pack(side="left",
                                                                              anchor="s", pady=6)
        self.turn_label = tk.Label(turn, bg=PANEL, fg=TEXT, font=H1)
        self.turn_label.pack(side="left", padx=(6, 4))
        self.turn_total = tk.Label(turn, bg=PANEL, fg=MUTED, font=SMALL_BOLD, width=6, anchor="w")
        self.turn_total.pack(side="left", anchor="s", pady=6)

        self.badge = tk.Canvas(hud, width=44, height=44, bg=PANEL, highlightthickness=0)
        self.badge.pack(side="left")
        who = tk.Frame(hud, bg=PANEL)
        who.pack(side="left", padx=(10, 28))
        self.who_name = tk.Label(who, bg=PANEL, fg=TEXT, font=H2)
        self.who_name.pack(anchor="w")
        self.who_info = tk.Label(who, bg=PANEL, fg=MUTED, font=SMALL)
        self.who_info.pack(anchor="w")
        self.bars = {kind: StatBar(hud, kind, color, width=150) for kind, color in STAT_COLORS.items()}
        for bar in self.bars.values():
            bar.pack(side="left", padx=10)
        gold = tk.Frame(hud, bg=PANEL)
        gold.pack(side="left", padx=10)
        tk.Label(gold, text="GOLD", bg=PANEL, fg=MUTED, font=SMALL_BOLD).pack(anchor="w")
        self.gold_label = tk.Label(gold, bg=PANEL, fg=GOLD, font=H2)
        self.gold_label.pack(anchor="w")

    def _build_bottom(self):
        bar = tk.Frame(self, bg=PANEL, padx=16, pady=10)
        bar.pack(side="bottom", fill="x")
        controls = tk.Frame(bar, bg=PANEL)
        controls.pack(side="left")
        IconButton(controls, "start", self.rewind).pack(side="left", padx=(0, 4))
        IconButton(controls, "back", self.back).pack(side="left", padx=(0, 4))
        self.play_button = IconButton(controls, "play", self.toggle_play, text="Play",
                                      kind="primary", fit_text="Pause")
        self.play_button.pack(side="left", padx=(0, 4))
        IconButton(controls, "step", self.step_once, text="Step").pack(side="left", padx=(0, 4))
        IconButton(controls, "end", self.skip_to_end, text="Skip").pack(side="left")
        slider(controls, "Speed", 1, 30, self.speed, self._set_speed, bg=PANEL, length=110,
               unit="/s").pack(side="left", padx=(16, 0))

        GameButton(bar, "Log & Legend", self.toggle_drawer, font=SMALL_BOLD, padx=12,
                   pady=6).pack(side="right")
        story = tk.Frame(bar, bg=PANEL)
        story.pack(side="left", fill="x", expand=True, padx=(24, 16))
        self.decision_title = tk.Label(story, bg=PANEL, fg=TEXT, font=H2, anchor="w")
        self.decision_title.pack(fill="x")
        self.decision_text = tk.Label(story, bg=PANEL, fg=MUTED, font=BODY, anchor="w",
                                      justify="left")
        self.decision_text.pack(fill="x")
        story.bind("<Configure>", lambda e: self.decision_text.config(wraplength=e.width))

    def _build_drawer(self, parent):
        self.drawer = d = tk.Frame(parent, bg=PANEL, padx=14, pady=12)
        tk.Label(d, text="LEGEND", bg=PANEL, fg=MUTED, font=SMALL_BOLD).pack(anchor="w")
        legend(d, PANEL).pack(anchor="w", pady=(6, 14))
        tk.Label(d, text="TURN LOG  ·  click a turn to jump there", bg=PANEL, fg=MUTED,
                 font=SMALL_BOLD).pack(anchor="w")
        self.log = tk.Listbox(d, font=MONO, width=40, bg=BG, fg=TEXT, bd=0, highlightthickness=0,
                              selectbackground=ACCENT, selectforeground=INK, activestyle="none",
                              exportselection=False, takefocus=False)
        self.log.pack(fill="both", expand=True, pady=(6, 0))
        self.log.bind("<<ListboxSelect>>", self._log_clicked)

    def _build_overlay(self, parent):
        o = self.overlay = tk.Frame(parent, bg=PANEL, padx=40, pady=28, highlightthickness=3)
        self.over_title = tk.Label(o, bg=PANEL, font=H1)
        self.over_title.pack()
        self.over_text = tk.Label(o, bg=PANEL, fg=TEXT, font=BODY)
        self.over_text.pack(pady=(8, 2))
        self.over_stats = tk.Label(o, bg=PANEL, fg=MUTED, font=SMALL)
        self.over_stats.pack(pady=(0, 18))
        row = tk.Frame(o, bg=PANEL)
        row.pack()
        GameButton(row, "Watch replay", self.replay, kind="primary").pack(side="left")
        GameButton(row, "New map", self.new_map).pack(side="left", padx=8)
        GameButton(row, "Change setup", self.on_change_setup).pack(side="left")
        GameButton(o, "View map", self.close_overlay, kind="subtle",
                   font=SMALL_BOLD).pack(pady=(12, 0))

    # ---------- starting a game ----------

    def start(self, setup):
        self.pause()
        self.setup, self.game = setup, setup.build_game()
        draw_badge(self.badge, setup.player_type[0].upper(), PLAYER_COLORS[setup.player_type], 44)
        self.who_name.config(text=setup.player_type.title())
        vision = setup.vision.title() + (" + Binoculars" if setup.binoculars else "")
        self.who_info.config(text=f"{vision}  ·  {setup.brain.title()} brain")
        self.map_view.caption = (f"{setup.difficulty.upper()}  {setup.width}×{setup.height}  ·  "
                                 f"SEED {setup.seed}")
        self.map_view.load(self.game.map)  # before any turn is played
        self.log.delete(0, "end")
        self.log.insert("end", self._log_line(self.game.history[0]))
        self.overlay_closed = False
        self.show(0)

    def new_map(self):
        self.setup.seed = new_seed()
        self.start(self.setup)

    # ---------- playback ----------

    @property
    def last_frame(self):
        return len(self.game.history) - 1

    def forward(self):
        """Show the next turn, playing it first if it hasn't happened yet. False at the end."""
        if self.frame == self.last_frame:
            if self.game.done:
                return False
            self._play_turn()
        self.show(self.frame + 1)
        return True

    def _play_turn(self):
        self.log.insert("end", self._log_line(self.game.step()))

    def step_once(self):
        self.pause()
        self.forward()

    def back(self):
        self.pause()
        if self.frame > 0:
            self.show(self.frame - 1)

    def rewind(self):
        self.pause()
        self.show(0)

    def skip_to_end(self):
        self.pause()
        while not self.game.done:
            self._play_turn()
        self.show(self.last_frame)

    def replay(self):
        self.show(0)
        self.toggle_play()

    def toggle_play(self):
        if self.after_id:
            self.pause()
            return
        if self.game.done and self.frame == self.last_frame:
            self.show(0)  # finished: Play watches it again from the start
        self.play_button.set("pause", "Pause")
        self._tick()

    def _tick(self):
        self.after_id = None
        if self.forward():
            self.after_id = self.after(int(1000 / self.speed), self._tick)
        else:
            self.pause()

    def pause(self):
        if self.after_id:
            self.after_cancel(self.after_id)
            self.after_id = None
        self.play_button.set("play", "Play")

    def _set_speed(self, value):
        self.speed = value

    def toggle_drawer(self):
        if self.drawer.winfo_ismapped():
            self.drawer.pack_forget()
        else:
            self.drawer.pack(side="right", fill="y", before=self.map_view)

    def _log_clicked(self, _):
        picked = self.log.curselection()
        if picked:
            self.pause()
            self.show(picked[0])

    def close_overlay(self):
        self.overlay_closed = True
        self.overlay.place_forget()

    # ---------- drawing ----------

    def show(self, i):
        self.frame, r = i, self.game.history[i]
        self.map_view.show(self.game.history, i, self.game.player.vision)
        p = self.game.player
        for kind, bar in self.bars.items():
            bar.set(getattr(r, kind), getattr(p, "max_" + kind))
        self.gold_label.config(text=str(r.gold))
        self.turn_label.config(text=str(r.turn))
        self.turn_total.config(text=f"of {self.last_frame}" if self.game.done else "")

        if r.turn == 0:
            self.decision_title.config(text="Ready to set out from the west edge")
            self.decision_text.config(text="Play to watch, Step to go one turn at a time, or "
                                           "Skip to jump to the end.   Keys: ← → Space End L")
        else:
            did = "Moved to" if r.action == "moved" else "Rested at"
            self.decision_title.config(text=f"{did} {r.pos}  ·  {r.terrain}")
            text = r.reason[:1].upper() + r.reason[1:] + "."
            if r.notes:
                text += "   " + "; ".join(r.notes).capitalize() + "."
            self.decision_text.config(text=text)

        self.log.selection_clear(0, "end")
        self.log.selection_set(i)
        self.log.see(i)
        self._update_overlay(r)

    def _update_overlay(self, r):
        if not r.outcome:
            self.overlay_closed = False  # left the last turn, so show the result again next time
        if not r.outcome or self.overlay_closed:
            self.overlay.place_forget()
            return
        won = r.outcome == "reached the east edge"
        color = GOOD if won else DANGER
        self.overlay.config(highlightbackground=color, highlightcolor=color)
        self.over_title.config(text="EXPEDITION COMPLETE" if won else "EXPEDITION FAILED",
                               fg=color)
        self.over_text.config(text=f"The {self.setup.player_type} {r.outcome} after "
                                   f"{r.turn} turns.")
        self.over_stats.config(text=f"Strength {r.strength}   ·   Water {r.water}   ·   "
                                    f"Food {r.food}   ·   Gold {r.gold}")
        self.overlay.place(in_=self.map_view, relx=0.5, rely=0.5, anchor="center")
        self.overlay.lift()

    @staticmethod
    def _log_line(r):
        notes = "  " + "; ".join(r.notes) if r.notes else ""
        return f"{r.turn:>3}  {r.action:<6} {str(r.pos):<8} {r.terrain}{notes}"
