#!/usr/bin/env python3
"""Balayage lent vers +amplitude puis -amplitude autour du repos software."""

from __future__ import annotations

import argparse
import math
import sys
import time

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.rustypot_position_hwi import HWI


def move_to(hwi: HWI, joint: str, sid: int, target: float, duration: float) -> float:
    t0 = time.time()
    start_sw = hwi.software_from_bus(joint, float(hwi.io.read_present_position([sid])[0]))
    while True:
        u = min(1.0, (time.time() - t0) / duration)
        u = 0.5 - 0.5 * math.cos(math.pi * u)
        hwi.set_position(joint, start_sw + (target - start_sw) * u)
        if u >= 1.0:
            break
        time.sleep(0.05)
    time.sleep(0.5)
    bus = float(hwi.io.read_present_position([sid])[0])
    return hwi.software_from_bus(joint, bus)


def main() -> int:
    ap = argparse.ArgumentParser(description="Balayage ±amplitude software autour repos")
    ap.add_argument("--id", type=int, required=True)
    ap.add_argument("--amplitude", type=float, default=math.pi, help="Amplitude rad (defaut pi = 180 deg)")
    ap.add_argument("--move-s", type=float, default=5.0, help="Duree chaque segment (s)")
    ap.add_argument("--kp", type=int, default=16)
    ap.add_argument(
        "--targets",
        help="Cibles software CSV (ex. 0,-0.796,0,0.4,0). Remplace le balayage ±amplitude.",
    )
    args = ap.parse_args()

    cfg = DuckConfig()
    hwi = HWI(cfg)
    id_to_name = {sid: name for name, sid in hwi.joints.items()}
    if args.id not in id_to_name:
        print(f"ID {args.id} inconnu", file=sys.stderr)
        return 1

    joint = id_to_name[args.id]
    sid = args.id
    all_ids = list(hwi.joints.values())

    hwi.io.disable_torque(all_ids)
    time.sleep(0.2)
    hwi.io.enable_torque([sid])
    hwi.io.set_kps([sid], [args.kp])
    hwi.io.set_kds([sid], [0])
    time.sleep(0.2)

    try:
        if args.targets:
            steps = [float(x.strip()) for x in args.targets.split(",")]
            print(f"{joint} (ID {sid}) séquence software: {steps}")
        else:
            rest = cfg.rest_software(joint)
            steps = [
                rest,
                rest + args.amplitude,
                rest,
                rest - args.amplitude,
                rest,
            ]
            print(
                f"{joint} (ID {sid}) repos={rest:+.4f} rad, "
                f"amplitude=±{args.amplitude:.4f} rad (±{math.degrees(args.amplitude):.0f}°)"
            )
        for i, target in enumerate(steps):
            print(f"→ step {i + 1} ({math.degrees(target):+.0f}° software)…")
            sw = move_to(hwi, joint, sid, target, args.move_s)
            print(f"  lu {sw:+.4f} rad ({math.degrees(sw):+.1f}°)")
        return 0
    finally:
        hwi.io.disable_torque([sid])
        print("Couple OFF.")


if __name__ == "__main__":
    sys.exit(main())
