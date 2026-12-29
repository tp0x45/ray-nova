import unittest
from pathlib import Path
from config import EXTRA_LIFE_INTERVAL, Difficulty, PlayerMode
from diagnostics import FrameStats, visible_x
from simulation import Simulation

ROOT = Path(__file__).resolve().parents[1]

class ReleaseTests(unittest.TestCase):
    def test_frame_stats(self):
        f = FrameStats(2)
        f.add(0, 0)
        self.assertIn('--', f.label())
        f.add(.02, 1); f.add(.02, 2)
        self.assertIn('50.0', f.label())
        self.assertIn('SIM 2', f.label())
        f.add(.04, 2)
        self.assertIn('33.3', f.label())

    def test_culling_margin(self):
        self.assertTrue(visible_x(780, 780, 1000, 1000))
        self.assertTrue(visible_x(100, 900, 1000, 1000))
        self.assertTrue(visible_x(2220, 2400, 1000, 1000))
        self.assertFalse(visible_x(100, 779, 1000, 1000))
        self.assertFalse(visible_x(2221, 2400, 1000, 1000))

    def test_extra_life_thresholds(self):
        s = Simulation(sorted((ROOT/'levels').glob('*.json')))
        s.start_new_game(Difficulty.MEDIUM, PlayerMode.TWO_COOP)
        a,b = s.accounts
        start = a.lives
        s.award_points(EXTRA_LIFE_INTERVAL-10, 1)
        self.assertEqual(a.lives, start)
        s.award_points(10, 1)
        self.assertEqual(a.lives, start+1)
        self.assertEqual(a.next_extra_life, 2*EXTRA_LIFE_INTERVAL)
        s.award_points(EXTRA_LIFE_INTERVAL*2, 2)
        self.assertEqual(b.lives, start+2)
        self.assertEqual(a.lives, start+1)

try:
    import pygame
except ImportError:
    pygame = None

@unittest.skipIf(pygame is None, 'pygame-ce unavailable')
class ReleaseSDLTests(unittest.TestCase):
    def test_smoke_both_views(self):
        from main import smoke_test
        smoke_test()
