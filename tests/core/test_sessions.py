from pylearn_tui.content.loader import load_curriculum, load_lesson
from pylearn_tui.core.sessions import ClassicSession, ExamSession, StudioSession, exam_unlocks


def test_classic_selesai_dan_gagal() -> None:
    s = ClassicSession(load_lesson("u1l1"))
    while not s.done:
        s.advance() if s.lesson.slides[s.index].kind == "study" else s.answer(True)
    assert (s.hearts, s.accuracy) == (5, 100)
    s = ClassicSession(load_lesson("u1l1"), index=6)
    for _ in range(5):
        s.answer(False)
    assert s.failed and s.index == 6


def test_studio_petunjuk() -> None:
    s = StudioSession()
    for _ in range(3):
        assert not s.hint_open
        s.submit(False)
    assert s.hint_open


def test_ujian() -> None:
    exam = load_lesson("u1l10")
    s = ExamSession(exam, time_left=1)
    s.tick()
    assert s.failed
    units = load_curriculum()
    assert exam_unlocks(units, exam) == ["u1l10"]
    assert len(exam_unlocks(units, exam, "u2")) == 10
