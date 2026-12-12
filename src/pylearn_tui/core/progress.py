"""Selesai / saat ini / terkunci."""
from collections.abc import Collection

from pylearn_tui.core.models import Unit


def statuses(units: list[Unit], completed: Collection[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    current_found = False
    for unit in units:
        for lesson in unit.lessons:
            if lesson.id in completed:
                result[lesson.id] = "done"
            else:
                result[lesson.id] = "locked" if current_found else "current"
                current_found = True
    return result
