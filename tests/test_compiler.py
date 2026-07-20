import unittest
from skyscrape.layout import KeyboardLayout, DEFAULT_QWERTY
from skyscrape.compiler import compile_to_xkb, compile_to_kmonad, compile_to_macos, compile_to_qmk

class TestCompiler(unittest.TestCase):
    def setUp(self):
        self.layout = KeyboardLayout.load_from_dict(DEFAULT_QWERTY)

    def test_compile_to_xkb(self):
        out = compile_to_xkb(self.layout)
        self.assertIn("xkb_symbols", out)
        self.assertIn("key <AD01>", out)

    def test_compile_to_kmonad(self):
        out = compile_to_kmonad(self.layout)
        self.assertIn("(deflayer qwerty", out)
        self.assertIn("(defsrc", out)

    def test_compile_to_macos(self):
        out = compile_to_macos(self.layout)
        self.assertIn("<keyboard", out)
        self.assertIn('code="12"', out) # Keycode 12 mapping

    def test_compile_to_qmk(self):
        out = compile_to_qmk(self.layout)
        self.assertIn("KC_Q", out)
        self.assertIn("LAYOUT_ansi", out)
