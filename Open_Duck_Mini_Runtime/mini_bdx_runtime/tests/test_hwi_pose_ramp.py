import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mini_bdx_runtime.rustypot_position_hwi import HWI


class PoseRampEaseTests(unittest.TestCase):
    def test_ease_starts_and_ends(self):
        self.assertAlmostEqual(HWI.ease_cosine(0.0), 0.0)
        self.assertAlmostEqual(HWI.ease_cosine(1.0), 1.0)

    def test_ease_clamps(self):
        self.assertAlmostEqual(HWI.ease_cosine(-1.0), 0.0)
        self.assertAlmostEqual(HWI.ease_cosine(2.0), 1.0)

    def test_ease_midpoint_is_half(self):
        self.assertAlmostEqual(HWI.ease_cosine(0.5), 0.5)

    def test_ease_slower_than_linear_at_start(self):
        self.assertLess(HWI.ease_cosine(0.1), 0.1)

    def test_lerp_software(self):
        start, target = 0.0, -0.63
        mid = start + (target - start) * HWI.ease_cosine(0.5)
        self.assertAlmostEqual(mid, -0.315)
        self.assertAlmostEqual(
            start + (target - start) * HWI.ease_cosine(1.0),
            target,
        )
