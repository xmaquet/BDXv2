#!/usr/bin/env python3
"""Couple OFF et lecture position pour un servo."""

from __future__ import annotations

import argparse
import sys

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.rustypot_position_hwi import HWI


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", type=int, required=True)
    args = ap.parse_args()

    cfg = DuckConfig()
    hwi = HWI(cfg)
    sid = args.id
    all_ids = list(hwi.joints.values())
    id_to_name = {v: k for k, v in hwi.joints.items()}

    try:
        pos = float(hwi.io.read_present_position([sid])[0])
        print(f"ID {sid} ({id_to_name.get(sid, '?')}) position bus: {pos:.6f} rad")
    except Exception as e:
        print(f"Lecture ID {sid}: {e}", file=sys.stderr)

    hwi.io.disable_torque(all_ids)
    print("Couple OFF tous servos.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
