#!/usr/bin/env python3
"""Tension STS au repos puis genoux sous charge. Mesure, pas recâblage."""

from __future__ import annotations

import math
import sys
import time
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(SCRIPTS.parent / "mini_bdx_runtime"))

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.rustypot_position_hwi import HWI


def _to_volts(raw) -> float | None:
    try:
        v = float(raw)
    except (TypeError, ValueError):
        return None
    if v <= 0:
        return None
    if v > 20:
        v = v * 0.1
    if v < 4.0 or v > 16.0:
        return None
    return round(v, 2)


def _read_raw(io, ids: list[int]):
    c = getattr(io, "_c", io)
    fn = getattr(c, "sync_read_present_voltage", None)
    if fn is None:
        fn = getattr(io, "get_present_voltage", None)
    if fn is None:
        raise RuntimeError("pas de lecture tension rustypot")
    return list(fn(ids))


def read_volts(hwi: HWI) -> dict[str, float | None]:
    names = list(hwi.joints.keys())
    ids = list(hwi.joints.values())
    raw = _read_raw(hwi.io, ids)
    return {n: _to_volts(r) for n, r in zip(names, raw)}


def print_row(label: str, volts: dict[str, float | None]) -> None:
    parts = []
    for name, v in volts.items():
        s = "—" if v is None else f"{v:.2f}"
        parts.append(f"{name}={s}")
    print(f"{label}: " + " ".join(parts), flush=True)


def main() -> int:
    cfg = DuckConfig()
    hwi = HWI(cfg)
    names = list(hwi.joints.keys())
    ids = list(hwi.joints.values())
    knees = ("left_knee", "right_knee")

    rest_samples: list[dict[str, float | None]] = []
    print("repos (couple OFF)…", flush=True)
    for i in range(5):
        rest_samples.append(read_volts(hwi))
        print_row(f"  rest{i}", rest_samples[-1])
        time.sleep(0.15)

    mins: dict[str, float] = {}
    maxs: dict[str, float] = {}
    for sample in rest_samples:
        for n, v in sample.items():
            if v is None:
                continue
            mins[n] = v if n not in mins else min(mins[n], v)
            maxs[n] = v if n not in maxs else max(maxs[n], v)

    print("Tient le robot. Genoux ±0,12 rad, 4 s, P=8.", flush=True)
    time.sleep(2.0)

    present = hwi.get_present_positions()
    if present is None:
        print("présent illisible", file=sys.stderr)
        return 1
    hold = {n: float(present[i]) for i, n in enumerate(names)}

    hwi.io.enable_torque(ids)
    hwi.io.set_kps(ids, [HWI.MOVE_KP] * len(ids))
    hwi.io.set_kds(ids, [0] * len(ids))
    hwi.set_position_all(hold)
    time.sleep(0.3)

    load_samples: list[dict[str, float | None]] = []
    t0 = time.time()
    duration = 4.0
    try:
        while True:
            t = time.time() - t0
            if t > duration:
                break
            u = 0.12 * math.sin(2.0 * math.pi * t)
            pose = dict(hold)
            for k in knees:
                pose[k] = hold[k] + u
            hwi.set_position_all(pose)
            load_samples.append(read_volts(hwi))
            time.sleep(0.08)
    finally:
        hwi.set_position_all(hold)
        time.sleep(0.2)
        hwi.io.disable_torque(ids)
        print("couple OFF", flush=True)

    load_min: dict[str, float] = {}
    load_max: dict[str, float] = {}
    for sample in load_samples:
        for n, v in sample.items():
            if v is None:
                continue
            load_min[n] = v if n not in load_min else min(load_min[n], v)
            load_max[n] = v if n not in load_max else max(load_max[n], v)

    print("joint                 rest_min rest_max load_min load_max", flush=True)
    for n in names:
        rm = mins.get(n)
        rx = maxs.get(n)
        lm = load_min.get(n)
        lx = load_max.get(n)
        def fmt(x):
            return "   —  " if x is None else f"{x:7.2f}"
        print(
            f"{n:20s} {fmt(rm)} {fmt(rx)} {fmt(lm)} {fmt(lx)}",
            flush=True,
        )

    left = [n for n in names if n.startswith("left_")]
    right = [n for n in names if n.startswith("right_")]
    head = [n for n in names if n not in left and n not in right]

    def chain_min(keys):
        vals = [load_min[k] for k in keys if k in load_min]
        return min(vals) if vals else None

    print(
        f"load min  G={chain_min(left)}  D={chain_min(right)}  tête={chain_min(head)}",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
