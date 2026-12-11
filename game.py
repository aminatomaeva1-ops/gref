import random

SINGLE = list("АÆБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧЫ")
DIGRAPHS = ["ГЪ", "ДЖ", "ДЗ", "КЪ", "ПЪ", "ТЪ", "ХЪ", "ЦЪ", "ЧЪ"]
ALPHABET = SINGLE + DIGRAPHS

ORTHO = [(0, 1), (1, 0)]
ORTHO_REV = ORTHO + [(0, -1), (-1, 0)]
ALL_DIRS = ORTHO_REV + [(1, 1), (-1, -1), (1, -1), (-1, 1)]

LEVELS = [
    {"size": 8, "time": 120, "dirs": ORTHO,
     "plain": ["дон", "бон", "арв", "хор", "мæй", "мад"], "n_plain": 2,
     "digraph": ["къах", "хъæд", "цъæх", "дзырд", "къам"], "n_digraph": 2},
    {"size": 9, "time": 150, "dirs": ORTHO_REV,
     "plain": ["цæст", "лæппу", "чызг", "зæхх", "фос", "сæр"], "n_plain": 2,
     "digraph": ["хъазт", "цъиу", "къуыри", "дзæбæх", "хъæу", "къам"],
     "n_digraph": 3},
    {"size": 10, "time": 180, "dirs": ALL_DIRS,
     "plain": ["бæлас", "уарын", "кæсын", "фысын", "хæрын", "цæрын", "тæрхон"],
     "n_plain": 2,
     "digraph": ["хъæбул", "къæсæр", "хъуыддаг", "дзуар", "дзæбæх", "дзырд"],
     "n_digraph": 4},
]


def tokenize(word):
    word = word.upper()
    tokens, i = [], 0
    while i < len(word):
        if word[i:i + 2] in DIGRAPHS:
            tokens.append(word[i:i + 2])
            i += 2
        else:
            tokens.append(word[i])
            i += 1
    return tokens


class Game:
    def __init__(self):
        self.reset()

    def reset(self):
        self.level = 0
        self.score = 0
        self.start_level()

    def next_level(self):
        if self.has_next:
            self.level += 1
            self.start_level()

    def start_level(self):
        cfg = LEVELS[self.level]
        self.size = cfg["size"]
        self.time_left = cfg["time"]
        chosen = (random.sample(cfg["plain"], cfg["n_plain"]) +
                  random.sample(cfg["digraph"], cfg["n_digraph"]))
        self.words = [w.upper() for w in chosen]
        self.tokens = {w: tokenize(w) for w in self.words}
        self.found = []
        self.selection = []
        self.found_cells = set()
        self._build_grid(cfg["dirs"])

    @property
    def level_number(self):
        return self.level + 1

    @property
    def has_next(self):
        return self.level + 1 < len(LEVELS)

    @property
    def level_done(self):
        return len(self.found) == len(self.words)

    @property
    def time_over(self):
        return self.time_left <= 0

    def remaining_hints(self):
        hints = []
        for w in self.words:
            if w not in self.found:
                t = self.tokens[w]
                hints.append(t[0].capitalize() + "•" * (len(t) - 1))
        return hints

    def _build_grid(self, dirs):
        while True:
            grid = [[None] * self.size for _ in range(self.size)]
            ok = True
            for word in sorted(self.words, key=lambda w: -len(self.tokens[w])):
                toks = self.tokens[word]
                cells = self._find_place(grid, toks, dirs)
                if cells is None:
                    ok = False
                    break
                for (r, c), tok in zip(cells, toks):
                    grid[r][c] = tok
            if ok:
                break
        for r in range(self.size):
            for c in range(self.size):
                if grid[r][c] is None:
                    grid[r][c] = random.choice(ALPHABET)
        self.grid = grid

    def _find_place(self, grid, toks, dirs):
        n = len(toks)
        for _ in range(200):
            dr, dc = random.choice(dirs)
            r, c = random.randrange(self.size), random.randrange(self.size)
            er, ec = r + dr * (n - 1), c + dc * (n - 1)
            if not (0 <= er < self.size and 0 <= ec < self.size):
                continue
            cells = [(r + dr * i, c + dc * i) for i in range(n)]
            if all(grid[x][y] in (None, t) for (x, y), t in zip(cells, toks)):
                return cells
        return None

    def current_word(self):
        return "".join(self.grid[r][c] for r, c in self.selection)

    def clear_selection(self):
        self.selection = []

    def select(self, cell):
        if self.selection and cell == self.selection[-1]:
            self.selection.pop()
            return "undo"
        if cell in self.selection:
            return "bad"
        if self.selection:
            lr, lc = self.selection[-1]
            dr, dc = cell[0] - lr, cell[1] - lc
            if max(abs(dr), abs(dc)) != 1:
                return "bad"
            if len(self.selection) >= 2:
                (r0, c0), (r1, c1) = self.selection[0], self.selection[1]
                if (dr, dc) != (r1 - r0, c1 - c0):
                    return "bad"
        self.selection.append(cell)

        word = self.current_word()
        if word in self.words and word not in self.found:
            self.found.append(word)
            self.found_cells.update(self.selection)
            self.score += 1
            self.selection = []
            return "word"
        return "ok"

    def tick(self):
        if self.time_left > 0:
            self.time_left -= 1
        return self.time_left

