"""Bench déterministe : mêmes axes → last_commands[:3] Xbox vs tablette."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mini_bdx_runtime.xbox_bridge import (
    TABLET_X_SCALE,
    TABLET_Y_SCALE,
    TABLET_YAW_SCALE,
    tablet_locomotion_commands,
)
from mini_bdx_runtime.xbox_controller import (
    X_RANGE,
    Y_RANGE,
    YAW_RANGE,
    xbox_locomotion_commands,
)


def _row(lx, ly, rx):
    return xbox_locomotion_commands(lx, ly, rx), tablet_locomotion_commands(lx, ly, rx)


class PadVsXboxBenchTests(unittest.TestCase):
    def test_repos_is_zero_both(self):
        xbox, tab = _row(0.0, 0.0, 0.0)
        self.assertEqual(xbox, (0.0, 0.0, 0.0))
        self.assertEqual(tab, (0.0, 0.0, 0.0))

    def test_full_forward_same_axis_different_scale(self):
        xbox, tab = _row(0.0, 1.0, 0.0)
        self.assertAlmostEqual(xbox[0], X_RANGE[1])
        self.assertEqual(xbox[1], 0.0)
        self.assertEqual(xbox[2], 0.0)
        self.assertAlmostEqual(tab[0], X_RANGE[1] * TABLET_X_SCALE)
        self.assertEqual(tab[1], 0.0)
        self.assertEqual(tab[2], 0.0)
        self.assertGreater(abs(xbox[0]), abs(tab[0]))

    def test_stick_x_is_lateral_on_xbox_yaw_on_tablet(self):
        xbox, tab = _row(1.0, 0.0, 0.0)
        self.assertEqual(xbox[0], 0.0)
        self.assertAlmostEqual(xbox[1], Y_RANGE[1])
        self.assertEqual(xbox[2], 0.0)
        self.assertEqual(tab[0], 0.0)
        self.assertEqual(tab[1], 0.0)
        self.assertAlmostEqual(tab[2], TABLET_YAW_SCALE)

    def test_slider_is_yaw_on_xbox_lateral_on_tablet(self):
        xbox, tab = _row(0.0, 0.0, 1.0)
        self.assertEqual(xbox[0], 0.0)
        self.assertEqual(xbox[1], 0.0)
        self.assertAlmostEqual(xbox[2], YAW_RANGE[1])
        self.assertEqual(tab[0], 0.0)
        self.assertAlmostEqual(tab[1], Y_RANGE[1] * TABLET_Y_SCALE)
        self.assertEqual(tab[2], 0.0)
        self.assertGreater(abs(xbox[2]), 0.9)

    def test_xbox_allows_forward_and_lateral_together(self):
        xbox, tab = _row(0.5, 0.8, 0.0)
        self.assertGreater(abs(xbox[0]), 0.0)
        self.assertGreater(abs(xbox[1]), 0.0)
        self.assertEqual(xbox[2], 0.0)
        self.assertGreater(abs(tab[0]), 0.0)
        self.assertEqual(tab[1], 0.0)
        self.assertEqual(tab[2], 0.0)

    def test_xbox_yaw_can_exceed_trained_theta(self):
        xbox, _tab = _row(0.0, 0.0, 1.0)
        self.assertGreater(abs(xbox[2]), 0.3)
