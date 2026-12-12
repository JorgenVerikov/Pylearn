"""Keadaan satu kali main. Kode dijalankan di luar; sesi hanya menerima hasil benar/salah."""
from dataclasses import dataclass, field

from pylearn_tui.core.models import Arrange, ClassicLesson, Cloze, Choice, CodeSlide, ExamSpec, Study, Unit


def is_correct(question: Choice | Cloze | Arrange, answer: str | list[str]) -> bool:
    return answer == question.answer


@dataclass
class ReviewItem:
    """Ringkasan satu soal untuk halaman review."""
    kind: str
    prompt: str
    correct: str
    why: str = ""
    answer: str = ""
    passed: bool = False
    wrong: int = 0
    errors: list[str] = field(default_factory=list)

    @property
    def has_issue(self) -> bool:
        return not self.passed or self.wrong > 0

    def record(self, answer: str, ok: bool, error: str = "") -> None:
        self.answer, self.passed = answer, ok
        self.wrong += not ok
        if error:
            self.errors.append(error)


@dataclass
class ClassicSession:
    lesson: ClassicLesson
    index: int = 0
    hearts: int = 5
    right: int = 0
    total: int = 0
    log: dict[int, ReviewItem] = field(default_factory=dict)

    @property
    def review(self) -> list[ReviewItem]:
        return list(self.log.values())

    def note(self, answer: str, ok: bool, error: str = "") -> None:
        """Catat ke review. Panggil sebelum answer()."""
        slide = self.lesson.slides[self.index]
        if isinstance(slide, CodeSlide):
            correct = slide.expected_out
        else:
            correct = " ".join(slide.answer) if isinstance(slide, Arrange) else slide.answer
        item = self.log.setdefault(self.index, ReviewItem(slide.kind, slide.prompt, correct, slide.why))
        item.record(answer, ok, error)

    @property
    def done(self) -> bool:
        return self.index >= len(self.lesson.slides)

    @property
    def failed(self) -> bool:
        return self.hearts <= 0

    @property
    def accuracy(self) -> int:
        return round(100 * self.right / self.total) if self.total else 100

    def answer(self, ok: bool) -> None:
        """Catat jawaban. Slide kode yang salah tetap di tempat (Coba lagi)."""
        slide = self.lesson.slides[self.index]
        self.total += 1
        self.right += ok
        self.hearts -= not ok
        if ok or not isinstance(slide, CodeSlide):
            self.index += 1

    def advance(self) -> None:
        if isinstance(self.lesson.slides[self.index], Study):
            self.index += 1


@dataclass
class StudioSession:
    wrong: int = 0
    passed: bool = False

    @property
    def hint_open(self) -> bool:
        return self.wrong >= 3

    def submit(self, ok: bool) -> None:
        self.passed = self.passed or ok
        self.wrong += not ok


@dataclass
class ExamSession:
    exam: ExamSpec
    step: int = 0
    hearts: int = 3
    time_left: int = -1
    passed: bool = False

    def __post_init__(self) -> None:
        if self.time_left < 0:
            self.time_left = self.exam.seconds

    @property
    def failed(self) -> bool:
        return not self.passed and (self.hearts <= 0 or self.time_left <= 0)

    @property
    def in_case_study(self) -> bool:
        return self.step >= len(self.exam.quizzes)

    def tick(self) -> None:
        if not (self.passed or self.failed):
            self.time_left -= 1

    def answer(self, ok: bool) -> None:
        self.hearts -= not ok
        self.step += 1

    def submit_case(self, ok: bool) -> None:
        if ok:
            self.passed = True
        else:
            self.hearts -= 1


def exam_unlocks(units: list[Unit], exam: ExamSpec, jump_to: str | None = None) -> list[str]:
    """Id lesson yang jadi selesai setelah lulus ujian."""
    ids = [u.id for u in units]
    if jump_to in ids and ids.index(jump_to) > 0:
        return [lesson.id for unit in units[: ids.index(jump_to)] for lesson in unit.lessons]
    return [exam.id]
