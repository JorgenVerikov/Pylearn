import asyncio

from pylearn_tui.app import PylearnApp
from pylearn_tui.content.loader import load_lesson
from pylearn_tui.core.sessions import ClassicSession
from pylearn_tui.services import store
from pylearn_tui.ui.screens.lesson import LessonScreen
from pylearn_tui.ui.screens.main import MainScreen
from pylearn_tui.ui.screens.narrow import NarrowScreen


def test_terminal_sempit(tmp_path) -> None:
    async def scenario() -> None:
        store.save(store.UserState(onboarded=True), tmp_path / "s.json")
        app = PylearnApp(tmp_path / "s.json")
        async with app.run_test(size=(60, 30)) as pilot:
            await pilot.pause()
            assert isinstance(app.screen, NarrowScreen)
            await pilot.resize_terminal(80, 30)
            await pilot.pause()
            assert isinstance(app.screen, MainScreen)

    asyncio.run(scenario())


def test_review_mencatat_jawaban_salah() -> None:
    session = ClassicSession(load_lesson("u1l1"))
    while session.lesson.slides[session.index].kind == "study":
        session.advance()
    session.note("x", False)
    session.answer(False)
    item = session.review[0]
    assert item.has_issue and item.wrong == 1 and item.answer == "x"


def test_filter_review(tmp_path) -> None:
    async def scenario() -> None:
        app = PylearnApp(tmp_path / "s.json")
        async with app.run_test(size=(80, 50)) as pilot:
            screen = LessonScreen(load_lesson("u1l1"))
            await app.push_screen(screen)
            slides = screen.session.lesson.slides
            screen.session.index = next(i for i, s in enumerate(slides) if s.kind != "study")
            screen.session.note("x", False)
            screen.session.answer(False)
            screen.session.index = len(slides)
            await screen.show()
            screen.query_one(".issues").press()
            await pilot.pause()
            assert len(screen.query(".review")) == 1

    asyncio.run(scenario())


def test_tab_bawah_dan_token_terlihat(tmp_path) -> None:
    async def scenario() -> None:
        store.save(store.UserState(onboarded=True), tmp_path / "s.json")
        app = PylearnApp(tmp_path / "s.json")
        async with app.run_test(size=(80, 44)) as pilot:
            await pilot.pause()
            nav = app.screen.query_one("#nav")
            assert nav.region.bottom <= app.screen.size.height
            screen = LessonScreen(load_lesson("u1l1"))
            await app.push_screen(screen)
            slides = screen.session.lesson.slides
            screen.session.index = next(i for i, s in enumerate(slides) if s.kind == "arrange")
            await screen.show()
            await pilot.pause()
            assert all(token.content_region.height >= 1 for token in screen.query(".token"))

    asyncio.run(scenario())
