"""Game rules used by the WordlePlus application."""


def evaluate_guess(guess, target):
    """Return the Wordle-style state for each letter in `guess`.

    `correct` marks the right letter in the right place, 
    `present` marks a letter that occurs elsewhere in the word, 
    and `absent` marks all other letters.  
    Matching correct positions first also handles repeated letters correctly.

    Preconditions:
        `guess` and `target` are both strings of equal length and in the same case.

    Return:
        A list containing `correct`, `present`, or `absent` for each letter in `guess`.
    """
    states = ["absent"] * len(guess)
    remaining = list(target)

    # Identify correct letters in the correct positions
    for index, letter in enumerate(guess):
        if letter == target[index]:
            states[index] = "correct"
            remaining[index] = None

    # Identify letters that are present but in the wrong position
    for index, letter in enumerate(guess):
        if states[index] == "absent" and letter in remaining:
            states[index] = "present"
            remaining[remaining.index(letter)] = None

    return states


def check_win(guess: str, target_word: str) -> bool:
    """Return whether `guess` matches `target_word`.

    Preconditions:
        `guess` and `target_word` are both strings of equal length and in the same case.

    Return:
        TRUE when the words match, otherwise FALSE.
    """
    return guess.upper() == target_word.upper()


def has_lost(guesses, target: str, maximum_guesses: int = 5) -> bool:
    """Return whether the player has used all guesses without finding `target` word.

    Preconditions:
        `guesses` contains (guess, states) pairs, 
        `maximum_guesses` is positive, 
        and submitted guesses use the same case as `target`.

    Return:
        TRUE if the guess limit is reached and the last guess differs from `target`
        otherwise FALSE.
    """
    return len(guesses) >= maximum_guesses and guesses[-1][0] != target


def get_vowel_hint(target_word: str) -> list:
    """Return the positions of vowels in `target_word`, leaving consonants as empty strings.
    """
    vowels = "AEIOU"

    return [
        letter if letter.upper() in vowels else ""
        for letter in target_word
    ]
