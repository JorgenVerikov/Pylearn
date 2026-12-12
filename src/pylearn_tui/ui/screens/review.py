"""Review jawaban setelah lesson classic atau ujian."""
from textual.widget import Widget
from textual.widgets import Static

from pylearn_tui.core.sessions import ReviewItem


def _line(value: str, cls: str = "p") -> Static:
    return Static(value, classes=cls, markup=False)


def cards(items: list[ReviewItem], only_issues: bool = False) -> list[Widget]:
    widgets: list[Widget] = []
    for number, item in enumerate(items, 1):
        if only_issues and not item.has_issue:
            continue
        status = "Salah" if not item.passed else f"Benar ({item.wrong}x salah)" if item.wrong else "Benar"
        lines = [f"{number}. {item.prompt}  [{status}]"]
        lines += [f"Percobaan #{n} gagal: {error}" for n, error in enumerate(item.errors, 1)]
        if item.kind == "code":
            lines += [f"Kode Kamu (target output: {item.correct})", item.answer]
        else:
            lines.append(f"Jawaban kamu: {item.answer}")
            if not item.passed:
                lines.append(f"Jawaban yang benar: {item.correct}")
        if item.why:
            lines.append(item.why)
        widgets.append(_line("\n".join(lines), "review"))
    return widgets
