#!/usr/bin/env bash
# Extra [rl] : onnxruntime 1.32.x (D-031). Hors pi-setup/install.sh (D-020).
# 1.25.1 abort à l'import sur Pi Zero 2W.
set -euo pipefail

if [[ "$(id -un)" != "bdxv2" ]]; then
  echo "À lancer en tant que bdxv2."
  exit 1
fi

RUNTIME="${HOME}/BDXv2/Open_Duck_Mini_Runtime"
if [[ ! -f "${RUNTIME}/.venv/bin/activate" ]]; then
  echo "venv introuvable. D’abord pi-setup/install.sh"
  exit 1
fi

# shellcheck source=/dev/null
source "${RUNTIME}/.venv/bin/activate"
cd "${RUNTIME}"
pip install -e ".[rl]"
python -c "import onnxruntime as o; print('onnxruntime', o.__version__)"
echo "Politique : copier BEST_WALK_ONNX_2.onnx vers ~/BEST_WALK_ONNX_2.onnx (hors Git). Voir docs/deploy.md."
