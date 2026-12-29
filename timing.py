"""Frame-rate-independent fixed-step accumulator, isolated for unit tests."""
from config import FIXED_DT, MAX_FRAME_TIME


class FixedStepper:
    def __init__(self):
        self.accumulator = 0.0

    def reset(self):
        self.accumulator = 0.0

    def advance(self, elapsed, update):
        self.accumulator += min(MAX_FRAME_TIME, max(0.0, elapsed))
        count = 0
        while self.accumulator + 1e-10 >= FIXED_DT:
            self.accumulator -= FIXED_DT
            update(FIXED_DT)
            count += 1
        return count
