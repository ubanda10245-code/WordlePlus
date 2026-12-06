"""WordlePlus entry point. Imports all other Python files.
"""

import pygame

import end_screens
import game_logic
import input_handler
import ui
import vs_mode
import word_manager
import score_tracker
import leaderboard
import records

FPS = 60

class App:
    """Owns the game window, session state, and main event/render loop."""

    def __init__(self):
        """Initialize Pygame, the window, and a fresh application state."""
        pygame.init()

        self.screen = pygame.display.set_mode((ui.WIDTH, ui.HEIGHT))
        pygame.display.set_caption("WordlePlus")

        self.clock = pygame.time.Clock()
        self.fonts = ui.make_fonts()

        self.running = True
        self.screen_state = "start"
        self.difficulty = None
        self.vs_game = None

        # Current guess entered by the player.
        self.current_guess = ""
        self.guesses = []
        self.error_message = ""
        self.target_word = None

        self.score = 0
        self.hint_used = False
        self.vowel_hint = None
        self.leaderboard_records = []
        self.current_player_record = None


    def reset_game(self):
        """Choose a target and reset solo-game input, score, and hint state.

        Preconditions:
            The difficulty is selected or can fall back to MEDIUM.
        """
        self.target_word = word_manager.choose_word(
            self.target_word, self.difficulty or "MEDIUM"
        )
        self.current_guess = ""
        self.guesses = []
        self.error_message = ""
        self.score = 0
        self.hint_used = False
        self.vowel_hint = None


    def screen_transitions(self, action, value):
        """Update screen state based on user events."""

        word_length = (
            word_manager.DIFFICULTY_CONFIG[self.difficulty][1]
            if self.difficulty else 5
        )

        # Handle quitting and the in-game exit button.
        if action == "quit":
            self.running = False
        elif (
            action == "click"
            and (
                self.screen_state == "playing"
                or (
                    self.screen_state == "vs"
                    and self.vs_game is not None
                    and not self.vs_game.game_over
                )
            )
            and ui.EXIT_BUTTON.collidepoint(value)
        ):
            self.screen_state = "start"

        # Move from the title into mode selection.
        elif self.screen_state == "start" and action == "enter":
            self.screen_state = "mode"

        # Start solo difficulty selection or initialize a VS match.
        elif self.screen_state == "mode":
            selected_mode = None

            if action == "click":
                selected_mode = ui.get_mode_click(value)
            elif action == "letter" and value in ("S", "V"):
                selected_mode = "SOLO" if value == "S" else "VS"

            if selected_mode == "SOLO":
                self.screen_state = "difficulty"
            elif selected_mode == "VS":
                self.vs_game = vs_mode.VSGame()
                self.screen_state = "vs"

        elif self.screen_state == "difficulty":
            selected_difficulty = None

            if action == "click":
                selected_difficulty = ui.get_difficulty_click(value)
            elif action == "letter" and value in ("E", "M", "H"):
                key_map = {"E": "EASY", "M": "MEDIUM", "H": "HARD"}
                selected_difficulty = key_map[value]

            if selected_difficulty:
                self.difficulty = selected_difficulty
                self.reset_game()
                self.screen_state = "playing"

        # Route input to the active VS match or handle its finished-state controls.
        elif self.screen_state == "vs" and self.vs_game is not None:
            if (
                self.vs_game.game_over
                and action == "click"
                and end_screens.is_title_click(value)
            ):
                self.screen_state = "start"
            elif self.vs_game.game_over and (
                action == "enter" or (
                    action == "click" and end_screens.is_retry_click(value)
                )
            ):
                prev = self.vs_game.target_word
                self.vs_game = vs_mode.VSGame(previous_word=prev)
            elif action == "letter":
                self.vs_game.add_letter(value)
            elif action == "backspace":
                self.vs_game.remove_letter()
            elif action == "enter":
                self.vs_game.submit_guess()

        # Update the solo guess, optional hint, and scoring state.
        elif self.screen_state == "playing" and action == "click":
            if ui.HINT_BUTTON.collidepoint(value) and not self.hint_used:
                self.vowel_hint = game_logic.get_vowel_hint(
                    self.target_word
                )
                self.hint_used = True
                self.score -= score_tracker.calculate_hint_penalty()

        elif self.screen_state == "playing" and action == "letter":
            if len(self.current_guess) < word_length:
                self.current_guess += value
                self.error_message = ""

        elif self.screen_state == "playing" and action == "backspace":
            self.current_guess = self.current_guess[:-1]
            self.error_message = ""

        elif self.screen_state == "playing" and action == "enter":
            if len(self.current_guess) == word_length:
                self.error_message = ""

                states = game_logic.evaluate_guess(
                    self.current_guess, self.target_word
                )

                self.score += score_tracker.calculate_letter_points(states)
                self.guesses.append((self.current_guess, states))

                if game_logic.check_win(self.current_guess, self.target_word):
                    self.score += score_tracker.calculate_win_bonus(
                        len(self.guesses)
                    )

                    self.current_player_record = leaderboard.record_game(
                        self.screen,
                        self.fonts["body"],
                        len(self.guesses),
                        self.score,
                        self.difficulty,
                    )

                    if self.current_player_record is None:
                        self.running = False

                    self.screen_state = "won"

                elif game_logic.has_lost(
                    self.guesses, self.target_word
                ):

                    self.screen_state = "lost"

                self.current_guess = ""

            else:
                self.error_message = f"Enter {word_length} letters."

        elif self.screen_state in ("won", "lost"):
            # From a completed solo game, open results, return to title, or retry.
            if (
                self.screen_state == "won"
                and action == "click"
                and end_screens.is_leaderboard_click(value)
            ):
                sorted_records = records.sort_saved_records()

                self.leaderboard_records = leaderboard.get_leaderboard_entries(
                    sorted_records,
                    self.difficulty,
                    self.current_player_record,
                )

                self.screen_state = "leaderboard"
            elif (
                action == "click"
                and end_screens.is_title_click(value)
            ):
                self.screen_state = "start"
            elif action == "enter" or (
                action == "click" and end_screens.is_retry_click(value)
            ):
                self.screen_state = "difficulty"
        elif self.screen_state == "leaderboard":
            if action == "click" and leaderboard.is_back_click(value):
                self.screen_state = "won"


    def draw_screen(self):
        """Draw new/updated screen state."""

        word_length = (
            word_manager.DIFFICULTY_CONFIG[self.difficulty][1]
            if self.difficulty else 5
        )

        # Render the selected screen, adding overlays for completed games.
        if self.screen_state == "start":
            ui.draw_start_screen(self.screen, self.fonts)

        elif self.screen_state == "mode":
            ui.draw_mode_screen(self.screen, self.fonts)

        elif self.screen_state == "difficulty":
            if self.target_word is None:
                self.screen.fill(ui.BACKGROUND)
            else:
                ui.draw_game_placeholder(
                    self.screen,
                    self.fonts,
                    guesses=self.guesses,
                    word_length=word_length,
                )
            ui.draw_difficulty_screen(self.screen, self.fonts)

        elif self.screen_state == "vs":
            ui.draw_vs_screen(self.screen, self.fonts, self.vs_game)
            if self.vs_game is not None and self.vs_game.game_over:
                end_screens.draw_vs_results_screen(
                    self.screen,
                    self.fonts,
                    self.vs_game.winner,
                    self.vs_game.target_word
                )

        elif self.screen_state == "playing":
            ui.draw_game_placeholder(
                self.screen,
                self.fonts,
                self.current_guess,
                self.guesses,
                self.error_message,
                word_length,
                self.score,
                vowel_hint=self.vowel_hint,
                hint_used=self.hint_used
            )

        elif self.screen_state == "won":
            ui.draw_game_placeholder(
                self.screen,
                self.fonts,
                "",
                self.guesses,
                word_length=word_length,
                score=self.score
            )
            end_screens.draw_win_screen(self.screen, self.fonts, self.score)

        elif self.screen_state == "leaderboard":
            leaderboard.draw_leaderboard_screen(
                self.screen, self.fonts, self.leaderboard_records, self.current_player_record
            )

        else:
            ui.draw_game_placeholder(
                self.screen,
                self.fonts,
                "",
                self.guesses,
                word_length=word_length,
                score=self.score
            )
            end_screens.draw_lose_screen(
                self.screen, self.fonts, self.target_word, self.score
            )

        if self.screen_state == "playing" or (
            self.screen_state == "vs"
            and self.vs_game is not None
            and not self.vs_game.game_over
        ):
            ui.draw_exit_button(self.screen, self.fonts)

        pygame.display.flip()


    def run(self):
        """Run the main game loop until the window is closed."""

        while self.running:
            for action, value in input_handler.get_actions():
                self.screen_transitions(action, value)

            self.draw_screen()
            self.clock.tick(FPS)

        pygame.quit()


if __name__ == "__main__":
    App().run()
