#!/usr/bin/env python3
"""Test bus bruts cheville 14, reste jambe droite en init_pos."""

from __future__ import annotations

import sys
import time

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.rustypot_position_hwi import HWI

RIGHT = ["right_hip_yaw", "right_hip_roll", "right_hip_pitch", "right_knee", "right_ankle"]


def main() -> int:
    cfg = DuckConfig()
    hwi = HWI(cfg)
    ids = [hwi.joints[j] for j in RIGHT]
    sid = hwi.joints["right_ankle"]
    all_ids = list(hwi.joints.values())

    hwi.io.disable_torque(all_ids)
    hwi.io.enable_torque(ids)
    hwi.io.set_kps(ids, [64] * len(ids))

    for j in RIGHT[:-1]:
        hwi.set_position(j, hwi.init_pos[j])
    time.sleep(1)

    goals = [
        hwi.bus_from_software("right_ankle", -0.796),
        -3.35,
        -3.2,
        -1.78,
    ]
    try:
        for g in goals:
            print(f"bus goal {g:.4f}")
            hwi.io.write_goal_position([sid], [g])
            time.sleep(5)
            bus = float(hwi.io.read_present_position([sid])[0])
            sw = hwi.software_from_bus("right_ankle", bus)
            print(f"  bus={bus:.4f} software={sw:.4f}")
        return 0
    finally:
        hwi.io.disable_torque(ids)


if __name__ == "__main__":
    sys.exit(main())
