"""Layout model, JSON + visual-text parsing, validation.

A layout is 4 rows (number, top, home, bottom) of ANSI keys. Each key has
a ``base`` legend and an optional ``shift`` legend (derived when omitted).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

ROW_LENGTHS = (13, 13, 11, 10)
ROW_NAMES = ("number", "top", "home", "bottom")

SHIFT_MAP = {
    "`": "~", "1": "!", "2": "@", "3": "#", "4": "$", "5": "%",
    "6": "^", "7": "&", "8": "*", "9": "(", "0": ")", "-": "_",
    "=": "+", "[": "{", "]": "}", "\\": "|", ";": ":", "'": '"',
    ",": "<", ".": ">", "/": "?",
}


class LayoutError(ValueError):
    """Raised when a layout file cannot be parsed or is invalid."""


def default_shift(base: str) -> str:
    if len(base) == 1 and base.isalpha():
        return base.upper()
    return SHIFT_MAP.get(base, base)


@dataclass(frozen=True)
class Key:
    base: str
    shift: str = ""

    def __post_init__(self):
        if not self.base:
            raise LayoutError("key with empty base legend")
        if not self.shift:
            object.__setattr__(self, "shift", default_shift(self.base))

    @classmethod
    def from_value(cls, value) -> "Key":
        if isinstance(value, str):
            return cls(value)
        if isinstance(value, (list, tuple)):
            if len(value) == 1:
                return cls(value[0])
            if len(value) == 2:
                return cls(value[0], value[1])
            raise LayoutError(f"key list must have 1-2 items: {value!r}")
        if isinstance(value, dict):
            if "base" not in value:
                raise LayoutError(f"key object missing 'base': {value!r}")
            return cls(str(value["base"]), str(value.get("shift", "")))
        raise LayoutError(f"unsupported key value: {value!r}")

    def to_dict(self) -> dict:
        return {"base": self.base, "shift": self.shift}


@dataclass
class Layout:
    name: str
    rows: list  # list[list[Key]]
    author: str = ""
    description: str = ""

    def __post_init__(self):
        if len(self.rows) != 4:
            raise LayoutError(
                f"layout {self.name!r} must have 4 rows, got {len(self.rows)}")
        for i, (row, expected) in enumerate(zip(self.rows, ROW_LENGTHS)):
            if len(row) != expected:
                raise LayoutError(
                    f"row {ROW_NAMES[i]} must have {expected} keys, "
                    f"got {len(row)}")

    # -- construction -----------------------------------------------------
    @classmethod
    def from_rows(cls, name, row_strings, author="", description=""):
        """Build from 4 strings of base legends, e.g. 'qwertyuiop[]\\\\'."""
        rows = [[Key(ch) for ch in row] for row in row_strings]
        return cls(name, rows, author, description)

    @classmethod
    def from_dict(cls, data: dict) -> "Layout":
        if not isinstance(data, dict) or "rows" not in data:
            raise LayoutError("layout JSON must be an object with 'rows'")
        rows = [[Key.from_value(v) for v in row] for row in data["rows"]]
        return cls(
            name=str(data.get("name", "Untitled")),
            rows=rows,
            author=str(data.get("author", "")),
            description=str(data.get("description", "")),
        )

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "author": self.author,
            "description": self.description,
            "rows": [[k.to_dict() for k in row] for row in self.rows],
        }

    def to_json(self, indent=2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    # -- queries ----------------------------------------------------------
    def keys(self):
        """Yield (row_index, col_index, Key)."""
        for r, row in enumerate(self.rows):
            for c, key in enumerate(row):
                yield r, c, key

    def find(self, legend: str):
        """Return (row, col) of the key producing legend, or None."""
        for r, c, key in self.keys():
            if key.base == legend or key.shift == legend:
                return r, c
        return None

    def base_string(self, row: int) -> str:
        return "".join(k.base for k in self.rows[row])

    def validate(self) -> list:
        """Return human-readable warnings (duplicates, missing letters)."""
        warnings = []
        seen = {}
        for r, c, key in self.keys():
            # Dvorak legitimately repeats - and = across rows; only
            # warn about duplicated letters/digits.
            if key.base in seen and key.base.isalnum():
                warnings.append(
                    f"duplicate key {key.base!r} at {ROW_NAMES[r]}[{c}] "
                    f"(first at {seen[key.base]})")
            else:
                seen[key.base] = f"{ROW_NAMES[r]}[{c}]"
        import string
        missing = [ch for ch in string.ascii_lowercase if ch not in seen]
        if missing:
            warnings.append("missing letters: " + " ".join(missing))
        return warnings


def parse_visual(text: str, name: str = "Untitled") -> Layout:
    """Parse the visual text format.

    One row per line, keys separated by spaces. A token is ``base`` or
    ``base/shift`` (e.g. ``1/!``). Lines starting with ``#`` are comments;
    ``# name: Foo`` sets the layout name.
    """
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            if line.lower().startswith("# name:"):
                name = line.split(":", 1)[1].strip() or name
            continue
        row = []
        for token in line.split():
            if "/" in token and len(token) >= 3 and token != "/":
                base, shift = token.split("/", 1)
                row.append(Key(base, shift))
            else:
                row.append(Key(token))
        rows.append(row)
    if not rows:
        raise LayoutError("no layout rows found in visual text")
    return Layout(name, rows)


def load_layout(path) -> Layout:
    """Load a layout from a .json or .txt (visual) file."""
    p = Path(path)
    if not p.exists():
        raise LayoutError(f"layout file not found: {path}")
    text = p.read_text(encoding="utf-8")
    if p.suffix.lower() == ".json":
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise LayoutError(f"invalid JSON in {path}: {exc}") from exc
        return Layout.from_dict(data)
    return parse_visual(text, name=p.stem)
