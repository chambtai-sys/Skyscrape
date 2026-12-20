"""Ergonomics analysis: finger effort, same-finger bigrams, balance.

The model is intentionally simplified and documented: each key position
has a row weight and a finger weight; effort is their product, averaged
over a corpus. It is good for comparing layouts, not a medical claim.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

from .layout import Layout, ROW_NAMES

# Finger per column, per row (standard touch-typing assignment).
# L/R hand, finger: pinky, ring, middle, index.
_FINGERS = (
    ("LP", "LP", "LR", "LM", "LI", "LI", "RI", "RI", "RM", "RR",
     "RP", "RP", "RP"),
    ("LP", "LR", "LM", "LI", "LI", "RI", "RI", "RM", "RR", "RP",
     "RP", "RP", "RP"),
    ("LP", "LR", "LM", "LI", "LI", "RI", "RI", "RM", "RR", "RP", "RP"),
    ("LP", "LR", "LM", "LI", "LI", "RI", "RI", "RM", "RR", "RP"),
)
_ROW_WEIGHT = (2.4, 1.6, 1.0, 1.9)          # number, top, home, bottom
_FINGER_WEIGHT = {"P": 1.5, "R": 1.2, "M": 1.05, "I": 1.0}
_SHIFT_PENALTY = 1.35

SAMPLE_CORPUS = """\
The quick brown fox jumps over the lazy dog. Programming is the art of
telling another human what one wants the computer to do. Good design is
as little design as possible. We shape our tools and thereafter our
tools shape us. A keyboard is a small city: every key a building, every
finger a traveler, and the home row the avenue where most of life
happens. When the layout fits the hand, words arrive before thought
has finished forming them, and the writer forgets the machine entirely.
Simplicity is the soul of efficiency, and clarity beats cleverness in
every system that people must maintain together over many years.
"""


def finger_of(row: int, col: int) -> str:
    return _FINGERS[row][col]


def effort_of(row: int, col: int, shifted: bool = False) -> float:
    finger = _FINGERS[row][col]
    effort = _ROW_WEIGHT[row] * _FINGER_WEIGHT[finger[1]]
    return effort * _SHIFT_PENALTY if shifted else effort


@dataclass
class Analysis:
    layout_name: str
    chars: int
    matched: int
    effort: float                 # mean effort per matched char
    sfb_percent: float            # same-finger bigram %
    left_percent: float
    right_percent: float
    row_percent: dict = field(default_factory=dict)
    finger_percent: dict = field(default_factory=dict)
    top_keys: list = field(default_factory=list)

    def summary(self) -> str:
        rows = "  ".join(
            f"{name} {self.row_percent.get(name, 0):.1f}%"
            for name in ROW_NAMES)
        top = " ".join(f"{k}:{n}" for k, n in self.top_keys[:8])
        return (
            f"{self.layout_name}\n"
            f"  effort/char   {self.effort:.3f}\n"
            f"  same-finger   {self.sfb_percent:.2f}% of bigrams\n"
            f"  hand balance  L {self.left_percent:.1f}% / "
            f"R {self.right_percent:.1f}%\n"
            f"  rows          {rows}\n"
            f"  matched       {self.matched}/{self.chars} chars\n"
            f"  top keys      {top}"
        )


def analyze(layout: Layout, corpus: str = SAMPLE_CORPUS) -> Analysis:
    positions = {}
    for r, c, key in layout.keys():
        positions.setdefault(key.base, (r, c, False))
        positions.setdefault(key.shift, (r, c, True))

    total_effort = 0.0
    matched = 0
    hands = Counter()
    rows = Counter()
    fingers = Counter()
    key_counts = Counter()
    sequence = []  # (finger, base) for matched non-space chars
    for ch in corpus:
        if ch.isspace():
            sequence.append(None)
            continue
        hit = positions.get(ch)
        if hit is None and ch.isupper():
            hit = positions.get(ch.lower())
            if hit:
                hit = (hit[0], hit[1], True)
        if hit is None:
            sequence.append(None)
            continue
        r, c, shifted = hit
        matched += 1
        total_effort += effort_of(r, c, shifted)
        finger = _FINGERS[r][c]
        hands[finger[0]] += 1
        rows[ROW_NAMES[r]] += 1
        fingers[finger] += 1
        key_counts[layout.rows[r][c].base] += 1
        sequence.append((finger, layout.rows[r][c].base))

    bigrams = sfb = 0
    for a, b in zip(sequence, sequence[1:]):
        if a and b:
            bigrams += 1
            if a[0] == b[0] and a[1] != b[1]:
                sfb += 1

    pct = (lambda n: 100.0 * n / matched) if matched else (lambda n: 0.0)
    return Analysis(
        layout_name=layout.name,
        chars=len(corpus),
        matched=matched,
        effort=total_effort / matched if matched else 0.0,
        sfb_percent=100.0 * sfb / bigrams if bigrams else 0.0,
        left_percent=pct(hands["L"]),
        right_percent=pct(hands["R"]),
        row_percent={name: pct(rows[name]) for name in ROW_NAMES},
        finger_percent={f: pct(n) for f, n in sorted(fingers.items())},
        top_keys=key_counts.most_common(10),
    )


def compare(a: Layout, b: Layout, corpus: str = SAMPLE_CORPUS) -> str:
    """Side-by-side comparison table; lower effort/SFB wins."""
    ra, rb = analyze(a, corpus), analyze(b, corpus)

    def mark(x, y, lower_better=True):
        if abs(x - y) < 1e-9:
            return " "
        better = x < y if lower_better else x > y
        return "◀" if better else " "

    lines = [
        f"{'metric':<16}{ra.layout_name:>14} {rb.layout_name:>14}",
        f"{'effort/char':<16}{ra.effort:>13.3f}{mark(ra.effort, rb.effort)}"
        f"{rb.effort:>13.3f}{mark(rb.effort, ra.effort)}",
        f"{'same-finger %':<16}{ra.sfb_percent:>13.2f}"
        f"{mark(ra.sfb_percent, rb.sfb_percent)}"
        f"{rb.sfb_percent:>13.2f}{mark(rb.sfb_percent, ra.sfb_percent)}",
        f"{'home row %':<16}{ra.row_percent['home']:>13.1f}"
        f"{mark(ra.row_percent['home'], rb.row_percent['home'], False)}"
        f"{rb.row_percent['home']:>13.1f}"
        f"{mark(rb.row_percent['home'], ra.row_percent['home'], False)}",
        f"{'left hand %':<16}{ra.left_percent:>13.1f} "
        f"{rb.left_percent:>13.1f} ",
    ]
    return "\n".join(lines)
