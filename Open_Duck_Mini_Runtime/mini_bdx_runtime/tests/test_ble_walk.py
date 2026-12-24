import sys
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mini_bdx_runtime.ble_walk import WalkMode, feet_lock_message, resolve_onnx_path


class WalkModeTests(unittest.TestCase):
    def test_status_idle(self):
        w = WalkMode(controller=object())
        ack = w.request({"type": "walk", "v": 1, "action": "status"})
        self.assertEqual(ack["type"], "walk_state")
        self.assertFalse(ack["running"])
        self.assertEqual(ack["phase"], "idle")

    def test_bad_version(self):
        w = WalkMode(controller=object())
        ack = w.request({"type": "walk", "v": 0, "action": "start"})
        self.assertFalse(ack["accepted"])

    def test_start_without_controller(self):
        w = WalkMode()
        ack = w.request({"type": "walk", "v": 1, "action": "start"})
        self.assertFalse(ack["accepted"])
        self.assertIn("Pad", ack["message"])

    def test_start_without_onnx_when_real_launch(self):
        w = WalkMode(controller=object(), onnx_path="/no/such/model.onnx")
        ack = w.request({"type": "walk", "v": 1, "action": "start"})
        self.assertFalse(ack["accepted"])
        self.assertIn("ONNX", ack["message"])

    def test_start_refused_when_a_foot_is_up(self):
        w = WalkMode(
            controller=object(),
            launch=lambda: None,
            feet_reader=lambda: [True, False],
        )
        ack = w.request({"type": "walk", "v": 1, "action": "start"})
        self.assertFalse(ack["accepted"])
        self.assertIn("Pieds pas au sol", ack["message"])
        self.assertEqual(ack["feet"], [True, False])
        self.assertFalse(w.running)

    def test_start_ok_when_both_feet_down(self):
        released = threading.Event()

        def launch():
            released.wait(timeout=2)

        w = WalkMode(
            controller=object(),
            launch=launch,
            feet_reader=lambda: [True, True],
        )
        ack = w.request({"type": "walk", "v": 1, "action": "start"})
        self.assertTrue(ack["accepted"])
        self.assertEqual(ack["feet"], [True, True])
        w.request({"type": "walk", "v": 1, "action": "stop"})
        released.set()
        deadline = time.time() + 2
        while w.running and time.time() < deadline:
            time.sleep(0.02)

    def test_status_reports_feet(self):
        w = WalkMode(controller=object(), feet_reader=lambda: [False, True])
        st = w.request({"type": "walk", "v": 1, "action": "status"})
        self.assertEqual(st["feet"], [False, True])
        self.assertEqual(st["message"], feet_lock_message([False, True]))

    def test_start_stop_with_fake_launch(self):
        released = threading.Event()

        def launch():
            released.wait(timeout=2)

        w = WalkMode(controller=object(), launch=launch)
        ack = w.request({"type": "walk", "v": 1, "action": "start"})
        self.assertTrue(ack["accepted"])
        deadline = time.time() + 2
        while not w.running and time.time() < deadline:
            time.sleep(0.02)
        self.assertTrue(w.running)
        stop = w.request({"type": "walk", "v": 1, "action": "stop"})
        self.assertTrue(stop["accepted"])
        released.set()
        deadline = time.time() + 2
        while w.running and time.time() < deadline:
            time.sleep(0.02)
        self.assertFalse(w.running)

    def test_resolve_onnx_missing(self):
        self.assertIsNone(resolve_onnx_path("/definitely/missing.onnx"))


if __name__ == "__main__":
    unittest.main()
