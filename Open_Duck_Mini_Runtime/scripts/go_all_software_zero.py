#!/usr/bin/env python3
"""Remet tous les servos joignables à software 0 (HWI + duck_config)."""

from __future__ import annotations

import argparse
import sys
import time

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.rustypot_position_hwi import HWI

# IDs absents connus (tête démontée) — exclus si pas de réponse au scan
OPTIONAL_ABSENT = {32, 33}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", default="/dev/ttyACM0")
    ap.add_argument("--hold", type=float, default=3.0)
    ap.add_argument("--kp", type=int, default=16)
    args = ap.parse_args()

    cfg = DuckConfig()
    hwi = HWI(cfg, usb_port=args.port)
    all_ids = list(hwi.joints.values())

    present: list[int] = []
    for sid in all_ids:
        if sid in OPTIONAL_ABSENT:
            try:
                hwi.io.read_present_position([sid])
                present.append(sid)
            except Exception:
                continue
        else:
            try:
                hwi.io.read_present_position([sid])
                present.append(sid)
            except Exception:
                print(f"ID {sid} : pas de réponse, ignoré.")

    id_to_name = {v: k for k, v in hwi.joints.items()}
    print(f"{len(present)} servo(s) → software 0, kp={args.kp}, hold={args.hold}s")

    hwi.io.disable_torque(all_ids)
    hwi.io.enable_torque(present)
    hwi.io.set_kps(present, [args.kp] * len(present))
    hwi.io.set_kds(present, [0] * len(present))
    time.sleep(0.3)

    try:
        for sid in present:
            name = id_to_name[sid]
            target = cfg.rest_software(name)
            hwi.set_position(name, target)
        time.sleep(args.hold)

        for sid in present:
            name = id_to_name[sid]
            try:
                bus = float(hwi.io.read_present_position([sid])[0])
                sw = hwi.software_from_bus(name, bus)
                target = cfg.rest_software(name)
                tag = f" (repos {target:+.3f})" if target != 0.0 else ""
                print(f"  ID {sid:2d} {name:18s} software≈{sw:+.4f} rad{tag}")
            except Exception as e:
                print(f"  ID {sid:2d} : lecture impossible ({e})")
        return 0
    finally:
        hwi.io.disable_torque(present)
        print("Torque OFF sur tous les servos joignables.")


if __name__ == "__main__":
    sys.exit(main())
