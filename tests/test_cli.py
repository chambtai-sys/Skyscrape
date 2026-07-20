import unittest
import sys
from unittest.mock import patch
from io import StringIO

from skyscrape.cli import main

class TestCLI(unittest.TestCase):
    @patch('sys.stdout', new_callable=StringIO)
    def test_logo_flag(self, mock_stdout):
        with patch.object(sys, 'argv', ['skyscrape', '--logo']):
            with self.assertRaises(SystemExit) as cm:
                main()
            self.assertEqual(cm.exception.code, 0)
            output = mock_stdout.getvalue()
            self.assertIn("SKYSCAPE KEYBOARD", output)
            self.assertIn("BETA v0.1.0", output)

    @patch('sys.stdout', new_callable=StringIO)
    def test_view_preset(self, mock_stdout):
        with patch.object(sys, 'argv', ['skyscrape', 'view', '--preset', 'colemak']):
            main()
            output = mock_stdout.getvalue()
            self.assertIn("Layout: Colemak (by Shai Coleman)", output)
            self.assertIn("TAB", output)
            self.assertIn("ENTER", output)

    @patch('sys.stdout', new_callable=StringIO)
    def test_analyze_preset(self, mock_stdout):
        with patch.object(sys, 'argv', ['skyscrape', 'analyze', '--preset', 'colemak']):
            main()
            output = mock_stdout.getvalue()
            self.assertIn("Layout Analysis: Colemak", output)
            self.assertIn("Average Finger Effort", output)
            self.assertIn("Same-Finger Bigram (SFB) Rate", output)
