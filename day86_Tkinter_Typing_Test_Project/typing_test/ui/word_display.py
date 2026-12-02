"""The read-only box of words, with highlighting for the current, correct and wrong words."""
import ttkbootstrap as tb
from ttkbootstrap.constants import DEFAULT, END, X

from typing_test.config import (
    COLOR_CORRECT,
    COLOR_CURRENT_BG,
    COLOR_CURRENT_FG,
    COLOR_MASKED,
    COLOR_WRONG,
    UI_FONT,
    WORD_SEPARATOR,
)

RESULT_TAGS = ("correct", "wrong")
SAVED_TAGS = ("current", *RESULT_TAGS)


class WordDisplay(tb.Frame):
    def __init__(self, master):
        super().__init__(master, bootstyle=DEFAULT)

        self.text = tb.Text(
            self,
            height=5,
            wrap="word",
            spacing1=12,
            spacing2=12,
            spacing3=12,
            cursor="arrow",
            state="disabled",
            font=(UI_FONT, 24),
        )
        self.text.pack(fill=X, expand=True)
        # ttkbootstrap's theming resets padx/pady when the Text is created, so set them afterwards
        self.text.configure(padx=20, pady=20)

        self.text.tag_configure("current", background=COLOR_CURRENT_BG, foreground=COLOR_CURRENT_FG)
        self.text.tag_configure("correct", foreground=COLOR_CORRECT)
        self.text.tag_configure("wrong", foreground=COLOR_WRONG)
        self.text.tag_configure("paused_overlay", foreground=COLOR_MASKED)

        # Green/red character highlights render on top of the blue "current" highlight
        self.text.tag_raise("correct", "current")
        self.text.tag_raise("wrong", "current")

        self.words: list[str] = []
        self.positions: list[tuple[str, str]] = []  # (start, end) Text index for each word
        self._saved_tags: dict = {}

    # --- Loading words ---

    def _set_text(self, content: str):
        """Replaces all text. The widget is unlocked only while writing."""
        self.text.config(state="normal")
        self.text.delete("1.0", END)
        self.text.insert("1.0", content)
        self.text.config(state="disabled")

    def load(self, words: list[str]):
        """Shows a new list of words and highlights the first one."""
        self.words = list(words)
        self._set_text(WORD_SEPARATOR.join(self.words))

        self.positions = []
        offset = 0
        for word in self.words:
            start = f"1.0 + {offset} chars"
            end = f"1.0 + {offset + len(word)} chars"
            self.positions.append((start, end))
            offset += len(word) + len(WORD_SEPARATOR)

        self.highlight(0)

    # --- Highlighting ---

    def highlight(self, index: int):
        """Moves the blue "current" highlight to the word at `index` and scrolls to it."""
        self.clear_highlight()
        if 0 <= index < len(self.positions):
            start, end = self.positions[index]
            self.text.tag_add("current", start, end)
            self.text.see(start)

    def clear_highlight(self):
        self.text.tag_remove("current", "1.0", "end")

    def _clear_result_tags(self, index: int):
        start, end = self.positions[index]
        for tag in RESULT_TAGS:
            self.text.tag_remove(tag, start, end)

    def show_typed_chars(self, index: int, typed: str):
        """Colors each character of word `index` green or red as it is typed."""
        self._clear_result_tags(index)
        expected = self.words[index]
        start, _ = self.positions[index]

        for i in range(min(len(typed), len(expected))):
            tag = "correct" if typed[i] == expected[i] else "wrong"
            self.text.tag_add(tag, f"{start} + {i} chars", f"{start} + {i + 1} chars")

    def mark_word(self, index: int, correct: bool):
        """Colors the whole submitted word green or red."""
        self._clear_result_tags(index)
        start, end = self.positions[index]
        self.text.tag_add("correct" if correct else "wrong", start, end)

    # --- Pause masking ---

    def mask(self):
        """Hides the words behind dots (same lengths, so saved positions stay valid)."""
        self._saved_tags = {tag: self.text.tag_ranges(tag) for tag in SAVED_TAGS}
        masked = WORD_SEPARATOR.join("•" * len(word) for word in self.words)
        self._set_text(masked)
        self.text.tag_add("paused_overlay", "1.0", "end")

    def unmask(self, current_index: int):
        """Restores the real words and their highlighting."""
        self.text.tag_remove("paused_overlay", "1.0", "end")
        self._set_text(WORD_SEPARATOR.join(self.words))

        for tag, ranges in self._saved_tags.items():
            for i in range(0, len(ranges), 2):
                self.text.tag_add(tag, ranges[i], ranges[i + 1])

        if 0 <= current_index < len(self.positions):
            self.text.see(self.positions[current_index][0])
