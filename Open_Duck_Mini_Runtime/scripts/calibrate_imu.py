"""Calibration NDOF BNO055 guidée. Écrire ~/imu_calib_data.pkl.

Chaque étape attend /tmp/ndof_go (touch quand la pose est tenue).
Pas de session Marche. Tenir le robot à la main.
"""

import os
import time

from mini_bdx_runtime.duck_config import DuckConfig
from mini_bdx_runtime.raw_imu import Imu, imu_calib_path

GO = "/tmp/ndof_go"
STEP = "/tmp/ndof_step"

POSES = [
    "Pieds vers le BAS — pose marche, stable",
    "Pieds vers le HAUT — robot retourné, stable",
    "TETE vers le SOL — bec en bas, stable",
    "TETE vers le CIEL — bec en haut, stable",
    "Flanc GAUCHE contre le sol, stable",
    "Flanc DROIT contre le sol, stable",
]


def announce(title, how):
    print("", flush=True)
    print("=" * 56, flush=True)
    print(title, flush=True)
    print(how, flush=True)
    print("Tiens la pose, puis on valide.", flush=True)
    print("=" * 56, flush=True)
    with open(STEP, "w", encoding="utf-8") as f:
        f.write(title + "\n" + how + "\n")


def wait_go(imu, hint):
    try:
        os.remove(GO)
    except OSError:
        pass
    print(f"  EN ATTENTE  ({hint})", flush=True)
    while not os.path.exists(GO):
        st = imu.calib_status()
        print(f"  {hint}  |  (sys, gyro, accel, mag) = {st}", flush=True)
        time.sleep(1.0)
    try:
        os.remove(GO)
    except OSError:
        pass
    print(f"  OK — reste figé 5 s  ({hint})", flush=True)
    for left in range(5, 0, -1):
        st = imu.calib_status()
        print(
            f"  {hint}  |  reste {left} s  |  (sys, gyro, accel, mag) = {st}",
            flush=True,
        )
        time.sleep(1.0)


def main():
    cfg = DuckConfig(ignore_default=True)
    print("imu_upside_down", cfg.imu_upside_down, flush=True)
    print("calib file", imu_calib_path(), flush=True)
    imu = Imu(50, calibrate=True, upside_down=cfg.imu_upside_down, guided=True)

    announce(
        "ETAPE 1 / 8  —  GYRO",
        "Immobilise le robot, PIEDS VERS LE BAS. Ne bouge plus du tout.",
    )
    wait_go(imu, "immobile")

    for i, pose in enumerate(POSES, start=1):
        announce(f"ETAPE {i + 1} / 8  —  ACCEL pose {i} / 6", pose)
        wait_go(imu, f"pose {i}/6")

    announce(
        "ETAPE 8 / 8  —  MAGNETO",
        "Trace un 8 HORIZONTAL dans l'air (robot a plat, pieds en bas).",
    )
    wait_go(imu, "8 horizontal")
    mag_s = 0
    while mag_s < 20:
        st = imu.calib_status()
        print(
            f"  continue le 8  |  {mag_s}s  |  (sys, gyro, accel, mag) = {st}",
            flush=True,
        )
        if st[1] >= 3 and st[2] >= 3 and st[3] >= 3:
            break
        time.sleep(1.0)
        mag_s += 1

    st = imu.calib_status()
    print("", flush=True)
    print(f"Statut final (sys, gyro, accel, mag) = {st}", flush=True)
    if st[1] >= 3 and st[2] >= 3 and st[3] >= 3:
        print("CALIBRATION DONE", flush=True)
        imu.write_offsets()
    else:
        print(
            "INCOMPLET — gyro={0} accel={1} mag={2} (cible 3)".format(
                st[1], st[2], st[3]
            ),
            flush=True,
        )


if __name__ == "__main__":
    main()
