import math

def lerp(a: float, b: float, t: float) -> float:
    """Linear interpolation between a and b."""
    return a + (b - a) * t

def ease_in_out_sine(t: float) -> float:
    """Ease-in-out sine curve."""
    return -(math.cos(math.pi * t) - 1) / 2

def ease_in_out_quad(t: float) -> float:
    """Ease-in-out quadratic curve."""
    return 2 * t * t if t < 0.5 else 1 - pow(-2 * t + 2, 2) / 2

class AnimationController:
    """Handles time-based animation logic and easing."""
    def __init__(self):
        self._time = 0.0

    def update(self, dt: float):
        self._time += dt

    @property
    def time(self) -> float:
        return self._time
