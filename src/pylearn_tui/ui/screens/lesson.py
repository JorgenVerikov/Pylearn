"""Layar lesson classic dan studio."""
from rich.text import Text
from textual.containers import Horizontal, VerticalScroll
from textual.screen import Screen
from textual.widgets import Button, Footer, Static, TextArea

from pylearn_tui.content.loader import load_curriculum
from pylearn_tui.core.sessions import ClassicSession, StudioSession, is_correct
from pylearn_tui.services import runner
from pylearn_tui.ui.screens.review import cards


def text(value: str, cls: str = "p") -> Static:
    return Static(value, classes=cls, markup=False)


def button(label: str, cls: str, value: str = "", variant: str = "default") -> Button:
    widget = Button(Text(label), classes=cls, variant=variant)
    widget.value = value
    return widget


class Player(Screen):
    """Dasar: kepala, badan yang diganti tiap langkah, keluar dengan Esc dua kali."""
    BINDINGS = [("escape", "leave", "Keluar")]
    leaving = over = False

    def compose(self):
        yield Static(classes="status")
        yield VerticalScroll(classes="body")
        yield Footer()

    async def on_mount(self):
        await self.show()

    async def put(self, status: str, *widgets):
        self.query_one(".status", Static).update(status)
        body = self.query_one(".body")
        await body.remove_children()
        await body.mount_all(widgets)

    def action_leave(self):
        if self.over or self.leaving:
            return self.app.pop_screen()
        self.leaving = True
        self.notify("Tekan Esc sekali lagi untuk keluar. Progres lesson ini hilang.")

    async def finish(self, title: str, detail: str, retry: bool = False, review: list | None = None):
        if not retry:
            self.app.sound("done")
        self.over = True
        extra = [button("Coba lagi", "retry", variant="primary")] if retry else []
        await self.put("", text(title, "h"), text(detail), *extra, button("Kembali ke jalur", "back"),
                       *(review or []))

    # ---- soal pilihan / susun (dipakai juga oleh ujian) ---- #
    def question(self, q) -> list:
        self.picked: list[str] = []
        widgets = [text(q.prompt, "h")]
        if getattr(q, "code", None):
            widgets.append(text(q.code, "code"))
        if q.kind == "arrange":
            widgets += [text("", "answer"), Horizontal(*(button(t, "token", t) for t in q.tokens), classes="tokens"),
                        button("Ulangi", "reset"), button("Periksa", "check", variant="primary")]
        else:
            widgets += [button(o, "option", o) for o in q.options]
        return widgets

    async def on_button_pressed(self, event: Button.Pressed):
        b = event.button
        if b.has_class("back"):
            self.app.pop_screen()
        elif b.has_class("token"):
            self.picked.append(b.value)
            b.disabled = True
            self.query_one(".answer", Static).update(" ".join(self.picked))
        elif b.has_class("reset"):
            self.picked = []
            self.query_one(".answer", Static).update("")
            for token in self.query(".token"):
                token.disabled = False
        else:
            await self.act(b)


