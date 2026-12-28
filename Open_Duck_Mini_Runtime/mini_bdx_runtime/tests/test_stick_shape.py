import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mini_bdx_runtime.rl_utils import slew_toward
from mini_bdx_runtime.xbox_bridge import (
    STICK_DEADZONE,
    TABLET_X_SCALE,
    TABLET_Y_SCALE,
    TABLET_YAW_SCALE,
    isolate_stick_intent,
    shape_axis,
    shape_stick,
    slew_tablet_locomotion,
    tablet_lin_command,
    tablet_locomotion_commands,
    tablet_yaw_command,
)
from mini_bdx_runtime.xbox_controller import X_RANGE, Y_RANGE


class ShapeStickTests(unittest.TestCase):
    def test_deadzone_zeroes_small_values(self):
        self.assertEqual(shape_stick(0.0), 0.0)
        self.assertEqual(shape_stick(STICK_DEADZONE), 0.0)
        self.assertEqual(shape_stick(-STICK_DEADZONE), 0.0)

    def test_full_deflection_still_reaches_one(self):
        self.assertEqual(shape_stick(1.0), 1.0)
        self.assertEqual(shape_stick(-1.0), -1.0)

    def test_mid_stick_is_less_than_linear(self):
        mid = STICK_DEADZONE + 0.5 * (1.0 - STICK_DEADZONE)
        got = shape_stick(mid)
        self.assertGreater(got, 0.0)
        self.assertLess(got, 0.5)


class TabletYawTests(unittest.TestCase):
    def test_full_deflection_is_capped(self):
        self.assertAlmostEqual(tablet_yaw_command(1.0), 0.2)
        self.assertAlmostEqual(tablet_yaw_command(-1.0), -0.2)
        self.assertAlmostEqual(TABLET_YAW_SCALE, 0.2)

    def test_center_is_zero(self):
        self.assertEqual(tablet_yaw_command(0.0), 0.0)


class TabletLinTests(unittest.TestCase):
    def test_full_forward_is_trained_max(self):
        self.assertAlmostEqual(
            tablet_lin_command(1.0, X_RANGE[0], X_RANGE[1], TABLET_X_SCALE),
            X_RANGE[1] * TABLET_X_SCALE,
        )
        self.assertAlmostEqual(
            tablet_lin_command(-1.0, X_RANGE[0], X_RANGE[1], TABLET_X_SCALE),
            X_RANGE[0] * TABLET_X_SCALE,
        )
        self.assertAlmostEqual(X_RANGE[1] * TABLET_X_SCALE, 0.10, places=2)

    def test_full_lateral_is_trained_max(self):
        self.assertAlmostEqual(
            tablet_lin_command(1.0, Y_RANGE[0], Y_RANGE[1], TABLET_Y_SCALE),
            Y_RANGE[1] * TABLET_Y_SCALE,
        )
        self.assertAlmostEqual(Y_RANGE[1] * TABLET_Y_SCALE, 0.12, places=2)

    def test_center_is_zero(self):
        self.assertEqual(tablet_lin_command(0.0, X_RANGE[0], X_RANGE[1], TABLET_X_SCALE), 0.0)


class TabletPadMappingTests(unittest.TestCase):
    def test_slider_is_lateral_not_yaw(self):
        vx, vy, yaw = tablet_locomotion_commands(0.0, 0.0, 1.0)
        self.assertEqual(vx, 0.0)
        self.assertAlmostEqual(vy, Y_RANGE[1] * TABLET_Y_SCALE)
        self.assertEqual(yaw, 0.0)

    def test_stick_x_is_yaw(self):
        vx, vy, yaw = tablet_locomotion_commands(1.0, 0.0, 0.0)
        self.assertEqual(vx, 0.0)
        self.assertEqual(vy, 0.0)
        self.assertAlmostEqual(yaw, TABLET_YAW_SCALE)

    def test_stick_y_is_forward(self):
        vx, vy, yaw = tablet_locomotion_commands(0.0, 1.0, 0.0)
        self.assertAlmostEqual(vx, X_RANGE[1] * TABLET_X_SCALE)
        self.assertEqual(vy, 0.0)
        self.assertEqual(yaw, 0.0)

    def test_forward_intent_zeroes_yaw(self):
        vx, vy, yaw = tablet_locomotion_commands(0.4, 0.8, 0.0)
        self.assertGreater(abs(vx), 0.0)
        self.assertEqual(yaw, 0.0)

    def test_yaw_intent_zeroes_forward(self):
        vx, vy, yaw = tablet_locomotion_commands(0.8, 0.3, 0.0)
        self.assertEqual(vx, 0.0)
        self.assertGreater(abs(yaw), 0.0)


class IsolateStickTests(unittest.TestCase):
    def test_vertical_wins(self):
        self.assertEqual(isolate_stick_intent(0.2, 0.5), (0.0, 0.5))

    def test_horizontal_wins(self):
        self.assertEqual(isolate_stick_intent(0.5, 0.2), (0.5, 0.0))


class ShapeAxisLinearTests(unittest.TestCase):
    def test_mid_slider_stays_readable(self):
        mid = STICK_DEADZONE + 0.5 * (1.0 - STICK_DEADZONE)
        got = shape_axis(mid, square=False)
        self.assertAlmostEqual(got, 0.5)


class TabletSlewTests(unittest.TestCase):
    def test_slew_does_not_jump_to_target(self):
        stepped = slew_tablet_locomotion([0.0, 0.0, 0.0], (0.10, 0.0, 0.0), 20.0)
        self.assertGreater(stepped[0], 0.0)
        self.assertLess(stepped[0], 0.10)


class SlewTowardTests(unittest.TestCase):
    def test_steps_toward_target(self):
        self.assertAlmostEqual(slew_toward(0.0, 1.0, 0.1), 0.1)
        self.assertAlmostEqual(slew_toward(0.5, 0.52, 0.1), 0.52)
        self.assertAlmostEqual(slew_toward(0.0, -1.0, 0.2), -0.2)
