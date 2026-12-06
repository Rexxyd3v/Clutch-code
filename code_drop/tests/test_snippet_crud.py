import json
import os
import tempfile
import unittest

from src.snippet_manager import SnippetManager


class TestSnippetCRUD(unittest.TestCase):
    def test_upsert_and_delete_persists(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "snippets.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(
                    {
                        "categories": {
                            "python": {
                                "label": "Python",
                                "snippets": [],
                            }
                        }
                    },
                    f,
                )

            mgr = SnippetManager()
            mgr.load(path)
            self.assertEqual(mgr.get_snippet_count("python"), 0)

            snip = {
                "id": "py_test_1",
                "difficulty": 1,
                "goal": "Return 42",
                "code_lines": ["def ans():", "    return ___BLANK___"],
                "blank_line_index": 1,
                "options": ["42", "0", "1", "None"],
                "correct_option": "42",
                "explanation": "",
            }
            idx = mgr.upsert_snippet("python", snip)
            self.assertEqual(idx, 0)
            self.assertEqual(mgr.get_snippet_count("python"), 1)

            # Update existing
            snip["goal"] = "Return forty-two"
            mgr.upsert_snippet("python", snip, index=0)

            mgr2 = SnippetManager()
            mgr2.load(path)
            self.assertEqual(mgr2.get_snippets("python")[0]["goal"], "Return forty-two")

            # Delete
            self.assertTrue(mgr2.delete_snippet("python", 0))
            mgr3 = SnippetManager()
            mgr3.load(path)
            self.assertEqual(mgr3.get_snippet_count("python"), 0)

    def test_add_and_delete_category(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "snippets.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"categories": {"math": {"label": "Math", "snippets": []}}}, f)

            mgr = SnippetManager()
            mgr.load(path)
            key = mgr.add_category("History")
            self.assertEqual(key, "history")
            self.assertEqual(len(mgr.get_categories()), 2)

            # Can delete newly added category
            self.assertTrue(mgr.delete_category("history"))
            self.assertEqual(len(mgr.get_categories()), 1)

            # Cannot delete the last remaining category
            self.assertFalse(mgr.delete_category("math"))


if __name__ == "__main__":
    unittest.main()
