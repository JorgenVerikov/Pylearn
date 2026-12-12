"""Kerangka: kepala, jalur belajar, tab bawah, kartu lesson."""
from textual import on
from textual.containers import Container, Horizontal
from textual.screen import Screen
from textual.widgets import Button, Footer, Label

from pylearn_tui.content.loader import load_curriculum
from pylearn_tui.ui.icons import icon
from pylearn_tui.ui.screens.learn import LearnView
from pylearn_tui.ui.widgets import GRAY_LIGHT, WHITE, LessonCard


class MainScreen(Screen):
    AUTO_FOCUS = ""
    BINDINGS = [("escape", "close_card", "Tutup")]
    held = None

    def compose(self):
        yield Label("Belajar", id="head")
        yield LearnView(load_curriculum(), self.app.user.completed)
        yield Horizontal(*(Container(Button(icon(name, color), id=f"tab-{name}", variant=v), classes="tab")
                           for name, color, v in (("home", WHITE, "primary"), ("book", GRAY_LIGHT, "default"), ("gear", GRAY_LIGHT, "default"))), id="nav")
        yield LessonCard(id="card")
        yield Footer()

    @on(Button.Pressed, ".tile")
    def tile_pressed(self, event: Button.Pressed):
        tile = event.button
        self.action_close_card()
        if not tile.card:
            return self.notify(tile.message)
        self.held = tile
        tile.add_class("-active")
        x, y = tile.region.x, tile.region.bottom + 1
        if y + 10 > self.size.height - 8:
            y = tile.region.y - 10
        x = max(0, min(x, self.size.width - 61))
        self.query_one(LessonCard).show(*tile.card, x, y)

    @on(Button.Pressed, "#card-go")
    def card_go(self):
        self.action_close_card()
        self.notify("Layar lesson belum tersedia (M5/M6).")

    @on(Button.Pressed, "#tab-book, #tab-gear")
    def tab_pressed(self):
        self.notify("Layar ini belum tersedia (M7).")

    def on_click(self, event):
        card = self.query_one(LessonCard)
        if card not in event.widget.ancestors_with_self and not getattr(event.widget, "card", None):
            self.action_close_card()

    def action_close_card(self):
        self.query_one(LessonCard).remove_class("-open")
        if self.held:
            self.held.remove_class("-active")
            self.held = None
