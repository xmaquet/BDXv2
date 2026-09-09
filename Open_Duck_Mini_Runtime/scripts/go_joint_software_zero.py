#!/usr/bin/env python3
"""Commande un servo à software 0 (HWI) — couple ON ciblé."""

from __future__ import annotations

import argparse
import sys
import time

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.rustypot_position_hwi import HWI


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", type=int, required=True)
    ap.add_argument("--port", default="/dev/ttyACM0")
    ap.add_argument("--hold", type=float, default=3.0, help="Maintien position (s)")
    ap.add_argument("--kp", type=int, default=16)
    ap.add_argument(
        "--gravity-rest",
        action="store_true",
        help="Repos gravité (duck_config) au lieu de software 0",
    )
    args = ap.parse_args()

    cfg = DuckConfig()
    hwi = HWI(cfg, usb_port=args.port)
    names = {sid: n for n, sid in hwi.joints.items()}
    if args.id not in names:
        print(f"ID {args.id} inconnu", file=sys.stderr)
        return 1

    joint = names[args.id]
    offset = cfg.joints_offset.get(joint, 0.0)
    target = cfg.rest_software(joint) if args.gravity_rest else 0.0
    all_ids = list(hwi.joints.values())

    label = f"repos gravité {target:+.4f}" if args.gravity_rest else "software 0"
    print(f"{joint} (ID {args.id}) offset={offset:.6f} → commande {label}")
    hwi.io.disable_torque(all_ids)
    hwi.io.enable_torque([args.id])
    hwi.io.set_kps([args.id], [args.kp])
    hwi.io.set_kds([args.id], [0])
    hwi.set_position(joint, target)
    time.sleep(args.hold)

    try:
        raw = hwi.io.read_present_position([args.id])
        bus = float(raw[0] if isinstance(raw, (list, tuple)) else raw)
        sw = hwi.software_from_bus(joint, bus)
        print(f"bus={bus:.6f} rad  software≈{sw:.6f} rad (cible {target:.4f})")
    except Exception as e:
        print(f"Lecture finale : {e}")
    finally:
        hwi.io.disable_torque([args.id])
        print("Torque OFF.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
