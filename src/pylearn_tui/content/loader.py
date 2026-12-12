"""Baca dan validasi konten JSON."""
from pathlib import Path

from pydantic import TypeAdapter

from pylearn_tui.core.models import Lesson, TopicMateri, Unit

ROOT = Path(__file__).parent


def _load(adapter: TypeAdapter, path: Path):
    return adapter.validate_json(path.read_text(encoding="utf-8"))


def load_curriculum() -> list[Unit]:
    return _load(TypeAdapter(list[Unit]), ROOT / "curriculum.json")


def load_lesson(lesson_id: str) -> Lesson:
    return _load(TypeAdapter(Lesson), ROOT / "lessons" / f"{lesson_id}.json")


def load_materi(lesson_id: str) -> TopicMateri:
    return _load(TypeAdapter(TopicMateri), ROOT / "materi" / f"{lesson_id}.json")
