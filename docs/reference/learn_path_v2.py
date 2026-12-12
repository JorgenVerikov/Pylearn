"""A Duolingo-style learning path built only from native Textual widgets.

Button = every tile and nav tab    Grid = places tiles and links
Rule/Label = "Unit 2" divider      Footer = key bindings
Theme = all colours in one place (press D to switch light / dark)
"""
import math

from rich.text import Text
from textual import on
from textual.app import App, ComposeResult
from textual.containers import Container, Grid, Horizontal, Vertical, VerticalScroll
from textual.theme import Theme
from textual.widgets import Button, Footer, Label, Rule, Static

DARK_THEME = Theme(
    name="learn-dark",
    primary="#1cb0f6",   # blue  -> Button(variant="primary")
    success="#58cc02",   # green -> Button(variant="success")
    background="#131f24",
    surface="#1f2f37",   # default Button colour (locked tiles)
    panel="#37464f",     # links and dividers
    dark=True,
)
GRAY, GRAY_LIGHT, WHITE = "#52656d", "#8a9aa2", "#ffffff"
LOCKED = "Terkunci! Selesaikan level sebelumnya."

# --------------------------------------------------------------------------- #
# Icons: a shape is f(x, y) -> bool on a 0..1 square ("is this point inked?")
# --------------------------------------------------------------------------- #
box = lambda x, y, l, t, r, b: l <= x <= r and t <= y <= b
ring = lambda x, y, cx, cy, r0, r1: r0 <= math.hypot(x - cx, y - cy) <= r1


def poly(x, y, pts):
    """Even-odd (ray casting) point-in-polygon test."""
    inside = False
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
    return inside


def star(x, y):
    pts = [(0.5 + r * math.cos(math.radians(36 * i - 90)), 0.56 + r * math.sin(math.radians(36 * i - 90)))
           for i in range(10) for r in [0.55 if i % 2 == 0 else 0.22]]
    return poly(x, y, pts)


def lock(x, y):
    return (box(x, y, 0.1, 0.45, 0.9, 1)
            or (y < 0.45 and ring(x, y, 0.5, 0.35, 0.17, 0.33))
            or box(x, y, 0.17, 0.35, 0.33, 0.45) or box(x, y, 0.67, 0.35, 0.83, 0.45))


def skip(x, y):
    return poly(x, y, [(0, 0.1), (0.5, 0.5), (0, 0.9)]) or poly(x, y, [(0.5, 0.1), (1, 0.5), (0.5, 0.9)])


def term(x, y):
    frame = box(x, y, 0, 0.05, 1, 0.95) and not box(x, y, 0.1, 0.15, 0.9, 0.85)
    arrow = poly(x, y, [(0.2, 0.25), (0.5, 0.48), (0.2, 0.72), (0.2, 0.58), (0.33, 0.48), (0.2, 0.39)])
    return frame or arrow or box(x, y, 0.52, 0.64, 0.8, 0.75)


def home(x, y):
    shape = poly(x, y, [(0.5, 0), (1, 0.45), (0, 0.45)]) or box(x, y, 0.15, 0.4, 0.85, 1)
    return shape and not box(x, y, 0.39, 0.66, 0.61, 1)


def book(x, y):
    page = [(0, 0.1), (0.28, 0.05), (0.45, 0.2), (0.45, 1), (0.28, 0.86), (0, 0.92)]
    return poly(x, y, page) or poly(x, y, [(1 - px, py) for px, py in page])   # right page = mirror


def gear(x, y):
    teeth = any(math.hypot(x - 0.5 - 0.39 * math.cos(i * math.pi / 4),
                           y - 0.5 - 0.39 * math.sin(i * math.pi / 4)) < 0.11 for i in range(8))
    return ring(x, y, 0.5, 0.5, 0.17, 0.36) or teeth


