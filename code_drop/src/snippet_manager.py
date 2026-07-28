
import json
import random
import os
from typing import Optional

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
SNIPPETS_PATH = os.path.join(DATA_DIR, "snippets.json")


class SnippetManager:
    """Manages snippet lifecycle: loading, shuffling options, advancing."""

    def __init__(self):
        self.snippets: list[dict] = []
        self._index = 0
        self._categories: dict[str, dict] = {}  # key -> {"label", "snippets"}

    def load(self, path: str = SNIPPETS_PATH):
        """Read the snippet file into self._categories. Call select() to
        pick a language (+ optional difficulty) before playing."""
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self._categories = data.get("categories", {})
        self.snippets = []
        self._index = 0

    def get_categories(self) -> list[tuple[str, str]]:
        """Return [(key, display_label), ...] for all available languages."""
        return [(key, meta.get("label", key)) for key, meta in self._categories.items()]

    def get_snippet_count(self, category: str) -> int:
        """Return the number of snippets available for a category."""
        if category in self._categories:
            return len(self._categories[category]["snippets"])
        return 0

    def select(self, category: str):
        """Pick snippets for one language, randomized order."""
        if category not in self._categories:
            raise KeyError(f"Unknown category: {category}")
        
        # Make copies so we do not mutate the original data source across multiple selections/runs
        import copy
        all_snips = [copy.deepcopy(s) for s in self._categories[category]["snippets"]]

        # Randomize snippet order
        random.shuffle(all_snips)

        # Shuffle the options within each snippet
        for s in all_snips:
            random.shuffle(s["options"])

        self.snippets = all_snips
        self._index = 0

    @property
    def current(self) -> Optional[dict]:
        """Return the current snippet dict, or None if exhausted."""
        if 0 <= self._index < len(self.snippets):
            return self.snippets[self._index]
        return None

    def advance(self) -> bool:
        """Move to next snippet. Returns True if more remain, False if run over."""
        self._index += 1
        return self._index < len(self.snippets)

    @property
    def progress(self) -> tuple[int, int]:
        """(current index, total count) for UI display."""
        if not self.snippets:
            return (0, 0)
        return (self._index + 1, len(self.snippets))

    def remaining(self) -> int:
        return max(0, len(self.snippets) - self._index - 1)

    def reset(self):
        """Reset to first snippet (keeps loaded data)."""
        self._index = 0
