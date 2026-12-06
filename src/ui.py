'''This module handles all ui elements of the game.'''

import pygame

# Window dimensions
WIDTH, HEIGHT = 1280, 800

# Colors (RGB tuples)
BACKGROUND = (18, 18, 18)
FONT_COLOR = (255, 255, 255)
TILE_COLOR = (35, 35, 35)
TILE_BORDER_COLOR = (90, 90, 90)
CORRECT_COLOR = (83, 141, 78)
PRESENT_COLOR = (181, 159, 59)
ABSENT_COLOR = (58, 58, 60)
ERROR_COLOR = (220, 70, 70)
BUTTON_GREEN = (83, 190, 110)
BUTTON_TEXT_COLOR = (18, 18, 18)

# Game board dimensions
ROWS = 5
TILE_SIZE = 64
TILE_GAP = 10

# Requirement 13: Vowel hint button (x, y, width, height)
HINT_BUTTON = pygame.Rect(WIDTH // 2 - 110, 730, 220, 50)
EXIT_BUTTON = pygame.Rect(WIDTH - 224, 24, 200, 60)

# Mode selection buttons (Requirement 16.1)
MODE_BUTTONS = {
    "SOLO": pygame.Rect(WIDTH // 2 - 140, 320, 280, 65),
    "VS": pygame.Rect(WIDTH // 2 - 140, 415, 280, 65),
}

# Difficulty selection buttons (x, y, width, height)
DIFFICULTY_BUTTONS = {
    "EASY": pygame.Rect(WIDTH // 2 - 140, 300, 280, 65),
    "MEDIUM": pygame.Rect(WIDTH // 2 - 140, 395, 280, 65),
    "HARD": pygame.Rect(WIDTH // 2 - 140, 490, 280, 65),
}


def make_fonts():
    """Create the title, body, and tile fonts used by the interface.

    Returns:
        A mapping with `title`, `body`, and `tile` Pygame fonts.
    """
    return {
        "title": pygame.font.Font(None, 120),
        "body": pygame.font.Font(None, 40),
        "tile": pygame.font.Font(None, 64)
    }


def draw_text(screen, text, font, color, center):
    """Draw text centered at the given screen position.

    Preconditions:
        `screen` is a Pygame surface,
        `font` is a Pygame font, 
        and `center` is an (x, y) position.
    """
    surface = font.render(text, True, color)
    screen.blit(surface, surface.get_rect(center=center))


def draw_exit_button(screen, fonts):
    """Draw the exit button using the body font.

    Preconditions:
        `fonts` contains a `body` font.
    """
    pygame.draw.rect(screen, ERROR_COLOR, EXIT_BUTTON, border_radius=10)
    draw_text(
        screen, "Exit Game", fonts["body"], FONT_COLOR, EXIT_BUTTON.center
        )


def draw_start_screen(screen, fonts):
    """Draw the title screen and its Enter-to-play prompt.

    Preconditions:
        `fonts` contains `title` and `body` fonts.
    """
    screen.fill(BACKGROUND)

    draw_text(
        screen, "WordlePlus", fonts["title"],FONT_COLOR, (WIDTH // 2, 220)
        )
    draw_text(
        screen, "Press Enter to play", fonts["body"],FONT_COLOR, (WIDTH // 2, 330)
        )


def draw_difficulty_screen(screen, fonts):
    """Draw the Easy, Medium, and Hard selection screen.

    Preconditions:
        `fonts` contains `title` and `body` fonts.
    """
    # Clear the previous game before showing difficulty selection.
    screen.fill(BACKGROUND)
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 175))
    screen.blit(overlay, (0, 0))

    draw_text(
        screen, "Select Difficulty", fonts["title"], FONT_COLOR, (WIDTH // 2, 160)
    )

    draw_text(
        screen, "Choose a difficulty to begin:", fonts["body"], FONT_COLOR, (WIDTH // 2, 235)
    )

    button_colors = {
        "EASY": CORRECT_COLOR,
        "MEDIUM": PRESENT_COLOR,
        "HARD": ERROR_COLOR,
    }

    for label, rect in DIFFICULTY_BUTTONS.items():
        pygame.draw.rect(screen, button_colors[label], rect, border_radius=8)
        pygame.draw.rect(screen, TILE_BORDER_COLOR, rect, width=2, border_radius=8)
        draw_text(screen, label, fonts["body"], FONT_COLOR, rect.center)

    draw_text(
        screen,
        "Click a button or press E (Easy), M (Medium), or H (Hard)",
        fonts["body"],
        FONT_COLOR,
        (WIDTH // 2, 625)
    )


def get_difficulty_click(position):
    """Return the clicked difficulty, or ``None`` if no button was clicked.

    Args:
        position: An (x, y) screen position.
    """
    for difficulty, rect in DIFFICULTY_BUTTONS.items():
        if rect.collidepoint(position):
            return difficulty
    return None


def draw_game_board(screen, current_guess, fonts, guesses=None, word_length=5):
    """Draws the 5x5 game board and displays typed letters.

    Args:
        screen (pygame.Surface): The game window.
        current_guess (str): Letters currently entered by the player.
        guesses (list): Submitted guesses and their evaluated letter states.
        word_length (int): Number of letter tiles in each row.

    Preconditions:
        Each submitted guess is a (word, states) pair with at least
        `word_length` letters and states.
    """
    # Calculate the total board dimensions.
    board_width = word_length * TILE_SIZE + (word_length - 1) * TILE_GAP
    board_height = ROWS * TILE_SIZE + (ROWS - 1) * TILE_GAP

    # Calculate the top-left corner to center the board.
    start_x = (WIDTH - board_width) // 2
    start_y = (HEIGHT - board_height) // 2 + 50

    # Draw each tile.
    for row in range(ROWS):
        for col in range(word_length):
            x = start_x + col * (TILE_SIZE + TILE_GAP)
            y = start_y + row * (TILE_SIZE + TILE_GAP)
            tile = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)

            letter = ""
            color = TILE_COLOR 

            # Fill the tile with the appropriate color based on the guess state or current guess.
            if guesses and row < len(guesses):
                word, states = guesses[row]
                letter = word[col]
                color = {
                    "correct": CORRECT_COLOR,
                    "present": PRESENT_COLOR,
                    "absent": ABSENT_COLOR
                }[states[col]]
            elif row == len(guesses or []) and col < len(current_guess):
                letter = current_guess[col]

            pygame.draw.rect(screen, color, tile)
            pygame.draw.rect(screen, TILE_BORDER_COLOR, tile, width=2)

            if letter:
                draw_text(
                    screen, letter, fonts["tile"], FONT_COLOR,
                    (x + TILE_SIZE // 2, y + TILE_SIZE // 2)
                )


def draw_game_placeholder(
    screen,
    fonts,
    current_guess="",
    guesses=None,
    error_message="",
    word_length=5,
    score=0,
    vowel_hint=None,
    hint_used=False
):
    """Draw the solo game board, status, score, and optional vowel hint.

    Preconditions:
        `fonts` contains `body` and `tile` fonts; 
        `guesses` uses (word, states) pairs;
        `vowel_hint` matches the word length.
    """
    screen.fill(BACKGROUND)
    draw_text(
        screen,
        f"Type a {word_length}-letter word and press Enter",
        fonts["body"],
        FONT_COLOR,
        (WIDTH // 2, 170)
    )

    draw_text(
        screen, f"Score: {score}", fonts["body"], (245, 205, 85),
        (WIDTH // 2, 245)
    )

    if error_message:
        draw_text(
            screen, error_message, fonts["body"], ERROR_COLOR,
            (WIDTH // 2, 220)
        )

    draw_game_board(screen, current_guess, fonts, guesses, word_length)

    # Keep the revealed vowel positions visible above the hint button.
    if vowel_hint is not None:
        hint_text = "  ".join(
            letter if letter else "_" for letter in vowel_hint
        )
        draw_text(
            screen, hint_text, fonts["body"], PRESENT_COLOR,
            (WIDTH // 2, 680)
        )

    # Change the control's appearance and label after the one-time hint is used.
    button_color = ABSENT_COLOR if hint_used else BUTTON_GREEN
    pygame.draw.rect(screen, button_color, HINT_BUTTON, border_radius=12)
    if hint_used:
        pygame.draw.rect(
            screen, TILE_BORDER_COLOR, HINT_BUTTON, width=2, border_radius=12
        )
    button_text = "Hint Used" if hint_used else "Reveal Vowels"

    draw_text(
        screen,
        button_text,
        fonts["body"],
        FONT_COLOR if hint_used else BUTTON_TEXT_COLOR,
        HINT_BUTTON.center
    )


def draw_mode_screen(screen, fonts):
    """Draw the Solo/VS selection screen.

    Preconditions:
        `fonts` contains `title` and `body` fonts.
    """
    screen.fill(BACKGROUND)

    draw_text(
        screen, "Select Game Mode", fonts["title"],
        FONT_COLOR, (WIDTH // 2, 180)
    )

    draw_text(
        screen, "Choose a mode to continue:", fonts["body"],
        FONT_COLOR, (WIDTH // 2, 255)
    )

    button_colors = {
        "SOLO": CORRECT_COLOR,
        "VS": PRESENT_COLOR,
    }

    for label, rect in MODE_BUTTONS.items():
        pygame.draw.rect(screen, button_colors[label], rect, border_radius=8)
        pygame.draw.rect(screen, TILE_BORDER_COLOR, rect, width=2, border_radius=8)
        draw_text(screen, label, fonts["body"], FONT_COLOR, rect.center)

    draw_text(
        screen,
        "Click a button or press S (Solo) or V (VS)",
        fonts["body"],
        FONT_COLOR,
        (WIDTH // 2, 560)
    )


def get_mode_click(position):
    """Return the selected mode, or `None` if no mode button was clicked.

    Args:
        position: An (x, y) screen position.
    """
    for mode, rect in MODE_BUTTONS.items():
        if rect.collidepoint(position):
            return mode
    return None


def draw_vs_screen(screen, fonts, vs_game):
    """Draw the VS board, active turn, player labels, and guess feedback.

    Preconditions:
        `fonts` contains `body` and `tile` fonts; 
        `vs_game` provides the match state, current guess, and submitted (player, word, states) rows.
    """
    screen.fill(BACKGROUND)

    draw_text(
        screen, "VS Mode", fonts["title"],
        FONT_COLOR, (WIDTH // 2, 85)
    )

    # Display the active turn
    #  final results are rendered by end_screens.
    if not vs_game.game_over:
        status_text = f"Player {vs_game.current_player}'s turn"
        status_color = CORRECT_COLOR if vs_game.current_player == 1 else PRESENT_COLOR
        draw_text(screen, status_text, fonts["body"], status_color, (WIDTH // 2, 160))

    if vs_game.error_message:
        draw_text(
            screen, vs_game.error_message, fonts["body"],
            ERROR_COLOR, (WIDTH // 2, 200)
        )

    # Draw 5x6 grid
    vs_rows = 6
    word_length = 5
    board_width = word_length * TILE_SIZE + (word_length - 1) * TILE_GAP
    board_height = vs_rows * TILE_SIZE + (vs_rows - 1) * TILE_GAP
    start_x = (WIDTH - board_width) // 2
    start_y = (HEIGHT - board_height) // 2 + 55

    for row in range(vs_rows):
        # Identify which player submitted each completed row.
        if row < len(vs_game.guesses):
            player_num, word, states = vs_game.guesses[row]
            label_y = start_y + row * (TILE_SIZE + TILE_GAP) + TILE_SIZE // 2
            draw_text(
                screen, f"P{player_num}", fonts["body"],
                FONT_COLOR, (start_x - 45, label_y)
            )

        for col in range(word_length):
            x = start_x + col * (TILE_SIZE + TILE_GAP)
            y = start_y + row * (TILE_SIZE + TILE_GAP)
            tile = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)

            letter = ""
            color = TILE_COLOR
            if row < len(vs_game.guesses):
                _, word, states = vs_game.guesses[row]
                letter = word[col]
                color = {
                    "correct": CORRECT_COLOR,
                    "present": PRESENT_COLOR,
                    "absent": ABSENT_COLOR,
                }[states[col]]
            elif row == len(vs_game.guesses) and col < len(vs_game.current_guess):
                letter = vs_game.current_guess[col]

            pygame.draw.rect(screen, color, tile)
            pygame.draw.rect(screen, TILE_BORDER_COLOR, tile, width=2)

            if letter:
                draw_text(
                    screen, letter, fonts["tile"],
                    FONT_COLOR, (x + TILE_SIZE // 2, y + TILE_SIZE // 2)
                )
