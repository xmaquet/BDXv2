#!/usr/bin/env python3
"""Maintient init_pos jambe droite et ajuste cheville seule."""

from __future__ import annotations

import sys
import time

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.rustypot_position_hwi import HWI

RIGHT = [
    "right_hip_yaw",
    "right_hip_roll",
    "right_hip_pitch",
    "right_knee",
    "right_ankle",
]


def main() -> int:
    cfg = DuckConfig()
    hwi = HWI(cfg)
    ids = [hwi.joints[j] for j in RIGHT]
    all_ids = list(hwi.joints.values())

    hwi.io.disable_torque(all_ids)
    hwi.io.enable_torque(ids)
    hwi.io.set_kps(ids, [48] * len(ids))
    hwi.io.set_kds(ids, [0] * len(ids))
    time.sleep(0.3)

    try:
        for j in RIGHT:
            hwi.set_position(j, hwi.init_pos[j])
        print("Jambe droite init_pos, maintien cheville 12 s…")
        ankle = "right_ankle"
        target = hwi.init_pos[ankle]
        sid = hwi.joints[ankle]
        for _ in range(120):
            hwi.set_position(ankle, target)
            time.sleep(0.1)

        bus = float(hwi.io.read_present_position([sid])[0])
        sw = hwi.software_from_bus(ankle, bus)
        sign = hwi._joint_sign(ankle)
        print(f"sign={sign:+.0f} cible={target:.4f} bus={bus:.4f} software={sw:.4f} err={sw-target:.4f}")

        # Test bus direct (init sign+1) si erreur large
        if abs(sw - target) > 0.2:
            bus = float(hwi.io.read_present_position([sid])[0])
            raw_goal = hwi.bus_goal_for_software(ankle, target, bus)
            print(f"Retry bus direct {raw_goal:.4f} rad, 10 s…")
            for _ in range(100):
                hwi.io.write_goal_position([sid], [raw_goal])
                time.sleep(0.1)
            bus2 = float(hwi.io.read_present_position([sid])[0])
            sw2 = hwi.software_from_bus(ankle, bus2)
            print(f"apres retry: bus={bus2:.4f} software={sw2:.4f} err={sw2-target:.4f}")
        return 0
    finally:
        hwi.io.disable_torque(ids)


if __name__ == "__main__":
    sys.exit(main())
