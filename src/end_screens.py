"""End-screen rendering and retry-button helpers."""

import random

import pygame

import ui

# Celebration colors (RGB tuples)
GREEN = ui.BUTTON_GREEN
YELLOW = (245, 205, 85)
PINK = (255, 120, 160)
BLUE = (100, 180, 255)
PURPLE = (180, 130, 255)
RED = (235, 90, 90)
CONFETTI_COLORS = [GREEN, YELLOW, PINK, BLUE, PURPLE, RED]

# rect(x, y, width, height)
RETRY_BUTTON = pygame.Rect(ui.WIDTH // 2 - 190, 565, 380, 70)
TITLE_BUTTON = pygame.Rect(15, 15, 230, 60)
LEADERBOARD_BUTTON = pygame.Rect(ui.WIDTH - 245, 15, 230, 60)


def make_confetti(seed, count=70):
    """Return confetti pieces as (x, y, color, size) tuples.
 
    Uses its own random generator, so the pieces stay in the same place and
    the global random state (used to choose target words) is not touched.
    """
    rng = random.Random(seed)
    pieces = []
    for i in range(count):
        x = rng.randint(30, ui.WIDTH - 30)
        y = rng.randint(30, ui.HEIGHT - 30)
        color = rng.choice(CONFETTI_COLORS)
        size = rng.randint(4, 9)
        pieces.append((x, y, color, size))
    return pieces
confetti = make_confetti(seed=42)


def draw_title_button(screen, fonts):
    """Draw the button that returns to the title screen."""
    pygame.draw.rect(screen, GREEN, TITLE_BUTTON, border_radius=10)
    ui.draw_text(
        screen,
        "Title Screen",
        fonts["body"],
        ui.BUTTON_TEXT_COLOR,
        TITLE_BUTTON.center
    )


def draw_leaderboard_button(screen, fonts):
    """Draw the button that opens the leaderboard from the win screen."""
    pygame.draw.rect(screen, GREEN, LEADERBOARD_BUTTON, border_radius=10)
    ui.draw_text(
        screen,
        "Leaderboard",
        fonts["body"],
        ui.BUTTON_TEXT_COLOR,
        LEADERBOARD_BUTTON.center
    )


def draw_retry_button(screen, fonts):
    """Draw the Retry button used by both end screens."""
    pygame.draw.rect(screen, GREEN, RETRY_BUTTON, border_radius=12)
    ui.draw_text(
        screen,
        "Press Enter to Retry",
        fonts["body"],
        ui.BUTTON_TEXT_COLOR,
        RETRY_BUTTON.center
    )


def draw_win_screen(screen, fonts, score=0):
    """Display a celebration over the already-drawn board when the player wins."""
 
    overlay = pygame.Surface((ui.WIDTH, ui.HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 230))
    screen.blit(overlay, (0, 0))
 
    # Colorful confetti
    for x, y, color, size in confetti:
        pygame.draw.rect(
            screen,
            color,
            (x, y, size, size),
            border_radius=2
        )
 
    # Main title
    ui.draw_text(
        screen,
        "YOU WIN!",
        fonts["title"],
        GREEN,
        (ui.WIDTH // 2, 220)
    )
 
    # Congratulations message
    ui.draw_text(
        screen,
        "Congratulations!",
        fonts["body"],
        ui.FONT_COLOR,
        (ui.WIDTH // 2, 330)
    )
    # Requirement 12.3: Display final score
    ui.draw_text(
        screen,
        f"Final Score: {score}",
        fonts["body"],
        YELLOW,
        (ui.WIDTH // 2, 410)
    )
 
    draw_retry_button(screen, fonts)
    draw_title_button(screen, fonts)
    draw_leaderboard_button(screen, fonts)
 
    return RETRY_BUTTON


def draw_lose_screen(screen, fonts, target_word, score=0):
    """Draw the lose message over the board, with the Retry button.
 
    The board must already be drawn on *screen* before this is called.
    """
    overlay = pygame.Surface((ui.WIDTH, ui.HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 175))
    screen.blit(overlay, (0, 0))

    ui.draw_text(screen, "Out of guesses", fonts["title"], ui.FONT_COLOR,
                 (ui.WIDTH // 2, 300))
    ui.draw_text(screen, "The word was " + target_word, fonts["body"],
                 ui.FONT_COLOR, (ui.WIDTH // 2, 485))
    # Requirement 12.3: Display final score
    ui.draw_text(
        screen,
        f"Final Score: {score}",
        fonts["body"],
        YELLOW,
        (ui.WIDTH // 2, 530)
    )
 
    draw_retry_button(screen, fonts)
    draw_title_button(screen, fonts)
 
    return RETRY_BUTTON


def draw_vs_results_screen(screen, fonts, winner, target_word):
    """Display the VS match result over the board with a rematch prompt."""
    overlay = pygame.Surface((ui.WIDTH, ui.HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 210))
    screen.blit(overlay, (0, 0))

    if winner == "TIE":
        title = "TIE GAME!"
        title_color = YELLOW
    else:
        title = f"PLAYER {winner} WINS!"
        title_color = GREEN if winner == 1 else YELLOW

    if winner != "TIE":
        for x, y, color, size in confetti:
            pygame.draw.rect(
                screen, color, (x, y, size, size), border_radius=2
            )

    # Main title
    ui.draw_text(
        screen, title, fonts["title"], title_color, (ui.WIDTH // 2, 245)
    )

    # Word reveal
    ui.draw_text(
        screen,
        f"The word was {target_word}",
        fonts["body"],
        ui.FONT_COLOR,
        (ui.WIDTH // 2, 390)
    )

    # Rematch prompt
    pygame.draw.rect(screen, GREEN, RETRY_BUTTON, border_radius=12)
    ui.draw_text(
        screen,
        "Press Enter to Rematch",
        fonts["body"],
        ui.BUTTON_TEXT_COLOR,
        RETRY_BUTTON.center
    )
    draw_title_button(screen, fonts)

    return RETRY_BUTTON


def is_title_click(position):
    """Return whether *position* is inside the Title Screen button."""
    return TITLE_BUTTON.collidepoint(position)


def is_leaderboard_click(position):
    """Return whether *position* is inside the win-screen leaderboard button."""
    return LEADERBOARD_BUTTON.collidepoint(position)


def is_retry_click(position):
    """Return whether *position* is inside the Retry button."""
    return RETRY_BUTTON.collidepoint(position)
