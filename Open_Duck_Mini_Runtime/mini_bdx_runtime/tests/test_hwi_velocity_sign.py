import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mini_bdx_runtime.rustypot_position_hwi import HWI


class SoftwareVelocityTests(unittest.TestCase):
    def test_default_sign_is_positive(self):
        self.assertEqual(HWI.software_velocity("left_knee", 1.5, {}), 1.5)

    def test_inverted_joint_flips_velocity(self):
        signs = {"right_knee": -1, "right_ankle": -1}
        self.assertEqual(HWI.software_velocity("right_knee", 2.0, signs), -2.0)
        self.assertEqual(HWI.software_velocity("left_knee", 2.0, signs), 2.0)
