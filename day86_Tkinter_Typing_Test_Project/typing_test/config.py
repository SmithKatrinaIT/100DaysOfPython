"""App-wide settings: file paths, test settings, fonts and colors."""
from pathlib import Path

# The project folder (one level above this package), so paths work from any launch folder
PROJECT_DIR = Path(__file__).resolve().parent.parent
SCORES_FILE = PROJECT_DIR / "typing_speed_test_scores.json"
BANNER_IMAGE = PROJECT_DIR / "static" / "images" / "typing_test_banner.jpg"

# Window
THEME = "flatly"
WINDOW_TITLE = "Typing Speed Test"
WINDOW_SIZE = (700, 700)

# Test settings
TEST_DURATION = 60  # seconds; fixed, not a constructor option
WORD_COUNT = 200  # default; override with TypingSpeedTest(word_count=...)
WORD_MAX_LENGTH = 10  # longest word shown; no minimum
WORD_SEPARATOR = "    "  # gap between words in the word display
PLACEHOLDER_TEXT = "Begin typing here to start the test"

# Fonts
UI_FONT = "Segoe UI"

# Colors
COLOR_CURRENT_BG = "#d9edf7"
COLOR_CURRENT_FG = "#000000"
COLOR_CORRECT = "#28a745"
COLOR_WRONG = "#dc3545"
COLOR_MASKED = "#adb5bd"
COLOR_PLACEHOLDER = "#888888"
COLOR_TYPED = "#111111"
COLOR_STATBOX_BG = "#ffffff"
COLOR_STATBOX_FG = "#111111"
COLOR_RESULT_CPM = "#2C3E50"
COLOR_RESULT_WPM = "#18BC9C"
