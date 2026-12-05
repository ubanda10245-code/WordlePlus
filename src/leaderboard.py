"""Prompt for and persist completed WordlePlus game records."""

from pathlib import Path

import pygame

import ui

RECORDS_FILE = Path(__file__).with_name("game_records.txt")
BACKGROUND = (18, 18, 18)
FONT_COLOR = (255, 255, 255)
ERROR_COLOR = (220, 70, 70)
PLAYER_NAME_LENGTH = 3
MAX_NAME_LENGTH = 20
BACK_BUTTON = pygame.Rect(15, 15, 230, 60)
MAX_DISPLAYED_RECORDS = 10


def prompt_player_name(screen, font):
    player_name = ""
    error_message = ""
    clock = pygame.time.Clock()
    width, height = screen.get_size()

    while True:
        for event in pygame.event.get(): #if player quits game at name screen completes name as none 
            if event.type == pygame.QUIT:
                return None
            if event.type != pygame.KEYDOWN:
                continue
            #validates player name length
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if len(player_name) == PLAYER_NAME_LENGTH:
                    return player_name
                if len(player_name) < PLAYER_NAME_LENGTH:
                    error_message = "Invalid name: too short; enter 3 letters."
                else:
                    error_message = "Invalid name: too long; enter 3 letters."
            elif event.key == pygame.K_BACKSPACE:
                player_name = player_name[:-1]
                error_message = ""
            elif (
                len(player_name) < MAX_NAME_LENGTH
                and len(event.unicode) == 1
                and event.unicode.isascii()
                and event.unicode.isalpha()
            ):
                player_name += event.unicode
                error_message = ""

        screen.fill(BACKGROUND)
        prompt = font.render(
            "Game complete! Enter your name:", True, FONT_COLOR
        )
        entered_name = font.render(player_name, True, FONT_COLOR)
        instruction = font.render("Press Enter to save", True, FONT_COLOR)
        screen.blit(
            prompt, prompt.get_rect(center=(width // 2, height // 2 - 60))
        )
        screen.blit(
            entered_name, entered_name.get_rect(center=(width // 2, height // 2))
        )
        screen.blit(
            instruction,
            instruction.get_rect(center=(width // 2, height // 2 + 60)),
        )
        if error_message:
            error = font.render(error_message, True, ERROR_COLOR)
            screen.blit(
                error, error.get_rect(center=(width // 2, height // 2 + 110))
            )
        pygame.display.flip()
        clock.tick(30)


def save_game_record(
    player_name, guesses_used, score, difficulty, records_file=RECORDS_FILE
):

    name = player_name.strip()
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

    with Path(records_file).open("a", encoding="utf-8", newline="\n") as records:
        records.write(f"{name},{guesses_used},{score},{difficulty}\n")


def sort_saved_records(records_file=RECORDS_FILE):
    path = Path(records_file)
    entries = []

    with path.open("r", encoding="utf-8", newline="") as records:
        for line_number, line in enumerate(records, start=1):
            if not line.strip():
                continue
            fields = line.rstrip("\r\n").split(",")
            if len(fields) != 4:
                raise ValueError(f"Invalid game record on line {line_number}.")
            name, guesses, score, difficulty = fields
            try:
                entries.append((name, int(guesses), int(score), difficulty))
            except ValueError as error:
                raise ValueError(
                    f"Invalid numeric value in game record on line {line_number}."
                ) from error

    entries.sort(key=lambda entry: entry[2], reverse=True)
    with path.open("w", encoding="utf-8", newline="\n") as records:
        for name, guesses, score, difficulty in entries:
            records.write(f"{name},{guesses},{score},{difficulty}\n")

    return entries


def draw_leaderboard_screen(screen, fonts, entries):
    screen.fill(ui.BACKGROUND)
    pygame.draw.rect(screen, ui.BUTTON_GREEN, BACK_BUTTON, border_radius=10)
    ui.draw_text(
        screen, "Back", fonts["body"], ui.BUTTON_TEXT_COLOR,
        BACK_BUTTON.center
    )
    ui.draw_text(
        screen, "Leaderboard", fonts["title"], FONT_COLOR,
        (ui.WIDTH // 2, 135)    )


    visible_entries = entries[:MAX_DISPLAYED_RECORDS]
    if not visible_entries:
        ui.draw_text(
            screen, "No scores saved yet.", fonts["body"], FONT_COLOR,
            (ui.WIDTH // 2, 300)
        )
        return

    for place, entry in enumerate(visible_entries, start=1):
        name, _, score, _ = entry
        ui.draw_text(
            screen,
            f"{place}. {name} {score}",
            fonts["body"],
            FONT_COLOR,
            (ui.WIDTH // 2, 265 + (place - 1) * 45),
        )


def is_back_click(position):
    """Return whether *position* is inside the leaderboard back button."""
    return BACK_BUTTON.collidepoint(position)


def record_game(screen, font, guesses_used, score, difficulty):
    """Prompt for a name and save the completed game; return False if quitting."""
    player_name = prompt_player_name(screen, font)
    if player_name is None:
        return False

    save_game_record(player_name, guesses_used, score, difficulty)
    return True
