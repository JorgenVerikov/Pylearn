import asyncio

from pylearn_tui.app import PylearnApp
from pylearn_tui.services import store
from pylearn_tui.ui.widgets import LessonCard, Tile


def test_jalur_dan_kartu(tmp_path) -> None:
    async def scenario() -> None:
        store.save(store.UserState(onboarded=True), tmp_path / "s.json")
        app = PylearnApp(tmp_path / "s.json")
        async with app.run_test(size=(80, 50)) as pilot:
            await pilot.pause()
            assert len(app.screen.query(Tile)) == 70
            await pilot.click(".ring .tile")
            await pilot.pause()
            assert app.screen.query_one(LessonCard).has_class("-open")
            await pilot.press("escape")
            assert not app.screen.query_one(LessonCard).has_class("-open")
            app.save_screenshot("m4.svg", path="/tmp")

    asyncio.run(scenario())
