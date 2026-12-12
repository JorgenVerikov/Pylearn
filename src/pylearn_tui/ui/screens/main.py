"""Kerangka: kepala, jalur belajar, tab bawah, kartu lesson."""
from textual import on
from textual.containers import Container, Horizontal
from textual.screen import Screen
from textual.widgets import Button, ContentSwitcher, Footer, Label

from pylearn_tui.content.loader import load_curriculum, load_lesson
from pylearn_tui.ui.screens.exam import ExamScreen
from pylearn_tui.ui.screens.lesson import LessonScreen
from pylearn_tui.ui.screens.materi import MateriView, ReaderScreen
from pylearn_tui.ui.screens.settings import SettingsView
from pylearn_tui.ui.icons import icon
from pylearn_tui.ui.screens.learn import LearnView
from pylearn_tui.ui.widgets import GRAY_LIGHT, WHITE, LessonCard


class MainScreen(Screen):
    AUTO_FOCUS = ""
    BINDINGS = [("escape", "close_card", "Tutup")]
    held = shown = None

    def compose(self):
        yield Label("Belajar", id="head")
        units, done = load_curriculum(), self.app.user.completed
        self.shown = list(done)
        with ContentSwitcher(initial="home"):
            yield LearnView(units, done, id="home")
            yield MateriView(units, done, id="book")
            yield SettingsView(id="gear")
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
        tile = self.held
        self.action_close_card()
        try:
            lesson = load_lesson(tile.lesson_id)
        except FileNotFoundError:
            return self.notify("Konten lesson ini belum dikonversi.")
        screen = ExamScreen(lesson, tile.jump_to) if lesson.kind == "exam" else LessonScreen(lesson)
        self.app.push_screen(screen)

    async def on_screen_resume(self):
        if self.shown != self.app.user.completed:
            await self.recompose()

    @on(Button.Pressed, "#nav Button")
    def tab_pressed(self, event: Button.Pressed):
        name = event.button.id.removeprefix("tab-")
        self.action_close_card()
        self.query_one(ContentSwitcher).current = name
        self.query_one("#head", Label).update({"home": "Belajar", "book": "Materi", "gear": "Pengaturan"}[name])
        for tab in self.query("#nav Button"):
            tab.variant = "primary" if tab is event.button else "default"

    @on(Button.Pressed, ".topic")
    def topic_pressed(self, event: Button.Pressed):
        self.app.push_screen(ReaderScreen(event.button.value, str(event.button.label)))

    def on_click(self, event):
        card = self.query_one(LessonCard)
        if card not in event.widget.ancestors_with_self and not getattr(event.widget, "card", None):
            self.action_close_card()

    def action_close_card(self):
        self.query_one(LessonCard).remove_class("-open")
        if self.held:
            self.held.remove_class("-active")
            self.held = None
