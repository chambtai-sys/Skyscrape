import sys

def draw_ansi_keyboard(layout):
    """
    Renders an ANSI keyboard layout as a beautiful, clean ASCII CLI art representation.
    We show both 'normal' and 'shift' layers merged nicely in keyboard blocks.
    Row 0: 13 keys (number row) + Backspace
    Row 1: Tab + 13 keys
    Row 2: CapsLock + 11 keys + Enter
    Row 3: Shift + 10 keys + Shift
    Row 4: Spacebar / Modifiers
    """
    normal_layers = layout.layers.get("normal", [])
    shift_layers = layout.layers.get("shift", [])

    # Ensure we have standard rows
    while len(normal_layers) < 4:
        normal_layers.append([])
    while len(shift_layers) < 4:
        shift_layers.append([])

    # Fill default / missing keys with spaces
    def get_key_char(layer, r, c, fallback=" "):
        try:
            if c < len(layer[r]):
                val = layer[r][c]
                return val if val is not None else fallback
            return fallback
        except IndexError:
            return fallback

    # Format per key:
    # +-----+
    # | S   |
    # |   N |
    # +-----+
    def key_cell(normal, shift):
        s = shift[:1] if shift else " "
        n = normal[:1] if normal else " "
        # Format backslash/special characters beautifully to not break layouts
        if s == "\\":
            s = "\\"
        if n == "\\":
            n = "\\"
        return [f"| {s}   ", f"|   {n} "]

    lines = []

    # Row 0: 13 regular keys + Backspace
    r0_top =  "+" + "-----+" * 13 + "---------+"
    r0_mid1 = ""
    r0_mid2 = ""
    for col in range(13):
        n = get_key_char(normal_layers, 0, col, " ")
        s = get_key_char(shift_layers, 0, col, " ")
        cell = key_cell(n, s)
        r0_mid1 += cell[0]
        r0_mid2 += cell[1]
    r0_mid1 += "| BACKSP  |"
    r0_mid2 += "|    <--- |"
    r0_bot =  "+" + "-----+" * 13 + "---------+"

    lines.append(r0_top)
    lines.append(r0_mid1)
    lines.append(r0_mid2)
    lines.append(r0_bot)

    # Row 1: Tab (8 chars) + 13 keys
    r1_mid1 = "| TAB  "
    r1_mid2 = "| |--| "
    for col in range(13):
        n = get_key_char(normal_layers, 1, col, " ")
        s = get_key_char(shift_layers, 1, col, " ")
        cell = key_cell(n, s)
        r1_mid1 += cell[0]
        r1_mid2 += cell[1]
    r1_mid1 += "|"
    r1_mid2 += "|"
    r1_bot =  "+------" + "+-----" * 13 + "+"

    lines.append(r1_mid1)
    lines.append(r1_mid2)
    lines.append(r1_bot)

    # Row 2: Caps + 11 keys + Enter
    r2_mid1 = "| CAPS LOCK "
    r2_mid2 = "| [A]       "
    for col in range(11):
        n = get_key_char(normal_layers, 2, col, " ")
        s = get_key_char(shift_layers, 2, col, " ")
        cell = key_cell(n, s)
        r2_mid1 += cell[0]
        r2_mid2 += cell[1]
    # Enter key:
    r2_mid1 += "| ENTER     |"
    r2_mid2 += "| <---'     |"
    r2_bot =  "+-----------" + "+-----" * 11 + "+-----------+"

    lines.append(r2_mid1)
    lines.append(r2_mid2)
    lines.append(r2_bot)

    # Row 3: LShift + 10 keys + RShift
    r3_mid1 = "| LSHIFT       "
    r3_mid2 = "| ^            "
    for col in range(10):
        n = get_key_char(normal_layers, 3, col, " ")
        s = get_key_char(shift_layers, 3, col, " ")
        cell = key_cell(n, s)
        r3_mid1 += cell[0]
        r3_mid2 += cell[1]
    r3_mid1 += "| RSHIFT       |"
    r3_mid2 += "| ^            |"
    r3_bot =  "+--------------" + "+-----" * 10 + "+--------------+"

    lines.append(r3_mid1)
    lines.append(r3_mid2)
    lines.append(r3_bot)

    # Row 4: Modifiers & Space
    r4_mid1 = "| CTRL   | WIN    | ALT    | " + " " * 30 + " | ALT    | WIN    | MENU   | CTRL   |"
    r4_mid2 = "| [^]    | [O]    | [/]    | " + "_" * 30 + " | [/]    | [O]    | [=]    | [^]    |"
    r4_bot =  "+--------+--------+--------+-" + "-" * 30 + "-+--------+--------+--------+--------+"

    lines.append(r4_mid1)
    lines.append(r4_mid2)
    lines.append(r4_bot)

    return "\n".join(lines)
