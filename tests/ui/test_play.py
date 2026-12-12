import asyncio

import pytest
from textual.widgets import TextArea

from pylearn_tui.app import PylearnApp
from pylearn_tui.content.loader import load_lesson
from pylearn_tui.ui.screens.exam import ExamScreen
from pylearn_tui.ui.screens.lesson import LessonScreen


@pytest.mark.parametrize("lesson_id", ["u1l1", "u1l6", "u1l10"])
def test_bisa_diselesaikan(tmp_path, lesson_id: str) -> None:
    async def scenario() -> None:
        app = PylearnApp(tmp_path / "s.json")
        async with app.run_test(size=(80, 50)) as pilot:
            lesson = load_lesson(lesson_id)
            screen = ExamScreen(lesson) if lesson.kind == "exam" else LessonScreen(lesson)
            await app.push_screen(screen)

            async def press(selector: str, value: str | None = None) -> None:
                found = [b for b in screen.query(selector) if value is None or b.value == value and not b.disabled]
                found[0].press()
                await pilot.pause()

            async def solve(q) -> None:
                if q.kind == "arrange":
                    for token in q.answer:
                        await press(".token", token)
                    await press(".check")
                else:
                    await press(".option", q.answer)

            if lesson.kind == "classic":
                for slide in lesson.slides:
                    if slide.kind == "study":
                        await press(".study")
                        continue
                    if slide.kind == "code":
                        screen.query_one(TextArea).text = 'print("Hello, Py!")'
                        await press(".check")
                    else:
                        await solve(slide)
                    await press(".next")
            else:
                if lesson.kind == "exam":
                    await press(".start")
                    for q in lesson.quizzes:
                        await solve(q)
                screen.query_one(TextArea).text = lesson.solution_code
                await press(".check")
            assert lesson_id in app.user.completed
            await press(".back")

    asyncio.run(scenario())
