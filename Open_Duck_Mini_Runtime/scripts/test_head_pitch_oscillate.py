#!/usr/bin/env python3
"""Oscillation légère head_pitch (ID 31) via HWI — un seul servo sous couple."""

from __future__ import annotations

import argparse
import math
import sys
import time

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.rustypot_position_hwi import HWI

JOINT = "head_pitch"
JOINT_ID = 31


def main() -> int:
    ap = argparse.ArgumentParser(description="Test oscillation head_pitch (HWI + duck_config)")
    ap.add_argument("--port", default="/dev/ttyACM0")
    ap.add_argument("--amplitude", type=float, default=0.10, help="Amplitude software (rad)")
    ap.add_argument("--period", type=float, default=2.0, help="Période oscillation (s)")
    ap.add_argument("--duration", type=float, default=6.0, help="Durée totale (s)")
    ap.add_argument("--kp", type=int, default=16, help="Kp servo ciblé")
    args = ap.parse_args()

    cfg = DuckConfig()
    offset = cfg.joints_offset.get(JOINT, 0.0)
    rest = cfg.rest_software(JOINT)
    print(f"duck_config head_pitch offset = {offset:.6f} rad")
    if rest != 0.0:
        print(f"repos gravité = {rest:+.4f} rad software")

    hwi = HWI(cfg, usb_port=args.port)
    all_ids = list(hwi.joints.values())

    print(f"Torque OFF sur {len(all_ids) - 1} servos ; ON sur {JOINT} (ID {JOINT_ID}) seul.")
    hwi.io.disable_torque(all_ids)
    hwi.io.enable_torque([JOINT_ID])
    hwi.io.set_kps([JOINT_ID], [args.kp])
    hwi.io.set_kds([JOINT_ID], [0])

    try:
        print(f"Oscillation software ±{args.amplitude:.3f} rad, période {args.period}s, {args.duration}s…")
        hwi.set_position(JOINT, rest)
        time.sleep(0.8)

        t0 = time.time()
        while time.time() - t0 < args.duration:
            t = time.time() - t0
            angle = rest + args.amplitude * math.sin(2 * math.pi * t / args.period)
            hwi.set_position(JOINT, angle)
            time.sleep(0.05)

        if rest != 0.0:
            print(f"Retour repos gravité {rest:+.4f} rad…")
        else:
            print("Retour software 0…")
        hwi.set_position(JOINT, rest)
        time.sleep(0.8)

        idx = list(hwi.joints.keys()).index(JOINT)
        positions = hwi.get_present_positions()
        if positions is not None:
            print(f"Position software finale head_pitch : {float(positions[idx]):.6f} rad (attendu ~{rest:.4f})")
        else:
            raw = hwi.io.read_present_position([JOINT_ID])
            print(f"Lecture software échouée ; position bus : {float(raw[0]):.6f} rad")
        return 0
    finally:
        hwi.io.disable_torque([JOINT_ID])
        print("Torque OFF.")


if __name__ == "__main__":
    sys.exit(main())
