import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mini_bdx_runtime.feetech_io import _Sts3215Adapter, _read_present_velocity


class FakeSpeedController:
    def sync_read_present_speed(self, ids):
        return [float(i) * 0.1 for i in ids]


class FakeVelocityController:
    def sync_read_present_velocity(self, ids):
        return [float(i) * 0.2 for i in ids]


class FeetechIoTests(unittest.TestCase):
    def test_read_present_velocity_falls_back_to_speed(self):
        got = _read_present_velocity(FakeSpeedController(), [10, 20])
        self.assertEqual(got, [1.0, 2.0])

    def test_read_present_velocity_prefers_velocity_name(self):
        got = _read_present_velocity(FakeVelocityController(), [10])
        self.assertEqual(got, [2.0])

    def test_adapter_uses_speed_when_velocity_is_missing(self):
        io = _Sts3215Adapter(FakeSpeedController())
        got = io.read_present_velocity([11, 12])
        self.assertEqual(len(got), 2)
        self.assertAlmostEqual(got[0], 1.1)
        self.assertAlmostEqual(got[1], 1.2)

    def test_missing_both_raises(self):
        with self.assertRaises(AttributeError):
            _read_present_velocity(object(), [10])
