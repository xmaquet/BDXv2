#!/usr/bin/env python3
"""Lit registres Feetech STS3215 (ex. 9/11 min/max angle)."""

from __future__ import annotations

import argparse
import sys


def open_controller(port: str):
    import rustypot

    cls = rustypot.Sts3215PyController
    try:
        return cls(serial_port=port, baudrate=1_000_000, timeout=0.1)
    except TypeError:
        return cls(port, 1_000_000, 0.1)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", type=int, default=14)
    ap.add_argument("--port", default="/dev/ttyACM0")
    args = ap.parse_args()

    c = open_controller(args.port)
    sid = args.id

    min_lim = int(c.sync_read_min_angle_limit([sid])[0])
    max_lim = int(c.sync_read_max_angle_limit([sid])[0])
    min_raw = int(c.sync_read_raw_min_angle_limit([sid])[0])
    max_raw = int(c.sync_read_raw_max_angle_limit([sid])[0])
    offset = int(c.sync_read_offset([sid])[0])
    offset_raw = int(c.sync_read_raw_offset([sid])[0])
    pos = float(c.sync_read_present_position([sid])[0])

    print(f"ID {sid}  Port {args.port}")
    print(f"{'Reg':>4}  {'Champ':<24}  {'Valeur':>8}")
    print("-" * 42)
    print(f"{9:4d}  {'Min angle limit':<24}  {min_lim:8d}")
    print(f"{11:4d}  {'Max angle limit':<24}  {max_lim:8d}")
    print(f"     {'Min angle (raw)':<24}  {min_raw:8d}")
    print(f"     {'Max angle (raw)':<24}  {max_raw:8d}")
    print(f"{31:4d}  {'Position offset':<24}  {offset:8d}")
    print(f"     {'Offset (raw)':<24}  {offset_raw:8d}")
    print(f"     {'Present position (rad)':<24}  {pos:8.4f}")

    ok = min_lim == 0 and max_lim == 4095
    print("")
    if ok:
        print("Limites: 0 / 4095 — pleine course (attendu).")
    else:
        print("Limites actives — peut bloquer le mouvement hors plage.")
        if min_lim != 0:
            print(f"  reg.9 min={min_lim} (~{min_lim * 360 / 4095:.1f}°)")
        if max_lim != 4095:
            print(f"  reg.11 max={max_lim} (~{max_lim * 360 / 4095:.1f}°)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
