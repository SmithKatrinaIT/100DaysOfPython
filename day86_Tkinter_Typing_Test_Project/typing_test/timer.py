"""A one-second countdown driven by Tk's after(), so the GUI never freezes."""
from typing import Callable


class Countdown:
    def __init__(self, widget, duration: int,
                 on_tick: Callable[[int], None], on_finish: Callable[[], None]):
        self._widget = widget  # any Tk widget; used for after() and after_cancel()
        self.duration = duration
        self.remaining = duration
        self._on_tick = on_tick
        self._on_finish = on_finish
        self._after_id = None

    @property
    def elapsed_seconds(self) -> int:
        return self.duration - self.remaining

    def start(self):
        """Starts or resumes the countdown. The first tick comes one second from now."""
        self.stop()
        self._after_id = self._widget.after(1000, self._tick)

    def stop(self):
        """Stops the countdown without resetting the time left (used for pause)."""
        if self._after_id is not None:
            self._widget.after_cancel(self._after_id)
            self._after_id = None

    def reset(self):
        self.stop()
        self.remaining = self.duration

    def _tick(self):
        self._after_id = None
        self.remaining -= 1
        self._on_tick(self.remaining)

        if self.remaining <= 0:
            self._on_finish()
        else:
            self._after_id = self._widget.after(1000, self._tick)
