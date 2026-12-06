"""Handles VS mode game state and turn-based logic for two players."""

import random
import game_logic
import word_manager

VS_WORD_LENGTH = 5
VS_MAX_GUESSES = 6


class VSGame:
    """Manages state and rules for a 2-player VS Wordle match."""

    def __init__(self, previous_word=None):
        """Create the VS match with a new medium-difficulty target.

        Args:
            previous_word: Optional word to avoid selecting again when another
                word is available.
        """
        self.target_word = word_manager.choose_word(previous_word, "MEDIUM")
        self.current_player = random.choice([1, 2])
        self.current_guess = ""
        # Stores tuples of (player_num, guess_word, letter_states)
        self.guesses = []
        self.error_message = ""
        self.winner = None  # 1, 2, or "TIE"
        self.game_over = False


    def add_letter(self, letter):
        """Append a letter if the match is active and the guess has room.
        """
        if not self.game_over and len(self.current_guess) < VS_WORD_LENGTH:
            self.current_guess += letter
            self.error_message = ""


    def remove_letter(self):
        """Remove the last letter from the active guess when the match is active.
        """
        if not self.game_over:
            self.current_guess = self.current_guess[:-1]
            self.error_message = ""


    def submit_guess(self):
        """Evaluate a complete guess and update the match state.
        """
        if self.game_over:
            return

        if len(self.current_guess) != VS_WORD_LENGTH:
            self.error_message = f"Enter {VS_WORD_LENGTH} letters."
            return

        self.error_message = ""
        
        # Record the evaluated guess so the board can display its letter states.
        states = game_logic.evaluate_guess(self.current_guess, self.target_word)
        self.guesses.append((self.current_player, self.current_guess, states))

        # End the match on a win or after the final guess.
        if game_logic.check_win(self.current_guess, self.target_word):
            self.winner = self.current_player
            self.game_over = True
        elif len(self.guesses) >= VS_MAX_GUESSES:
            self.winner = "TIE"
            self.game_over = True
        else:
            # Give the next guess to the other player.
            self.current_player = 2 if self.current_player == 1 else 1

        self.current_guess = ""
