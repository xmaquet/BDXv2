# Déploiement — banc existant et robot neuf

Source **canonique** pour poser ou mettre à jour le runtime BDXv2 sur un Pi. Ne pas dupliquer ces étapes ailleurs ; y renvoyer.

**D-020 :** `pi-setup/install.sh` **n’a pas** été lancé sur le banc actuel. Sur un **robot neuf**, c’est bien le chemin d’install post-OS. Extra Xbox (`[control]`) : **non** (D-018). Extra `[rl]` : **pas** dans l’install défaut ; étape séparée ci-dessous.

Les `.onnx` **ne sont pas** dans Git (`Open_Duck_Mini/.gitignore`). La politique active se copie à la main.

---

## A. Banc déjà installé (mise à jour)

Sur le Pi, user `bdxv2`, **fichiers suivis** propres (un `.onnx` ou un backup non suivi ne bloque pas) :

```bash
bash ~/BDXv2/Open_Duck_Mini_Runtime/scripts/apply_runtime_update.sh
```

Le script fait `git pull --ff-only`, réinstalle `.[ble,hardware,rl]`, remet le bit exécutable des `.sh` (un `git reset` le retire : systemd alors **203/EXEC**), puis **SIGKILL** du GATT (SIGTERM est souvent ignoré). systemd `Restart=on-failure` relance le process.

**Ensuite, tablette :** Couper, puis Connecter. Le bandeau CONNECTÉ peut mentir après un SIGKILL.

Équivalent manuel :

```bash
cd ~/BDXv2 && git pull --ff-only
source ~/BDXv2/Open_Duck_Mini_Runtime/.venv/bin/activate
pip install -e ".[ble,hardware,rl]"
bash ~/BDXv2/Open_Duck_Mini_Runtime/scripts/reload_gatt.sh
```

Un `git pull` **sans** tuer le GATT ne change pas le process en mémoire.

---

## B. Robot neuf (après OS + SSH)

Préalable lot 1 : Raspberry Pi OS **Lite 64-bit**, hostname / user **`bdxv2`**, SSH, Wi‑Fi. Voir `docs/hardware/PROMPT-agent-infra-pi.md`.

### 1. Install post-OS

```bash
bash ~/BDXv2/pi-setup/install.sh
```

Machine sans clone :

```bash
curl -fsSL https://raw.githubusercontent.com/xmaquet/BDXv2/main/pi-setup/install.sh | bash
```

Pose : sparse `Open_Duck_Mini_Runtime` + `pi-setup`, venv, extras **`ble,hardware`**, I2C, overlay I2S, udev FTDI, `~/duck_config.json` **seulement s’il n’existe pas** (copie de `example_config.json`). **Ne démarre pas** le GATT. **N’installe pas** `[rl]`. Reboot **manuel** si l’overlay I2S vient d’être écrit. Nouveaux groupes : déconnexion SSH.

### 2. Une fois — droits et boot GATT

En tant que `bdxv2` (sudo demandé) :

```bash
bash ~/BDXv2/Open_Duck_Mini_Runtime/scripts/enable_halt_sudo.sh
bash ~/BDXv2/Open_Duck_Mini_Runtime/scripts/enable_wifi_sudo.sh
bash ~/BDXv2/Open_Duck_Mini_Runtime/scripts/enable_ble_robot_boot.sh
```

Hello boot (yeux / antennes / WAV) part avec le service. Tablette : scan → Connecter.

### 3. Marche RL (D-031)

```bash
bash ~/BDXv2/Open_Duck_Mini_Runtime/scripts/enable_rl.sh
```

Installe `onnxruntime` **1.32.x** (`setup.cfg` extra `[rl]`). **1.25.1 abort** à l’import sur Pi Zero 2W.

Politique — **hors Git**. Copier `BEST_WALK_ONNX_2.onnx` vers **`~/BEST_WALK_ONNX_2.onnx`** (premier chemin après `BDX_ONNX_PATH` ; indispensable sur un clone sparse **sans** `Open_Duck_Mini/`).

