from pylearn_tui.content.loader import load_curriculum
from pylearn_tui.core.progress import statuses


def test_statuses() -> None:
    got = statuses(load_curriculum(), ["u1l1"])
    assert (got["u1l1"], got["u1l2"], got["u1l3"]) == ("done", "current", "locked")