SHAPES = dict(star=star, lock=lock, skip=skip, term=term, home=home, book=book, gear=gear)
QUADRANTS = " ▘▝▀▖▌▞▛▗▚▐▜▄▙▟█"   # index = TL*1 + TR*2 + BL*4 + BR*8


def icon(name: str, color: str, cols: int = 8, rows: int | None = None) -> Text:
    """Draw an icon `cols` wide (default `cols // 2` tall) using 2x2 'pixels' per character."""
    shape, rows = SHAPES[name], rows or cols // 2
    lines = ("".join(
        QUADRANTS[sum(shape((c * 2 + dx + 0.5) / (cols * 2), (r * 2 + dy + 0.5) / (rows * 2)) << bit
                      for bit, (dx, dy) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]))]
        for c in range(cols)) for r in range(rows))
    return Text("\n".join(lines), style=color)


# --------------------------------------------------------------------------- #
# Widgets
# --------------------------------------------------------------------------- #
class Tile(Button):
    """Every level tile is a native Button. `card` = (title, subtitle, button text, colour) opens the lesson card."""

    def __init__(self, name: str, message: str, color=GRAY, variant="default", wide=False, card=None):
        super().__init__(icon(name, color, 9, 5), variant=variant, classes="tile")
        self.message, self.card = message, card
        if card:
            self.active_effect_duration = 0   # no 0.2 s flash: the app holds Button's own "-active" while the card is open
        if wide:
            self.styles.column_span = 5

    def on_click(self, event):
        # Button ignores clicks while "-active", so tapping a held tile is handled here: release it, and keep
        # Button's own handler from seeing a now-inactive tile and pressing it again
        if self.card and self.has_class("-active"):
            event.prevent_default()
            self.app.action_close_card()


class Banner(Button):
    """Unit card: text on the left, a divider line, then the terminal icon (all one native Button label)."""
    TEXT_WIDTH = 55                 # 73 usable cells = 55 text + 1 divider + 4 gap + 10 icon + 3 gap
    DIVIDER = "#46a302"             # a darker shade of the card's green

    def __init__(self, unit: str, title: str):
        art = icon("term", WHITE, 10).plain.split("\n")
        text = {1: "  " + unit, 3: "  " + title}
        label = Text()
        for r in range(7):
            label.append(text.get(r, "").ljust(self.TEXT_WIDTH), style=f"bold {WHITE}")
            label.append("│", style=self.DIVIDER)
            label.append(" " * 4 + (art[r - 1] if 1 <= r <= 5 else " " * 10), style=WHITE)
            label.append("   \n" if r < 6 else "   ")
        super().__init__(label, variant="success", classes="banner")


class LessonCard(Vertical):
    """The popup under a tile: title, subtitle and a white call-to-action Button."""

    def compose(self) -> ComposeResult:
        yield Label(id="card-title")
        yield Label(id="card-sub")
        yield Button("", id="card-go")

    def show(self, title: str, sub: str, cta: str, color: str, x: int, y: int):
        self.query_one("#card-title", Label).update(title)
        self.query_one("#card-sub", Label).update(sub)
        self.query_one("#card-go", Button).label = cta
        self.set_class(color == "blue", "blue")
        self.styles.offset = (x, y)
        self.add_class("-open")


locked = lambda wide=False: Tile("lock", LOCKED, wide=wide)
hlink = lambda: Static("━" * 15, classes="hlink")
vlink = lambda h=3: Static("\n".join(["┃"] * h), classes="vlink")


