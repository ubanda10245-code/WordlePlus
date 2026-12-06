"""This module handles all input events from the user."""

import pygame


def get_actions():
    """Translate queued Pygame events into game actions.

    Preconditions:
        Pygame is initialized and its event subsystem is available.

    Returns:
        A list of (action, value) tuples in event order.
        Actions are `quit`, `enter`, `backspace`, `letter`, or `click`.
        Values are `None` for quit/enter/backspace, uppercase letters for letter actions, and
        screen coordinates for click actions.
    """
    actions = []

    # Normalize supported quit, keyboard, and primary-button events.
    for event in pygame.event.get():

        # Handle quit
        if event.type == pygame.QUIT:
            actions.append(("quit", None))

        # Handle keyboard input
        elif event.type == pygame.KEYDOWN:

            # Handle Enter key
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                actions.append(("enter", None))

            # Handle Backspace key
            elif event.key == pygame.K_BACKSPACE:
                actions.append(("backspace", None))

            # Ignore non-ASCII, non-letter, and multi-character key events.
            elif (
                len(getattr(event, "unicode", "")) == 1
                and getattr(event, "unicode", "").isascii()
                and getattr(event, "unicode", "").isalpha()
            ):
                actions.append(("letter", event.unicode.upper()))

        # Handle mouse click
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            actions.append(("click", event.pos))

    return actions
