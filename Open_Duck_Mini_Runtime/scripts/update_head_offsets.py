#!/usr/bin/env python3
"""Met à jour joints_offsets tête depuis positions bus (zéro mécanique)."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path

HEAD_IDS = {
    30: "neck_pitch",
    31: "head_pitch",
    32: "head_yaw",
    33: "head_roll",
}


def read_head_bus(port: str) -> dict[str, float]:
    from mini_bdx_runtime.feetech_io import open_feetech_io

    io = open_feetech_io(port, 1_000_000)
    out: dict[str, float] = {}
    for sid, name in HEAD_IDS.items():
        raw = io.read_present_position([sid])
        out[name] = float(raw[0] if isinstance(raw, (list, tuple)) else raw)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(Path.home() / "duck_config.json"))
    ap.add_argument("--port", default="/dev/ttyACM0")
    ap.add_argument(
        "--values-json",
        help='JSON {"neck_pitch": 3.09, ...} — sinon scan bus direct',
    )
    args = ap.parse_args()

    path = Path(args.config)
    if not path.is_file():
        print(f"Config introuvable: {path}", file=sys.stderr)
        return 1

    if args.values_json:
        values = {k: float(v) for k, v in json.loads(args.values_json).items()}
    else:
        values = read_head_bus(args.port)

    backup = path.with_suffix(f".json.bak-{int(time.time())}")
    shutil.copy(path, backup)

    cfg = json.loads(path.read_text())
    old = {k: cfg.get("joints_offsets", {}).get(k) for k in values}
    cfg.setdefault("joints_offsets", {})
    cfg["joints_offsets"].update(values)
    path.write_text(json.dumps(cfg, indent=4) + "\n")

    print(f"Backup: {backup}")
    print("")
    print(f"{'Joint':<14} {'Ancien':>14} {'Nouveau':>14} {'Delta':>10}")
    print("-" * 56)
    for k, new in values.items():
        o = old.get(k)
        delta = (new - o) if o is not None else float("nan")
        print(f"{k:<14} {o:14.6f} {new:14.6f} {delta:10.6f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
