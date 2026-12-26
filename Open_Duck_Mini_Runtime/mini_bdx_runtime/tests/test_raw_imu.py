import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mini_bdx_runtime.raw_imu import finite_vec3, imu_calib_path


class FiniteVec3Tests(unittest.TestCase):
    def test_none_tuple(self):
        self.assertIsNone(finite_vec3((None, None, None)))

    def test_none(self):
        self.assertIsNone(finite_vec3(None))

    def test_ok(self):
        got = finite_vec3((0.1, -0.2, 9.6))
        self.assertEqual(list(got), [0.1, -0.2, 9.6])

    def test_nan(self):
        self.assertIsNone(finite_vec3((0.0, float("nan"), 1.0)))


class ImuCalibPathTests(unittest.TestCase):
    def test_default_is_home(self):
        path = imu_calib_path()
        self.assertTrue(path.endswith("imu_calib_data.pkl"))
        self.assertIn(str(Path.home()), path)
