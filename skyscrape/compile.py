"""Compilers: XKB, KMonad, macOS keylayout, QMK, Windows .reg/.klc."""
from __future__ import annotations

import json
import struct
import xml.sax.saxutils as xml

from .layout import Layout
from .presets import get_preset

FORMATS = ("xkb", "kmonad", "keylayout", "qmk", "reg", "klc", "json")
EXTENSIONS = {"xkb": ".xkb", "kmonad": ".kbd", "keylayout": ".keylayout",
              "qmk": ".json", "reg": ".reg", "klc": ".klc", "json": ".json"}

_XKB_CODES = (
    ["TLDE"] + [f"AE{i:02d}" for i in range(1, 13)],
    [f"AD{i:02d}" for i in range(1, 13)] + ["BKSL"],
    [f"AC{i:02d}" for i in range(1, 12)],
    [f"AB{i:02d}" for i in range(1, 11)],
)
# PS/2 set-1 scancodes per position.
_SCANCODES = (
    [0x29, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, 0x09, 0x0A,
     0x0B, 0x0C, 0x0D],
    [0x10, 0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17, 0x18, 0x19,
     0x1A, 0x1B, 0x2B],
    [0x1E, 0x1F, 0x20, 0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27, 0x28],
    [0x2C, 0x2D, 0x2E, 0x2F, 0x30, 0x31, 0x32, 0x33, 0x34, 0x35],
)
# macOS virtual keycodes per position.
_MAC_CODES = (
    [50, 18, 19, 20, 21, 23, 22, 26, 28, 25, 29, 27, 24],
    [12, 13, 14, 15, 17, 16, 32, 34, 31, 35, 33, 30, 42],
    [0, 1, 2, 3, 5, 4, 38, 40, 37, 41, 39],
    [6, 7, 8, 9, 11, 45, 46, 43, 47, 44],
)

_KEYSYM = {
    "`": "grave", "~": "asciitilde", "!": "exclam", "@": "at",
    "#": "numbersign", "$": "dollar", "%": "percent", "^": "asciicircum",
    "&": "ampersand", "*": "asterisk", "(": "parenleft", ")": "parenright",
    "-": "minus", "_": "underscore", "=": "equal", "+": "plus",
    "[": "bracketleft", "{": "braceleft", "]": "bracketright",
    "}": "braceright", "\\": "backslash", "|": "bar", ";": "semicolon",
    ":": "colon", "'": "apostrophe", '"': "quotedbl", ",": "comma",
    "<": "less", ".": "period", ">": "greater", "/": "slash",
    "?": "question", " ": "space",
}
_KMONAD = {
    "`": "grv", "-": "-", "=": "=", "[": "[", "]": "]", "\\": "\\",
    ";": ";", "'": "'", ",": ",", ".": ".", "/": "/",
}
_QMK = {
    "`": "KC_GRV", "-": "KC_MINS", "=": "KC_EQL", "[": "KC_LBRC",
    "]": "KC_RBRC", "\\": "KC_BSLS", ";": "KC_SCLN", "'": "KC_QUOT",
    ",": "KC_COMM", ".": "KC_DOT", "/": "KC_SLSH",
}


def _keysym(ch: str) -> str:
    return _KEYSYM.get(ch, ch)


def _slug(name: str) -> str:
    return "".join(c if c.isalnum() else "_" for c in name.lower()).strip("_")


def to_xkb(layout: Layout) -> str:
    lines = [
        f"// Skyscrape layout: {layout.name}",
        "partial alphanumeric_keys",
        f'xkb_symbols "{_slug(layout.name)}" {{',
        f'    name[Group1] = "{layout.name} (Skyscrape)";',
    ]
    for r, row in enumerate(layout.rows):
        for c, key in enumerate(row):
            lines.append(
                f"    key <{_XKB_CODES[r][c]}> {{ [ "
                f"{_keysym(key.base)}, {_keysym(key.shift)} ] }};")
    lines.append("};")
    return "\n".join(lines) + "\n"


def to_kmonad(layout: Layout) -> str:
    qwerty = get_preset("qwerty")
    src, layer = [], []
    for r in range(4):
        src.append(" ".join(
            _KMONAD.get(k.base, k.base) for k in qwerty.rows[r]))
        layer.append(" ".join(
            _KMONAD.get(k.base, k.base) for k in layout.rows[r]))
    return (
        f";; Skyscrape layout: {layout.name}\n"
        "(defcfg\n  input  (device-file \"/dev/input/by-id/CHANGE-ME\")\n"
        "  output (uinput-sink \"Skyscrape\")\n  fallthrough true)\n\n"
        "(defsrc\n  " + "\n  ".join(src) + ")\n\n"
        "(deflayer base\n  " + "\n  ".join(layer) + ")\n"
    )


