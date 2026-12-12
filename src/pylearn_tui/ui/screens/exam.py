"""Ujian unit: intro, kuis, studi kasus, lulus/gagal."""
from textual.widgets import Static, TextArea

from pylearn_tui.content.loader import load_curriculum
from pylearn_tui.core.sessions import ExamSession, exam_unlocks, is_correct
from pylearn_tui.services import runner
from pylearn_tui.ui.screens.lesson import Player, button, text


class ExamScreen(Player):
    def __init__(self, exam, jump_to: str | None = None):
        super().__init__()
        self.exam, self.jump_to, self.session = exam, jump_to, None

    async def on_mount(self):
        self.set_interval(1, self.tick)
        await self.show()

    def header(self) -> str:
        minutes, seconds = divmod(self.session.time_left, 60)
        return f"⏱ {minutes}:{seconds:02d}   ♥ {self.session.hearts}"

    async def tick(self):
        if not self.session or self.over:
            return
        self.session.tick()
        self.query_one(".status", Static).update(self.header())
        if self.session.failed:
            await self.show()

    async def show(self):
        e, s = self.exam, self.session
        if s is None:
            return await self.put("", text(e.title, "h"), text(e.module_title),
                                  text(f"Waktu {e.seconds} detik, 3 nyawa."), button("Mulai", "start", variant="primary"))
        if s.failed:
            return await self.finish("Waktu Habis!" if s.time_left <= 0 else "Nyawa Habis", "Ujian belum lulus.", True)
        if s.passed:
            self.app.complete(exam_unlocks(load_curriculum(), e, self.jump_to))
            return await self.finish("Lulus!", e.title)
        if s.in_case_study:
            goals = "\n".join(f"• {o.label}" for o in e.objectives)
            return await self.put(self.header(), text(e.case_title, "h"), text(e.case_scenario), text(goals),
                                  TextArea.code_editor(e.starter, language="python"), text("", "feedback"),
                                  button("Jalankan", "trial"), button("Kumpulkan", "check", variant="primary"))
        await self.put(self.header(), *self.question(e.quizzes[s.step]))

    async def act(self, b):
        if b.has_class("start") or b.has_class("retry"):
            self.session, self.over = ExamSession(self.exam), False
            return await self.show()
        s = self.session
        if not s.in_case_study:
            q = self.exam.quizzes[s.step]
            s.answer(is_correct(q, self.picked if q.kind == "arrange" else b.value))
            return await self.show()
        code = self.query_one(TextArea).text
        result = runner.run(code)
        missed = [o.label for o in self.exam.objectives if not all(runner.passes(c, code, result) for c in o.checks)]
        report = [result.output, result.error or "", result.explanation or ""]
        if b.has_class("check"):
            s.submit_case(result.ok and not missed)
            if s.passed or s.failed:
                return await self.show()
            report.append("Objektif belum terpenuhi: " + ", ".join(missed))
            self.query_one(".status", Static).update(self.header())
        self.query_one(".feedback", Static).update("\n".join(filter(None, report)))
