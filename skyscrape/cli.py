"""Skyscrape command-line interface."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import LOGO, __version__
from .analyze import SAMPLE_CORPUS, analyze, compare
from .compile import EXTENSIONS, FORMATS, compile_layout
from .layout import LayoutError, load_layout
from .presets import PRESETS, PRESET_DESCRIPTIONS, get_preset
from .render import render


def _resolve(name_or_path: str):
    """A preset name or a path to a .json/.txt layout file."""
    if name_or_path.lower() in PRESETS:
        return get_preset(name_or_path)
    return load_layout(name_or_path)


def _warn(layout) -> None:
    for warning in layout.validate():
        print(f"warning: {warning}", file=sys.stderr)


def cmd_presets(_args) -> int:
    for name in PRESETS:
        print(f"{name:<10} {PRESET_DESCRIPTIONS[name]}")
    return 0


def cmd_view(args) -> int:
    layout = _resolve(args.layout)
    _warn(layout)
    if args.banner:
        print(LOGO)
        print()
    print(f"{layout.name}" + (f" — {layout.description}"
                              if layout.description else ""))
    print(render(layout, layer=args.layer, ansi=args.ansi))
    return 0


def cmd_analyze(args) -> int:
    layout = _resolve(args.layout)
    _warn(layout)
    corpus = SAMPLE_CORPUS
    if args.corpus:
        corpus = Path(args.corpus).read_text(encoding="utf-8")
    print(analyze(layout, corpus).summary())
    return 0


def cmd_compare(args) -> int:
    a, b = _resolve(args.a), _resolve(args.b)
    corpus = SAMPLE_CORPUS
    if args.corpus:
        corpus = Path(args.corpus).read_text(encoding="utf-8")
    print(compare(a, b, corpus))
    return 0


def cmd_init(args) -> int:
    layout = get_preset(args.from_preset)
    layout.name = args.name
    out = Path(args.out or f"{args.name.lower().replace(' ', '-')}.json")
    if out.exists() and not args.force:
        print(f"error: {out} exists (use --force)", file=sys.stderr)
        return 1
    out.write_text(layout.to_json() + "\n", encoding="utf-8")
    print(f"wrote {out} (based on {args.from_preset})")
    return 0


def cmd_compile(args) -> int:
    layout = _resolve(args.layout)
    _warn(layout)
    text = compile_layout(layout, args.format)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"wrote {args.out} ({args.format})")
    else:
        sys.stdout.write(text)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="skyscrape",
        description="Design your keyboard like a skyline. "
                    "View, analyze and compile keyboard layouts.")
    parser.add_argument("--version", action="version",
                        version=f"skyscrape {__version__}")
    parser.add_argument("--banner", action="store_true",
                        help="print the Skyscrape skyline logo")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("presets", help="list built-in layouts")
    p.set_defaults(func=cmd_presets)

    p = sub.add_parser("view", help="render a layout as ASCII keys")
    p.add_argument("layout", help="preset name or .json/.txt file")
    p.add_argument("--layer", choices=("base", "shift", "both"),
                   default="base")
    p.add_argument("--ansi", action="store_true",
                   help="highlight the home row with ANSI color")
    p.add_argument("--banner", action="store_true",
                   help="print the skyline logo first")
    p.set_defaults(func=cmd_view)

    p = sub.add_parser("analyze", help="ergonomics report for a layout")
    p.add_argument("layout")
    p.add_argument("--corpus", help="text file to analyze against")
    p.set_defaults(func=cmd_analyze)

    p = sub.add_parser("compare", help="compare two layouts side by side")
    p.add_argument("a")
    p.add_argument("b")
    p.add_argument("--corpus", help="text file to analyze against")
    p.set_defaults(func=cmd_compare)

    p = sub.add_parser("init", help="start a new layout JSON from a preset")
    p.add_argument("name")
    p.add_argument("--from", dest="from_preset", default="qwerty",
                   choices=PRESETS)
    p.add_argument("--out")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("compile", help="compile a layout to a target format")
    p.add_argument("layout")
    p.add_argument("--format", "-f", required=True, choices=FORMATS)
    p.add_argument("--out", "-o",
                   help=f"output file (suggested extension per format: "
                        f"{EXTENSIONS})")
    p.set_defaults(func=cmd_compile)
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if getattr(args, "banner", False) and not getattr(args, "command", None):
        print(LOGO)
        print(f"\nskyscrape {__version__}")
        return 0
    if not getattr(args, "command", None):
        print(LOGO)
        print()
        parser.print_help()
        return 0
    try:
        return args.func(args)
    except (LayoutError, KeyError, ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
