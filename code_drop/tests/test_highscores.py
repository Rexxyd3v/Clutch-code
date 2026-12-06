import os
import tempfile
import unittest

from src.highscore_manager import HighScoreManager


class TestHighScoreManager(unittest.TestCase):
    def test_missing_file_starts_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "highscores.json")
            mgr = HighScoreManager(path=path)
            self.assertEqual(mgr.get_best("python"), 0)

    def test_update_and_persist_high_score(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "highscores.json")
            mgr = HighScoreManager(path=path)

            is_new, best = mgr.update_score("python", 350)
            self.assertTrue(is_new)
            self.assertEqual(best, 350)

            # Lower score does not overwrite
            is_new, best = mgr.update_score("python", 200)
            self.assertFalse(is_new)
            self.assertEqual(best, 350)

            # Reloading from disk preserves best score
            mgr2 = HighScoreManager(path=path)
            self.assertEqual(mgr2.get_best("python"), 350)

    def test_corrupt_file_handled_gracefully(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "highscores.json")
            with open(path, "w", encoding="utf-8") as f:
                f.write("{not valid json")
            mgr = HighScoreManager(path=path)
            self.assertEqual(mgr.get_best("python"), 0)


if __name__ == "__main__":
    unittest.main()
