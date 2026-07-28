import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Adjust path to import src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'code_drop')))

from src.game import Game

class TestGame(unittest.TestCase):
    @patch('pygame.init')
    @patch('pygame.display.set_mode')
    @patch('pygame.font.Font')  # Add this mock
    @patch('src.snippet_manager.SnippetManager.load')
    @patch('src.game.HandTracker')
    @patch('src.ui.UI')
    @patch('src.audio.Audio')
    @patch('src.effects.FlashOverlay')
    @patch('src.effects.FloatingText')
    @patch('src.effects.TransitionFade')
    @patch('src.menu.Menu')
    @patch('src.code_card.CodeCard')
    @patch('src.timer_bar.TimerBar')
    def test_start_game_from_menu_sets_was_grabbing(self, 
                                                    mock_timer_bar, 
                                                    mock_code_card, 
                                                    mock_menu, 
                                                    mock_transition, 
                                                    mock_float_text, 
                                                    mock_flash, 
                                                    mock_audio, 
                                                    mock_ui, 
                                                    mock_hand_tracker,
                                                    mock_snippet_load,
                                                    mock_font, # Add this arg
                                                    mock_set_mode,
                                                    mock_pygame_init):
        # Initialize Game
        game = Game()
        
        # Mock snippet_manager to avoid KeyError
        game.snippet_manager.select = MagicMock()
        game.snippet_manager.get_categories = MagicMock(return_value=[("python", "Python")])
        
        # Simulate menu setup
        game.menu.chosen_language = "python"
        
        # Call the method
        game._start_game_from_menu()
        
        # Assert the fix
        self.assertTrue(game._was_grabbing)

if __name__ == '__main__':
    unittest.main()
