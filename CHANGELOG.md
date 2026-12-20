# Changelog

## 2.0.0 — stable 🎉

Skyscrape leaves beta and becomes one project in one repo.

### Merged
- **Skyscrape for PowerShell** moved into this repo under `powershell/`
  (interactive Base/Shift/AltGr editor, remap/swap, registry scancode
  apply, silent `-Preset`/`-ExportFormat`/`-OutPath` export to
  REG/KLC/PS1/JSON, PowerShell 5.1 + 7). The old
  *Skyscrape-for-PowerShell* repo is now a README pointing here.
- Shared presets (QWERTY, Colemak, Dvorak, **Workman**) across both
  editions, cross-checked by tests.

### New
- 🏙️ New skyline ASCII logo: towers over S-K-Y-S-C-R-A-P-E keycaps,
  in the README, Python banner and PowerShell banner.
- `compare` command: side-by-side ergonomics (effort, same-finger
  bigrams, home-row %, hand balance).
- Compilers for **Windows `.reg` and `.klc`** from the Python edition,
  alongside XKB, KMonad, macOS `.keylayout` and QMK JSON.
- Layout validation warnings (duplicate/missing letters), visual `.txt`
  layout format, `init` from any preset.
- Real test suites: 37 Python unittests + PowerShell assert tests,
  CI on Python 3.10/3.12 and Windows PowerShell.
- Wiki: Home, Getting Started, Layout Format, PowerShell, FAQ.

## Beta history (0.1.0 era)

- **Skyscrape (Python, beta)** — layout designer CLI: JSON/visual
  layouts, ASCII preview with shift legends, ergonomics (finger effort,
  same-finger bigrams, hand balance, row distribution),
  QWERTY/Colemak/Dvorak presets, compile to XKB/KMonad/keylayout/QMK.
  Commands: `view`, `analyze`, `init`, `compile`.
- **Skyscrape for PowerShell (beta)** — interactive console editor with
  Base/Shift/AltGr layers, remap/swap, registry scancode mapping,
  QWERTY/Colemak/Dvorak/Workman presets, export `.reg`/`.klc`/`.ps1`,
  silent CLI mode.

Both betas were built by Perseu with Jules (Google Labs). 2.0.0 is
Project P.J rescue #6/#7 — Peace, Jules 🖐😌
