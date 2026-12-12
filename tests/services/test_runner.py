import pytest

from pylearn_tui.content import loader
from pylearn_tui.core.models import RunWith
from pylearn_tui.services import runner, store


def test_output_dan_error() -> None:
    assert runner.run("print(9.5 * 4)").output == "38.0"
    bad = runner.run("x = 1\nprint(y)")
    assert (bad.ok, bad.error_line) == (False, 2) and bad.explanation


@pytest.mark.parametrize("code", ["import os", "open('x')", "eval('1')"])
def test_diblokir(code: str) -> None:
    assert not runner.run(code).ok


def test_timeout() -> None:
    assert not runner.run("while True:\n    pass", timeout=0.5).ok


def test_run_with() -> None:
    code = "score = 1\nif score > 5:\n    print('A')\nelse:\n    print('B')"
    check = RunWith(type="run_with", vars={"score": 9}, stdout=["A"])
    assert runner.passes(check, code, runner.run(code))


@pytest.mark.parametrize("lesson_id", ["u1l6", "u1l10"])
def test_solusi_lolos(lesson_id: str) -> None:
    lesson = loader.load_lesson(lesson_id)
    checks = getattr(lesson, "checks", None) or [c for o in lesson.objectives for c in o.checks]
    result = runner.run(lesson.solution_code)
    assert all(runner.passes(c, lesson.solution_code, result) for c in checks)


def test_store(tmp_path) -> None:
    path = tmp_path / "s.json"
    store.save(store.UserState(completed=["u1l1"], name="Ani"), path)
    assert store.load(path).completed == ["u1l1"]
    path.write_text("rusak")
    assert store.load(path) == store.UserState()
