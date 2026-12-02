"""Custom ttk styles."""
from tkinter import font

from typing_test.config import COLOR_STATBOX_BG, COLOR_STATBOX_FG, UI_FONT


def configure_styles(style):
    """Styles that can be set up before any widgets exist."""
    style.configure(
        "StatBox.TLabel",
        background=COLOR_STATBOX_BG,
        foreground=COLOR_STATBOX_FG,
        font=(UI_FONT, 14),
        padding=(6, 3),
    )


def configure_restart_link_style(style):
    """Underlined link-style Restart button that blends into the primary-colored container."""
    restart_font = font.Font(family=UI_FONT, size=16, underline=True)
    style.configure(
        "warning.Link.TButton",
        font=restart_font,
        padding=0,
        background=style.colors.primary,
    )
