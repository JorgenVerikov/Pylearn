from pylearn_tui.content import loader


def test_setiap_lesson_punya_materi() -> None:
    ids = {x.id for u in loader.load_curriculum() for x in u.lessons}
    for folder in ("lessons", "materi"):
        assert {p.stem for p in (loader.ROOT / folder).glob("*.json")} == ids
