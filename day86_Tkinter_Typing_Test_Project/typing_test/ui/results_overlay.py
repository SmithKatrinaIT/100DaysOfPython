"""The results panel placed over the word display when a test ends."""
import ttkbootstrap as tb

from typing_test.config import COLOR_RESULT_CPM, COLOR_RESULT_WPM, UI_FONT
from typing_test.scoring import TestResult


class ResultsOverlay(tb.Frame):
    def __init__(self, container, anchor_widget, result: TestResult,
                 session_best_cpm: int, on_restart, on_close):
        super().__init__(container, bootstyle="light", padding=(24, 16))
        self._container = container
        self._anchor = anchor_widget  # the overlay sits just below this widget

        self._container.update_idletasks()
        self.reposition()
        self.lift()
        self._build(result, session_best_cpm, on_restart, on_close)

    def reposition(self):
        """Fills the container below the anchor widget. Call again when the window resizes."""
        top_offset = self._anchor.winfo_y() + self._anchor.winfo_height() + 12
        self.place(
            x=0,
            y=top_offset,
            relwidth=1.0,
            height=max(0, self._container.winfo_height() - top_offset),
        )

    def _label(self, text, size, bold=False, **options):
        weight = ("bold",) if bold else ()
        options.setdefault("bootstyle", "inverse-light")
        return tb.Label(self, text=text, font=(UI_FONT, size, *weight), **options)

    def _build(self, result: TestResult, session_best_cpm: int, on_restart, on_close):
        heading = (
            "Time's Up! Here are your final results:"
            if result.time_up
            else "Test stopped. Here are your final results:"
        )
        self._label(heading, 15, bold=True, anchor="center").pack(pady=(4, 10))

        self._label(
            f"{result.corrected_cpm} Characters Per Minute", 24, bold=True,
            foreground=COLOR_RESULT_CPM,
        ).pack()

        self._label(
            f"({result.wpm} Words Per Minute)", 17, bold=True,
            foreground=COLOR_RESULT_WPM,
        ).pack(pady=(2, 8))

        self._label(
            f"Your Session Best: {session_best_cpm} Characters Per Minute", 12, bold=True,
            bootstyle="secondary",
        ).pack(pady=(0, 12))

        summary_text = (
            f"In reality, you typed {result.raw_cpm} Characters Per Minute, "
            f"but you made {len(result.mistakes)} mistake(s) (out of {result.words_attempted} words), "
            f"which were not counted in your corrected score."
        )
        self._label(summary_text, 11, wraplength=560, justify="center").pack(pady=(0, 12))

        self._label(
            "Your mistakes were:" if result.mistakes else "No mistakes—clean run!", 12, bold=True,
        ).pack(pady=(0, 6))

        if result.mistakes:
            self._build_mistakes_list(result.mistakes)

        # Action buttons, side by side
        actions = tb.Frame(self, bootstyle="light")
        actions.pack(pady=(8, 4))

        tb.Button(
            actions,
            text="Take Test Again",
            bootstyle="primary",
            cursor="hand2",
            padding=(20, 8),
            command=on_restart,
        ).pack(side="left", padx=(0, 8))

        tb.Button(
            actions,
            text="Close",
            bootstyle="secondary",
            cursor="hand2",
            padding=(20, 8),
            command=on_close,
        ).pack(side="left")

    def _build_mistakes_list(self, mistakes):
        scroll = tb.ScrolledFrame(self, autohide=True, bootstyle="light", height=140)
        scroll.pack(fill="x", padx=40, pady=(0, 12))

        for expected, typed in mistakes:
            tb.Label(
                scroll,
                text=f'•  Instead of "{expected}", you typed "{typed}".',
                font=(UI_FONT, 11),
                bootstyle="inverse-light",
                anchor="w",
            ).pack(fill="x", padx=12, pady=2)
