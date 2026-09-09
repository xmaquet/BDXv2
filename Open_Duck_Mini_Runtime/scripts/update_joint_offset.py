#!/usr/bin/env python3
"""Met à jour un offset joint dans duck_config.json."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.rustypot_position_hwi import HWI


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", type=int, required=True)
    ap.add_argument("--config", default=str(Path.home() / "duck_config.json"))
    ap.add_argument("--port", default="/dev/ttyACM0")
    ap.add_argument("--bus", type=float, help="Offset bus (rad) ; défaut = lecture actuelle")
    args = ap.parse_args()

    cfg = DuckConfig(config_json_path=args.config)
    hwi = HWI(cfg, usb_port=args.port)
    id_to_name = {sid: name for name, sid in hwi.joints.items()}
    if args.id not in id_to_name:
        print(f"ID {args.id} inconnu", file=sys.stderr)
        return 1

    joint = id_to_name[args.id]
    if args.bus is not None:
        bus = args.bus
    else:
        raw = hwi.io.read_present_position([args.id])
        bus = float(raw[0] if isinstance(raw, (list, tuple)) else raw)

    path = Path(args.config)
    backup = path.with_suffix(f".json.bak-{int(time.time())}")
    shutil.copy(path, backup)

    data = json.loads(path.read_text())
    old = data.get("joints_offsets", {}).get(joint)
    data.setdefault("joints_offsets", {})[joint] = bus
    path.write_text(json.dumps(data, indent=4) + "\n")

    print(f"Backup: {backup}")
    print(f"{joint} (ID {args.id})")
    print(f"  ancien offset : {old}")
    print(f"  nouveau offset: {bus:.6f} rad")
    print("  software      : 0.000000 rad (attendu ~0, offset = position lue)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
