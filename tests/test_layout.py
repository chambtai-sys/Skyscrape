import unittest
from skyscrape.layout import KeyboardLayout, DEFAULT_QWERTY

class TestKeyboardLayout(unittest.TestCase):
    def test_load_from_dict(self):
        kl = KeyboardLayout.load_from_dict(DEFAULT_QWERTY)
        self.assertEqual(kl.name, "Qwerty")
        self.assertEqual(kl.author, "Christopher Latham Sholes")
        self.assertEqual(kl.get_key("normal", 1, 0), "q")
        self.assertEqual(kl.get_key("shift", 1, 0), "Q")

    def test_text_diagram_conversion(self):
        kl = KeyboardLayout.load_from_dict(DEFAULT_QWERTY)
        text = kl.to_text_diagram()
        self.assertIn("Name: Qwerty", text)
        self.assertIn("Author: Christopher Latham Sholes", text)
        self.assertIn("Normal:", text)
        self.assertIn("Shift:", text)

        # Test parsing back
        parsed_kl = KeyboardLayout.load_from_text(text)
        self.assertEqual(parsed_kl.name, "Qwerty")
        self.assertEqual(parsed_kl.author, "Christopher Latham Sholes")
        self.assertEqual(parsed_kl.get_key("normal", 1, 0), "q")
        self.assertEqual(parsed_kl.get_key("shift", 1, 0), "Q")
