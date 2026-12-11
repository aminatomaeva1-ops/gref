import tkinter as tk
from tkinter import messagebox
from game import Game

def rgb(r, g, b):
    return f"#{r:02x}{g:02x}{b:02x}"

BG = rgb(34, 48, 60)
PANEL = rgb(45, 63, 80)
CELL = rgb(232, 238, 244)
SELECTED = rgb(244, 162, 89)
FOUND = rgb(107, 191, 122)
TEXT = rgb(255, 255, 255)
GOLD = rgb(246, 211, 101)
DARK = rgb(34, 34, 34)
FONT = "Arial"
TITLE = "Ссар дзырд ирон æвзагыл"
RULES = (
    "1. Таблицæйы æмбæхст сты ирон дзырдтæ.\n"
    "2. Дзырд ссарынæн ныххæц дамгъæтыл сæ рæнхъæй: рахиз, галиу, "
    "уæлæмæ, дæлæмæ æмæ диагоналæй.\n"
    "3. Алы ссард дзырд — 1 балл.\n"
    "4. Ныхас кæнын нæ хъæуы: нысан кæн дамгъæтæ æмæ дзырд "
    "æппæлдзæн.\n"
    "5. Рæстæг куы фæуа, уæд хъазт фæци.\n"
    "6. Æппæт дзырдтæ куы ссарай, уæд ацæудзынæ дарддæр къæпхæнмæ."
)

