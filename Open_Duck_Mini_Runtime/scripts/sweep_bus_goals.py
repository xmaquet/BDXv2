#!/usr/bin/env python3
"""Sweep bus goals bruts sur un servo seul."""

from __future__ import annotations

import argparse
import sys
import time

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.rustypot_position_hwi import HWI


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", type=int, default=14)
    ap.add_argument("--goals", nargs="+", type=float, required=True)
    args = ap.parse_args()

    cfg = DuckConfig()
    hwi = HWI(cfg)
    id_to_name = {sid: n for n, sid in hwi.joints.items()}
    joint = id_to_name[args.id]
    sid = args.id
    all_ids = list(hwi.joints.values())

    hwi.io.disable_torque(all_ids)
    hwi.io.enable_torque([sid])
    hwi.io.set_kps([sid], [48])
    time.sleep(0.2)

    bus0 = float(hwi.io.read_present_position([sid])[0])
    print(f"ID {sid} ({joint}) start bus={bus0:.4f}")
    for g in args.goals:
        for _ in range(25):
            hwi.io.write_goal_position([sid], [g])
            time.sleep(0.08)
        bus = float(hwi.io.read_present_position([sid])[0])
        sw = hwi.software_from_bus(joint, bus)
        print(f"  goal={g:+.4f} -> bus={bus:+.4f} sw={sw:+.4f}")

    hwi.io.disable_torque([sid])
    return 0


if __name__ == "__main__":
    sys.exit(main())
