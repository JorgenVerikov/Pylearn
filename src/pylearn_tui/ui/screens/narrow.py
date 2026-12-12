"""Penutup layar saat terminal terlalu sempit."""
from textual.screen import ModalScreen
from textual.widgets import Static

MIN_WIDTH = 80


class NarrowScreen(ModalScreen):
    def compose(self):
        yield Static(f"Perbesar terminal (minimal {MIN_WIDTH} kolom)", id="narrow")
