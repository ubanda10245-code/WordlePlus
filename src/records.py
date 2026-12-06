"""Persist and retrieve completed WordlePlus game records."""

from pathlib import Path

RECORDS_FILE = Path(__file__).with_name("game_records.txt")
PLAYER_NAME_LENGTH = 3


def save_game_record(player_name, guesses_used, score, difficulty, records_file=RECORDS_FILE):
    """Validate and append one completed game record.

    Preconditions:
        `player_name` is a string; 
        `records_file` is a writable path.

    Raises:
        ValueError: If player_name is not exactly three letters,
         guesses_used is not a positive integer, 
         score is not an integer, 
         or difficulty is not one of "EASY", "MEDIUM", or "HARD".
    """
    # Validate inputs for player name, guesses used, score, and difficulty.
    name = player_name.strip().upper()
    if (
        len(name) != PLAYER_NAME_LENGTH
        or not name.isascii()
        or not name.isalpha()
    ):
        raise ValueError("Player name must be exactly three letters.")
    
    if not isinstance(guesses_used, int) or guesses_used < 1:
        raise ValueError("Guesses used must be a positive integer.")
    
    if not isinstance(score, int):
        raise ValueError("Score must be an integer.")
    
    if difficulty not in ("EASY", "MEDIUM", "HARD"):
        raise ValueError("Difficulty must be EASY, MEDIUM, or HARD.")

    # Append new record to the records file in <name>,<guesses_used>,<score>,<difficulty> format.
    with Path(records_file).open("a", encoding="utf-8", newline="\n") as records:
        records.write(f"{name},{guesses_used},{score},{difficulty}\n")


def sort_saved_records(records_file=RECORDS_FILE):
    """Read, rank, and sort records in the saved records file.

    Preconditions:
        `records_file` exists and every entry is a comma-separated four-field record.
        Every entry is in the format <name>,<guesses_used>,<score>,<difficulty> where:
            - <name> is a string of three letters,
            - <guesses_used> is a positive integer,
            - <score> is an integer,
            - <difficulty> is one of "EASY", "MEDIUM", or "HARD".

    Returns:
        A list of (name, guesses, score, difficulty) tuples, ordered by
        descending score, then ascending guesses and case-insensitive name.

    Raises:
        ValueError: If a record has the wrong number of fields 
        or contains a non-integer guesses
        or score value.
    """
    path = Path(records_file)
    entries = []

    # Parse nonblank lines and raise malformed data using its source line.
    with path.open("r", encoding="utf-8", newline="") as records:
        for line_number, line in enumerate(records, start=1):
            if not line.strip():
                continue

            fields = line.rstrip("\r\n").split(",")

            if len(fields) != 4:
                raise ValueError(
                    f"Invalid game record on line {line_number}."
                )

            name, guesses, score, difficulty = fields

            try:
                entries.append(
                    (name, int(guesses), int(score), difficulty)
                )
            except ValueError as error:
                raise ValueError(
                    f"Invalid numeric value in game record on line {line_number}."
                ) from error

    # Rank by score, then use guesses and name for deterministic tie-breaking.
    entries.sort(
        key=lambda entry: (
            -entry[2],
            entry[1],
            entry[0].casefold()
        )
    )

    # Persist the sorted order so future reads see the same ranking.
    with path.open("w", encoding="utf-8", newline="\n") as records:
        for name, guesses, score, difficulty in entries:
            records.write(
                f"{name},{guesses},{score},{difficulty}\n"
            )

    return entries
