"""Load and select words for WordlePlus."""

from pathlib import Path
import random

BASE_DIR = Path(__file__).resolve().parent

# Each difficulty maps to its word list and required answer length.
DIFFICULTY_CONFIG = {
    "EASY": (BASE_DIR / "word_dictionary_easy.txt", 4),
    "MEDIUM": (BASE_DIR / "word_dictionary_medium.txt", 5),
    "HARD": (BASE_DIR / "word_dictionary_hard.txt", 6),
}


def get_words(difficulty="MEDIUM"):
    """Load uppercase words that match the difficulty.
    Returns:
        Alphabetic words of the configured length, normalized to uppercase.
    """
    dictionary_path, word_length = DIFFICULTY_CONFIG.get(
        difficulty.upper(), DIFFICULTY_CONFIG["MEDIUM"]
    )
    with dictionary_path.open(encoding="utf-8") as dictionary:
        # Normalize entries and discard words that do not meet the game format.
        return [
            word.strip().upper()
            for word in dictionary
            if len(word.strip()) == word_length and word.strip().isalpha()
        ]


def choose_word(previous_word=None, difficulty="MEDIUM"):
    """Choose a random target, avoiding the previous word when possible.

    Returns:
        A randomly selected uppercase word from the chosen dictionary,
        that is not the same as previous_word unless it is the only option.
    """
    words = get_words(difficulty)
    choices = [word for word in words if word != previous_word]
    selected_word = random.choice(choices or words)

    # Debug chosen word for testing.
    # print(f"Chosen word: {selected_word}")

    return selected_word