class LessonScreen(Player):
    def __init__(self, lesson):
        super().__init__()
        self.lesson = lesson
        self.session = ClassicSession(lesson) if lesson.kind == "classic" else StudioSession()

    async def show(self):
        s, lesson = self.session, self.lesson
        if lesson.kind == "studio":
            points = "\n".join(f"• {b}" for b in lesson.bullets)
            return await self.put(
                lesson.title, *(text(p) for p in lesson.learn_paras), text(points), text("Contoh:", "h"),
                text(lesson.example_code, "code"), text(lesson.mission_text, "h"), text(lesson.mission_note),
                TextArea.code_editor(lesson.starter, language="python"), text("", "feedback"),
                button("Jalankan", "check", variant="primary"))
        if s.failed:
            return await self.finish("Nyawa habis", "Pelajari lagi materinya, lalu coba level ini kembali.", True)
        if s.done:
            self.app.complete([lesson.id])
            return await self.summary()
        slide = lesson.slides[s.index]
        status = f"{s.index + 1}/{len(lesson.slides)}   ♥ {s.hearts}"
        match slide.kind:
            case "study":
                await self.put(status, text(slide.title, "h"), text(slide.body), text(slide.code, "code"),
                               text(slide.tip or ""), button("Lanjut", "study", variant="success"))
            case "code":
                await self.put(status, text(slide.prompt, "h"), text(slide.goal),
                               TextArea.code_editor(slide.starter, language="python"),
                               text("", "feedback"), button("Periksa", "check", variant="primary"))
            case _:
                await self.put(status, *self.question(slide))

    @property
    def title_text(self) -> str:
        return next((x.title for u in load_curriculum() for x in u.lessons if x.id == self.lesson.id), "Level")

    async def summary(self, only_issues: bool = False):
        s = self.session
        items = s.review
        issues = sum(i.has_issue for i in items)
        detail = (f"Akurasi {s.accuracy}%   Langsung benar {len(items) - issues}/{len(items)}   "
                  f"Percobaan salah {sum(i.wrong for i in items)}")
        review = [text("Review Hasil Jawaban", "h")] if items else []
        if issues:
            review += [button(f"Semua ({len(items)})", "all"), button(f"Perlu Dicek ({issues})", "issues")]
        if not self.over:
            self.over = True
            self.app.sound("done")
        await self.put("", text(f"{self.title_text} selesai", "h"), text(detail),
                       button("Kembali ke jalur", "back"), *review, *cards(items, only_issues))

    async def act(self, b):
        s, lesson = self.session, self.lesson
        if b.has_class("all") or b.has_class("issues"):
            return await self.summary(b.has_class("issues"))
        if b.has_class("retry"):
            self.session, self.over = ClassicSession(lesson), False
            return await self.show()
        if b.has_class("study"):
            s.advance()
            return await self.show()
        if b.has_class("next"):
            return await self.show()
        if lesson.kind == "studio":
            return await self.run_studio()
        slide = lesson.slides[s.index]
        if slide.kind == "code":
            code = self.query_one(TextArea).text
            result = runner.run(code)
            ok = result.ok and result.output == slide.expected_out.strip()
            message = "Output sesuai!" if ok else (result.explanation or result.error or f'Hasil: "{result.output or "(kosong)"}" — {slide.why}')
            s.note(code, ok, "" if ok else message)
            s.answer(ok)
            self.app.sound("correct" if ok else "incorrect")
            if ok or s.failed:
                await self.reveal(message)
            else:
                self.query_one(".status", Static).update(f"{s.index + 1}/{len(lesson.slides)}   ♥ {s.hearts}")
                self.query_one(".feedback", Static).update(message)
            return
        answer = self.picked if slide.kind == "arrange" else b.value
        ok = is_correct(slide, answer)
        right = " ".join(slide.answer) if slide.kind == "arrange" else slide.answer
        s.note(" ".join(answer) if slide.kind == "arrange" else answer, ok)
        s.answer(ok)
        self.app.sound("correct" if ok else "incorrect")
        await self.reveal("Bagus!" if ok else f"{right} — {slide.why}")

    async def reveal(self, message: str):
        for w in self.query(".option, .token, .reset, .check"):
            w.disabled = True
        await self.query_one(".body").mount(text(message, "feedback"), button("Lanjut", "next", variant="success"))

    async def run_studio(self):
        lesson, code = self.lesson, self.query_one(TextArea).text
        result = runner.run(code)
        failed = next((c for c in lesson.checks if not runner.passes(c, code, result)), None)
        self.session.submit(failed is None)
        if failed is None:
            self.app.complete([lesson.id])
            return await self.finish(lesson.success_msg, result.output)
        self.app.sound("incorrect")
        message = result.error or failed.msg or f'Belum sesuai. Hasil: "{result.output or "(kosong)"}"'
        if result.explanation:
            message += f"\n{result.explanation}"
        if self.session.hint_open:
            message += f"\nPetunjuk: {lesson.hint_text}"
        self.query_one(".feedback", Static).update(message)
