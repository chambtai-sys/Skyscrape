import argparse
import sys
import os

from skyscrape.layout import KeyboardLayout, DEFAULT_QWERTY, DEFAULT_COLEMAK, DEFAULT_DVORAK
from skyscrape.view import draw_ansi_keyboard
from skyscrape.analyzer import analyze_layout
from skyscrape.compiler import compile_to_xkb, compile_to_kmonad, compile_to_macos, compile_to_qmk

ASCII_LOGO = r"""
     _______. __   ___  ____  _______.  ______ .______          ___      .______    _______
    /       ||  | /  /  \   \/       / /      ||   _  \        /   \     |   _  \  |   ____|
   |   (----`|  |/  /    \   \   (----`|  ,----'|  |_)  |      /  ^  \    |  |_)  | |  |__
    \   \    |     (      \   \   \    |  |     |      /      /  /_\  \   |   ___/  |   __|
.----)   |   |  |\  \ .----)   |   |   |  `----.|  |\  \----./  _____  \  |  |      |  |____
|_______/    |__| \__\|_______/ \___/   \______|| _| `._____/__/     \__\ | _|      |_______|

                       ========================================
                       *          SKYSCAPE KEYBOARD           *
                       *             BETA v0.1.0              *
                       ========================================
"""

def print_logo():
    print(ASCII_LOGO)

