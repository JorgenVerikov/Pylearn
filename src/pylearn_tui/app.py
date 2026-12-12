from pathlib import Path

from textual.app import App

from pylearn_tui.services import store
from pylearn_tui.ui.screens.main import MainScreen
from pylearn_tui.ui.theme import DARK, NAMES


class PylearnApp(App):
    CSS_PATH = Path(__file__).parent / "ui" / "app.tcss"
    BINDINGS = [("d", "toggle_mode", "Tema"), ("q", "quit", "Keluar")]

    def __init__(self, state_path: Path | None = None):
        super().__init__()
        self.state_path = state_path
        self.user = store.load(state_path)

    def on_mount(self):
        self.register_theme(DARK)
        self.theme = NAMES.get(self.user.theme, "learn-dark")
        self.push_screen(MainScreen())

    def complete(self, ids: list[str]):
        self.user.completed += [i for i in ids if i not in self.user.completed]
        store.save(self.user, self.state_path)

    def action_toggle_mode(self):
        self.user.theme = "light" if self.user.theme == "dark" else "dark"
        self.theme = NAMES[self.user.theme]
        store.save(self.user, self.state_path)
