"""Prompt for and display completed WordlePlus game records."""

import pygame

import records
import ui

BACKGROUND = (18, 18, 18)
FONT_COLOR = (255, 255, 255)
ERROR_COLOR = (220, 70, 70)
PLAYER_NAME_LENGTH = 3
MAX_NAME_LENGTH = 20
BACK_BUTTON = pygame.Rect(15, 15, 230, 60)
MAX_DISPLAYED_RECORDS = 10


def prompt_player_name(screen, font):
    """Collect and return a three-letter uppercase name.

    Preconditions:
        Pygame is initialized; `screen` is a display surface 
        and `font` is a Pygame font.

    Return:
        Three uppercase ASCII letters when Enter confirms a valid name, 
        or None if the player quits.
    """
    player_name = ""
    error_message = ""
    clock = pygame.time.Clock()
    width, height = screen.get_size()

    while True:
        # Accept letters, allow corrections, and confirm only a three-letter name.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type != pygame.KEYDOWN:
                continue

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
                player_name += event.unicode.upper()
                error_message = ""

        # Draw title and prompt for player name
        screen.fill(BACKGROUND)
        prompt = font.render(
            "Game complete! Enter your Player name as 3 letters:", True, FONT_COLOR
        )

        # Draw the prompt, entered name, and instructions on the screen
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

        # Display any validation feedback if the name is not valid.
        if error_message:
            error = font.render(error_message, True, ERROR_COLOR)
            screen.blit(
                error, error.get_rect(center=(width // 2, height // 2 + 110))
            )
        pygame.display.flip()
        clock.tick(30)


def get_leaderboard_entries(entries, difficulty=None, current_player_record=None):
    """Select the five highest scores and keep the current player's record last.

    Preconditions:
        `entries` is ranked highest-first and contains four-item records;
        `difficulty` is an optional difficulty filter.

    Return:
        The first five matching records, followed by the current player's
        record when supplied.
    """
    filtered_entries = entries if difficulty is None else [
        entry for entry in entries if entry[3].upper() == difficulty.upper()
    ]

    # Keep the five highest-ranked records for this difficulty.
    leaderboard_entries = filtered_entries[:5]

    # Always show the current player's record separately after the ranked rows.
    if current_player_record is not None:
        leaderboard_entries.append(current_player_record)

    return leaderboard_entries


def draw_leaderboard_screen(screen, fonts, entries, current_player_record=None):
    """Display leaderboard entries and mark the current player. 
    Only the top five entries are shown, but the current player's record is always visible.

    Preconditions:
        `screen` is a Pygame surface, 
        `fonts` contains `body` and `title` fonts,
        and each entry is a (name, guesses, score, difficulty) record.
    
    Return:
        None if there are no entries, otherwise the rectangle used by the Back button.
    """
    screen.fill(ui.BACKGROUND)

    pygame.draw.rect(
        screen, ui.BUTTON_GREEN, BACK_BUTTON, border_radius=10
    )

    # Draw the back button
    ui.draw_text(
        screen,
        "Back",
        fonts["body"],
        ui.BUTTON_TEXT_COLOR,
        BACK_BUTTON.center,
    )

    # Draw the leaderboard title
    ui.draw_text(
        screen,
        "Leaderboard",
        fonts["title"],
        FONT_COLOR,
        (ui.WIDTH // 2, 135),
    )

    if not entries:
        ui.draw_text(
            screen,
            "No scores saved yet.",
            fonts["body"],
            FONT_COLOR,
            (ui.WIDTH // 2, 300),
        )
        return

    # Label the columns before drawing the ranked rows.
    ui.draw_text(
        screen, "Rank", fonts["body"], FONT_COLOR, (155, 215)
    )
    ui.draw_text(
        screen, "Player", fonts["body"], FONT_COLOR, (365, 215)
    )
    ui.draw_text(
        screen, "Guesses", fonts["body"], FONT_COLOR, (620, 215)
    )
    ui.draw_text(
        screen, "Score", fonts["body"], FONT_COLOR, (835, 215)
    )
    ui.draw_text(screen, "Difficulty", fonts["body"], FONT_COLOR, (1060, 215))

    # Draw each row and distinguish the current player's record.
    for index, entry in enumerate(entries):
        name, guesses, score, difficulty = entry

        is_current_player = (
            current_player_record is not None
            and entry == current_player_record
            and index == len(entries) - 1
        )

        is_separate_current = is_current_player and index >= 5
        rank_text = "You" if is_separate_current else str(index + 1)

        y_position = 270 + index * 65

        # Draw the rank, player name, guesses, and score for this row.
        ui.draw_text(
            screen,
            rank_text,
            fonts["body"],
            FONT_COLOR,
            (155, y_position),
        )

        player_text = f"{name} (You)" if is_current_player else name

        # Draw the player name, guesses, and score for this row.
        ui.draw_text(
            screen,
            player_text,
            fonts["body"],
            FONT_COLOR,
            (365, y_position),
        )

        # Draw the guesses for this row.
        ui.draw_text(
            screen,
            str(guesses),
            fonts["body"],
            FONT_COLOR,
            (620, y_position),
        )

        # Draw the score for this row.
        ui.draw_text(
            screen,
            str(score),
            fonts["body"],
            FONT_COLOR,
            (835, y_position),
        )
        ui.draw_text(screen, difficulty.title(), fonts["body"], FONT_COLOR, (1060, y_position))


def is_back_click(position):
    """Return whether an (x, y) position is inside the back button."""
    return BACK_BUTTON.collidepoint(position)


def record_game(screen, font, guesses_used, score, difficulty):
    """Prompt for and save a completed game record.

    Return:
        The current player's (name, guesses, score, difficulty) record, 
        or None if the player quits the name prompt.
    """
    player_name = prompt_player_name(screen, font)

    if player_name is None:
        return None

    records.save_game_record(player_name, guesses_used, score, difficulty)

    return (
        player_name.upper(),
        guesses_used,
        score,
        difficulty
    )
