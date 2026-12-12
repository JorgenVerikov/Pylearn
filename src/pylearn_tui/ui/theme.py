from textual.theme import Theme

NAMES = {"dark": "learn-dark", "light": "learn-light"}


def themes(accent: str) -> list[Theme]:
    return [
        Theme(name="learn-dark", primary=accent, success="#58cc02", background="#131f24",
              surface="#1f2f37", panel="#37464f", dark=True),
        Theme(name="learn-light", primary=accent, success="#58cc02", background="#ffffff",
              surface="#e5ecef", panel="#c5d0d5", dark=False),
    ]
