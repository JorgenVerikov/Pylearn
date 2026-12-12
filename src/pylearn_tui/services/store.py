"""State pengguna yang disimpan."""
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

from platformdirs import user_data_dir

ACCENTS = {
    "red": "#ff4c4b", "orange": "#f5a632", "amber": "#e09b00", "green": "#58cc04", "teal": "#14b8a6",
    "blue": "#4bb0f6", "indigo": "#6366f1", "purple": "#b47aff", "pink": "#f886d0", "rose": "#f43f5e",
}


@dataclass
class UserState:
    completed: list[str] = field(default_factory=list)
    name: str = ""
    onboarded: bool = False
    theme: str = "dark"
    accent: str = "blue"
    muted: bool = False


def default_path() -> Path:
    return Path(user_data_dir("pylearn-tui")) / "state.json"


def load(path: Path | None = None) -> UserState:
    try:
        raw = json.loads((path or default_path()).read_text(encoding="utf-8"))
        blank = asdict(UserState())
        return UserState(**{k: raw[k] if type(raw.get(k)) is type(v) else v for k, v in blank.items()})
    except (OSError, ValueError, AttributeError):
        return UserState()


def save(state: UserState, path: Path | None = None) -> None:
    path = path or default_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(asdict(state), ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)
