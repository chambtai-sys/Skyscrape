import unittest
from skyscrape.layout import KeyboardLayout, DEFAULT_QWERTY, DEFAULT_COLEMAK
from skyscrape.analyzer import analyze_layout

class TestAnalyzer(unittest.TestCase):
    def test_qwerty_vs_colemak_effort(self):
        qwerty = KeyboardLayout.load_from_dict(DEFAULT_QWERTY)
        colemak = KeyboardLayout.load_from_dict(DEFAULT_COLEMAK)

        q_metrics = analyze_layout(qwerty)
        c_metrics = analyze_layout(colemak)

        # Colemak is physically optimized, hence effort should be strictly less
        self.assertLess(c_metrics["average_effort"], q_metrics["average_effort"])

        # Home Row distribution for Colemak should be higher
        self.assertGreater(c_metrics["row_distribution"]["Home"], q_metrics["row_distribution"]["Home"])

    def test_hand_balance(self):
        colemak = KeyboardLayout.load_from_dict(DEFAULT_COLEMAK)
        metrics = analyze_layout(colemak)
        self.assertGreater(metrics["hand_balance"]["Left"], 30)
        self.assertGreater(metrics["hand_balance"]["Right"], 30)
