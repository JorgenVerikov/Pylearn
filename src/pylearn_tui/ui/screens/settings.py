"""Nama, tema, aksen, reset progres."""
from textual.containers import Horizontal, VerticalScroll
from textual.widgets import Input

from pylearn_tui.services.store import ACCENTS
from pylearn_tui.ui.screens.lesson import button, text

LABELS = dict(zip(ACCENTS, "Merah Oranye Kuning Hijau Toska Biru Nila Ungu".split() + ["Merah Muda", "Mawar"]))


class SettingsView(VerticalScroll):
    confirming = False

    def compose(self):
        user = self.app.user
        yield text("Nama (Enter untuk simpan)", "h")
        yield Input(user.name, placeholder="Nama panggilanmu", max_length=24)
        yield text("Tema", "h")
        yield button("Gelap / Terang", "mode")
        yield text("Suara", "h")
        yield button("Nyalakan / Matikan suara", "mute")
        yield text("Aksen", "h")
        yield Horizontal(*(button(label, "accent", key) for key, label in LABELS.items()), classes="tokens")
        yield text("Progres", "h")
        yield button("Reset semua progres", "wipe", variant="error")

    def on_input_submitted(self, event: Input.Submitted):
        self.app.user.name = event.value.strip()
        self.app.save()
        self.notify("Tersimpan")

    def on_button_pressed(self, event):
        b = event.button
        if b.has_class("mode"):
            self.app.action_toggle_mode()
        elif b.has_class("mute"):
            self.app.action_toggle_mute()
        elif b.has_class("accent"):
            self.app.set_accent(b.value)
        elif self.confirming:
            self.app.reset()
        else:
            self.confirming = True
            b.label = "Tekan lagi untuk menghapus"
