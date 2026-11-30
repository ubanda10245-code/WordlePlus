# Mode selection buttons (Requirement 16.1)
MODE_BUTTONS = {
    "SOLO": pygame.Rect(WIDTH // 2 - 140, 320, 280, 65),
    "VS": pygame.Rect(WIDTH // 2 - 140, 415, 280, 65),
}


def draw_mode_screen(screen, fonts):
    """Display mode selection screen with SOLO and VS options (Requirement 16.1)."""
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
    """Return 'SOLO' or 'VS' if position clicks a mode button, else None."""
    for mode, rect in MODE_BUTTONS.items():
        if rect.collidepoint(position):
            return mode
    return None


def draw_vs_screen(screen, fonts, vs_game):
    """Draw the VS mode board, turn indicator, player labels, and outcome (Requirement 16)."""
    screen.fill(BACKGROUND)

    draw_text(
        screen, "VS Mode", fonts["title"],
        FONT_COLOR, (WIDTH // 2, 85)
    )

    # Display active turn or final match outcome
    if not vs_game.game_over:
        status_text = f"Player {vs_game.current_player}'s turn"
        status_color = CORRECT_COLOR if vs_game.current_player == 1 else PRESENT_COLOR
    elif vs_game.winner == "TIE":
        status_text = f"Tie Game! The word was {vs_game.target_word} (Press Enter for Rematch)"
        status_color = PRESENT_COLOR
    else:
        status_text = f"Player {vs_game.winner} Wins! (Press Enter for Rematch)"
        status_color = CORRECT_COLOR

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
        # Show P1 / P2 label beside submitted rows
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
