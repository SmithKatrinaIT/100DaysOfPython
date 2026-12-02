"""Browser version of the Typing Speed Test.

Flask serves the page and generates words. The test itself (timer, highlighting,
scoring) runs in the browser in static/js/typing_test.js, because it reacts to
every keystroke.

This folder is self-contained and does not import the desktop (Tkinter) app.

Local:  python app.py              -> http://127.0.0.1:5000
Render: gunicorn app:app
"""
import os

from flask import Flask, jsonify, render_template, request
from wonderwords import RandomWord

# Same settings as the desktop app (typing_test/config.py)
TEST_DURATION = 60  # seconds; fixed
WORD_COUNT = 200
WORD_MAX_LENGTH = 10
PLACEHOLDER_TEXT = "Begin typing here to start the test"
MAX_WORD_REQUEST = 500  # cap so one request can't ask the server for millions of words

app = Flask(__name__)
random_word = RandomWord()


def generate_words(count: int) -> list[str]:
    """Returns `count` random single words (no spaces), each at most WORD_MAX_LENGTH characters.

    Phrases like "ad hoc" are excluded because pressing space submits a word,
    so they could never be typed correctly.
    """
    return random_word.random_words(
        count,
        word_max_length=WORD_MAX_LENGTH,
        exclude_with_spaces=True,
    )


@app.get("/")
def index():
    return render_template(
        "index.html",
        words=generate_words(WORD_COUNT),
        duration=TEST_DURATION,
        word_count=WORD_COUNT,
        placeholder=PLACEHOLDER_TEXT,
    )


@app.get("/api/words")
def api_words():
    """Returns a fresh word list as JSON. Used by Restart."""
    count = request.args.get("count", default=WORD_COUNT, type=int)
    count = max(1, min(count, MAX_WORD_REQUEST))
    return jsonify(words=generate_words(count))


@app.get("/healthz")
def health_check():
    """Lightweight endpoint for Render's health check."""
    return "ok"


if __name__ == "__main__":
    # Debug only when explicitly asked for; never on a public server
    app.run(
        host="127.0.0.1",
        port=int(os.environ.get("PORT", 5001)),
        debug=os.environ.get("FLASK_DEBUG") == "1",
    )
