"""Scoring logic. Has no Tkinter code, so it can be tested on its own."""
from dataclasses import dataclass, field

# Used only in the WPM formula: standard typing tests count every 5 correct characters
# as one "word". It does NOT limit word length (see WORD_MAX_LENGTH in config.py for that).
CHARS_PER_WORD = 5


def per_minute(count: float, elapsed_seconds: float) -> int:
    """Converts a count into a per-minute rate. Returns 0 if no time has passed."""
    if elapsed_seconds <= 0:
        return 0
    return round(count / (elapsed_seconds / 60))


@dataclass
class TestResult:
    """Final numbers shown on the results screen and saved to the scores file."""
    corrected_cpm: int
    wpm: int
    raw_cpm: int
    accuracy: int
    words_attempted: int
    mistakes: list[tuple[str, str]]
    time_up: bool


@dataclass
class TypingStats:
    """Running counters for one test."""
    correct_chars: int = 0
    total_typed_chars: int = 0
    words_attempted: int = 0
    mistakes: list[tuple[str, str]] = field(default_factory=list)  # (expected, typed)

    def record_word(self, typed: str, expected: str) -> bool:
        """Records a submitted word. Returns True if it was correct."""
        self.words_attempted += 1
        self.total_typed_chars += len(typed) + 1  # +1 counts the space

        if typed == expected:
            self.correct_chars += len(expected) + 1  # +1 counts the space
            return True

        self.mistakes.append((expected, typed))
        return False

    def corrected_cpm(self, elapsed_seconds: float) -> int:
        return per_minute(self.correct_chars, elapsed_seconds)

    def wpm(self, elapsed_seconds: float) -> int:
        return per_minute(self.correct_chars / CHARS_PER_WORD, elapsed_seconds)

    def raw_cpm(self, elapsed_seconds: float) -> int:
        return per_minute(self.total_typed_chars, elapsed_seconds)

    def accuracy(self) -> int:
        if self.total_typed_chars == 0:
            return 0
        return round(self.correct_chars / self.total_typed_chars * 100)

    def result(self, elapsed_seconds: float, time_up: bool) -> TestResult:
        return TestResult(
            corrected_cpm=self.corrected_cpm(elapsed_seconds),
            wpm=self.wpm(elapsed_seconds),
            raw_cpm=self.raw_cpm(elapsed_seconds),
            accuracy=self.accuracy(),
            words_attempted=self.words_attempted,
            mistakes=list(self.mistakes),
            time_up=time_up,
        )
