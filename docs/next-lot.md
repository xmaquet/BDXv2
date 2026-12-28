# Prochain travail

Roadmap révisée (2026-08-24, PO). Point 2026-12-28 (rampe pose marche validée PO).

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

**Statut :** **tenu** : 3a, Tests, halt, hello, accueil STS, Monitoring, Wi‑Fi banc (D-023), **Mode démo (D-027)**, bouton marche Piloter (D-031). APK **1.3.39**. Cou 30 au repos gravité (2026-09-05). Prompt démo : `docs/hardware/PROMPT-agent-demo-mode.md`.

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

**Statut :** **câblage écrit** (2026-12-23). **D-031 :** bouton **Marche / Arrêter** dans Piloter ; `{ "type": "walk" }` ; un process GATT ; **verrou 2 pieds ON** au start (2026-12-24). **Pas** de manette Xbox (D-018).

**Sur le Pi (2026-12-26) :** extra `[rl]` (`onnxruntime` **1.32.0**). Politique **active** `BEST_WALK_ONNX_2.onnx`. Calib NDOF **faite**. Pad tablette (pont) : slider = **latéral** ±0,12 m/s ; stick haut/bas = avant ±0,10 ; stick G/D = lacet ±0,2 (un axe à la fois) ; rampe 0,25 s. Max entraîné 0,15 / 0,20 / 0,3 trop brutal au pouce. **PO :** robot identique au projet → la politique **doit** marcher ; ne pas changer d’ONNX tant que la chaîne GATT n’est pas close.

**Fait (2026-12-27) :** GATT **sans** `cutoff_frequency` ; rampe 0,6 s **retirée**. À valider au sol.

**Essai immédiat :** C sol **suivi OK**. Premier coup de hanche déjà dans l’inférence (IMU calme). **Pas** un nouvel ONNX (D-031).

**Discord (`docs/knowledge/discord-bdx.md`, notes communautaires, 2026-12-28) :** ne pas coller une PISTE Discord sans mesure. Grille §11 vs notre banc : pieds L/R, signes, IMU brute / `upside_down`, mapping pad — **déjà clos**. Tension sous petit effort : jambes ~8,0 V, **pas** de sag 5,6 V — ne pas recâbler. Reste ouvert avant un autre 2 s politique : variante STS (C001/C044 inconnue), masse (projecteur, HP), offsets yaw 10/20, pieds frame par frame. Cadence `phase_frequency_factor_offset` **en dernier**.

**Bench pad vs Xbox (2026-12-27) :** essai `pad_xbox` dans Tests — **fait**, pas le produit (D-018). N’a pas débloqué la marche.

**IMU (D-030) :** **sens validé** (2026-12-23). Canon `raw_imu.py` ; flag Pi `imu_upside_down: true` ; I2C ARM on. **Calib NDOF :** **faite** (2026-12-26), `~/imu_calib_data.pkl`. `imu_server` / `imu.py` = autre API, pas la marche.

**USB Waveshare (D-028) :** pendant une session marche, USB **exclusif** locomotion. Hors marche : poll STS, démo, Tests `rest_pose` / `walk_pose`. Pas de deux clients en parallèle sur `/dev/ttyACM0`.

**Hors périmètre immédiat de ce lot :** coder avant que le PO ait compris le processus et adapté l’UI.

---

**Prochaine étape :** diagnostic marche (premier coup de hanche / pieds frame par frame). Redéploiement : [`docs/deploy.md`](deploy.md). **Pas** le lot 2 sur le banc actuel. **Pas** D-025 / D-026 / reste D-024. Pas de nouvel ONNX. **Pas** recâbler l’alim.
