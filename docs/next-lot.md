# Prochain travail

Roadmap révisée (2026-08-24, PO). Point 2026-12-23 (D-031 activation UI).

## Lot 0 — Monorepo BDXv2

**Statut :** fait. [https://github.com/xmaquet/BDXv2](https://github.com/xmaquet/BDXv2) — `main`.

---

## Parallèle — STS3215

**Statut :** IDs 10–14, 20–24, 30–33 **déclarés programmés**. Bus **lu** (14/14, ~7,7 V). Zéro méca **Feetech** ; `joints_offsets` = **0**.

Hors périmètre : oreilles / antennes (PWM).

---

## Lot 1 — Réinstall OS Pi Zero 2W

**Statut :** fait (2026-08-25). SSH `bdxv2` ; IP DHCP récente **`192.168.1.111`** (2026-12-23).

---

## Lot 2 — Script d’install complet

**Statut :** `pi-setup/` créé ; **pas exécuté** (D-020).

**Canon :** `pi-setup/install.sh`. Plus tard : y absorber `enable_halt_sudo.sh`, `enable_wifi_sudo.sh`, `enable_ble_robot_boot.sh`.

**Cible (D-026), pas maintenant :** migrer le runtime BDXv2 **sous** `pi-setup/` pour que l’install n’ait plus besoin d’aller chercher le paquet dans `Open_Duck_Mini_Runtime/`. Les arbres d’origine restent en référence.

---

## Lot 3 — App Android BLE native

**Statut :** **tenu** : 3a, Tests, halt, hello, accueil STS, Monitoring, Wi‑Fi banc (D-023), **Mode démo (D-027)** APK **1.3.27** (Git). Cou 30 au repos gravité (2026-09-05). Prompt démo : `docs/hardware/PROMPT-agent-demo-mode.md`.

**Reste lot 3 :** après un SIGKILL GATT, **reconnecter** la tablette (bandeau CONNECTÉ n’implique pas un ATT vivant). Valider visuellement Curieux / Attente mix (cou pas coincé en arrière).

**Hors périmètre immédiat :** Xbox, vidéo (D-022), reste D-024 (énergie, idle, Wi‑Fi en session), **D-025** (liste de robots).

---

## Plus tard — Choix de robot BLE (D-025)

**Statut :** décidé, **pas autorisé à coder** maintenant.

- Liste des appareils qui annoncent le service BDX (noms `--name`).
- Choix dans l’app, puis **mémoire de l’adresse** Bluetooth.
- Noms uniques par machine (aujourd’hui tous = `Open Duck Mini`).
- Pas de pairing PIN / pas d’UUID par robot.

---

## Plus tard — Sons D-024 (suite)

**Statut :** init Wi‑Fi **faite** (code + WAV sur GitHub et sur le Pi). Le reste : **pas autorisé à coder** maintenant.

- Rejouer `WIFI_OKAY` / `WIFI_PROBLEM` sur join / perte de lien **en session**.
- `ENERGY_PROBLEM` sur événement tension.
- `random_sounds/` : hello aléatoire + mimiques + yeux après **inactivité durable** (seuil à définir). Chargeur récursif requis.

---

## Parallèle — Banc SSH

**Statut :** **clos** (2026-08-25).

---

## Lot 4 — Commandes hors Tests (dont parallèle marche)

**Statut :** découverte **partielle**. **D-031 adoptée** (2026-12-23) : marche = **action UI**, pas au boot GATT. Prompt : `docs/hardware/PROMPT-agent-marche.md`. **Pas** de manette Xbox (D-018). **Pas de code** tant que le lot d’implémentation n’est pas ouvert.

L’écran **Piloter** envoie déjà `ControllerFrame` v1 (`protocol.md`). Consommation par `RLWalk` / GATT, forme du bouton / message, un ou deux process : **lot d’implémentation**.

**IMU (D-030) :** **sens validé** (2026-12-23). Canon `raw_imu.py` ; flag Pi `imu_upside_down: true` ; I2C ARM on. Reste plus tard : calib NDOF (`calibrate_imu.py`). `imu_server` / `imu.py` = autre API, pas la marche.

**USB Waveshare (D-028) :** dès que la marche existe, le USB est **exclusif** au Waveshare / locomotion. Pas de poll STS ni de démo en parallèle sur `/dev/ttyACM0`. **Ne pas coder** tant que le lot marche n’est pas ouvert.

**Hors périmètre immédiat de ce lot :** coder avant que le PO ait compris le processus et adapté l’UI.

---

**Prochaine étape recommandée :** lot borné **câblage marche** (D-031) : extra `[rl]`, `.onnx` sur le Pi, USB exclusif (D-028) à l’activation, action UI dédiée. **Pas** le lot 2. **Pas** D-025 / D-026 / reste D-024. Ne pas démarrer ce lot tant que le PO ne l’ouvre pas.
