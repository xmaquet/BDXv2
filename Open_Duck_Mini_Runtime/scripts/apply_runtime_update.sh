#!/usr/bin/env bash
# Mise à jour d’un Pi déjà installé : pull ff-only, extras banc, reload GATT.
# Canon : docs/deploy.md §A.
set -euo pipefail

if [[ "$(id -un)" != "bdxv2" ]]; then
  echo "À lancer en tant que bdxv2."
  exit 1
fi

REPO="${HOME}/BDXv2"
RUNTIME="${REPO}/Open_Duck_Mini_Runtime"

[[ -d "${REPO}/.git" ]] || { echo "Pas de clone ${REPO}"; exit 1; }
[[ -f "${RUNTIME}/.venv/bin/activate" ]] || { echo "venv introuvable. Robot neuf : docs/deploy.md §B"; exit 1; }

if [[ -n "$(git -C "${REPO}" status --porcelain --untracked-files=no 2>/dev/null)" ]]; then
  echo "Fichiers suivis modifiés — pas de pull. Commit / stash / restore, puis relancer."
  git -C "${REPO}" status --porcelain --untracked-files=no
  exit 1
fi

git -C "${REPO}" checkout main >/dev/null 2>&1 || true
git -C "${REPO}" pull --ff-only

# shellcheck source=/dev/null
source "${RUNTIME}/.venv/bin/activate"
cd "${RUNTIME}"
pip install -e ".[ble,hardware,rl]"
chmod +x "${RUNTIME}/scripts/"*.sh

bash "${RUNTIME}/scripts/reload_gatt.sh"
