"""Model konten. Tanpa Textual."""
from typing import Annotated, Any, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, model_validator


def _join(value: Any) -> str:
    if isinstance(value, list) and all(isinstance(line, str) for line in value):
        return "\n".join(value)
    raise ValueError("kode harus ditulis sebagai daftar baris")


Code = Annotated[str, BeforeValidator(_join)]


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Study(Model):
    kind: Literal["study"]
    title: str
    body: str
    code: Code
    tip: str | None = None
    runnable: bool = False


class Choice(Model):
    kind: Literal["choice"]
    prompt: str
    options: list[str]
    answer: str
    code: Code | None = None
    why: str | None = None

    @model_validator(mode="after")
    def _answer_listed(self) -> "Choice":
        if self.answer not in self.options:
            raise ValueError("answer tidak ada di options")
        return self


class Cloze(Choice):
    kind: Literal["cloze"]  # type: ignore[assignment]
    code: Code

    @model_validator(mode="after")
    def _has_blank(self) -> "Cloze":
        if "___" not in self.code:
            raise ValueError("cloze tanpa ___")
        return self


class Arrange(Model):
    kind: Literal["arrange"]
    prompt: str
    tokens: list[str]
    answer: list[str]
    why: str | None = None

    @model_validator(mode="after")
    def _tokens_cover_answer(self) -> "Arrange":
        if any(self.answer.count(t) > self.tokens.count(t) for t in self.answer):
            raise ValueError("tokens tidak cukup untuk answer")
        return self


class CodeSlide(Model):
    kind: Literal["code"]
    prompt: str
    goal: str
    starter: Code
    expected_out: Code
    why: str


Slide = Annotated[Study | Choice | Cloze | Arrange | CodeSlide, Field(discriminator="kind")]
Question = Annotated[Choice | Cloze | Arrange, Field(discriminator="kind")]


class Stdout(Model):
    type: Literal["stdout"]
    equals: Code
    msg: str | None = None


class Global(Model):
    type: Literal["global"]
    name: str
    equals: Any
    unordered: bool = False
    msg: str | None = None


class CodeContains(Model):
    type: Literal["code_contains"]
    any: list[str] = Field(min_length=1)
    msg: str | None = None


class RunWith(Model):
    type: Literal["run_with"]
    vars: dict[str, Any]
    stdout: Code
    msg: str | None = None


class Call(Model):
    type: Literal["call"]
    expr: str
    last_line: str
    msg: str | None = None


Check = Annotated[Stdout | Global | CodeContains | RunWith | Call, Field(discriminator="type")]


class ClassicLesson(Model):
    kind: Literal["classic"]
    id: str
    slides: list[Slide] = Field(min_length=1)


class StudioLesson(Model):
    kind: Literal["studio"]
    id: str
    title: str
    learn_paras: list[str]
    bullets: list[str] = []
    mission_text: str
    example_code: Code
    mission_note: str
    starter: Code
    hint_text: str
    solution_code: Code
    checks: list[Check] = Field(min_length=1)
    success_msg: str


class Objective(Model):
    label: str
    checks: list[Check] = Field(min_length=1)


class ExamSpec(Model):
    kind: Literal["exam"]
    id: str
    unit_id: str
    title: str
    module_title: str
    target_module: str | None = None
    seconds: int = Field(gt=0)
    quizzes: list[Question] = Field(min_length=1)
    case_title: str
    case_scenario: str
    starter: Code
    solution_code: Code
    objectives: list[Objective] = Field(min_length=1)


Lesson = Annotated[ClassicLesson | StudioLesson | ExamSpec, Field(discriminator="kind")]


class RefItem(Model):
    label: str
    example: str
    desc: str


class Section(Model):
    title: str
    body: str
    items: list[RefItem] = []
    code: Code | None = None
    pitfall: str | None = None


class TopicMateri(Model):
    id: str
    synopsis: str
    tags: list[str]
    sections: list[Section] = Field(min_length=1)
    playground: Code


class LessonRef(Model):
    id: str
    title: str
    is_exam: bool = False


class Unit(Model):
    id: str
    title: str
    hue: str
    shade: str
    lessons: list[LessonRef]
