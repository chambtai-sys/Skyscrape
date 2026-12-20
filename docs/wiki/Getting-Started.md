# Getting Started

## Python edition (3.10+, zero dependencies)

```bash
git clone https://github.com/chambtai-sys/Skyscrape
cd Skyscrape
python3 -m skyscrape presets
python3 -m skyscrape view colemak            # ASCII keyboard
python3 -m skyscrape view dvorak --layer both
python3 -m skyscrape analyze workman         # ergonomics report
python3 -m skyscrape compare qwerty colemak  # side by side
python3 -m skyscrape init "My Layout" --from colemak
python3 -m skyscrape compile colemak -f xkb -o colemak.xkb
```

Install the command with `pip install .`, then just `skyscrape ...`.

Analyze against your own text: `skyscrape analyze colemak --corpus notes.txt`.

## PowerShell edition

See [[PowerShell]].

## Tests

```bash
python3 -m unittest discover -s tests
pwsh -File powershell/Skyscrape.Tests.ps1
```
