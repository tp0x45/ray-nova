"""Small, SDL-independent release diagnostics helpers."""
from collections import deque


class FrameStats:
    def __init__(self, window=60):
        self.samples = deque(maxlen=window)

    def add(self, elapsed, steps):
        if elapsed > 0:
            self.samples.append((elapsed, steps))

    def label(self):
        if not self.samples:
            return 'FPS -- | FRAME -- | SIM --'
        n = len(self.samples)
        elapsed = sum(s[0] for s in self.samples)
        return f'FPS {n/elapsed:4.1f} | FRAME {elapsed/n*1000:4.1f}ms | SIM {self.samples[-1][1]}'


def visible_x(left, right, camera, width, margin=220):
    """Conservative world-space culling; includes shear, height and shadows."""
    return right >= camera-margin and left <= camera+width+margin
