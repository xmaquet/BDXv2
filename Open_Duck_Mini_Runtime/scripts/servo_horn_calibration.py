#!/usr/bin/env python3
"""Maintien au milieu encodeur Feetech (raw 2048 = 0 rad rustypot)."""

from __future__ import annotations

import argparse
import math
import sys
import time

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.rustypot_position_hwi import HWI

CENTER = 0.0  # rustypot : 0 rad = raw 2048 (π est le wrap 0/4095)


def move_bus(hwi: HWI, sid: int, goal: float, duration: float = 2.0) -> float:
    t0 = time.time()
    try:
        start = float(hwi.io.read_present_position([sid])[0])
    except Exception:
        start = goal
    while True:
        u = min(1.0, (time.time() - t0) / duration)
        u = 0.5 - 0.5 * math.cos(math.pi * u)
        pos = start + (goal - start) * u
        hwi.io.write_goal_position([sid], [pos])
        if u >= 1.0:
            break
        time.sleep(0.05)
    time.sleep(0.4)
    return float(hwi.io.read_present_position([sid])[0])


def test_range(hwi: HWI, sid: int, joint: str, lo: float, hi: float, steps: int) -> None:
    print(f"Test plage bus {joint} (ID {sid}) : {lo:.2f} → {hi:.2f} rad, {steps} points")
    goals = [lo + (hi - lo) * i / max(steps - 1, 1) for i in range(steps)]
    reached: list[tuple[float, float]] = []
    for g in goals:
        actual = move_bus(hwi, sid, g, duration=2.5)
        sw = hwi.software_from_bus(joint, actual)
        err = actual - g
        reached.append((g, actual))
        print(f"  goal={g:+.4f}  bus={actual:+.4f}  software={sw:+.4f}  err={err:+.4f}")
    mins = min(a for _, a in reached)
    maxs = max(a for _, a in reached)
    span = maxs - mins
    print(f"Plage atteinte : bus [{mins:+.4f}, {maxs:+.4f}]  span={span:.4f} rad ({math.degrees(span):.1f} deg)")


def hold_center(hwi: HWI, sid: int, duration_s: float) -> None:
    print(f"Maintien ID {sid} à {CENTER:.4f} rad ({duration_s:.0f} s)…")
    t0 = time.time()
    while time.time() - t0 < duration_s:
        hwi.io.write_goal_position([sid], [CENTER])
        time.sleep(0.1)
    hwi.io.disable_torque([sid])
    print("Maintien terminé, couple OFF.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", type=int, required=True)
    ap.add_argument("--range-min", type=float, default=-3.14)
    ap.add_argument("--range-max", type=float, default=3.14)
    ap.add_argument("--steps", type=int, default=9)
    ap.add_argument("--skip-range", action="store_true")
    ap.add_argument("--hold", type=float, default=600.0, help="Maintien centre (s), 0 = pas de hold")
    ap.add_argument("--move-s", type=float, default=4.0, help="Durée de rampe vers le milieu (s)")
    ap.add_argument("--kp", type=int, default=16)
    args = ap.parse_args()

    cfg = DuckConfig()
    hwi = HWI(cfg)
    id_to_name = {v: k for k, v in hwi.joints.items()}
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

    before = float(hwi.io.read_present_position([sid])[0])
    print(f"{joint} (ID {sid}) — position initiale bus={before:.4f} rad")

    try:
        if not args.skip_range:
            test_range(hwi, sid, joint, args.range_min, args.range_max, args.steps)
            print("")
        print(f"→ Position milieu raw 2048 (0 rad rustypot), rampe {args.move_s:.1f} s…")
        after = move_bus(hwi, sid, CENTER, duration=max(0.5, args.move_s))
        sw = hwi.software_from_bus(joint, after)
        print(f"  bus={after:.4f} rad  software={sw:+.4f} rad")
        if args.hold > 0:
            hold_center(hwi, sid, args.hold)
        else:
            print("Couple ON au milieu — fixe le horn.")
        return 0
    except KeyboardInterrupt:
        hwi.io.disable_torque([sid])
        return 130


if __name__ == "__main__":
    sys.exit(main())
