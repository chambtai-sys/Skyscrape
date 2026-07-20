# Skyscrape (Beta)

```text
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
```

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)

**Skyscrape** is a powerful, user-friendly CLI tool for designing, visualizing, analyzing, and compiling the keyboard layouts of your dreams. Whether you're an ergonomics enthusiast, a modern layouts researcher, or a firmware engineer wanting custom configurations for QMK or KMonad, Skyscrape gives you the ultimate workspace to build high-performance keyboard maps.

---

## 🚀 Features

- **Multi-Format Input**: Define your keyboard layouts using clean, structured JSON or simple, lightweight visual text files.
- **Beautiful ASCII Previews**: Render layouts directly in your terminal in physical keyboard outlines (ANSI) including shift/unshift legends.
- **Advanced Ergonomics Metrics**:
  - **Average Finger Effort**: Distance/weight metrics based on modern ergonomic research.
  - **Same-Finger Bigrams (SFBs)**: Calculates percentage of consecutive keys typed using the same finger over standard corpora.
  - **Hand Balance & Row Distribution**: Visualizes percentages of typing load on Left/Right hands and Home/Top/Bottom/Number rows.
- **Target Compilers**: Export your custom creations instantly into multiple OS mappings and keyboard firmware configurations:
  - 🐧 **Linux XKB**: Standard alphanumeric symbols configs.
  - 💻 **KMonad (`.kbd`)**: Cross-platform advanced keyboard daemon mapping.
  - 🍎 **macOS `.keylayout` XML**: Standard system layouts bundle.
  - ⌨️ **QMK Firmware JSON**: Standard keyboard configuration file format.

---

## 🛠️ Installation

Clone the repository and install it using Python:

```bash
git clone https://github.com/Perseu/skyscrape.git
cd skyscrape
pip install .
```

---

## 📖 Command Line Usage

Once installed, use the `skyscrape` command from anywhere, or invoke via python module run:

```bash
python -m skyscrape.cli [command]
```

### 1. View Layout
Render custom layouts or built-in presets (Qwerty, Colemak, Dvorak):
```bash
skyscrape view --preset colemak
```

### 2. Analyze Ergonomics
Calculate movement metrics and Same-Finger Bigram (SFB) rates against a standard English corpus:
```bash
skyscrape analyze --preset colemak
```

### 3. Initialize Custom Layout Template
Generate a JSON template file to build your own layout:
```bash
skyscrape init "My Dream Layout" --type colemak
```

### 4. Compile layout to target platforms
Compile your layout JSON to Linux, macOS, QMK, and KMonad configurations:
```bash
skyscrape compile my_dream_layout.json --format all --output-dir dist/
```

---

## 📂 Layout Specification Format

Skyscrape layouts are simple to edit. Here is an example of the visual text specification:

```text
Name: Minimalist Layout
Author: Jane Doe
Description: A highly ergonomic layout with ZXCV placement preserved.

Normal:
 ` 1 2 3 4 5 6 7 8 9 0 - =
 q w f p g j l u y ; [ ] \
 a r s t d h n e i o '
 z x c v b k m , . /

Shift:
 ~ ! @ # $ % ^ & * ( ) _ +
 Q W F P G J L U Y : { } |
 A R S T D H N E I O "
 Z X C V B K M < > ?
```

To view or analyze this visual format directly, just run:
```bash
skyscrape view minimalist_layout.txt
```

---

## 📄 License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for more information. Copyright © 2026 Perseu.