class LearnPath(App):
    AUTO_FOCUS = ""
    BINDINGS = [("d", "toggle_theme", "Toggle theme"), ("escape", "close_card", "Close"), ("q", "quit", "Quit")]

    CSS = """
    Screen { background: $background; layers: default overlay; }
    #head { width: 100%; height: 3; padding: 1 3 0 3; text-style: bold; border-bottom: heavy $panel; }
    VerticalScroll { scrollbar-size-vertical: 1; scrollbar-background: $background; scrollbar-color: $panel; }
    #content { height: auto; padding: 1 1; }

    /* unit banner */
    .banner-wrap { height: auto; align-horizontal: center; margin-bottom: 1; }
    .banner { width: 75; height: 9; padding: 0; text-align: left; content-align: left top; }

    /* the path: 5 columns of 15 = tile, link, tile, link, tile */
    .path-wrap { height: auto; align-horizontal: center; }
    .path-col { width: 77; height: auto; }
    .path-col Grid { margin: 0 1; }
    .path { grid-size: 5; grid-columns: 15; width: 75; height: auto; }
    #unit-one { grid-rows: 9 3 7 3 7 3 7; }
    #unit-two { grid-rows: 7; margin: 1 1 0 1; }

    .tile { width: 1fr; height: 100%; min-width: 0; padding: 0; margin: 0; }
    /* focus keeps Button's normal look (no inverted icon); the pressed look is Button's own "-active" */
    .tile:focus { text-style: bold; background-tint: transparent; }
    .ring { height: 100%; border: dashed $success; }

    /* node = [1-cell stub][tile][1-cell stub]; the stubs make links touch the tile */
    .node { width: 100%; height: 100%; }
    .stub { width: 1; height: 100%; content-align: center middle; color: $panel; }
    .node.inset .tile { margin: 1 0; }
    .nodecol { width: 100%; height: 100%; }
    .nodecol .node { height: 1fr; }
    .nodecol .tile { margin: 1 0 0 0; }
    .nodecol .stub { margin: 1 0 0 0; }
    .nodecol .vlink { height: 1; }

    .hlink { width: 100%; height: 100%; content-align: center middle; color: $panel; }
    .vlink { width: 100%; height: 3; text-align: center; color: $panel; }

    /* badges and divider */
    .badge-line { width: 100%; height: 3; padding-left: 4; }
    .badge-line.wide { padding-left: 0; }
    .badge { width: auto; height: 3; padding: 0 1; text-style: bold; border: round $success; color: $success; }
    .badge-blue { border: round $primary; color: $primary; padding: 0; }
    .divider { height: 3; margin-top: 2; }
    .divider Rule { width: 1fr; margin: 1 2; color: $panel; }
    .divider Label { width: auto; height: 3; content-align: center middle; text-style: bold; }

    /* lesson card: a layer above everything, placed under the tapped tile */
    #card { layer: overlay; display: none; width: 61; height: auto; padding: 1 2; background: $success; }
    #card.blue { background: $primary; }
    #card.-open { display: block; }
    #card-title { width: 100%; text-style: bold; color: white; }
    #card-sub { width: 100%; text-style: bold; color: white; margin-bottom: 1; }
    #card-go { width: 100%; color: $success; background: white; border-top: tall white; border-bottom: tall #c8c8c8; }
    #card.blue #card-go { color: $primary; }
    #card-go:hover { background: #f1f1f1; }
    #card-go:focus { text-style: bold; background-tint: transparent; }
    #card-go.-active { border-top: tall #c8c8c8; border-bottom: tall white; }

    /* bottom navigation */
    #nav { height: 8; border-top: heavy $panel; }
    .tab { width: 1fr; height: 100%; align: center middle; }
    .tab Button { width: 14; height: 6; min-width: 0; }
    """

    def on_mount(self):
        self.register_theme(DARK_THEME)
        self.theme = "learn-dark"

    def compose(self) -> ComposeResult:
        yield Label("Belajar", id="head")
        with VerticalScroll(), Container(id="content"):
            yield Container(Banner("UNIT 1", "Dasar Python"), classes="banner-wrap")
            yield self.path("unit-one", self.unit_one(), "MULAI")
            yield Horizontal(Rule(line_style="heavy"), Label("Unit 2 · Percabangan"),
                             Rule(line_style="heavy"), classes="divider")
            yield self.path("unit-two", self.unit_two(), "LOMPAT KE SINI?", "badge-blue", wide=True)
        yield Horizontal(
            *(Container(Button(icon(n, c), variant=v), classes="tab")
              for n, c, v in [("home", WHITE, "primary"), ("book", GRAY_LIGHT, "default"), ("gear", GRAY_LIGHT, "default")]),
            id="nav",
        )
        yield LessonCard(id="card")
        yield Footer()

    # ---- building blocks ------------------------------------------------ #

    def path(self, grid_id, children, badge, extra="", wide=False) -> Container:
        """Badge line above a 5-column grid (outside it, so it can't span or drift)."""
        line = Container(Label(badge, classes=f"badge {extra}"), classes="badge-line wide" if wide else "badge-line")
        return Container(Vertical(line, Grid(*children, id=grid_id, classes="path"), classes="path-col"),
                         classes="path-wrap")

    def node(self, tile, left=True, right=True, inset=False, down=False):
        """Tile flanked by 1-cell link stubs; down=True adds a vertical stub underneath."""
        stub = lambda on: Static("━" if on else "", classes="stub")
        row = Horizontal(stub(left), tile, stub(right), classes="node inset" if inset else "node")
        return Vertical(row, vlink(1), classes="nodecol") if down else row

    def tile_row(self, a, b, c, ring=False, down=False) -> list:
        """3 tiles + 2 links = one grid row. ring=True: `a` is the already-wrapped start tile."""
        return [a if ring else self.node(a, left=False), hlink(),
                self.node(b, inset=ring), hlink(),
                self.node(c, right=False, inset=ring and not down, down=down)]

    def link_row(self, side: str) -> list:
        """A vertical link under the left or right tile column."""
        blank = [Static() for _ in range(4)]
        return [vlink(), *blank] if side == "left" else [*blank, vlink()]

    # ---- the two units -------------------------------------------------- #

    def unit_one(self) -> list:
        start = Container(Tile("star", "Mulai belajar!", WHITE, "success", card=("print() & Komentar", "Pelajaran 1 dari 10", "MULAI +15 XP", "green")), classes="ring")
        return [
            *self.tile_row(start, locked(), locked(), ring=True, down=True),
            *self.link_row("right"),
            *self.tile_row(locked(), locked(), locked()),
            *self.link_row("left"),
            *self.tile_row(locked(), locked(), locked()),
            *self.link_row("right"),
            locked(wide=True),
        ]

    def unit_two(self) -> list:
        return self.tile_row(Tile("skip", "Lompat ke Unit 2?", WHITE, "primary", card=("Lompat ke Unit 2?", "Tes singkat dulu", "MULAI TES", "blue")), locked(), locked())

    # ---- events and actions --------------------------------------------- #

    held = None   # the tile shown pressed while the card is open

    @on(Button.Pressed, ".tile")
    def tile_pressed(self, event: Button.Pressed):
        tile = event.button
        self.action_close_card()               # release any other held tile first
        if not tile.card:
            return self.notify(tile.message)
        self.held = tile
        tile.add_class("-active")              # Button's native pressed look, kept until the card closes
        x, y = tile.region.x, tile.region.bottom + 1          # just under the ring / tile
        if y + 10 > self.size.height - 8:                     # no room above the nav bar: open upwards
            y = tile.region.y - 10
        self.query_one("#card", LessonCard).show(*tile.card[:3], tile.card[3], x, y)

    @on(Button.Pressed, "#card-go")
    def card_go(self):
        self.action_close_card()
        self.notify("Mulai! +15 XP")

    def on_click(self, event):
        card = self.query_one("#card")
        if card not in event.widget.ancestors_with_self and not getattr(event.widget, "card", None):
            self.action_close_card()           # a tap outside the card (and not on a card tile) closes it

    def action_close_card(self):
        self.query_one("#card").remove_class("-open")
        if self.held:
            self.held.remove_class("-active")
            self.held = None

    def action_toggle_theme(self):
        self.theme = "textual-light" if self.theme == "learn-dark" else "learn-dark"


if __name__ == "__main__":
    LearnPath().run()