class Menu:
    def __init__(self, root):
        self.root = root
        self.root.title(TITLE)
        self.root.geometry("940x640")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        self.game = Game()
        self.frame = None
        self.timer_id = None
        self.active = False
        self.show_main()

    def _new_screen(self):
        self._stop_timer()
        if self.frame is not None:
            self.frame.destroy()
        self.frame = tk.Frame(self.root, bg=BG)
        self.frame.pack(fill="both", expand=True)

    def _stop_timer(self):
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

    def _button(self, parent, text, command, width=22, bg=GOLD, fg=DARK):
        return tk.Button(parent, text=text, command=command, width=width,
                         font=(FONT, 14, "bold"), bg=bg, fg=fg,
                         activebackground=rgb(255, 255, 255), relief="flat",
                         pady=6, cursor="hand2")

    def show_main(self):
        self._new_screen()
        tk.Label(self.frame, text=TITLE, font=(FONT, 30, "bold"),
                 bg=BG, fg=GOLD, wraplength=800).pack(pady=(90, 10))
        tk.Label(self.frame, text="Ссар æмбæхст дзырдтæ дамгъæты æхсæн",
                 font=(FONT, 14), bg=BG, fg=TEXT).pack(pady=(0, 50))
        self._button(self.frame, "Райдайын", self.start_game).pack(pady=8)
        self._button(self.frame, "Хъазты закъæттæ", self.show_rules).pack(pady=8)
        self._button(self.frame, "Рацæуын", self.root.destroy).pack(pady=8)

    def show_rules(self):
        messagebox.showinfo("Хъазты закъæттæ", RULES)

    def start_game(self):
        self.game.reset()
        self.show_game()

    def show_game(self):
        self._new_screen()
        g = self.game
        self.active = True
        board = tk.Frame(self.frame, bg=BG)
        board.pack(side="left", padx=20, pady=20)
        self.cells = {}
        for r in range(g.size):
            for c in range(g.size):
                lbl = tk.Label(board, text=g.grid[r][c].capitalize(), width=3,
                               font=(FONT, 15, "bold"), bg=CELL, fg=DARK,
                               relief="ridge", bd=2, cursor="hand2")
                lbl.grid(row=r, column=c, padx=1, pady=1)
                lbl.bind("<Button-1>", lambda e, rc=(r, c): self.on_click(rc))
                self.cells[(r, c)] = lbl
        side = tk.Frame(self.frame, bg=PANEL, padx=15, pady=15)
        side.pack(side="right", fill="both", expand=True, padx=(0, 20), pady=20)
        self.level_lbl = tk.Label(side, font=(FONT, 16, "bold"), bg=PANEL, fg=GOLD)
        self.time_lbl = tk.Label(side, font=(FONT, 16), bg=PANEL, fg=TEXT)
        self.score_lbl = tk.Label(side, font=(FONT, 16), bg=PANEL, fg=TEXT)
        self.word_lbl = tk.Label(side, font=(FONT, 14, "bold"), bg=PANEL,
                                 fg=SELECTED, height=1)
        self.left_lbl = tk.Label(side, font=(FONT, 12), bg=PANEL, fg=TEXT,
                                 justify="left", wraplength=240)
        self.found_lbl = tk.Label(side, font=(FONT, 12), bg=PANEL, fg=FOUND,
                                  justify="left", wraplength=240)
        for w in (self.level_lbl, self.time_lbl, self.score_lbl):
            w.pack(anchor="w", pady=2)
        self.word_lbl.pack(anchor="w", pady=(10, 4))
        self.left_lbl.pack(anchor="w", pady=4)
        self.found_lbl.pack(anchor="w", pady=4)
        self.result_lbl = tk.Label(side, font=(FONT, 14, "bold"), bg=PANEL,
                                   fg=GOLD, wraplength=240, justify="left")
        self.result_lbl.pack(anchor="w", pady=(10, 4))
        self.action_frame = tk.Frame(side, bg=PANEL)
        self.action_frame.pack(anchor="w")
        tk.Button(side, text="Сæйраг меню", command=self.show_main,
                  font=(FONT, 11), width=18).pack(side="bottom", pady=(6, 0))
        tk.Button(side, text="Æппарын", command=self.clear,
                  font=(FONT, 11), width=18).pack(side="bottom")
        self._refresh()
        self._schedule_tick()

    def _refresh(self):
        g = self.game
        for (r, c), lbl in self.cells.items():
            if (r, c) in g.selection:
                lbl.config(bg=SELECTED)
            elif (r, c) in g.found_cells:
                lbl.config(bg=FOUND)
            else:
                lbl.config(bg=CELL)
        m, s = divmod(max(g.time_left, 0), 60)
        self.level_lbl.config(text=f"Къæпхæн: {g.level_number}")
        self.time_lbl.config(text=f"Рæстæг: {m:02d}:{s:02d}")
        self.score_lbl.config(text=f"Баллтæ: {g.score}")
        self.word_lbl.config(text=g.current_word())
        self.left_lbl.config(
            text="Ссарæн дзырдтæ:\n" + " ".join(g.remaining_hints()))
        self.found_lbl.config(
            text="Ссард дзырдтæ:\n" + ("\n".join(g.found) if g.found else "—"))

    def on_click(self, cell):
        if not self.active:
            return
        result = self.game.select(cell)
        self._refresh()
        if result == "word" and self.game.level_done:
            self._end(win=True)

    def clear(self):
        if self.active:
            self.game.clear_selection()
            self._refresh()

    def _schedule_tick(self):
        self.timer_id = self.root.after(1000, self._tick)

    def _tick(self):
        if not self.active:
            return
        self.game.tick()
        self._refresh()
        if self.game.time_over:
            self._end(win=False)
        else:
            self._schedule_tick()

    def _end(self, win):
        self.active = False
        self._stop_timer()
        g = self.game
        for w in self.action_frame.winfo_children():
            w.destroy()
        if win and g.has_next:
            text = "Æгас цу! Ацы къæпхæн фæци."
            self._button(self.action_frame, "Дарддæр", self._go_next,
                         width=18).pack(pady=3)
        elif win:
            text = "Уæлахиз! Æппæт къæпхæнтæ рацыдтæ!"
            self._button(self.action_frame, "Ногæй райдайын",
                         self.start_game, width=18).pack(pady=3)
        else:
            text = "Хъыг у! Рæстæг фæци."
            self._button(self.action_frame, "Ногæй райдайын",
                         self.start_game, width=18).pack(pady=3)
        self.result_lbl.config(text=f"{text}\nБаллтæ: {g.score}")

    def _go_next(self):
        self.game.next_level()
        self.show_game()
