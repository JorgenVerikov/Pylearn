import asyncio

from pylearn_tui.app import PylearnApp
from pylearn_tui.content import loader
from pylearn_tui.ui.screens.exam import ExamScreen
from pylearn_tui.ui.screens.lesson import LessonScreen


def test_semua_lesson_bisa_dibuka(tmp_path) -> None:
    async def scenario() -> None:
        app = PylearnApp(tmp_path / "s.json")
        async with app.run_test(size=(80, 40)) as pilot:
            for unit in loader.load_curriculum():
                for ref in unit.lessons:
                    lesson = loader.load_lesson(ref.id)
                    screen = ExamScreen(lesson) if lesson.kind == "exam" else LessonScreen(lesson)
                    await app.push_screen(screen)
                    await pilot.pause()
                    assert screen.query_one(".body").children
                    await app.pop_screen()

    asyncio.run(scenario())
