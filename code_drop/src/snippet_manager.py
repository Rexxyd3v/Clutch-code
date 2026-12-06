
import copy
import json
import random
import os
import shutil
from typing import Optional
from src.data_paths import get_bundled_root, get_writable_data_dir

DATA_DIR = get_writable_data_dir()
SNIPPETS_PATH = os.path.join(DATA_DIR, "snippets.json")
BUNDLED_SNIPPETS_PATH = os.path.join(get_bundled_root(), "data", "snippets.json")
TRIVIA_PATH = os.path.join(DATA_DIR, "trivia.json")
BUNDLED_TRIVIA_PATH = os.path.join(get_bundled_root(), "data", "trivia.json")


class SnippetManager:
    """Manages snippet lifecycle: loading, editing, saving, shuffling options, advancing."""

    MODE_CODE = "code"
    MODE_TRIVIA = "trivia"

    def __init__(self):
        self.snippets: list[dict] = []
        self._index = 0
        self._categories: dict[str, dict] = {}  # key -> {"label", "snippets"}
        self._loaded_path: str = SNIPPETS_PATH
        self.mode: str = self.MODE_CODE

    def load_mode(self, mode: str):
        """Load either Code Completion ('code') or Trivia ('trivia') question set."""
        self.mode = mode
        if mode == self.MODE_TRIVIA:
            self.load(TRIVIA_PATH, bundled_fallback=BUNDLED_TRIVIA_PATH)
        else:
            self.load(SNIPPETS_PATH, bundled_fallback=BUNDLED_SNIPPETS_PATH)

    def load(self, path: str = SNIPPETS_PATH, bundled_fallback: str = BUNDLED_SNIPPETS_PATH):
        """Read the snippet file into self._categories. Seeds from bundled data if missing."""
        self._loaded_path = path
        if not os.path.exists(path) and os.path.exists(bundled_fallback) and os.path.abspath(path) != os.path.abspath(bundled_fallback):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            shutil.copy2(bundled_fallback, path)

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self._categories = data.get("categories", {})
        self.snippets = []
        self._index = 0

    def save(self, path: Optional[str] = None):
        """Persist all categories and snippets back to JSON."""
        target = path or self._loaded_path or SNIPPETS_PATH
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            json.dump({"categories": self._categories}, f, indent=2, ensure_ascii=False)

    def get_snippets(self, category: str) -> list[dict]:
        """Return raw list of snippet dicts for a category (for editing)."""
        if category not in self._categories:
            return []
        return self._categories[category].get("snippets", [])

    def upsert_snippet(self, category: str, snippet_data: dict, index: Optional[int] = None) -> int:
        """Insert or update a snippet in a category and save to disk. Returns its index."""
        if category not in self._categories:
            self._categories[category] = {"label": category.capitalize(), "snippets": []}
        snips = self._categories[category]["snippets"]
        clean = copy.deepcopy(snippet_data)
        if index is not None and 0 <= index < len(snips):
            snips[index] = clean
            out_idx = index
        else:
            snips.append(clean)
            out_idx = len(snips) - 1
        self.save()
        return out_idx

    def add_category(self, label: str) -> str:
        """Create a new category (if not existing) and save to JSON. Returns category key."""
        clean_label = label.strip()
        if not clean_label:
            raise ValueError("Category name cannot be empty.")
        base_key = "".join(ch if ch.isalnum() else "_" for ch in clean_label.lower()).strip("_") or "category"
        key = base_key
        suffix = 2
        while key in self._categories and self._categories[key].get("label", "").lower() != clean_label.lower():
            key = f"{base_key}_{suffix}"
            suffix += 1
        if key not in self._categories:
            self._categories[key] = {"label": clean_label, "snippets": []}
            self.save()
        return key

    def delete_category(self, category: str) -> bool:
        """Delete a category (unless it is the last remaining one) and save."""
        if category not in self._categories or len(self._categories) <= 1:
            return False
        del self._categories[category]
        self.save()
        return True

    def delete_snippet(self, category: str, index: int) -> bool:
        """Delete a snippet at index from a category and save. Returns True if deleted."""
        if category not in self._categories:
            return False
        snips = self._categories[category]["snippets"]
        if 0 <= index < len(snips):
            snips.pop(index)
            self.save()
            return True
        return False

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
