#!/usr/bin/env bash
# Relance bdx-ble-robot : SIGKILL (SIGTERM souvent ignoré), systemd Restart=on-failure.
# Sans sudo. Après : tablette Couper puis Connecter.
set -euo pipefail

if [[ "$(id -un)" != "bdxv2" ]]; then
  echo "À lancer en tant que bdxv2."
  exit 1
fi

old_pids="$(pgrep -f '/bdx-ble-robot( |$)' || true)"
if [[ -z "${old_pids}" ]]; then
  echo "Aucun bdx-ble-robot. Si le service est installé : sudo systemctl start bdx-ble-robot"
  echo "Sinon une fois : bash ~/BDXv2/Open_Duck_Mini_Runtime/scripts/enable_ble_robot_boot.sh"
  exit 1
fi

echo "SIGKILL ${old_pids}"
kill -9 ${old_pids} || true

for _ in 1 2 3 4 5 6 7 8; do
  sleep 1
  new_pids="$(pgrep -f '/bdx-ble-robot( |$)' || true)"
  if [[ -n "${new_pids}" ]]; then
    still_old=0
    for p in ${old_pids}; do
      if echo " ${new_pids} " | grep -q " ${p} "; then
        still_old=1
      fi
    done
    if [[ "${still_old}" -eq 0 ]]; then
      echo "GATT relancé PID ${new_pids}"
      echo "Tablette : Couper, puis Connecter."
      exit 0
    fi
  fi
done

echo "Pas de nouveau process après SIGKILL. systemd Restart=on-failure devrait reprendre ; sinon start manuel."
exit 1
