#!/usr/bin/env python3
"""Test un seul servo : couple OFF partout sauf l'ID ciblé."""

from __future__ import annotations

import argparse
import sys
import time

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.rustypot_position_hwi import HWI


def main() -> int:
    ap = argparse.ArgumentParser(description="Test cible software, un servo seul")
    ap.add_argument("--id", type=int, help="ID servo (prioritaire sur --joint)")
    ap.add_argument("--joint", default="right_ankle")
    ap.add_argument("--software", type=float, default=-0.796)
    ap.add_argument("--hold", type=float, default=8.0)
    ap.add_argument("--kp", type=int, default=32)
    args = ap.parse_args()

    cfg = DuckConfig()
    hwi = HWI(cfg)
    id_to_name = {sid: name for name, sid in hwi.joints.items()}
    if args.id is not None:
        if args.id not in id_to_name:
            print(f"ID {args.id} inconnu", file=sys.stderr)
            return 1
        joint = id_to_name[args.id]
        sid = args.id
    else:
        joint = args.joint
        sid = hwi.joints[joint]

    all_ids = list(hwi.joints.values())
    others = [i for i in all_ids if i != sid]

    hwi.io.disable_torque(all_ids)
    time.sleep(0.2)
    hwi.io.enable_torque([sid])
    hwi.io.set_kps([sid], [args.kp])
    hwi.io.set_kds([sid], [0])
    time.sleep(0.2)

    offset = cfg.joints_offset.get(joint, 0.0)
    sign = hwi._joint_sign(joint)
    print(f"Torque ON : ID {sid} ({joint}) seul — {len(others)} autres OFF")
    print(f"  offset={offset:.6f}  sign={sign:+.0f}")

    try:
        bus_before = hwi.read_bus(joint)
        sw_before = hwi.software_from_bus(joint, bus_before)
        bus_goal = hwi.bus_goal_for_software(joint, args.software, bus_before)
        print(
            f"  avant   : bus={bus_before:.4f}  software={sw_before:.4f}"
        )
        print(
            f"  cible   : software={args.software:.4f}  bus_goal={bus_goal:.4f}"
        )

        _, sent = hwi.set_position(joint, args.software)
        print(f"  envoye  : bus={sent:.4f}")
        t0 = time.time()
        while time.time() - t0 < args.hold:
            hwi.set_position(joint, args.software)
            time.sleep(0.1)

        bus_after = hwi.read_bus(joint)
        sw_after = hwi.software_from_bus(joint, bus_after)
        err = sw_after - args.software
        print(
            f"  apres   : bus={bus_after:.4f}  software={sw_after:.4f}  err={err:.4f}"
        )
        return 0 if abs(err) < 0.08 else 2
    finally:
        hwi.io.disable_torque([sid])
        print("Couple OFF ID", sid)

if __name__ == "__main__":
    sys.exit(main())
