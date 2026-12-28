#!/usr/bin/env python3
"""Check B : petits plus logiciels depuis init_pos, un test à la fois."""

from __future__ import annotations

import argparse
import sys
import time

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.rustypot_position_hwi import HWI

TESTS: dict[str, dict] = {
    "knees": {
        "title": "1/8 — deux genoux +",
        "look": "Les deux tibias doivent faire le MÊME geste (plus plié, ou plus ouvert).",
        "deltas": {"left_knee": 0.18, "right_knee": 0.18},
    },
    "ankles": {
        "title": "2/8 — deux chevilles +",
        "look": "Les deux pieds doivent basculer dans le MÊME sens (pointe ou talon).",
        "deltas": {"left_ankle": 0.18, "right_ankle": 0.18},
    },
    "hip_pitch": {
        "title": "3/8 — deux hanches pitch +",
        "look": "Ici ce n’est PAS la même pose : une cuisse doit se relever, l’autre s’enfoncer (miroirs).",
        "deltas": {"left_hip_pitch": 0.15, "right_hip_pitch": 0.15},
    },
    "hip_roll": {
        "title": "4/8 — deux hanches roll +",
        "look": "Écarte ou resserre : les deux jambes doivent bouger en miroir (une dehors, une dedans).",
        "deltas": {"left_hip_roll": 0.12, "right_hip_roll": 0.12},
    },
    "hip_yaw": {
        "title": "5/8 — deux hanches yaw +",
        "look": "Les pieds pivotent : même logique miroir (un vers l’intérieur, l’autre vers l’extérieur).",
        "deltas": {"left_hip_yaw": 0.15, "right_hip_yaw": 0.15},
    },
    "neck": {
        "title": "6/8 — cou +",
        "look": "Le cou doit bouger (tête un peu plus haut ou plus bas), pas rester figé.",
        "deltas": {"neck_pitch": 0.12},
    },
    "head_pitch": {
        "title": "7/8 — tête pitch +",
        "look": "Le museau doit bouger (plus haut ou plus vers le sol).",
        "deltas": {"head_pitch": 0.15},
    },
    "head_yaw": {
        "title": "8/8 — tête yaw +",
        "look": "La tête doit tourner à gauche ou à droite (pas un roll).",
        "deltas": {"head_yaw": 0.20},
    },
}


def _pose(init: dict[str, float], deltas: dict[str, float]) -> dict[str, float]:
    out = dict(init)
    for name, delta in deltas.items():
        out[name] = float(init[name]) + float(delta)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("test", choices=tuple(TESTS))
    ap.add_argument("--hold", type=float, default=8.0)
    ap.add_argument("--scale", type=float, default=1.0, help="Multiplie les deltas (mouvement plus lisible)")
    args = ap.parse_args()
    spec = dict(TESTS[args.test])
    spec["deltas"] = {
        name: float(delta) * float(args.scale) for name, delta in spec["deltas"].items()
    }

    cfg = DuckConfig()
    hwi = HWI(cfg)
    names = list(hwi.joints.keys())
    ids = list(hwi.joints.values())
    init = {n: float(hwi.init_pos[n]) for n in names}
    nudged = _pose(init, spec["deltas"])
    kps = [30] * len(ids)
    kps[5:9] = [8, 8, 8, 8]

    print(spec["title"], flush=True)
    print("À regarder :", spec["look"], flush=True)
    moving_ids = [f"{name} ID {hwi.joints[name]}" for name in spec["deltas"]]
    print("Servos qui DOIVENT bouger :", ", ".join(moving_ids), flush=True)
    idle = [
        f"{name} ID {hwi.joints[name]}"
        for name in names
        if name not in spec["deltas"]
    ]
    print("Les autres restent à init_pos (dont rolls 11 et 21 si ce n’est pas leur test).", flush=True)
    print("Deltas :", spec["deltas"], flush=True)

    try:
        hwi.io.enable_torque(ids)
        hwi.io.set_kps(ids, [8] * len(ids))
        hwi.io.set_kds(ids, [0] * len(ids))
        hwi.set_position_all(init)
        time.sleep(1.2)
        hwi.io.set_kps(ids, kps)
        time.sleep(0.4)
        print("Mouvement…", flush=True)
        hwi.set_position_all(nudged)
        time.sleep(max(2.0, args.hold))
        present = hwi.get_present_positions()
        if present is not None and len(present) == len(names):
            for name, delta in spec["deltas"].items():
                i = names.index(name)
                got = float(present[i]) - init[name]
                print(
                    f"  {name}: delta cmd {delta:+.3f}  lu {got:+.3f}",
                    flush=True,
                )
        print("Retour init_pos…", flush=True)
        hwi.set_position_all(init)
        time.sleep(1.0)
        return 0
    finally:
        try:
            hwi.io.disable_torque(ids)
            print("couple OFF", flush=True)
        except Exception as e:
            print(f"couple OFF échoué : {e}", file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
