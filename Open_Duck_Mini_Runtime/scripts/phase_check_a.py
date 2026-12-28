#!/usr/bin/env python3
"""Check A : init_pos vs présent, sans politique. Couple ON puis OFF."""

from __future__ import annotations

import math
import sys
import time

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.rustypot_position_hwi import HWI

WARN_RAD = 0.08  # ~5°


def main() -> int:
    cfg = DuckConfig()
    hwi = HWI(cfg)
    names = list(hwi.joints.keys())
    ids = list(hwi.joints.values())
    hold_kps = [30] * len(ids)
    hold_kps[5:9] = [8, 8, 8, 8]
    try:
        hwi.io.enable_torque(ids)
        hwi.io.set_kps(ids, [8] * len(ids))
        hwi.io.set_kds(ids, [0] * len(ids))
        hwi.set_position_all(hwi.init_pos)
        time.sleep(1.2)
        hwi.io.set_kps(ids, hold_kps)
        time.sleep(2.0)
        present = hwi.get_present_positions()
        if present is None or len(present) != len(names):
            print("Lecture positions impossible", file=sys.stderr)
            return 1
        print(
            f"{'joint':<18} {'sign':>4} {'init':>8} {'present':>8} "
            f"{'err':>8} {'deg':>7}  note",
            flush=True,
        )
        worst: list[tuple[str, float]] = []
        for i, name in enumerate(names):
            init = float(hwi.init_pos[name])
            sw = float(present[i])
            err = sw - init
            sign = int(float(cfg.joints_sign.get(name, 1.0)))
            flag = ""
            if abs(err) >= WARN_RAD:
                flag = "ECART"
                worst.append((name, err))
            print(
                f"{name:<18} {sign:>4} {init:8.3f} {sw:8.3f} "
                f"{err:8.3f} {math.degrees(err):7.1f}  {flag}",
                flush=True,
            )
        if worst:
            print(
                "ECART >= 0.08 rad (~5°) : "
                + ", ".join(f"{n} {e:+.3f}" for n, e in worst),
                flush=True,
            )
        else:
            print("Tous les axes < 0.08 rad de init_pos.", flush=True)
        return 0
    finally:
        try:
            hwi.io.disable_torque(ids)
            print("couple OFF", flush=True)
        except Exception as e:
            print(f"couple OFF échoué : {e}", file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
