import json

def compile_to_xkb(layout):
    """
    Compiles layout to standard Linux XKB file syntax.
    """
    name = layout.name.lower().replace(" ", "_")

    # We construct partial alphanumeric keys mapping
    # Standard mapping map QWERTY positions to custom symbols.
    # QWERTY standard key symbols code:
    # Row 0: TLDE, AE01, AE02, ... AE12
    # Row 1: AD01, AD02, ... AD12
    # Row 2: AC01, AC02, ... AC11
    # Row 3: AB01, AB02, ... AB10

    xkb_codes = [
        ["TLDE", "AE01", "AE02", "AE03", "AE04", "AE05", "AE06", "AE07", "AE08", "AE09", "AE10", "AE11", "AE12"],
        ["AD01", "AD02", "AD03", "AD04", "AD05", "AD06", "AD07", "AD08", "AD09", "AD10", "AD11", "AD12", "BKSL"],
        ["AC01", "AC02", "AC03", "AC04", "AC05", "AC06", "AC07", "AC08", "AC09", "AC10", "AC11"],
        ["AB01", "AB02", "AB03", "AB04", "AB05", "AB06", "AB07", "AB08", "AB09", "AB10"]
    ]

    # Helper maps special symbols to names XKB understands
    symbol_names = {
        "`": "grave", "~": "asciitilde",
        "1": "1", "!": "exclam",
        "2": "2", "@": "at",
        "3": "3", "#": "numbersign",
        "4": "4", "$": "dollar",
        "5": "5", "%": "percent",
        "6": "6", "^": "asciicircum",
        "7": "7", "&": "ampersand",
        "8": "8", "*": "asterisk",
        "9": "9", "(": "parenleft",
        "0": "0", ")": "parenright",
        "-": "minus", "_": "underscore",
        "=": "equal", "+": "plus",
        "[": "bracketleft", "{": "braceleft",
        "]": "bracketright", "}": "braceright",
        "\\": "backslash", "|": "bar",
        ";": "semicolon", ":": "colon",
        "'": "apostrophe", '"': "quotedbl",
        ",": "comma", "<": "less",
        ".": "period", ">": "greater",
        "/": "slash", "?": "question"
    }

    def get_sym(char):
        if char in symbol_names:
            return symbol_names[char]
        if char.isalpha():
            return char
        return char

    lines = []
    lines.append(f"// Skyscrape Generated XKB Layout: {layout.name}")
    lines.append(f"// Author: {layout.author}")
    if layout.description:
        lines.append(f"// {layout.description}")
    lines.append("")
    lines.append(f"partial alphanumeric_keys")
    lines.append(f'xkb_symbols "{name}" {{')
    lines.append(f'    name[Group1]= "{layout.name}";')
    lines.append("")

    for r_idx, row in enumerate(xkb_codes):
        for c_idx, code in enumerate(row):
            norm = layout.get_key("normal", r_idx, c_idx)
            shft = layout.get_key("shift", r_idx, c_idx)
            if norm is not None:
                n_sym = get_sym(norm)
                s_sym = get_sym(shft) if shft else "NoSymbol"
                lines.append(f"    key <{code}> {{ [ {n_sym}, {s_sym} ] }};")

    lines.append("};")
    return "\n".join(lines)


def compile_to_kmonad(layout):
    """
    Compiles layout to KMonad .kbd template file configuration.
    """
    lines = []
    lines.append(f";; Skyscrape Generated KMonad Layout: {layout.name}")
    lines.append(f";; Author: {layout.author}")
    lines.append("")
    lines.append("(defcfg")
    lines.append("  input  (device-file \"/dev/input/by-id/some-keyboard\")")
    lines.append("  output (uinput-sink \"Skyscrape KMonad Layout\")")
    lines.append(")")
    lines.append("")

    # We define the physical key references for standard ANSI
    lines.append("(defsrc")
    lines.append("  grv  1    2    3    4    5    6    7    8    9    0    -    =    bspc")
    lines.append("  tab  q    w    e    r    t    y    u    i    o    p    [    ]    \\")
    lines.append("  caps a    s    d    f    g    h    j    k    l    ;    '    ret")
    lines.append("  lsft z    x    c    v    b    n    m    ,    .    /    rsft")
    lines.append(")")
    lines.append("")

    lines.append(f"(deflayer {layout.name.lower().replace(' ', '_')}")

    # Map normal keys
    # Map layout characters to KMonad alias/symbols
    kmonad_symbols = {
        "`": "grv", "-": "-", "=": "=", "[": "[", "]": "]", "\\": "\\",
        ";": ";", "'": "'", ",": ",", ".": ".", "/": "/"
    }

    def k_key(char):
        if not char:
            return "_"
        if char in kmonad_symbols:
            return kmonad_symbols[char]
        return char.lower()

    # R0
    r0_keys = []
    for col in range(13):
        r0_keys.append(k_key(layout.get_key("normal", 0, col)))
    r0_keys.append("bspc")
    lines.append("  " + "  ".join(r0_keys))

    # R1
    r1_keys = ["tab"]
    for col in range(13):
        r1_keys.append(k_key(layout.get_key("normal", 1, col)))
    lines.append("  " + "  ".join(r1_keys))

    # R2
    r2_keys = ["caps"]
    for col in range(11):
        r2_keys.append(k_key(layout.get_key("normal", 2, col)))
    r2_keys.append("ret")
    lines.append("  " + "  ".join(r2_keys))

    # R3
    r3_keys = ["lsft"]
    for col in range(10):
        r3_keys.append(k_key(layout.get_key("normal", 3, col)))
    r3_keys.append("rsft")
    lines.append("  " + "  ".join(r3_keys))

    lines.append(")")
    return "\n".join(lines)


