"""Daftar topik dan pembaca materi dengan playground."""
from textual.containers import VerticalScroll
from textual.widgets import Button, Static, TextArea

from pylearn_tui.content.loader import load_materi
from pylearn_tui.core.progress import statuses
from pylearn_tui.services import runner
from pylearn_tui.ui.screens.lesson import Player, button, text


class MateriView(VerticalScroll):
    def __init__(self, units, completed, **kwargs):
        super().__init__(**kwargs)
        self.units, self.completed = units, completed

    def compose(self):
        state = statuses(self.units, self.completed)
        for n, unit in enumerate(self.units, 1):
            yield text(f"Unit {n} · {unit.title}", "h")
            for lesson in unit.lessons:
                widget = button(lesson.title, "topic", lesson.id)
                widget.disabled = state[lesson.id] == "locked"
                yield widget


class ReaderScreen(Player):
    def __init__(self, lesson_id: str, title: str):
        super().__init__()
        self.materi, self.heading = load_materi(lesson_id), title
        self.over = True  # Esc langsung keluar

    async def show(self):
        m = self.materi
        widgets = [text(m.synopsis), text(" · ".join(m.tags))]
        for section in m.sections:
            widgets += [text(section.title, "h"), text(section.body)]
            widgets += [text(f"{i.label}  ({i.example}): {i.desc}") for i in section.items]
            if section.code:
                widgets.append(text(section.code, "code"))
            if section.pitfall:
                widgets.append(text(f"Awas: {section.pitfall}", "feedback"))
        widgets += [text("Playground", "h"), TextArea.code_editor(m.playground, language="python"),
                    button("Jalankan", "run", variant="primary"), text("", "output code"),
                    button("Kembali", "back")]
        await self.put(self.heading, *widgets)

    async def act(self, b: Button):
        result = runner.run(self.query_one(TextArea).text)
        lines = [result.output, result.error or "", result.explanation or ""]
        self.query_one(".output", Static).update("\n".join(filter(None, lines)) or "(kosong)")
