from pathlib import Path

from textual.app import App

from pylearn_tui.content.loader import load_lesson
from pylearn_tui.services import audio, store
from pylearn_tui.ui.screens.exam import ExamScreen
from pylearn_tui.ui.screens.main import MainScreen
from pylearn_tui.ui.screens.narrow import MIN_WIDTH, NarrowScreen
from pylearn_tui.ui.screens.onboarding import OnboardingScreen
from pylearn_tui.ui.theme import NAMES, themes


class PylearnApp(App):
    CSS_PATH = Path(__file__).parent / "ui" / "app.tcss"
    BINDINGS = [("d", "toggle_mode", "Tema"), ("m", "toggle_mute", "Suara"), ("q", "quit", "Keluar")]

    def __init__(self, state_path: Path | None = None):
        super().__init__()
        self.state_path = state_path
        self.user = store.load(state_path)

    def on_mount(self):
        self.apply_theme()
        self.push_screen(MainScreen() if self.user.onboarded else OnboardingScreen())
        self.call_after_refresh(self.check_width)

    def on_resize(self):
        self.call_after_refresh(self.check_width)

    def check_width(self):
        narrow = self.size.width < MIN_WIDTH
        covered = isinstance(self.screen, NarrowScreen)
        if narrow and not covered:
            self.push_screen(NarrowScreen())
        elif covered and not narrow:
            self.pop_screen()

    def sound(self, name: str):
        if not self.is_headless:
            audio.play(name, self.user.muted, self.bell)

    def action_toggle_mute(self):
        self.user.muted = not self.user.muted
        self.save()
        self.notify("Suara dimatikan" if self.user.muted else "Suara dinyalakan")

    def apply_theme(self):
        for theme in themes(store.ACCENTS.get(self.user.accent, store.ACCENTS["blue"])):
            self.register_theme(theme)
        name = NAMES.get(self.user.theme, "learn-dark")
        if self.theme == name:  # paksa muat ulang warna aksen
            self.theme = "textual-dark"
        self.theme = name

    def save(self):
        store.save(self.user, self.state_path)

    def set_accent(self, accent: str):
        self.user.accent = accent
        self.save()
        self.apply_theme()

    def reset(self):
        self.user = store.UserState(theme=self.user.theme, accent=self.user.accent, muted=self.user.muted)
        self.save()
        self.switch_screen(OnboardingScreen())

    def finish_onboarding(self, name: str, exam_id: str | None, target: str | None):
        self.user.name, self.user.onboarded = name, True
        self.save()
        self.switch_screen(MainScreen())
        if exam_id:
            self.push_screen(ExamScreen(load_lesson(exam_id), target))

    def complete(self, ids: list[str]):
        self.user.completed += [i for i in ids if i not in self.user.completed]
        store.save(self.user, self.state_path)

    def action_toggle_mode(self):
        self.user.theme = "light" if self.user.theme == "dark" else "dark"
        self.theme = NAMES[self.user.theme]
        store.save(self.user, self.state_path)
