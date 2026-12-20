"""Skyscrape — design your keyboard like a skyline.

A zero-dependency keyboard layout designer: view, analyze and compile
layouts for Linux (XKB, KMonad), macOS (.keylayout), QMK and Windows
(.reg / .klc). The PowerShell edition lives in ``powershell/``.
"""

__version__ = "2.0.0"

LOGO = """\
               ╷               ╷
              ▄▄▄             ▄▄▄
      ▄▄▄     █░█     ▄▄▄     █░█
      █░█ ▄▄▄ █░█ ▄▄▄ █░█     █░█ ▄▄▄
  ▄▄▄ █░█ █░█ █░█ █░█ █░█ ▄▄▄ █░█ █░█
  █░█ █░█ █░█ █░█ █░█ █░█ █░█ █░█ █░█
  ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀
┌───┬───┬───┬───┬───┬───┬───┬───┬───┐
│ S │ K │ Y │ S │ C │ R │ A │ P │ E │
└───┴───┴───┴───┴───┴───┴───┴───┴───┘
   design your keyboard like a skyline"""

from .layout import Key, Layout, LayoutError, load_layout, parse_visual
from .presets import PRESETS, get_preset
from .render import render
from .analyze import Analysis, analyze, compare
from .compile import compile_layout, FORMATS

__all__ = [
    "__version__", "LOGO", "Key", "Layout", "LayoutError", "load_layout",
    "parse_visual", "PRESETS", "get_preset", "render", "Analysis",
    "analyze", "compare", "compile_layout", "FORMATS",
]
