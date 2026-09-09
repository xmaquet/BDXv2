#!/usr/bin/env python3
"""Place jambes / tout le robot en init_pos (pose de début de marche RL)."""

from __future__ import annotations

import argparse
import math
import sys
import time

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.rustypot_position_hwi import HWI

LEGS = {
    "left": [
        "left_hip_yaw",
        "left_hip_roll",
        "left_hip_pitch",
        "left_knee",
        "left_ankle",
    ],
    "right": [
        "right_hip_yaw",
        "right_hip_roll",
        "right_hip_pitch",
        "right_knee",
        "right_ankle",
    ],
}

HEAD = [
    "neck_pitch",
    "head_pitch",
    "head_yaw",
    "head_roll",
]


def _wrap_pi(angle: float) -> float:
    return (angle + math.pi) % (2 * math.pi) - math.pi


def _goal_bus(cfg: DuckConfig, hwi: HWI, joint: str, software: float) -> float:
    return hwi.bus_from_software(joint, software)


def _report_leg(cfg: DuckConfig, hwi: HWI, joints: list[str], label: str) -> None:
    print(f"Vérif {label} (bus / software / cible init_pos) :")
    for joint in joints:
        sid = hwi.joints[joint]
        target = hwi.init_pos[joint]
        try:
            bus = float(hwi.io.read_present_position([sid])[0])
            sw = _wrap_pi(hwi.software_from_bus(joint, bus))
            err = _wrap_pi(sw - target)
            print(
                f"  {joint:18s} bus={bus:8.4f}  sw={sw:7.4f}  "
                f"cible={target:7.4f}  err={err:7.4f}"
            )
        except Exception as e:
            print(f"  {joint}: lecture impossible ({e})")


def _closest_bus_goal(current_bus: float, target_bus: float) -> float:
    goal = target_bus
    while goal - current_bus > math.pi:
        goal -= 2 * math.pi
    while goal - current_bus < -math.pi:
        goal += 2 * math.pi
    return goal


def _command_leg(cfg: DuckConfig, hwi: HWI, joints: list[str], software: dict[str, float]) -> None:
    ids = [hwi.joints[j] for j in joints]
    try:
        present = hwi.io.read_present_position(ids)
        buses = [
            hwi.bus_goal_for_software(j, software[j], float(cur))
            for j, cur in zip(joints, present)
        ]
    except Exception:
        buses = [_goal_bus(cfg, hwi, j, software[j]) for j in joints]
    hwi.io.write_goal_position(ids, buses)


def _ramp_to(
    cfg: DuckConfig,
    hwi: HWI,
    joints: list[str],
    software_target: dict[str, float],
    duration: float,
) -> None:
    ids = [hwi.joints[j] for j in joints]
    try:
        present = hwi.io.read_present_position(ids)
        start = {
            j: _wrap_pi(hwi.software_from_bus(j, float(cur)))
            for j, cur in zip(joints, present)
        }
    except Exception:
        start = {j: software_target[j] for j in joints}
    t0 = time.time()
    duration = max(0.5, duration)
    while True:
        u = min(1.0, (time.time() - t0) / duration)
        u = 0.5 - 0.5 * math.cos(math.pi * u)
        now = {
            j: start[j] + (software_target[j] - start[j]) * u for j in joints
        }
        _command_leg(cfg, hwi, joints, now)
        if u >= 1.0:
            break
        time.sleep(0.05)


def main() -> int:
    ap = argparse.ArgumentParser(description="Jambe → init_pos HWI (début marche)")
    ap.add_argument("--leg", choices=("left", "right", "both", "all"), required=True)
    ap.add_argument("--port", default="/dev/ttyACM0")
    ap.add_argument("--hold", type=float, default=5.0, help="Maintien position (s)")
    ap.add_argument("--kp", type=int, default=32)
    ap.add_argument(
        "--move-s",
        type=float,
        default=0.0,
        help="Durée de chaque rampe (s). 0 = consigne directe (comportement historique).",
    )
    ap.add_argument(
        "--via-zero",
        action="store_true",
        help="Passer d'abord par software 0 (évite le chemin long sur roll proche de ±π)",
    )
    ap.add_argument(
        "--verify-only",
        action="store_true",
        help="Lecture seule, pas de mouvement",
    )
    args = ap.parse_args()

    if args.leg == "both":
        joints = LEGS["left"] + LEGS["right"]
        label = "2 jambes"
    elif args.leg == "all":
        joints = LEGS["left"] + LEGS["right"] + HEAD
        label = "corps + tête"
    else:
        joints = LEGS[args.leg]
        label = f"jambe {args.leg}"

    cfg = DuckConfig()
    hwi = HWI(cfg, usb_port=args.port)
    leg_ids = [hwi.joints[j] for j in joints]
    all_ids = list(hwi.joints.values())

    if args.verify_only:
        _report_leg(cfg, hwi, joints, label)
        return 0

    print(f"Torque OFF sur {len(all_ids) - len(leg_ids)} servos ; ON {label}.")
    hwi.io.disable_torque(all_ids)
    hwi.io.enable_torque(leg_ids)
    hwi.io.set_kps(leg_ids, [args.kp] * len(leg_ids))
    hwi.io.set_kds(leg_ids, [0] * len(leg_ids))
    time.sleep(0.3)

    try:
        if args.via_zero:
            print(f"{label} → software 0 ({args.move_s:.1f}s rampe)…" if args.move_s else f"{label} → software 0 (sync)…")
            zero = {j: 0.0 for j in joints}
            if args.move_s > 0:
                _ramp_to(cfg, hwi, joints, zero, args.move_s)
            else:
                _command_leg(cfg, hwi, joints, zero)
                time.sleep(max(2.0, args.hold / 2))

        init = {j: hwi.init_pos[j] for j in joints}
        print(f"{label} → init_pos ({args.move_s:.1f}s rampe) :" if args.move_s else f"{label} → init_pos (software, sync) :")
        for joint in joints:
            print(f"  {joint}: {init[joint]:.4f} rad")
        if args.move_s > 0:
            _ramp_to(cfg, hwi, joints, init, args.move_s)
        else:
            _command_leg(cfg, hwi, joints, init)
        time.sleep(args.hold)

        _report_leg(cfg, hwi, joints, label)
        return 0
    finally:
        hwi.io.disable_torque(leg_ids)
        print("Torque OFF.")


if __name__ == "__main__":
    sys.exit(main())
