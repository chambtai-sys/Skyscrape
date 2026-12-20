"""ASCII keyboard rendering with shift legends."""
from __future__ import annotations

from .layout import Layout

# Horizontal stagger per row, in characters.
_STAGGER = (0, 1, 2, 3)
KEY_W = 5  # inner width of one keycap cell


def _cell(key, layer: str) -> str:
    if layer == "shift":
        legend = key.shift
    elif layer == "both":
        legend = f"{key.shift}{key.base}" if key.shift != key.base.upper() \
            else key.base.upper()
    else:
        legend = key.base
    return legend.center(KEY_W)


def render(layout: Layout, layer: str = "base", ansi: bool = False) -> str:
    """Render the layout as an ASCII keyboard.

    layer: 'base', 'shift', or 'both' (shift+base in one cell).
    ansi: wrap the home row in ANSI bold/color escapes.
    """
    if layer not in ("base", "shift", "both"):
        raise ValueError(f"unknown layer {layer!r}")
    lines = []
    for r, row in enumerate(layout.rows):
        pad = " " * _STAGGER[r]
        top = pad + "┌" + "┬".join("─" * KEY_W for _ in row) + "┐"
        mid = pad + "│" + "│".join(_cell(k, layer) for k in row) + "│"
        bot = pad + "└" + "┴".join("─" * KEY_W for _ in row) + "┘"
        if ansi and r == 2:
            mid = "\033[1;36m" + mid + "\033[0m"
        lines.extend([top, mid, bot])
    return "\n".join(lines)
