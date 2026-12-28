#!/usr/bin/env python3
"""Check C : 2 s de politique, cible vs présent. Socle OK (pas de verrou pieds)."""

from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

from mini_bdx_runtime.ble_walk import resolve_onnx_path  # noqa: E402
from v2_rl_walk_mujoco import RLWalk  # noqa: E402


def main() -> int:
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--freeze-imu", action="store_true")
    ap.add_argument(
        "--valid-phase",
        action="store_true",
        help="Démarre imitation_phase à [1, 0] au lieu de [0, 0]",
    )
    ap.add_argument(
        "--vx",
        type=float,
        default=0.0,
        help="Commande vx constante (Xbox marche lente = 0.15)",
    )
    args = ap.parse_args()
    onnx = resolve_onnx_path()
    if onnx is None:
        print("ONNX introuvable", file=sys.stderr)
        return 1
    print(
        f"phase C : {onnx}  ~2 s  vx={args.vx}  freeze_imu={args.freeze_imu}  "
        f"valid_phase={args.valid_phase}",
        flush=True,
    )
    walk = RLWalk(
        str(onnx),
        commands=False,
        max_frames=100,
        freeze_imu=args.freeze_imu,
        valid_phase_start=args.valid_phase,
    )
    walk.last_commands[0] = float(args.vx)
    walk.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
