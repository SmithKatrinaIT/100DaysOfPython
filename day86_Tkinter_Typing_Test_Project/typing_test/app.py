"""The main window. Builds the layout and handles typing, timer and test lifecycle events."""
import ttkbootstrap as tb
from ttkbootstrap.constants import BOTH, RIGHT, X

from typing_test.config import (
    BANNER_IMAGE,
    PLACEHOLDER_TEXT,
    SCORES_FILE,
    TEST_DURATION,
    THEME,
    WINDOW_SIZE,
    WINDOW_TITLE,
    WORD_COUNT,
)
from typing_test.images import load_header_banner
from typing_test.score_store import ScoreStore
from typing_test.scoring import TestResult, TypingStats
from typing_test.timer import Countdown
from typing_test.ui.results_overlay import ResultsOverlay
from typing_test.ui.stats_bar import StatsBar
from typing_test.ui.styles import configure_restart_link_style, configure_styles
from typing_test.ui.typing_entry import TypingEntry
from typing_test.ui.word_display import WordDisplay
from typing_test.words import generate_words


class TypingSpeedTest(tb.Window):
    def __init__(self, themename=THEME, title=WINDOW_TITLE, window_size=WINDOW_SIZE,
                 word_count=WORD_COUNT):
        super().__init__(themename=themename)
        self.title(title)
        self.geometry(f"{window_size[0]}x{window_size[1]}")

        # Test configuration & state
        self.word_count = word_count
        self.test_started = False
        self.is_paused = False
        self.current_word_index = 0
        self.stats = TypingStats()
        self.score_store = ScoreStore(SCORES_FILE)
        self.session_best_cpm = 0
        self.results_overlay = None
        self.countdown = Countdown(self, TEST_DURATION, on_tick=self._on_tick, on_finish=self._finish_test)

        configure_styles(self.style)
        self._build_ui()
        self._load_new_words()

    # --- Layout ---

    def _build_ui(self):
        self.container = tb.Frame(self, padding=24, bootstyle="primary")
        self.container.pack(fill=BOTH, expand=True)
        self.container.bind("<Configure>", self._on_container_resize)

        # Transparent banner image (56px high). Keep a reference or Tk discards the image.
        self.title_photo = load_header_banner(BANNER_IMAGE)
        tb.Label(self.container, image=self.title_photo, bootstyle="inverse-primary").pack(pady=(48, 16))

        self.stats_bar = StatsBar(self.container, self.countdown.duration, self.toggle_pause)
        self.stats_bar.pack(fill=X)

        self.word_display = WordDisplay(self.container)
        self.word_display.pack(fill=X)

        self.type_entry = TypingEntry(self.container, PLACEHOLDER_TEXT)
        self.type_entry.pack(fill=X, ipady=16)
        self.type_entry.show_placeholder()
        self.type_entry.focus_set()

        self.type_entry.bind("<FocusOut>", self._on_entry_focus_out)
        self.type_entry.bind("<KeyPress>", self._on_first_keypress)
        self.type_entry.bind("<KeyRelease>", self._on_key_release)
        self.type_entry.bind("<space>", self._on_space_press)

        # Bottom controls row, aligned right
        bottom_controls = tb.Frame(self.container, bootstyle="primary")
        bottom_controls.pack(fill=X, pady=(12, 0))

        configure_restart_link_style(self.style)
        tb.Button(
            bottom_controls,
            text="Restart Typing Test",
            bootstyle="warning-link",
            cursor="hand2",
            command=self.restart_test,
        ).pack(side=RIGHT)

    def _load_new_words(self):
        self.current_word_index = 0
        self.word_display.load(generate_words(self.word_count))

    def _on_container_resize(self, event=None):
        """Keeps the results overlay aligned below the stats bar if the window is resized."""
        if self.results_overlay is not None and self.results_overlay.winfo_exists():
            self.results_overlay.reposition()

    # --- Entry events ---

    def _on_entry_focus_out(self, event):
        if not self.type_entry.get() and not self.test_started:
            self.type_entry.show_placeholder()

    def _on_first_keypress(self, event):
        # Only a printable key starts the test (not Shift, Ctrl, arrows, etc.)
        if not self.test_started and event.char and event.char.isprintable():
            self.type_entry.clear_placeholder()
            self.stats_bar.enable_pause(True)
            self.test_started = True
            self.countdown.start()

    def _on_key_release(self, event):
        # Space is handled by _on_space_press; ignore keys after the test or before it starts
        if event.keysym == "space" or self.countdown.remaining <= 0 or self.type_entry.has_placeholder:
            return
        if self.current_word_index >= len(self.word_display.words):
            return

        typed = self.type_entry.get()
        expected = self.word_display.words[self.current_word_index]
        self.word_display.show_typed_chars(self.current_word_index, typed)

        # Turn the Entry red when the typed text no longer matches the start of the word
        self.type_entry.set_error(not expected.startswith(typed))

    def _on_space_press(self, event):
        words = self.word_display.words
        if (self.countdown.remaining <= 0
                or self.current_word_index >= len(words)
                or self.type_entry.has_placeholder):
            return "break"

        typed = self.type_entry.get().strip()
        self.type_entry.clear()
        self.type_entry.set_error(False)

        if not typed:
            return "break"

        correct = self.stats.record_word(typed, words[self.current_word_index])
        self.word_display.mark_word(self.current_word_index, correct)

        self.current_word_index += 1
        self._update_live_metrics()

        if self.current_word_index < len(words):
            self.word_display.highlight(self.current_word_index)
        else:
            self._finish_test()

        return "break"  # stop the space from being inserted into the Entry

    # --- Timer & metrics ---

    def _on_tick(self, remaining: int):
        self.stats_bar.set_time(remaining)
        self._update_live_metrics()

    def _update_live_metrics(self):
        elapsed = self.countdown.elapsed_seconds
        if elapsed > 0:
            self.stats_bar.set_metrics(self.stats.corrected_cpm(elapsed), self.stats.wpm(elapsed))

    # --- Pause / finish / restart ---

    def toggle_pause(self):
        if not self.test_started:
            return

        if not self.is_paused:
            self.is_paused = True
            self.countdown.stop()
            self.type_entry.config(state="disabled")
            self.stats_bar.show_paused(True)
            self.word_display.mask()
        else:
            self.is_paused = False
            self.type_entry.config(state="normal")
            self.type_entry.focus_set()
            self.stats_bar.show_paused(False)
            self.word_display.unmask(self.current_word_index)
            self.countdown.start()

    def _finish_test(self):
        self.test_started = False
        self.countdown.stop()  # needed when the words run out before the time does
        self.type_entry.config(state="disabled")
        self.word_display.clear_highlight()
        self.stats_bar.enable_pause(False)
        self.stats_bar.show_pause_button(False)  # nothing to pause on the results screen

        result = self.stats.result(self.countdown.elapsed_seconds, time_up=self.countdown.remaining <= 0)
        self.stats_bar.set_metrics(result.corrected_cpm, result.wpm)
        self.session_best_cpm = max(self.session_best_cpm, result.corrected_cpm)
        self.score_store.add(result.corrected_cpm, result.wpm, result.accuracy)

        self._show_results(result)

    def _show_results(self, result: TestResult):
        if self.results_overlay is not None and self.results_overlay.winfo_exists():
            self.results_overlay.destroy()

        self.results_overlay = ResultsOverlay(
            self.container,
            anchor_widget=self.stats_bar,
            result=result,
            session_best_cpm=self.session_best_cpm,
            on_restart=self.restart_test,
            on_close=self.restart_test,  # closing returns to the launch state, same as a restart
        )

    def restart_test(self):
        if self.results_overlay is not None and self.results_overlay.winfo_exists():
            self.results_overlay.destroy()
        self.results_overlay = None

        self.countdown.reset()
        self.test_started = False
        self.is_paused = False
        self.stats = TypingStats()
        self.stats_bar.reset(self.countdown.duration)

        self.type_entry.config(state="normal")
        self.type_entry.show_placeholder()
        self.type_entry.set_error(False)
        self.type_entry.focus_set()

        self._load_new_words()
