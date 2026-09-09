#!/usr/bin/env python3
"""Scan bus STS3215 : IDs qui répondent + position présente + nom joint connu."""

from __future__ import annotations

import argparse
import sys

from mini_bdx_runtime.rustypot_position_hwi import HWI
from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.feetech_io import open_feetech_io

# IDs attendus Open Duck Mini (HWI)
KNOWN_IDS = (10, 11, 12, 13, 14, 20, 21, 22, 23, 24, 30, 31, 32, 33)


def id_to_joint(hwi: HWI) -> dict[int, str]:
    return {sid: name for name, sid in hwi.joints.items()}


def probe_id(io, sid: int) -> float | None:
    try:
        raw = io.read_present_position([sid])
        return float(raw[0] if isinstance(raw, (list, tuple)) else raw)
    except Exception:
        return None


def main() -> int:
    ap = argparse.ArgumentParser(description="Scan servos STS3215 sur le bus série")
    ap.add_argument("--port", default="/dev/ttyACM0", help="Port série (défaut /dev/ttyACM0)")
    ap.add_argument(
        "--full",
        action="store_true",
        help="Scanner tous les IDs 0–253 (lent). Défaut : IDs connus seulement.",
    )
    args = ap.parse_args()

    dummy = DuckConfig(config_json_path=None, ignore_default=True)
    hwi = HWI(dummy, usb_port=args.port)
    names = id_to_joint(hwi)
    scan_ids = list(range(254)) if args.full else list(KNOWN_IDS)

    print(f"Port : {args.port}")
    print(f"Scan : {len(scan_ids)} ID(s)")
    print("")

    found: list[tuple[int, float]] = []
    missing_known: list[int] = []

    for sid in scan_ids:
        pos = probe_id(hwi.io, sid)
        if pos is not None:
            found.append((sid, pos))
        elif sid in KNOWN_IDS:
            missing_known.append(sid)

    if not found:
        print("Aucun servo détecté.")
        print("Vérifie : alim robot, câble USB, port série, bdx-ble-robot arrêté.")
        return 1

    print(f"{'ID':>4}  {'Joint':<18}  {'Position (rad bus)':>20}")
    print("-" * 48)
    for sid, pos in sorted(found):
        label = names.get(sid, "(inconnu)")
        print(f"{sid:4d}  {label:<18}  {pos:20.6f}")

    print("")
    print(f"Total : {len(found)} servo(s) répondant(s)")

    if not args.full and missing_known:
        print("")
        print("IDs attendus sans réponse :", ", ".join(str(i) for i in missing_known))

    extra = [sid for sid, _ in found if sid not in KNOWN_IDS]
    if extra:
        print("IDs hors mapping HWI :", ", ".join(str(i) for i in extra))

    return 0 if not missing_known else 2


if __name__ == "__main__":
    sys.exit(main())
