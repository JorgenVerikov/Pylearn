import asyncio

from textual.widgets import Input

from pylearn_tui.app import PylearnApp
from pylearn_tui.ui.screens.exam import ExamScreen
from pylearn_tui.ui.screens.main import MainScreen
from pylearn_tui.ui.screens.materi import ReaderScreen


def test_onboarding_tab_materi_reset(tmp_path) -> None:
    async def scenario() -> None:
        app = PylearnApp(tmp_path / "s.json")
        async with app.run_test(size=(80, 50)) as pilot:
            async def press(selector: str, index: int = 0) -> None:
                list(app.screen.query(selector))[index].press()
                await pilot.pause()

            app.screen.query_one(Input).value = "Ani"
            await pilot.press("enter")
            await pilot.pause()
            await press(".tier", 1)
            assert isinstance(app.screen, ExamScreen) and app.screen.jump_to == "u2"
            await pilot.press("escape", "escape")
            await pilot.pause()
            assert isinstance(app.screen, MainScreen)
            await press("#tab-book")
            await press(".topic")
            assert isinstance(app.screen, ReaderScreen)
            await press(".run")
            await press(".back")
            await press("#tab-gear")
            await press(".accent")
            assert app.user.accent == "red"
            await press(".wipe")
            await press(".wipe")
            assert not app.user.onboarded and app.screen.query_one(Input)

    asyncio.run(scenario())
