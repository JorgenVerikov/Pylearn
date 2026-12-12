"""Widget turunan native (dari referensi)."""
from rich.text import Text
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Button, Label, Static

from pylearn_tui.ui.icons import icon

GRAY, GRAY_LIGHT, WHITE = "#52656d", "#8a9aa2", "#ffffff"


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
            self.screen.action_close_card()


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


hlink = lambda: Static("━" * 15, classes="hlink")
vlink = lambda h=3: Static("\n".join(["┃"] * h), classes="vlink")