Source amont : [BEST_WALK_ONNX_2.onnx](https://github.com/apirrone/Open_Duck_Mini/blob/v2/BEST_WALK_ONNX_2.onnx) (branche `v2`).

Copie validée sur le banc **2026-12-28** :

| | |
|--|--|
| Taille | 884177 octets |
| SHA-256 | `3c606f9381a1710cc8fecdb7442787dcbfce3ee9bc02a6f1224774ab2b3a1067` |
| Emplacement banc | `~/BDXv2/Open_Duck_Mini/BEST_WALK_ONNX_2.onnx` (clone complet) |

Ne pas committer le fichier. Ne pas changer de politique tant que D-031 (chaîne GATT) n’est pas clos.

### 4. `~/duck_config.json` — flags BDXv2, pas les offsets d’un autre robot

Après la copie initiale depuis `example_config.json` :

- `imu_upside_down` : **`true`** (D-030, montage sous le corps).
- `expression_features` : `projector` / `antennas` / `speaker` = **true** si le HAT est celui du projet ; yeux / micro / caméra restent false tant que non câblés.
- `phase_frequency_factor_offset` : laisser **0.0** (dernier levier, pas un réglage d’install).
- `joints_offsets` : **recaler sur cette machine**. Ne **jamais** copier les offsets du banc actuel (propres à ses horns).

Recalage à la pose zéro **visuelle** :

```bash
cd ~/BDXv2/Open_Duck_Mini_Runtime/scripts
source ../.venv/bin/activate
python find_soft_offsets_interactive.py
```

`init_pos` (accroupie marche) n’est **pas** un second calage.

### 5. IMU

I2C ARM déjà demandé par `install.sh`. Calib NDOF **par robot** :

```bash
cd ~/BDXv2/Open_Duck_Mini_Runtime/scripts
source ../.venv/bin/activate
python calibrate_imu.py
```

Écrit `~/imu_calib_data.pkl` (chargé au `start` marche). Pas dans Git.

### 6. Tablette

APK native : `Open_Duck_Mini_Runtime/android_app/` — version **1.3.39** (code 55) au moment de cette note. Rebuild / sideload. Pas dans `pi-setup`.

---

## C. Relancer le GATT seul

```bash
bash ~/BDXv2/Open_Duck_Mini_Runtime/scripts/reload_gatt.sh
```

Sans sudo : `kill -9` du process user, systemd relance. Tablette : **Couper / Connecter**.

---

## D. Scripts de diagnostic (SSH, robot tenu)

GATT **arrêté** ou USB libre (D-028) : un seul maître sur `/dev/ttyACM0`.

| Script | Rôle |
|--------|------|
| `scripts/walk_pose_ramp.py` | Rampe pose marche seule (présent → 3 s → P 8→30), 5 s, couple OFF |
| `scripts/phase_check_a.py` | Présent vs `init_pos` |
| `scripts/phase_check_b.py` | Signes : petits plus logiciels, visuel PO |
| `scripts/phase_check_c.py` | ~2 s politique (`--freeze-imu`, `--valid-phase`, `--vx`) |
| `scripts/phase_check_feet.py` | Switchs `[G, D]` (D-029 : G=BCM27 D=BCM22) |
| `scripts/voltage_sag_test.py` | Tension repos + genoux sous charge — **mesure**, pas recâblage |

Depuis le venv, `PYTHONPATH` = paquet installé en editable.

---

## E. Invariants câblage (logiciel déjà dans le dépôt)

| Élément | BDXv2 | Ne pas « corriger » vers l’amont |
|---------|-------|----------------------------------|
| Pieds | G BCM **27**, D BCM **22** | Open Duck Mini inverse |
| IMU | `imu_upside_down: true` | `example_config.json` Git reste `false` (défaut générique) |
| Antennes HAT | G BCM **12**, D BCM **13** | Amont inverse |
| USB marche | exclusif locomotion (D-028) | — |
| Halt | `bdx-poweroff` sudoers (D-021) | — |

Notes Discord (`docs/knowledge/discord-bdx.md`) : **pas** un contrat. Ne pas recâbler l’alim sans sag **inégal** mesuré.

---

## Hors périmètre de ce fichier

- Exécuter `install.sh` **sur le banc actuel** (D-020).
- Migrer le runtime sous `pi-setup/` (D-026).
- Produit Xbox (D-018). Mapping Xbox tablette = **essai** seulement.
- Nouvel ONNX.
- D-025 (liste de robots), reste D-024 (sons énergie / idle).