def main():
    parser = argparse.ArgumentParser(
        description="Skyscrape (Beta): Create, view, analyze, and compile custom keyboard layouts of your dreams!"
    )

    subparsers = parser.add_subparsers(dest="command", help="Skyscrape commands")

    # init command
    init_parser = subparsers.add_parser("init", help="Initialize a template keyboard layout file")
    init_parser.add_argument("name", help="Name of layout to generate")
    init_parser.add_argument("--type", choices=["qwerty", "colemak", "dvorak"], default="qwerty", help="Layout template type")
    init_parser.add_argument("-o", "--output", help="Output layout file path (default: layout_name.json)")

    # view command
    view_parser = subparsers.add_parser("view", help="Render layout visually as standard ANSI keymap ASCII")
    view_parser.add_argument("file", nargs="?", help="Layout file to load (supports JSON and simple text diagram). If not provided, loads standard QWERTY.")
    view_parser.add_argument("--preset", choices=["qwerty", "colemak", "dvorak"], help="Quickly view built-in layout presets")

    # analyze command
    analyze_parser = subparsers.add_parser("analyze", help="Calculate ergonomic metrics of the keyboard layout")
    analyze_parser.add_argument("file", nargs="?", help="Layout file to analyze. If omitted, analyzes QWERTY.")
    analyze_parser.add_argument("--preset", choices=["qwerty", "colemak", "dvorak"], help="Quickly analyze built-in layout presets")

    # compile command
    compile_parser = subparsers.add_parser("compile", help="Compile layout to operating systems or firmware layout configurations")
    compile_parser.add_argument("file", help="Layout file to compile")
    compile_parser.add_argument("-f", "--format", choices=["xkb", "kmonad", "macos", "qmk", "all"], default="all", help="Target output format")
    compile_parser.add_argument("-o", "--output-dir", default=".", help="Directory to save compiled configurations")

    # parser level options
    parser.add_argument("--logo", action="store_true", help="Print Skyscrape ASCII Logo with Beta Label")

    args = parser.parse_args()

    if args.logo or (len(sys.argv) == 1):
        print_logo()
        if len(sys.argv) == 1:
            parser.print_help()
        sys.exit(0)

    if not args.command:
        parser.print_help()
        sys.exit(0)

    # Executing subcommands
    if args.command == "init":
        if args.type == "colemak":
            preset = DEFAULT_COLEMAK
        elif args.type == "dvorak":
            preset = DEFAULT_DVORAK
        else:
            preset = DEFAULT_QWERTY

        preset_data = dict(preset)
        preset_data["name"] = args.name

        output_path = args.output or f"{args.name.lower().replace(' ', '_')}.json"

        kl = KeyboardLayout.load_from_dict(preset_data)
        kl.to_json(output_path)
        print(f"Successfully initialized keyboard layout templates at: {output_path}")

    elif args.command == "view":
        kl = None
        if args.preset:
            if args.preset == "colemak":
                kl = KeyboardLayout.load_from_dict(DEFAULT_COLEMAK)
            elif args.preset == "dvorak":
                kl = KeyboardLayout.load_from_dict(DEFAULT_DVORAK)
            else:
                kl = KeyboardLayout.load_from_dict(DEFAULT_QWERTY)
        elif args.file:
            kl = KeyboardLayout.load_from_file(args.file)
        else:
            kl = KeyboardLayout.load_from_dict(DEFAULT_QWERTY)

        print_logo()
        print(f"Layout: {kl.name} (by {kl.author})")
        if kl.description:
            print(f"Description: {kl.description}")
        print()
        print(draw_ansi_keyboard(kl))

    elif args.command == "analyze":
        kl = None
        if args.preset:
            if args.preset == "colemak":
                kl = KeyboardLayout.load_from_dict(DEFAULT_COLEMAK)
            elif args.preset == "dvorak":
                kl = KeyboardLayout.load_from_dict(DEFAULT_DVORAK)
            else:
                kl = KeyboardLayout.load_from_dict(DEFAULT_QWERTY)
        elif args.file:
            kl = KeyboardLayout.load_from_file(args.file)
        else:
            kl = KeyboardLayout.load_from_dict(DEFAULT_QWERTY)

        metrics = analyze_layout(kl)

        print_logo()
        print(f"Layout Analysis: {kl.name}")
        print("=" * 40)
        print(f"Average Finger Effort (Lower is better): {metrics['average_effort']:.3f}")
        print(f"Same-Finger Bigram (SFB) Rate:           {metrics['sfb_rate']:.3f}%")
        print("\nHand Balance:")
        print(f"  Left Hand:  {metrics['hand_balance']['Left']:.1f}%")
        print(f"  Right Hand: {metrics['hand_balance']['Right']:.1f}%")
        print("\nRow Distribution:")
        print(f"  Number Row: {metrics['row_distribution']['Number']:.1f}%")
        print(f"  Top Row:    {metrics['row_distribution']['Top']:.1f}%")
        print(f"  Home Row:   {metrics['row_distribution']['Home']:.1f}%")
        print(f"  Bottom Row: {metrics['row_distribution']['Bottom']:.1f}%")
        print("\nFinger Frequency Usage:")
        for finger, pct in sorted(metrics['finger_usage'].items(), key=lambda x: x[1], reverse=True):
            print(f"  {finger}: {pct:.1f}%")
        print("=" * 40)

    elif args.command == "compile":
        if not args.file or not os.path.exists(args.file):
            print(f"Error: layout file '{args.file}' not found.")
            sys.exit(1)

        kl = KeyboardLayout.load_from_file(args.file)
        os.makedirs(args.output_dir, exist_ok=True)

        base_name = kl.name.lower().replace(" ", "_")

        formats_to_compile = []
        if args.format == "all":
            formats_to_compile = ["xkb", "kmonad", "macos", "qmk"]
        else:
            formats_to_compile = [args.format]

        print_logo()
        print(f"Compiling Layout: {kl.name}")
        print("-" * 40)

        for fmt in formats_to_compile:
            if fmt == "xkb":
                out_path = os.path.join(args.output_dir, f"{base_name}.xkb")
                content = compile_to_xkb(kl)
                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(content)
                print(f" -> Compiled XKB layout to: {out_path}")
            elif fmt == "kmonad":
                out_path = os.path.join(args.output_dir, f"{base_name}.kbd")
                content = compile_to_kmonad(kl)
                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(content)
                print(f" -> Compiled KMonad configuration to: {out_path}")
            elif fmt == "macos":
                out_path = os.path.join(args.output_dir, f"{base_name}.keylayout")
                content = compile_to_macos(kl)
                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(content)
                print(f" -> Compiled macOS keylayout XML to: {out_path}")
            elif fmt == "qmk":
                out_path = os.path.join(args.output_dir, f"{base_name}_qmk.json")
                content = compile_to_qmk(kl)
                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(content)
                print(f" -> Compiled QMK JSON keymap to: {out_path}")
        print("-" * 40)
        print("Compilation Complete!")

if __name__ == "__main__":
    main()
