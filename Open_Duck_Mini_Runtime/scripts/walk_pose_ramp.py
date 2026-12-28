#!/usr/bin/env python3
"""Rampe pose marche (présent → cosine 3 s → P 8→30), maintien 5 s, couple OFF. Pas de politique."""

from __future__ import annotations

import time

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.rustypot_position_hwi import HWI


def main() -> int:
    hwi = HWI(DuckConfig())
    kps = [30] * 14
    kps[5:9] = [8, 8, 8, 8]
    hwi.kps = kps
    hwi.set_kds([0] * 14)
    print(
        f"rampe {hwi.POSE_MOVE_S:.1f} s vers pose marche — tiens le robot",
        flush=True,
    )
    hwi.turn_on()
    print("pose atteinte, maintien 5 s", flush=True)
    t0 = time.time()
    while time.time() - t0 < 5.0:
        hwi.set_position_all(hwi.init_pos)
        time.sleep(0.2)
    hwi.turn_off()
    print("couple OFF", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
