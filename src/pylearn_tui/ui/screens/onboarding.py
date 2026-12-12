"""Nama panggilan lalu tingkat."""
from textual.containers import VerticalScroll
from textual.screen import Screen
from textual.widgets import Button, Input

from pylearn_tui.ui.screens.lesson import button, text

# (judul, keterangan, ujian, unit tujuan)
TIERS = (
    ("Pemula", "Baru mengenal Python atau ingin mulai dari awal.", None, None),
    ("Menengah", "Sudah terbiasa dengan print(), variabel, dan tipe data.", "u1l10", "u2"),
    ("Mahir", "Menguasai variabel, tipe data, perbandingan, dan percabangan if / else.", "u2l10", "u3"),
)


class OnboardingScreen(Screen):
    AUTO_FOCUS = "Input"
    nickname = ""

    def compose(self):
        with VerticalScroll(classes="body"):
            yield text("Siapa nama panggilanmu? (Enter untuk lanjut)", "h")
            yield Input(placeholder="Masukkan nama panggilan...", max_length=24)

    async def on_input_submitted(self, event: Input.Submitted):
        if not event.value.strip():
            return
        self.nickname = event.value.strip()
        body = self.query_one(".body")
        await body.remove_children()
        await body.mount(text("Pilih tingkatmu", "h"))
        for i, (title, subtitle, _, _) in enumerate(TIERS):
            await body.mount(button(title, "tier", str(i), "primary"), text(subtitle))

    def on_button_pressed(self, event: Button.Pressed):
        _, _, exam_id, target = TIERS[int(event.button.value)]
        self.app.finish_onboarding(self.nickname, exam_id, target)
