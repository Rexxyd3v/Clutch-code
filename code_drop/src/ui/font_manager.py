import pygame
import os

class FontManager:
    """Manages loading and caching of game fonts."""
    
    def __init__(self, assets_dir="assets/fonts"):
        self.assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), assets_dir)
        self._cache = {}
        
        # Mapping of font roles to filenames
        self.font_files = {
            "title": "Orbitron-ExtraBold.ttf",
            "header": "Rajdhani-Bold.ttf",
            "body": "Inter-Regular.ttf",
            "button": "Inter-SemiBold.ttf",
            "label": "RobotoMono-Regular.ttf",
        }

    def get_font(self, role, size):
        key = (role, size)
        if key not in self._cache:
            filename = self.font_files.get(role, "Inter-Regular.ttf")
            path = os.path.join(self.assets_dir, filename)
            
            try:
                self._cache[key] = pygame.font.Font(path, size)
            except:
                self._cache[key] = pygame.font.SysFont("Arial", size)
                
        return self._cache[key]
