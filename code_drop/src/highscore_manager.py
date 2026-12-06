"""
Persistent per-language high score storage in JSON format.
"""

import json
import os
from typing import Dict, Optional, Tuple
from src.data_paths import get_writable_data_dir


DEFAULT_SCORES_PATH = os.path.join(get_writable_data_dir(), "highscores.json")


class HighScoreManager:
    """Loads and saves best scores per language to a local JSON file."""

    def __init__(self, path: Optional[str] = None):
        self.path = path or DEFAULT_SCORES_PATH
        self._scores: Dict[str, int] = {}
        self.load()

    def load(self) -> None:
        """Load high scores from disk; gracefully handle missing or corrupt files."""
        if not os.path.exists(self.path):
            self._scores = {}
            return
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                self._scores = {str(k): int(v) for k, v in data.items() if isinstance(v, (int, float))}
            else:
                self._scores = {}
        except (OSError, ValueError, TypeError):
            self._scores = {}

    def save(self) -> None:
        """Persist current high scores to disk."""
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self._scores, f, indent=2, sort_keys=True)

    def get_best(self, language: str) -> int:
        """Return the best recorded score for the given language (0 if none)."""
        if not language:
            return 0
        return self._scores.get(language, 0)

    def update_score(self, language: str, score: int) -> Tuple[bool, int]:
        """
        Check and record a score for the given language.
        Returns (is_new_high_score, best_score).
        """
        if not language:
            return False, 0
        current_best = self.get_best(language)
        if score > current_best and score > 0:
            self._scores[language] = int(score)
            self.save()
            return True, int(score)
        return False, current_best