def compile_to_macos(layout):
    """
    Compiles layout to macOS .keylayout XML layout format.
    """
    name = layout.name
    xml = []
    xml.append('<?xml version="1.0" encoding="UTF-8"?>')
    xml.append('<!DOCTYPE keyboard SYSTEM "file://localhost/System/Library/DTDs/KeyboardLayout.dtd">')
    xml.append(f'<keyboard group="126" id="5000" name="{name}" max_index="1">')
    xml.append('  <layouts>')
    xml.append(f'    <layout first="0" last="0" mapIndex="0" modifiers="common_modifiers"/>')
    xml.append('  </layouts>')
    xml.append('  <modifierMap id="common_modifiers" defaultIndex="0">')
    xml.append('    <keyMapSelect mapIndex="0">')
    xml.append('      <modifier keys=""/>')
    xml.append('    </keyMapSelect>')
    xml.append('    <keyMapSelect mapIndex="1">')
    xml.append('      <modifier keys="shift"/>')
    xml.append('    </keyMapSelect>')
    xml.append('  </modifierMap>')
    xml.append('  <keyMapSet id="custom_keymap_set">')

    # Standard macOS Keycodes mappings (virtual keycodes):
    # Row 0
    # 50(`,~), 18(1), 19(2), 20(3), 21(4), 23(5), 22(6), 26(7), 28(8), 25(9), 29(0), 27(-), 24(=)
    # Row 1
    # 12(q), 13(w), 14(e), 15(r), 17(t), 16(y), 32(u), 34(i), 31(o), 35(p), 33([), 30(]), 42(\)
    # Row 2
    # 0(a), 1(s), 2(d), 3(f), 5(g), 4(h), 38(j), 40(k), 37(l), 41(;), 39(')
    # Row 3
    # 6(z), 7(x), 8(c), 9(v), 11(b), 45(n), 46(m), 43(,), 47(.), 44(/)

    macos_keycodes = [
        [50, 18, 19, 20, 21, 23, 22, 26, 28, 25, 29, 27, 24],
        [12, 13, 14, 15, 17, 16, 32, 34, 31, 35, 33, 30, 42],
        [0, 1, 2, 3, 5, 4, 38, 40, 37, 41, 39],
        [6, 7, 8, 9, 11, 45, 46, 43, 47, 44]
    ]

    for map_idx, layer_name in enumerate(["normal", "shift"]):
        xml.append(f'    <keyMap index="{map_idx}">')
        for r_idx, row in enumerate(macos_keycodes):
            for c_idx, code in enumerate(row):
                char = layout.get_key(layer_name, r_idx, c_idx)
                if char is not None:
                    # Escape XML entities
                    escaped = char.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("'", "&apos;")
                    xml.append(f'      <key code="{code}" output="{escaped}"/>')
        xml.append('    </keyMap>')

    xml.append('  </keyMapSet>')
    xml.append('</keyboard>')
    return "\n".join(xml)


def compile_to_qmk(layout):
    """
    Compiles layout to QMK JSON configuration file format.
    """
    # Standard layout alias mapping QWERTY key names in QMK format:
    # Row 0: KC_GRV, KC_1, KC_2, KC_3, KC_4, ... KC_EQL
    # Row 1: KC_TAB, KC_Q, KC_W, KC_E, ... KC_BSLS
    # Row 2: KC_CAPS, KC_A, KC_S, ... KC_ENT
    # Row 3: KC_LSFT, KC_Z, KC_X, ... KC_RSFT

    qmk_symbols = {
        "`": "KC_GRV", "1": "KC_1", "2": "KC_2", "3": "KC_3", "4": "KC_4",
        "5": "KC_5", "6": "KC_6", "7": "KC_7", "8": "KC_8", "9": "KC_9",
        "0": "KC_0", "-": "KC_MINS", "=": "KC_EQL",
        "[": "KC_LBRC", "]": "KC_RBRC", "\\": "KC_BSLS",
        ";": "KC_SCLN", "'": "KC_QUOT",
        ",": "KC_COMM", ".": "KC_DOT", "/": "KC_SLSH"
    }

    def get_qmk_key(char):
        if not char:
            return "KC_TRNS"
        if char.upper() in qmk_symbols:
            return qmk_symbols[char.upper()]
        if char in qmk_symbols:
            return qmk_symbols[char]
        if char.isalpha():
            return f"KC_{char.upper()}"
        return "KC_TRNS"

    qmk_layout = []

    # R0
    for col in range(13):
        qmk_layout.append(get_qmk_key(layout.get_key("normal", 0, col)))
    qmk_layout.append("KC_BSPC")

    # R1
    qmk_layout.append("KC_TAB")
    for col in range(13):
        qmk_layout.append(get_qmk_key(layout.get_key("normal", 1, col)))

    # R2
    qmk_layout.append("KC_CAPS")
    for col in range(11):
        qmk_layout.append(get_qmk_key(layout.get_key("normal", 2, col)))
    qmk_layout.append("KC_ENT")

    # R3
    qmk_layout.append("KC_LSFT")
    for col in range(10):
        qmk_layout.append(get_qmk_key(layout.get_key("normal", 3, col)))
    qmk_layout.append("KC_RSFT")

    # R4 (Space / Mods)
    qmk_layout.extend(["KC_LCTL", "KC_LGUI", "KC_LALT", "KC_SPC", "KC_RALT", "KC_RGUI", "KC_APP", "KC_RCTL"])

    qmk_json = {
        "keyboard": "handwired/skyscrape",
        "keymap": layout.name.lower().replace(" ", "_"),
        "layout": "LAYOUT_ansi",
        "layers": [
            qmk_layout
        ]
    }

    return json.dumps(qmk_json, indent=2)
