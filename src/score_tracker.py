"""Score calculation functions for WordlePlus."""

POINTS_PER_LETTER = 10
POINTS_PER_UNUSED_GUESS = 20
MAX_GUESSES = 5
HINT_PENALTY = 20


def calculate_letter_points(states):
    """Award points for each correctly placed letter.

    Preconditions:
        `states` is a collection supporting `count`.

    Returns:
        The number of `correct` states multiplied by POINTS_PER_LETTER.
    """
    correct_letters = states.count("correct")
    return correct_letters * POINTS_PER_LETTER


def calculate_win_bonus(guesses_used):
    """Return a win bonus based on the number of guesses used.

    Args:
        guesses_used: Positive integer count of guesses used to win.

    Returns:
        A bonus that decreases as more guesses are used; returns zero when
        guesses_used exceeds MAX_GUESSES.

    Raises:
        ValueError: If guesses_used is not an integer greater than zero.
    """
    if not isinstance(guesses_used, int) or guesses_used < 1:
        raise ValueError("Guesses used must be a positive integer.")
    if guesses_used > MAX_GUESSES:
        return 0

    unused_guesses = MAX_GUESSES - guesses_used + 1
    return unused_guesses * POINTS_PER_UNUSED_GUESS


def calculate_hint_penalty():
    """Return the configured point penalty for using a vowel hint.

    Returns:
        The integer point penalty HINT_PENALTY.
    """
    return HINT_PENALTY