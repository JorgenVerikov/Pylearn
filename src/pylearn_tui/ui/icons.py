"""Ikon kuadran (dari referensi)."""
import math

from rich.text import Text

box = lambda x, y, l, t, r, b: l <= x <= r and t <= y <= b
ring = lambda x, y, cx, cy, r0, r1: r0 <= math.hypot(x - cx, y - cy) <= r1


def poly(x, y, pts):
    """Even-odd (ray casting) point-in-polygon test."""
    inside = False
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
    return inside


def star(x, y):
    pts = [(0.5 + r * math.cos(math.radians(36 * i - 90)), 0.56 + r * math.sin(math.radians(36 * i - 90)))
           for i in range(10) for r in [0.55 if i % 2 == 0 else 0.22]]
    return poly(x, y, pts)


def lock(x, y):
    return (box(x, y, 0.1, 0.45, 0.9, 1)
            or (y < 0.45 and ring(x, y, 0.5, 0.35, 0.17, 0.33))
            or box(x, y, 0.17, 0.35, 0.33, 0.45) or box(x, y, 0.67, 0.35, 0.83, 0.45))


def skip(x, y):
    return poly(x, y, [(0, 0.1), (0.5, 0.5), (0, 0.9)]) or poly(x, y, [(0.5, 0.1), (1, 0.5), (0.5, 0.9)])


def term(x, y):
    frame = box(x, y, 0, 0.05, 1, 0.95) and not box(x, y, 0.1, 0.15, 0.9, 0.85)
    arrow = poly(x, y, [(0.2, 0.25), (0.5, 0.48), (0.2, 0.72), (0.2, 0.58), (0.33, 0.48), (0.2, 0.39)])
    return frame or arrow or box(x, y, 0.52, 0.64, 0.8, 0.75)


def home(x, y):
    shape = poly(x, y, [(0.5, 0), (1, 0.45), (0, 0.45)]) or box(x, y, 0.15, 0.4, 0.85, 1)
    return shape and not box(x, y, 0.39, 0.66, 0.61, 1)


def book(x, y):
    page = [(0, 0.1), (0.28, 0.05), (0.45, 0.2), (0.45, 1), (0.28, 0.86), (0, 0.92)]
    return poly(x, y, page) or poly(x, y, [(1 - px, py) for px, py in page])   # right page = mirror


def gear(x, y):
    teeth = any(math.hypot(x - 0.5 - 0.39 * math.cos(i * math.pi / 4),
                           y - 0.5 - 0.39 * math.sin(i * math.pi / 4)) < 0.11 for i in range(8))
    return ring(x, y, 0.5, 0.5, 0.17, 0.36) or teeth


SHAPES = dict(star=star, lock=lock, skip=skip, term=term, home=home, book=book, gear=gear)
QUADRANTS = " ▘▝▀▖▌▞▛▗▚▐▜▄▙▟█"   # index = TL*1 + TR*2 + BL*4 + BR*8


def icon(name: str, color: str, cols: int = 8, rows: int | None = None) -> Text:
    """Draw an icon `cols` wide (default `cols // 2` tall) using 2x2 'pixels' per character."""
    shape, rows = SHAPES[name], rows or cols // 2
    lines = ("".join(
        QUADRANTS[sum(shape((c * 2 + dx + 0.5) / (cols * 2), (r * 2 + dy + 0.5) / (rows * 2)) << bit
                      for bit, (dx, dy) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]))]
        for c in range(cols)) for r in range(rows))
    return Text("\n".join(lines), style=color)