def to_keylayout(layout: Layout) -> str:
    def keymap(index, attr):
        out = [f'    <keyMap index="{index}">']
        for r, row in enumerate(layout.rows):
            for c, key in enumerate(row):
                out.append(
                    f'      <key code="{_MAC_CODES[r][c]}" '
                    f'output="{xml.quoteattr(getattr(key, attr))[1:-1]}"/>')
        out.append("    </keyMap>")
        return out

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<!DOCTYPE keyboard SYSTEM '
        '"file://localhost/System/Library/DTDs/KeyboardLayout.dtd">',
        f'<keyboard group="126" id="-1000" name="{xml.escape(layout.name)}">',
        '  <layouts><layout first="0" last="0" mapSet="ANSI" '
        'modifiers="common"/></layouts>',
        '  <modifierMap id="common" defaultIndex="0">',
        '    <keyMapSelect mapIndex="0"><modifier keys=""/></keyMapSelect>',
        '    <keyMapSelect mapIndex="1">'
        '<modifier keys="anyShift"/></keyMapSelect>',
        "  </modifierMap>",
        '  <keyMapSet id="ANSI">',
    ]
    lines += keymap(0, "base")
    lines += keymap(1, "shift")
    lines += ["  </keyMapSet>", "</keyboard>"]
    return "\n".join(lines) + "\n"


def to_qmk(layout: Layout) -> str:
    rows = []
    for row in layout.rows:
        rows.append([
            _QMK.get(k.base, f"KC_{k.base.upper()}" if k.base.isalpha()
                     else f"KC_{k.base}")
            for k in row
        ])
    return json.dumps({
        "keyboard": "skyscrape/ansi",
        "keymap": _slug(layout.name),
        "layout": "LAYOUT_ansi",
        "layers": [rows],
    }, indent=2) + "\n"


def _remaps(layout: Layout):
    """(source_scancode, target_scancode) pairs vs QWERTY positions."""
    qwerty = get_preset("qwerty")
    home = {}
    for r, row in enumerate(qwerty.rows):
        for c, key in enumerate(row):
            home[key.base] = _SCANCODES[r][c]
    pairs = []
    for r, row in enumerate(layout.rows):
        for c, key in enumerate(row):
            src = _SCANCODES[r][c]
            dst = home.get(key.base)
            if dst is not None and dst != src:
                pairs.append((src, dst))
    return pairs


def to_reg(layout: Layout) -> str:
    """Windows Scancode Map .reg (needs admin + reboot; see README)."""
    pairs = _remaps(layout)
    blob = struct.pack("<II", 0, 0) + struct.pack("<I", len(pairs) + 1)
    for src, dst in pairs:
        blob += struct.pack("<HH", dst, src)
    blob += struct.pack("<I", 0)
    hexbytes = ",".join(f"{b:02x}" for b in blob)
    return (
        "Windows Registry Editor Version 5.00\n\n"
        f"; Skyscrape layout: {layout.name} "
        f"({len(pairs)} remapped keys)\n"
        "; Import as administrator, then sign out / reboot.\n"
        "[HKEY_LOCAL_MACHINE\\SYSTEM\\CurrentControlSet\\Control"
        "\\Keyboard Layout]\n"
        f'"Scancode Map"=hex:{hexbytes}\n'
    )


def to_klc(layout: Layout) -> str:
    """MSKLC .klc source (build with Microsoft Keyboard Layout Creator)."""
    lines = [
        f"KBD\t{_slug(layout.name)[:8]}\t\"{layout.name} (Skyscrape)\"",
        "",
        "SHIFTSTATE",
        "0\t// Column 4: Base",
        "1\t// Column 5: Shift",
        "",
        "LAYOUT",
        "// SC\tVK_\tCap\tBase\tShift",
    ]
    for r, row in enumerate(layout.rows):
        for c, key in enumerate(row):
            vk = key.base.upper() if key.base.isalpha() else "OEM"
            cap = "1" if key.base.isalpha() else "0"
            lines.append(
                f"{_SCANCODES[r][c]:02x}\t{vk}\t{cap}\t"
                f"{ord(key.base):04x}\t{ord(key.shift):04x}")
    lines += ["", "ENDKBD", ""]
    return "\n".join(lines)


_COMPILERS = {
    "xkb": to_xkb, "kmonad": to_kmonad, "keylayout": to_keylayout,
    "qmk": to_qmk, "reg": to_reg, "klc": to_klc,
    "json": lambda layout: layout.to_json() + "\n",
}


def compile_layout(layout: Layout, fmt: str) -> str:
    fmt = fmt.strip().lower().lstrip(".")
    if fmt not in _COMPILERS:
        raise ValueError(
            f"unknown format {fmt!r}; choose from {', '.join(FORMATS)}")
    return _COMPILERS[fmt](layout)
