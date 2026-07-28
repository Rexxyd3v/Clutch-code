import unittest
import pygame
from src.ui.components import Button
from src.ui.theme import COLORS

# Mock font
class MockFont:
    def render(self, text, antialias, color):
        return pygame.Surface((10, 10))

class TestButton(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.font = MockFont()
        self.rect = pygame.Rect(0, 0, 100, 50)
        self.callback = lambda: None

    def test_button_init(self):
        btn = Button("Test", self.font, self.rect, self.callback, style="secondary")
        self.assertEqual(btn.style, "secondary")

if __name__ == '__main__':
    unittest.main()
