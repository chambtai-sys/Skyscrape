"""Skyscrape 2.0.0 test suite (unittest, zero dependencies)."""
import io
import json
import struct
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from skyscrape import LOGO, __version__, analyze, compare, compile_layout
from skyscrape.cli import main
from skyscrape.layout import Key, Layout, LayoutError, load_layout, parse_visual
from skyscrape.presets import PRESETS, get_preset
from skyscrape.render import render

ROOT = Path(__file__).resolve().parent.parent


class TestPresets(unittest.TestCase):
    def test_version(self):
        self.assertEqual(__version__, "2.0.0")

    def test_logo_spells_skyscrape(self):
        self.assertIn("│ S │ K │ Y │ S │ C │ R │ A │ P │ E │", LOGO)

    def test_all_presets_valid(self):
        self.assertEqual(set(PRESETS),
                         {"qwerty", "colemak", "dvorak", "workman"})
        for name in PRESETS:
            layout = get_preset(name)
            self.assertEqual([len(r) for r in layout.rows], [13, 13, 11, 10])
            self.assertEqual(layout.validate(), [], name)

    def test_preset_home_rows(self):
        self.assertEqual(get_preset("qwerty").base_string(2), "asdfghjkl;'")
        self.assertEqual(get_preset("colemak").base_string(2), "arstdhneio'")
        self.assertEqual(get_preset("dvorak").base_string(2), "aoeuidhtns-")
        self.assertEqual(get_preset("workman").base_string(2), "ashtgyneoi'")

    def test_unknown_preset(self):
        with self.assertRaises(KeyError):
            get_preset("azerty")

    def test_shift_derivation(self):
        self.assertEqual(Key("a").shift, "A")
        self.assertEqual(Key("1").shift, "!")
        self.assertEqual(Key(";").shift, ":")


class TestParsing(unittest.TestCase):
    def test_json_round_trip(self):
        layout = get_preset("colemak")
        clone = Layout.from_dict(json.loads(layout.to_json()))
        self.assertEqual(clone.base_string(1), layout.base_string(1))
        self.assertEqual(clone.rows[0][1].shift, "!")

    def test_visual_format(self):
        text = """\
# name: Tiny Test
` 1/! 2/@ 3/# 4/$ 5/% 6/^ 7/& 8/* 9/( 0/) -/_ =/+
q w e r t y u i o p [ ] \\
a s d f g h j k l ; '
z x c v b n m , . /
"""
        layout = parse_visual(text)
        self.assertEqual(layout.name, "Tiny Test")
        self.assertEqual(layout.rows[0][1].shift, "!")
        self.assertEqual(layout.base_string(2), "asdfghjkl;'")

    def test_load_example_files(self):
        for name in PRESETS:
            layout = load_layout(ROOT / "examples" / f"{name}.json")
            self.assertEqual(layout.name.lower(), name)

    def test_bad_row_length(self):
        with self.assertRaises(LayoutError):
            Layout.from_rows("Bad", ["abc"] * 4)

    def test_missing_file(self):
        with self.assertRaises(LayoutError):
            load_layout(ROOT / "examples" / "nope.json")

    def test_duplicate_warning(self):
        rows = [list(r) for r in
                ("`1234567890-=", "qwertyuiop[]\\", "asdfghjkl;'", "zxcvbnm,./")]
        rows[1][0] = "a"  # duplicate a, missing q
        layout = Layout.from_rows("Dup", ["".join(r) for r in rows])
        warnings = layout.validate()
        self.assertTrue(any("duplicate" in w for w in warnings))
        self.assertTrue(any("missing letters: q" in w for w in warnings))


class TestRender(unittest.TestCase):
    def test_render_contains_keys(self):
        out = render(get_preset("colemak"))
        self.assertIn("q", out)
        self.assertIn("┌", out)
        self.assertEqual(len(out.splitlines()), 12)

    def test_render_shift_layer(self):
        out = render(get_preset("qwerty"), layer="shift")
        self.assertIn("Q", out)
        self.assertIn("!", out)

    def test_render_both_layer(self):
        out = render(get_preset("qwerty"), layer="both")
        self.assertIn("!1", out)

    def test_render_bad_layer(self):
        with self.assertRaises(ValueError):
            render(get_preset("qwerty"), layer="altgr")


class TestAnalyze(unittest.TestCase):
    def test_colemak_beats_qwerty_effort(self):
        self.assertLess(analyze(get_preset("colemak")).effort,
                        analyze(get_preset("qwerty")).effort)

    def test_colemak_home_row_dominates(self):
        result = analyze(get_preset("colemak"))
        self.assertGreater(result.row_percent["home"], 60)
        self.assertGreater(result.row_percent["home"],
                           analyze(get_preset("qwerty")).row_percent["home"])

    def test_sfb_known_case(self):
        # 'de' on QWERTY: d and e are both left middle finger.
        result = analyze(get_preset("qwerty"), corpus="de de de")
        self.assertAlmostEqual(result.sfb_percent, 100.0)
        # Same key repeated is not a same-finger bigram.
        result = analyze(get_preset("qwerty"), corpus="ddd")
        self.assertEqual(result.sfb_percent, 0.0)

    def test_hand_balance_sums_100(self):
        result = analyze(get_preset("workman"))
        self.assertAlmostEqual(result.left_percent + result.right_percent, 100)

    def test_compare_table(self):
        out = compare(get_preset("qwerty"), get_preset("colemak"))
        self.assertIn("Qwerty", out)
        self.assertIn("Colemak", out)
        self.assertIn("effort/char", out)


