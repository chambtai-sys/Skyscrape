# Skyscrape

```text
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
   design your keyboard like a skyline
```

**Skyscrape 2.0.0 — stable, out of beta 🎉**

A keyboard layout designer that lives in your terminal. View layouts as
ASCII keycaps, measure their ergonomics, and compile them for Linux,
macOS, QMK keyboards and Windows — from one layout file.

Skyscrape 2.0 **merges the two original projects into this one repo**:

- 🐍 **Python edition** (this folder) — CLI designer, analyzer, compilers
- 🪟 **PowerShell edition** ([`powershell/`](powershell/)) — interactive
  console editor with Base/Shift/AltGr layers, registry remapping and
  silent export. It used to live in the separate *Skyscrape-for-PowerShell*
  repo, which now just points here.

![Skyscrape view colemak](docs/screenshots/view-colemak.png)

## Trailer

[![Watch the trailer](docs/trailer-poster.jpg)](docs/trailer.mp4)

*Click the poster to watch — 29 seconds — rescues #6+#7, design your keyboard. Peace, Jules.*

## Quick start (Python)

Requires Python 3.10+, zero dependencies.

```bash
git clone https://github.com/chambtai-sys/Skyscrape
cd Skyscrape
python3 -m skyscrape presets
python3 -m skyscrape view colemak
python3 -m skyscrape analyze colemak
python3 -m skyscrape compare qwerty colemak
```

Or install the `skyscrape` command: `pip install .`

## Commands

| Command | What it does |
|---|---|
| `skyscrape presets` | List QWERTY, Colemak, Dvorak, Workman |
| `skyscrape view <layout>` | ASCII keyboard (`--layer base\|shift\|both`, `--ansi`, `--banner`) |
| `skyscrape analyze <layout>` | Effort/char, same-finger bigrams, hand balance, row distribution |
| `skyscrape compare <a> <b>` | Side-by-side ergonomics table |
| `skyscrape init <name> --from colemak` | Start your own layout JSON |
| `skyscrape compile <layout> -f <format>` | Compile to a target format |

`<layout>` is a preset name or a `.json` / `.txt` layout file
(see [Layout Format](docs/wiki/Layout-Format.md)).

## Compile matrix

| Format | Target | Notes |
|---|---|---|
| `xkb` | Linux XKB symbols | Drop into `/usr/share/X11/xkb/symbols/` |
| `kmonad` | KMonad `.kbd` | Set your device path in `defcfg` |
| `keylayout` | macOS `.keylayout` | Install in `~/Library/Keyboard Layouts/` |
| `qmk` | QMK keymap JSON | ANSI layout, adapt to your board |
| `reg` | Windows Scancode Map | Import as admin, reboot; remaps vs QWERTY |
| `klc` | MSKLC source | Build with Microsoft Keyboard Layout Creator |
| `json` | Skyscrape layout JSON | Round-trip / sharing |

```bash
python3 -m skyscrape compile colemak -f xkb -o colemak.xkb
python3 -m skyscrape compile examples/workman.json -f reg -o workman.reg
```

## PowerShell edition

Windows PowerShell 5.1 or PowerShell 7:

```powershell
cd powershell
.\Skyscrape.ps1                                  # interactive editor
.\Skyscrape.ps1 -Preset colemak -ExportFormat reg -OutPath colemak.reg
.\Skyscrape.ps1 -Preset workman -ApplyRegistry   # admin + reboot
```

Editor commands: `show`, `layer base|shift|altgr`, `preset <name>`,
`remap <at> <new>`, `swap <a> <b>`, `export reg|klc|ps1|json <path>`,
`apply`, `quit`. Presets are shared with the Python edition via
`powershell/presets.json` (cross-checked by the test suite).

## Ergonomics model

`analyze` scores a layout against a bundled English corpus (or your own
with `--corpus file.txt`): mean finger effort (row × finger weights,
shift penalty), same-finger bigram %, hand balance and row distribution.
It is a simplified model for *comparing* layouts, not a medical claim.
On the bundled corpus Colemak beats QWERTY on effort, same-finger
bigrams and home-row usage:

![Skyscrape compare](docs/screenshots/analyze-compare.png)

## Honest limits

- ANSI boards only (47 keys, 4 rows); no ISO/JIS, no split/ergo geometry.
- The Windows `.reg` scancode map remaps whole keys vs QWERTY and needs
  administrator rights + reboot; `.klc` needs MSKLC to build an installer.
- Ergonomics weights are a documented heuristic, not lab data.
- The PowerShell `.ps1` export is a text-translation emulator helper,
  not a system-wide keyboard hook.

## Tests

```bash
python3 -m unittest discover -s tests   # 37 tests
pwsh -File powershell/Skyscrape.Tests.ps1
```

## Credits

Skyscrape began as two beta projects built by Perseu with
[Jules](https://jules.google) (Google Labs' coding agent). Version 2.0.0
merges them into one stable release as part of **Project P.J — Peace,
Jules 🖐😌**, PawOps' revival of Jules-era projects. Peace, Jules —
the skyline stands. 🏙️

## License

[MIT](LICENSE)
