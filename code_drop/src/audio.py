
import os
import pygame

SFX_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "sfx")


class Audio:
    """Thin wrapper around pygame.mixer.Sound."""

    def __init__(self):
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        self._load("correct")
        self._load("wrong")
        self._load("grab")

    def _load(self, name: str):
        path = os.path.join(SFX_DIR, f"{name}.wav")
        if os.path.isfile(path):
            try:
                self.sounds[name] = pygame.mixer.Sound(path)
            except Exception:
                pass  # file exists but is invalid/corrupt

    def play(self, name: str):
        sound = self.sounds.get(name)
        if sound:
            sound.play()

    def set_volume(self, vol: float):
        for s in self.sounds.values():
            s.set_volume(max(0.0, min(1.0, vol)))