class TestCompile(unittest.TestCase):
    def test_xkb(self):
        out = compile_layout(get_preset("colemak"), "xkb")
        self.assertIn('xkb_symbols "colemak"', out)
        self.assertIn("key <AD03> { [ f, F ] };", out)

    def test_kmonad(self):
        out = compile_layout(get_preset("dvorak"), "kmonad")
        self.assertIn("(defsrc", out)
        self.assertIn("(deflayer base", out)

    def test_keylayout_xml(self):
        out = compile_layout(get_preset("qwerty"), "keylayout")
        self.assertIn("<keyboard", out)
        self.assertIn('output="q"', out)
        self.assertIn('output="Q"', out)  # shift keyMap

    def test_qmk_json(self):
        data = json.loads(compile_layout(get_preset("workman"), "qmk"))
        self.assertEqual(data["keymap"], "workman")
        self.assertIn("KC_Q", data["layers"][0][1])

    def test_reg_scancode_map(self):
        out = compile_layout(get_preset("colemak"), "reg")
        self.assertIn('"Scancode Map"=hex:', out)
        hexpart = out.split("hex:")[1].strip()
        blob = bytes(int(b, 16) for b in hexpart.split(","))
        self.assertEqual(struct.unpack("<II", blob[:8]), (0, 0))
        count = struct.unpack("<I", blob[8:12])[0]
        self.assertGreater(count, 1)
        self.assertEqual(len(blob), 12 + (count - 1) * 4 + 4)

    def test_reg_qwerty_no_remaps(self):
        out = compile_layout(get_preset("qwerty"), "reg")
        self.assertIn("(0 remapped keys)", out)

    def test_klc(self):
        out = compile_layout(get_preset("colemak"), "klc")
        self.assertIn("ENDKBD", out)
        self.assertIn("LAYOUT", out)

    def test_unknown_format(self):
        with self.assertRaises(ValueError):
            compile_layout(get_preset("qwerty"), "exe")


class TestPowerShellParity(unittest.TestCase):
    def test_ps_presets_match_python(self):
        data = json.loads(
            (ROOT / "powershell" / "presets.json").read_text("utf-8"))
        self.assertEqual(set(data), set(PRESETS))
        for name in PRESETS:
            layout = get_preset(name)
            self.assertEqual(
                data[name],
                [layout.base_string(r) for r in range(4)], name)

    def test_ps_files_version_and_logo(self):
        module = (ROOT / "powershell" / "Skyscrape.psm1").read_text(
            "utf-8-sig")
        self.assertIn("2.0.0", module)
        self.assertIn("│ S │ K │ Y │ S │ C │ R │ A │ P │ E │", module)
        self.assertNotIn("beta", module.lower())
        manifest = (ROOT / "powershell" / "Skyscrape.psd1").read_text(
            "utf-8-sig")
        self.assertIn("ModuleVersion     = '2.0.0'", manifest)


class TestCli(unittest.TestCase):
    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_presets_command(self):
        code, out, _ = self.run_cli(["presets"])
        self.assertEqual(code, 0)
        self.assertIn("colemak", out)

    def test_view_command(self):
        code, out, _ = self.run_cli(["view", "colemak"])
        self.assertEqual(code, 0)
        self.assertIn("Colemak", out)

    def test_banner(self):
        code, out, _ = self.run_cli(["--banner"])
        self.assertEqual(code, 0)
        self.assertIn("SKYSCRAPE".replace("SKYSCRAPE", "S │ K"), out)
        self.assertIn("2.0.0", out)

    def test_analyze_and_compare(self):
        code, out, _ = self.run_cli(["analyze", "dvorak"])
        self.assertEqual(code, 0)
        self.assertIn("effort/char", out)
        code, out, _ = self.run_cli(["compare", "qwerty", "workman"])
        self.assertEqual(code, 0)
        self.assertIn("Workman", out)

    def test_init_and_compile(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = str(Path(tmp) / "mine.json")
            code, _, _ = self.run_cli(
                ["init", "Mine", "--from", "colemak", "--out", target])
            self.assertEqual(code, 0)
            code, _, err = self.run_cli(
                ["init", "Mine", "--from", "colemak", "--out", target])
            self.assertEqual(code, 1)  # refuses overwrite
            code, out, _ = self.run_cli(
                ["compile", target, "--format", "xkb"])
            self.assertEqual(code, 0)
            self.assertIn("xkb_symbols", out)

    def test_bad_layout_exit_code(self):
        code, _, err = self.run_cli(["view", "does-not-exist.json"])
        self.assertEqual(code, 1)
        self.assertIn("error:", err)


if __name__ == "__main__":
    unittest.main()
