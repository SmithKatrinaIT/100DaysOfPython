"""Top bar showing Corrected CPM, WPM, time left, and the Pause/Resume button."""
import ttkbootstrap as tb
from ttkbootstrap.constants import E, LEFT, LIGHT, X

from typing_test.config import UI_FONT


class StatsBar(tb.Frame):
    def __init__(self, master, duration: int, on_pause_toggle):
        super().__init__(master, bootstyle="light", borderwidth=1, relief="solid", padding=(8, 8))

        self.cpm_var = tb.StringVar(value="0")
        self.wpm_var = tb.StringVar(value="0")
        self.time_var = tb.StringVar(value=str(duration))

        self._group = tb.Frame(self, bootstyle=LIGHT, padding=(0, 8))
        self._group.columnconfigure((0, 1, 2, 3), weight=1)
        self._group.rowconfigure(0, weight=1)
        self._group.pack(fill=X, expand=True)

        self._add_stat("Corrected CPM:", self.cpm_var, 0, 0)
        self._add_stat("WPM:", self.wpm_var, 0, 1)
        self._add_stat("Time left:", self.time_var, 0, 2)

        self.pause_btn = tb.Button(
            self._group,
            text="Pause",
            bootstyle="warning",
            cursor="hand2",
            width=8,
            state="disabled",
            command=on_pause_toggle,
        )
        self.pause_btn.grid(row=0, column=3, padx=(0, 8), sticky="e")

    def _add_stat(self, label_text, text_var, row, col):
        """Creates a label and white value box pair."""
        stats_frame = tb.Frame(self._group, bootstyle=LIGHT)
        stats_frame.grid(row=row, column=col, padx=5)

        tb.Label(
            stats_frame,
            text=label_text,
            bootstyle="inverse-light",
            font=(UI_FONT, 14),
        ).pack(side=LEFT, padx=(0, 10))

        tb.Label(
            stats_frame,
            textvariable=text_var,
            style="StatBox.TLabel",
            width=4,
            anchor=E,
        ).pack(side=LEFT, padx=(0, 12))

    def set_metrics(self, cpm: int, wpm: int):
        self.cpm_var.set(str(cpm))
        self.wpm_var.set(str(wpm))

    def set_time(self, seconds: int):
        self.time_var.set(str(seconds))

    def enable_pause(self, enabled: bool):
        self.pause_btn.configure(state="normal" if enabled else "disabled")

    def show_paused(self, paused: bool):
        if paused:
            self.pause_btn.configure(text="Resume", bootstyle="success")
        else:
            self.pause_btn.configure(text="Pause", bootstyle="warning")

    def show_pause_button(self, visible: bool):
        """Hides the Pause button (e.g. on the results screen) or puts it back."""
        if visible:
            self.pause_btn.grid()  # grid() with no options restores the previous position
        else:
            self.pause_btn.grid_remove()

    def reset(self, duration: int):
        self.set_metrics(0, 0)
        self.set_time(duration)
        self.show_paused(False)
        self.enable_pause(False)
        self.show_pause_button(True)
