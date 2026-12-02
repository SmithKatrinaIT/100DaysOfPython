"""The Entry the user types into, with placeholder text and an error (red) state."""
import ttkbootstrap as tb
from ttkbootstrap.constants import END

from typing_test.config import COLOR_PLACEHOLDER, COLOR_TYPED, UI_FONT


class TypingEntry(tb.Entry):
    def __init__(self, master, placeholder: str):
        super().__init__(master, font=(UI_FONT, 18), justify="center")
        self.placeholder = placeholder
        self.has_placeholder = False

    def show_placeholder(self):
        self.has_placeholder = True
        self.delete(0, END)
        self.insert(0, self.placeholder)
        self.configure(foreground=COLOR_PLACEHOLDER)

    def clear_placeholder(self):
        if self.has_placeholder:
            self.delete(0, END)
            self.configure(foreground=COLOR_TYPED)
            self.has_placeholder = False

    def clear(self):
        self.delete(0, END)

    def set_error(self, is_error: bool):
        self.configure(bootstyle="danger" if is_error else "default")
