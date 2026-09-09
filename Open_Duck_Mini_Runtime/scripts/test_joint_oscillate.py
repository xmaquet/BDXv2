#!/usr/bin/env python3
"""Oscillation légère d'un servo via HWI — un seul ID sous couple."""

from __future__ import annotations

import argparse
import math
import sys
import time

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.rustypot_position_hwi import HWI


def main() -> int:
    ap = argparse.ArgumentParser(description="Test oscillation joint par ID (HWI + duck_config)")
    ap.add_argument("--id", type=int, required=True, help="ID servo (ex. 14, 31)")
    ap.add_argument("--port", default="/dev/ttyACM0")
    ap.add_argument("--amplitude", type=float, default=0.08, help="Amplitude software (rad)")
    ap.add_argument("--period", type=float, default=2.0, help="Période oscillation (s)")
    ap.add_argument("--duration", type=float, default=5.0, help="Durée totale (s)")
    ap.add_argument("--kp", type=int, default=16, help="Kp servo ciblé")
    args = ap.parse_args()

    cfg = DuckConfig()
    hwi = HWI(cfg, usb_port=args.port)
    id_to_name = {sid: name for name, sid in hwi.joints.items()}

    if args.id not in id_to_name:
        print(f"ID {args.id} inconnu. Valides : {sorted(id_to_name)}", file=sys.stderr)
        return 1

    joint = id_to_name[args.id]
    offset = cfg.joints_offset.get(joint, 0.0)
    rest = cfg.rest_software(joint)
    print(f"{joint} (ID {args.id}) — offset duck_config = {offset:.6f} rad")
    if rest != 0.0:
        print(f"  repos gravité (sans couple) = {rest:+.4f} rad software")

    all_ids = list(hwi.joints.values())
    print(f"Torque OFF sur {len(all_ids) - 1} servos ; ON sur {joint} seul.")
    hwi.io.disable_torque(all_ids)
    hwi.io.enable_torque([args.id])
    hwi.io.set_kps([args.id], [args.kp])
    hwi.io.set_kds([args.id], [0])

    try:
        print(f"Oscillation software ±{args.amplitude:.3f} rad, période {args.period}s, {args.duration}s…")
        hwi.set_position(joint, rest)
        time.sleep(0.8)

        t0 = time.time()
        while time.time() - t0 < args.duration:
            t = time.time() - t0
            angle = rest + args.amplitude * math.sin(2 * math.pi * t / args.period)
            hwi.set_position(joint, angle)
            time.sleep(0.05)

        if rest != 0.0:
            print(f"Retour repos gravité {rest:+.4f} rad…")
        else:
            print("Retour software 0…")
        hwi.set_position(joint, rest)
        time.sleep(0.8)

        idx = list(hwi.joints.keys()).index(joint)
        positions = hwi.get_present_positions()
        if positions is not None:
            sw = float(positions[idx])
            print(f"Position software finale {joint} : {sw:.6f} rad (attendu ~{rest:.4f})")
        else:
            try:
                raw = hwi.io.read_present_position([args.id])
                bus = float(raw[0] if isinstance(raw, (list, tuple)) else raw)
                sw = hwi.software_from_bus(joint, bus)
                print(f"Lecture groupée échouée ; bus={bus:.6f} rad, software≈{sw:.6f} rad")
            except Exception as e:
                print(f"Lecture finale impossible ({e}) — oscillation terminée.")
        return 0
    finally:
        hwi.io.disable_torque([args.id])
        print("Torque OFF.")


if __name__ == "__main__":
    sys.exit(main())
