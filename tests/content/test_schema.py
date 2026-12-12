import pytest
from pydantic import ValidationError

from pylearn_tui.content import loader
from pylearn_tui.core.models import Arrange, Choice


def test_curriculum() -> None:
    units = loader.load_curriculum()
    assert len(units) == 7
    assert all(len(u.lessons) == 10 and u.lessons[-1].is_exam for u in units)


@pytest.mark.parametrize("path", sorted((loader.ROOT / "lessons").glob("*.json")), ids=lambda p: p.stem)
def test_lesson(path) -> None:
    assert loader.load_lesson(path.stem).id == path.stem


@pytest.mark.parametrize("path", sorted((loader.ROOT / "materi").glob("*.json")), ids=lambda p: p.stem)
def test_materi(path) -> None:
    assert loader.load_materi(path.stem).id == path.stem


def test_tolak_data_salah() -> None:
    with pytest.raises(ValidationError):
        Choice(kind="choice", prompt="?", options=["a"], answer="b")
    with pytest.raises(ValidationError):
        Arrange(kind="arrange", prompt="?", tokens=["a"], answer=["a", "a"])
    with pytest.raises(ValidationError):
        Choice(kind="choice", prompt="?", options=["a"], answer="a", code="bukan daftar")
