"""Random word generation for the test."""
from wonderwords import RandomWord

from typing_test.config import WORD_MAX_LENGTH


def generate_words(count: int) -> list[str]:
    """Returns `count` random single words (no spaces), each at most WORD_MAX_LENGTH characters.

    Phrases like "ad hoc" are excluded because pressing space submits a word,
    so they could never be typed correctly.
    """
    return RandomWord().random_words(
        count,
        word_max_length=WORD_MAX_LENGTH,
        exclude_with_spaces=True,
    )
