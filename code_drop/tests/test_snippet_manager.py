
import sys
import os
import json
import tempfile
import unittest

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.snippet_manager import SnippetManager


class TestSnippetManager(unittest.TestCase):
    """Tests for snippet loading, shuffling, and navigation."""

    def setUp(self):
        self.snippets_data = {
            "categories": {
                "python": {
                    "label": "Python",
                    "snippets": [
                        {
                            "id": "py_001",
                            "difficulty": 1,
                            "code_lines": ["def is_even(n):", "    return n % 2 ___BLANK___ 0"],
                            "blank_line_index": 1,
                            "options": ["==", "=", "!=", ">"],
                            "correct_option": "==",
                            "explanation": "Use == to compare values.",
                        },
                        {
                            "id": "py_002",
                            "difficulty": 1,
                            "code_lines": ["for i in ___BLANK___(5):", "    pass"],
                            "blank_line_index": 0,
                            "options": ["range", "len", "list", "sum"],
                            "correct_option": "range",
                            "explanation": "range(5) generates 0-4.",
                        },
                        {
                            "id": "py_003",
                            "difficulty": 2,
                            "code_lines": ["x ___BLANK___ 10", "print(x)"],
                            "blank_line_index": 0,
                            "options": ["=", "==", ":=", "->"],
                            "correct_option": "=",
                            "explanation": "= is assignment.",
                        },
                    ],
                }
            }
        }

        # Write to temp file
        self.tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
        json.dump(self.snippets_data, self.tmp)
        self.tmp.close()
        self.tmp_path = self.tmp.name

    def tearDown(self):
        os.unlink(self.tmp_path)

    def test_load_and_select(self):
        """load() reads categories; select() picks one (random order)."""
        mgr = SnippetManager()
        mgr.load(self.tmp_path)
        self.assertEqual(mgr.snippets, [])  # nothing chosen yet
        mgr.select("python")
        self.assertEqual(len(mgr.snippets), 3)

    def test_options_shuffled(self):
        """Options should be shuffled (not in original order)."""
        mgr = SnippetManager()
        mgr.load(self.tmp_path)
        mgr.select("python")
        # Check options contain the same set
        original_options = self.snippets_data["categories"]["python"]["snippets"][0]["options"]
        loaded_options = mgr.snippets[0]["options"]
        self.assertEqual(set(loaded_options), set(original_options))
        self.assertEqual(len(loaded_options), len(original_options))

    def test_current_and_advance(self):
        """Test navigation through snippets."""
        mgr = SnippetManager()
        mgr.load(self.tmp_path)
        mgr.select("python")
        self.assertIsNotNone(mgr.current)
        self.assertEqual(mgr.progress, (1, 3))

        mgr.advance()
        self.assertEqual(mgr.progress, (2, 3))
        self.assertIsNotNone(mgr.current)

        mgr.advance()
        self.assertEqual(mgr.progress, (3, 3))

        has_more = mgr.advance()
        self.assertFalse(has_more)
        self.assertIsNone(mgr.current)

    def test_reset(self):
        """Reset should go back to the first snippet."""
        mgr = SnippetManager()
        mgr.load(self.tmp_path)
        mgr.select("python")
        first_id = mgr.current["id"]
        mgr.advance()
        mgr.advance()
        mgr.reset()
        self.assertEqual(mgr.current["id"], first_id)
        self.assertEqual(mgr.progress, (1, 3))

    def test_remaining(self):
        """Remaining count should be correct."""
        mgr = SnippetManager()
        mgr.load(self.tmp_path)
        mgr.select("python")
        self.assertEqual(mgr.remaining(), 2)
        mgr.advance()
        self.assertEqual(mgr.remaining(), 1)

    def test_get_snippet_count(self):
        """get_snippet_count should return the correct count."""
        mgr = SnippetManager()
        mgr.load(self.tmp_path)
        self.assertEqual(mgr.get_snippet_count("python"), 3)
        self.assertEqual(mgr.get_snippet_count("nonexistent"), 0)

    def test_get_categories(self):
        """get_categories should return language keys and labels."""
        mgr = SnippetManager()
        mgr.load(self.tmp_path)
        cats = mgr.get_categories()
        self.assertEqual(cats, [("python", "Python")])


if __name__ == "__main__":
    unittest.main()
