"""Saves and loads past test results in a JSON file."""
import json
from datetime import datetime
from pathlib import Path


class ScoreStore:
    def __init__(self, path: Path):
        self.path = path
        self.scores = self._load()

    def _load(self) -> list:
        """Loads past results, returning an empty list if the file is missing or unreadable."""
        if not self.path.exists():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    def add(self, cpm: int, wpm: int, accuracy: int):
        """Appends the latest attempt and writes the updated history to the file."""
        self.scores.append({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "cpm": cpm,
            "wpm": wpm,
            "accuracy": accuracy,
        })
        self.path.write_text(json.dumps(self.scores, indent=2), encoding="utf-8")

    def best_cpm(self) -> int:
        if not self.scores:
            return 0
        return max(entry.get("cpm", 0) for entry in self.scores)

    def most_recent_summary(self) -> str:
        if not self.scores:
            return "N/A"
        last = self.scores[-1]
        return f"{last['wpm']} WPM ({last['cpm']} CPM)"
