"""Jalur belajar: data curriculum -> ubin."""
from textual.containers import Container, Grid, Horizontal, Vertical, VerticalScroll
from textual.widgets import Button, Label, Rule, Static

from pylearn_tui.core.models import Unit
from pylearn_tui.core.progress import statuses
from pylearn_tui.ui.widgets import GRAY, WHITE, Banner, Tile, hlink, vlink

LOCKED = "Terkunci! Selesaikan level sebelumnya."
# urutan lesson di tiap baris (ular), lalu ubin ujian selebar jalur
ROWS = ((0, 1, 2), (5, 4, 3), (6, 7, 8))


def _tile(units: list[Unit], n: int, i: int, state: str) -> Tile:
    unit, lesson = units[n], units[n].lessons[i]
    number = f"Pelajaran {i + 1} dari {len(unit.lessons)}"
    wide = lesson.is_exam
    if state == "locked":
        if i == 0 and n > 0:
            tile = Tile("skip", "", WHITE, "primary", card=(f"Lompat ke {unit.title}?", f"Lewat ujian {units[n - 1].title}", "LOMPAT KE SINI", "blue"))
            tile.lesson_id, tile.jump_to = units[n - 1].lessons[-1].id, unit.id
        else:
            tile = Tile("lock", LOCKED, GRAY, wide=wide)
        return tile
    cta = "LATIHAN +5 XP" if state == "done" else "MULAI UJIAN" if wide else "MULAI +15 XP"
    tile = Tile("star", "", WHITE, "success", wide=wide, card=(lesson.title, number, cta, "green"))
    tile.lesson_id, tile.jump_to = lesson.id, None
    return tile


def _path(units: list[Unit], n: int, state: dict[str, str]) -> Grid:
    lessons = units[n].lessons
    cells, heights = [], []

    def place(i: int, **node):
        tile = _tile(units, n, i, state[lessons[i].id])
        widget = tile
        if state[lessons[i].id] == "current":
            widget = Container(tile, classes="ring")
            if tile.styles.column_span == 5:
                widget.styles.column_span = 5
        if lessons[i].is_exam:
            return widget
        current_row = any(state[lessons[j].id] == "current" for row in ROWS if i in row for j in row)
        stub = lambda on: Static("━" if on else "", classes="stub")
        inset = current_row and widget is tile
        return Horizontal(stub(node["left"]), widget, stub(node["right"]), classes="node inset" if inset else "node")

    for r, row in enumerate(ROWS):
        a, b, c = (place(i, left=col > 0, right=col < 2) for col, i in enumerate(row))
        cells += [a, hlink(), b, hlink(), c]
        side = 0 if r == 1 else 4
        cells += [vlink() if col == side else Static() for col in range(5)]
        heights += [9 if any(state[lessons[i].id] == "current" for i in row) else 7, 3]
    cells.append(place(9))
    heights.append(9 if state[lessons[9].id] == "current" else 7)
    grid = Grid(*cells, classes="path")
    grid.styles.grid_rows = " ".join(map(str, heights))
    return grid


class LearnView(VerticalScroll):
    def __init__(self, units: list[Unit], completed: list[str], **kwargs):
        super().__init__(**kwargs)
        self.units, self.completed = units, completed

    def compose(self):
        state = statuses(self.units, self.completed)
        with Container(id="content"):
            for n, unit in enumerate(self.units):
                if n:
                    yield Horizontal(Rule(line_style="heavy"), Label(f"Unit {n + 1} · {unit.title}"),
                                     Rule(line_style="heavy"), classes="divider")
                yield Container(Banner(f"UNIT {n + 1}", unit.title), classes="banner-wrap")
                yield Container(Vertical(_path(self.units, n, state), classes="path-col"), classes="path-wrap")
