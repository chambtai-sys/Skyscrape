"""Built-in layout presets (shared with the PowerShell edition)."""
from __future__ import annotations

from .layout import Layout

_NUMBER = "`1234567890-="

_PRESET_ROWS = {
    "qwerty": (
        _NUMBER,
        "qwertyuiop[]\\",
        "asdfghjkl;'",
        "zxcvbnm,./",
    ),
    "colemak": (
        _NUMBER,
        "qwfpgjluy;[]\\",
        "arstdhneio'",
        "zxcvbkm,./",
    ),
    "dvorak": (
        _NUMBER,
        "',.pyfgcrl/=\\",
        "aoeuidhtns-",
        ";qjkxbmwvz",
    ),
    "workman": (
        _NUMBER,
        "qdrwbjfup;[]\\",
        "ashtgyneoi'",
        "zxmcvkl,./",
    ),
}

PRESET_DESCRIPTIONS = {
    "qwerty": "The classic typewriter layout.",
    "colemak": "Modern ergonomic layout keeping QWERTY shortcuts (Z/X/C/V).",
    "dvorak": "August Dvorak's 1936 home-row-focused layout.",
    "workman": "Ergonomic layout designed around finger strength.",
}

PRESETS = tuple(_PRESET_ROWS)


def preset_rows(name: str):
    key = name.strip().lower()
    if key not in _PRESET_ROWS:
        raise KeyError(
            f"unknown preset {name!r}; choose from {', '.join(PRESETS)}")
    return _PRESET_ROWS[key]


def get_preset(name: str) -> Layout:
    rows = preset_rows(name)
    title = name.strip().capitalize()
    return Layout.from_rows(
        title, rows, description=PRESET_DESCRIPTIONS[name.strip().lower()])
