import unittest

from mini_bdx_runtime.antennas import (
    held_antenna_value,
    trigger_is_rest,
    value_to_duty_percent,
)


class AntennaTriggerTests(unittest.TestCase):
    def test_released_pad_is_rest(self):
        self.assertTrue(trigger_is_rest(0))
        self.assertTrue(trigger_is_rest(0.0))
        self.assertTrue(trigger_is_rest(0.09))
        self.assertTrue(trigger_is_rest(-0.05))

    def test_held_pad_is_not_rest(self):
        self.assertFalse(trigger_is_rest(0.1))
        self.assertFalse(trigger_is_rest(1))
        self.assertFalse(trigger_is_rest(0.5))

    def test_center_duty_is_stable(self):
        self.assertEqual(value_to_duty_percent(0), 7.5)

    def test_released_hold_is_idle(self):
        self.assertIsNone(held_antenna_value(0, 0.25))

    def test_held_wiggle_matches_tests_sine(self):
        self.assertAlmostEqual(held_antenna_value(1, 0.0), 0.0)
        self.assertAlmostEqual(held_antenna_value(1, 0.25), 1.0)
        self.assertAlmostEqual(held_antenna_value(1, 0.75), -1.0)
        self.assertAlmostEqual(held_antenna_value(0.5, 0.25), 0.5)


if __name__ == "__main__":
    unittest.main()
