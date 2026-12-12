import pytest

from pylearn_tui.content import loader
from pylearn_tui.services import runner

LESSONS = [loader.load_lesson(x.id) for u in loader.load_curriculum() for x in u.lessons]


@pytest.mark.parametrize("lesson", [x for x in LESSONS if x.kind != "classic"], ids=lambda x: x.id)
def test_solusi_lolos(lesson) -> None:
    checks = lesson.checks if lesson.kind == "studio" else [c for o in lesson.objectives for c in o.checks]
    result = runner.run(lesson.solution_code)
    failed = [c for c in checks if not runner.passes(c, lesson.solution_code, result)]
    assert not failed, (failed, result)


@pytest.mark.parametrize("lesson", [x for x in LESSONS if x.kind != "classic"], ids=lambda x: x.id)
def test_starter_tidak_lolos(lesson) -> None:
    checks = lesson.checks if lesson.kind == "studio" else [c for o in lesson.objectives for c in o.checks]
    result = runner.run(lesson.starter)
    assert not all(runner.passes(c, lesson.starter, result) for c in checks)
