# État actuel — BDXv2

Dernière mise à jour : 2026-12-28 (rampe pose validée ; GATT relancé ; `docs/deploy.md`).

## Situation du projet

**Brownfield cadrée.** Dépôt : [https://github.com/xmaquet/BDXv2](https://github.com/xmaquet/BDXv2) — branche `main`.

Le Pi Zero 2W a un **OS Lite 64-bit**. SSH : user / hostname `bdxv2`. IP **DHCP** : constatée **2026-12-23 : `192.168.1.111`** (auparavant `10.160.173.117`, `192.168.10.132`, `192.168.10.131`). Clone `~/BDXv2` : mise à jour = `scripts/apply_runtime_update.sh` (voir [`docs/deploy.md`](deploy.md)). Venv banc conservé.

Le robot sert de **banc de dev** (D-020). L’install complète `pi-setup/install.sh` est **écrite, pas exécutée** sur **ce** banc. Un **robot neuf** suit `docs/deploy.md` §B (install.sh + scripts `enable_*` + `[rl]` + ONNX).

## Ce qui est tenu

| Lot / volet | État |
|-------------|------|
| Lot 0 monorepo | Fait |
| Lot 1 OS + SSH | Fait |
| Lot 2 `pi-setup` | Script écrit ; **pas** lancé sur ce banc (D-020). Robot neuf : `docs/deploy.md` |
| Banc SSH accessoires (D-016) | **Clos** — yeux, projecteur, HP, antennes validés (polarité **active-high**) |
| IDs STS3215 (D-014) | 14 IDs **déclarés programmés** |
| Lecture bus STS | **Validée PO** (2026-08-28) : accueil **STS OK · 7,7 V** (14/14, pyserial `/dev/ttyACM0`) |
| Lot 3 app BLE native (D-022) | APK **1.3.39** (code 55) : accueil, Piloter (3 tiers cam / pad / journal CRT), Tests (**repos** / **pose marche** / **mapping Xbox essai**), **Mode démo**, halt, Monitoring |
| Halt UI (D-021) | Contrat + envoi OK ; sudoers `bdx-poweroff` + wrapper **LF** (2026-09-04). `/sbin/poweroff` = lien `systemctl` |
| Hello boot (D-008) | In-process : yeux / antennes / `happy1` ; `BLE_OKAY` ; puis **Wi‑Fi init** `WIFI_OKAY` / `WIFI_PROBLEM` |
| Autostart GATT | `enable_ble_robot_boot.sh` (une fois). SIGTERM souvent ignoré → SIGKILL pour relancer. **Après SIGKILL :** la tablette peut rester « BLE CONNECTÉ » sur un ATT mort — Couper puis Connecter (sinon commandes muettes) |
| Wi‑Fi BLE (D-023) | **Déployé** sur le banc (scan / join / défaut). WAV init **sur le Pi** |

## App tablette (D-015, D-018, D-022)

Surface produit = **UI Android native** (accueil à cartes). WebView / proto Figma **abandonnés**. `android_ui/` gelé.

Accueil : Piloter · Tests · **Mode démo** · Vidéo (placeholder) · Monitoring · Éteindre. Boutons d’accueil : `StarcomButton` (cadre graphite chanfreiné, liseré cyan segmenté, inserts orange, icône contour + libellé Rajdhani en capitales ; Éteindre en orange-rouge).

**FAIT banc / robot :** scan/connexion GATT ; TX `ControllerFrame` ; RX notify ; Tests accessoires + **Position de repos** / **Position de marche** (`rest_pose` / `walk_pose`, couple ON / 2e tap OFF) ; halt ; badges STS + tension ; hello boot + sons BLE/Wi‑Fi d’init **dans le dépôt et sur le clone Pi**. Tirage aléatoire (pad Son) **sans** WAV système (`BLE_OKAY`, `WIFI_*`, `ENERGY_PROBLEM`).

**Mode démo (D-027) :** presets `nod` / `look_around` / `curious` / **`idle` (Attente, mix d’effets)** / **`idle_mix` (les 3 presets en ordre aléatoire)**. **Cou (ID 30) fixé au repos gravité** dans toutes les salves (plus d’inclinaison arrière « Curieux » : le look-up passe par `head_pitch` seulement). Après salve / Stop : repos **réécrit ~0,7 s** avant couple OFF ; pendant la pause Attente, repos réécrit ~0,4 s. Pause **entre** salves : `period_s` réglable dans **Monitoring** (5–300 s, défaut 30). **Attente / Attente mix : antennes à chaque salve.** Accueil : bandeau jaune **MODE DÉMO EN COURS** tant qu’une séquence tourne. Tête 30–33. Robot **sur support**. `{ "type": "demo" }`. APK **1.3.39**.

**Piloter (APK 1.3.39) :** écran en **trois tiers** (caméra / pad / journal CRT **COMPUTER LOGS**, bouton Clean). Contrat `ControllerFrame` v1 (héritage Xbox, D-018). En-tête : bouton **Marche / Arrêter** (D-031, `{ "type": "walk" }`). **Start refusé** si un switch pied est OFF (G/D, D-029) — autorité Pi. Rangée haute : **Ant. G** · Tempo +/− · **Ant. D**. Stick **Marche** (haut = avant, G/D du stick = lacet **±0,2 rad/s**, un axe à la fois) et **slider Latéral G/D** (relâche = 0, **±0,12 m/s**). Avant/arrière tablette = **±0,10 m/s** (fond de stick ; 0,15 / 0,20 / 0,3 = max entraîné, trop brutaux au pad). Pont tablette : rampe **0,25 s** (`xbox_bridge`, pas RLWalk). **RLWalk :** plus de rampe consignes 0,6 s (2026-12-27). Boutons pad : style `StarcomButton` compact (même langage que l’accueil) ; **maintenus** visuellement tant que le doigt est posé (liseré plus lumineux + enfoncé), relâchés au lever. Pause=A, Son=B, Proj.=X, Tête=Y (**ignoré pendant une session marche**) = tap suffisant côté robot ; Rythme=LB, Ant. G=`rt`, Ant. D=`lt`, Stop=`estop` = **tenir**. Tempo=croix. RB non utilisé. Mapping : `protocol.md`. Journal bas : TX walk, pad ON/OFF, CMD stick, ACK / STATE walk (pas les trames 20 Hz). Stick Marche : deadzone 0,12 ; lacet en courbe carrée ; avant/slider linéaires. Pendant une démo, les trames Piloter sont **ignorées**. Pendant une session marche, elles alimentent `RLWalk`. Pause (A) ≠ lancer la session.

**Monitoring — santé Pi :** CPU %, charge 1 min, RAM, température SoC, disque `/`, uptime. Poll `{ "type": "sys" }` ~8 s si l’écran est ouvert.

**Wi‑Fi robot (D-023) :** scan / join / défaut **sur le banc**. Hello init : après `BLE_OKAY`, attente ~20 s NM → `WIFI_OKAY` ou `WIFI_PROBLEM` (alors Monitoring). **Pour entendre le nouveau hello :** relancer `bdx-ble-robot` (SIGKILL) — le `git pull` ne recharge pas le process. **Join :** un SSID visible au scan pouvait échouer (`No network with SSID found`) — le wrapper rescane, desserre BSSID/bande, puis retente le BSS 2,4 GHz.

**Pi `duck_config.json` (2026-12-26) :** `projector` / `antennas` / `speaker` = **true** (yeux / micro / caméra restent false). Pendant Marche : **Ant. G/D** = oscillation 1 Hz de l’oreille correspondante (tenir) ; relâché = PWM off. HAT : gauche BCM **12**, droite BCM **13** (inversé vs amont, comme les pieds D-029).

**Pas encore :** marche **fluide** type vidéos Open Duck. PO : robot **identique** → `_2` **doit** marcher ; écart = **notre** chaîne. **2026-12-27 :** filtre 40 Hz et rampe 0,6 s **retirés** (aligné CLI amont). Bench pad vs Xbox (essai `pad_xbox`, APK 1.3.39) : consignes obs **différentes** ; n’a pas débloqué la marche. Vidéo (D-022, hors BLE) ; **choix de robot** (D-025 — **ne pas coder** maintenant). Scan actuel = premier appareil au service UUID ; nom annoncé = `Open Duck Mini`.

**Pi (2026-12-26) :** extra `[rl]` = `onnxruntime` **1.32.0** (venv ; **1.25.1 abort** à l’import, cpuinfo vendor 0) ; politique active `BEST_WALK_ONNX_2.onnx`. Essai `BEST_WALK_ONNX.onnx` : **pas mieux, voire pire** (PO). Import ONNX uniquement au `start` marche.

## STS3215 (D-014)

IDs 10–14, 20–24, 30–33 programmés (FT SCServo Debug). Bus lu depuis le GATT (pyserial, pas rustypot pour la télémétrie accueil).

**Waveshare USB (D-028) :** hors marche, le port sert à (1) la télémétrie accueil (poll 30 s), (2) la démo tête, (3) Tests `rest_pose` / `walk_pose`. Dès qu’une session marche est active : USB **100 %** locomotion ; poll, démo et poses Tests libèrent `/dev/ttyACM0`.

**Tension STS (2026-12-28, `voltage_sag_test.py`) :** repos **8,0–8,1 V** partout (tête pitch 7,9). Genoux ±0,12 rad / 4 s / P=8 : jambes **restent ~8,0** (genou D min 7,9). Tête : cou 7,6, pitch 7,4, **roll 6,8**. Pas le sag Discord 5,6 V vs 6,6 V sur une jambe. **Ne pas recâbler** sur cet essai. Charge faible vs marche saturée.

**Offsets logiciels :** `~/duck_config.json` **sur le Pi** (pas le `example_config.json` Git). Recalage **2026-12-23** : tête 30–33 + jambes. Yaw 10/20 : horns peu accessibles ce jour-là ; le fichier banc **contient** quand même des offsets yaw (ne pas les copier sur un robot neuf). `find_soft_offsets` à la pose zéro **visuelle de cette machine** ; `init_pos` = accroupie marche (commandée, pas un second calage). **2026-12-27 :** essai `head_pitch` +0,30 rad (regard horizon) → **bascule arrière** ; **restauré** (`head_pitch` −0,060). Ne pas relancer cet offset. Ne **jamais** recopier les offsets d’un robot vers un autre.

**Mise en pose marche (2026-12-28, validé PO) :** consigne = pose actuelle **avant** le couple ; rampe cosine **3 s** à P=8 ; P 8→30 en 1 s. Tests `walk_pose` / `rest_pose` et `turn_on`. GATT relancé **11:45** (PID 1631) — tablette en hérite après Couper/Connecter. Pas la rampe consignes 0,6 s (retirée).

**Sens servos (2026-12-28, socle, PO) :** A = présent collé à `init_pos` (≤ 0,7° jambes). B = petits plus logiciels, visuel PO. Genoux 23/13 **même geste** ; chevilles 24/14 **même sens** ; pitch 22/12, roll 21/11, yaw 20/10 **OK (miroirs attendus)** ; cou 30 OK ; **31 + = tête en haut** ; **32 + = tourne à gauche**. Roll tête 33 non testé (horn). `joints_sign` −1 genou/cheville droits **cohérent**.

**Suivi politique C (2026-12-28) :** `_2`, 100 frames. Servos suivent à cmd=0. **Sol IMU live :** act0 déjà violent (cou ~0,67, pitch hanche ±0,5) ; |act|max saturé à **1**. **IMU gelée :** act0 pareil ; saturation moindre. **Phase [1,0] :** act0 hanche inchangé (~−0,50) ; pas le levier. **vx=0,15 (Xbox lente) + phase [1,0] :** pire, pas un cycle — hanche G act0 **−0,63** ; saturation 1 ; imuN acc X **+2,6** ; écarts servo jusqu’à 0,34 rad. **Même vx, IMU gelée :** act0 **identique** (−0,63) ; saturation un peu moindre (hanche 0,86 / 0,96) ; IMU réelle finale encore en mouvement (yaw 1,4) ; genou D décroche encore (dernier écart 0,20). Geler l’IMU n’invente pas un cycle ; ça atténue seulement le relance.

**Switchs pieds (D-029) :** validés. Gauche = BCM **27**, droit = BCM **22** (inversé vs Open Duck Mini upstream). Pull-up, appui = bas. **2026-12-28, PO :** appui G → `[True, False]` ; appui D → `[False, True]`. L/R dans l’obs **pas inversé**.

**IMU (D-030) :** BNO055 sous le corps, montage à l’envers. `~/duck_config.json` Pi : `imu_upside_down` = **`true`**. I2C ARM on (`/dev/i2c-1`). Lecture `raw_imu.py` validée (repos Z ≈ +9,6 ; inclinaison avant → X monte). **Calib NDOF faite** (2026-12-26) : `~/imu_calib_data.pkl` (acc 210/−18/3, gyro 3/2/0, mag 224/−75/−188). Chargé au start marche. `calibrate_imu.py` lit le flag Pi. GATT n’utilise pas l’IMU **hors session marche**. Un échantillon `(None, None, None)` tuait le thread IMU (`TypeError` sur `accelero[0] -= offset`) : `finite_vec3` ignore l’échantillon et le worker continue.

**Vitesses STS (rustypot) :** `Sts3215PyController` expose `sync_read_present_speed` (rad/s), pas `sync_read_present_velocity`. L’adaptateur `feetech_io` retombe sur `speed`. Les signes logiciels (`joints_sign` : genou/cheville droits = −1) s’appliquent aussi aux vitesses, comme aux positions — sinon la jambe droite voit vitesse et position opposées et titube.

Ce n’est pas encore la locomotion.

## Audio

**Suivis Git (racine `assets/`) :** `happy1–3`, `beep1–2`, `lamp` / `lamp2` / `lamp3`, `motor`, `BLE_OKAY`, `WIFI_OKAY`, `WIFI_PROBLEM`, `ENERGY_PROBLEM`. Plus `random_sounds/` (3 WAV). **Présents sur le Pi** après `git pull` du 2026-08-30.

`sounds.py` charge **uniquement** les `.wav` à la racine (pas `random_sounds/`).

| Fichier | État |
|---------|------|
| `BLE_OKAY_mini_BDX.wav` | **Fait** — pub BLE |
| `WIFI_OKAY` / `WIFI_PROBLEM` | **Fait à l’init** (D-008 / D-024). Rejouer en session = plus tard |
| `ENERGY_PROBLEM_mini_BDX.wav` | **Todo** — événement tension |
| `random_sounds/*.wav` | **Todo** — hello aléatoire + mimiques + yeux, inactivité durable |

Captures locales non suivies : `bdxv2-tablet.png`, `Open_Duck_Mini_Runtime/bdxv2-now.png` (hors canon).

## Contenu du workspace

| Chemin | Rôle |
|--------|------|
| `AGENTS.md` | Règles permanentes des agents |
| `docs/` | Canon + prompts agents |
| `docs/deploy.md` | Redéploiement banc / robot neuf |
| `docs/knowledge/` | Notes Discord (pas un contrat) |
| `Open_Duck_Mini/` | Mécanique / sim |
| `Open_Duck_Mini_Runtime/` | Runtime Pi + app tablette BLE |
| `pi-setup/` | Orchestration install post-OS (D-019). **Cible D-026 :** y loger le runtime BDXv2 — **ne pas migrer maintenant** |

## Cible (roadmap)

1. OS neuf + SSH — **fait**.
2. Script d’install (`pi-setup/`) — **écrit** ; **pas** lancé sur ce banc (D-020). Robot neuf : `docs/deploy.md`.
3. App BLE native — **tenue** (Tests, halt, accueil STS, Monitoring, Wi‑Fi banc). Hello Wi‑Fi **codé et tiré** ; valider à l’oreille après restart GATT. Vidéo plus tard.
4. Commandes hors Tests / marche — **D-031 câblé**. `[rl]` + `_2.onnx` **sur le Pi**. GATT aligné CLI amont (2026-12-27). Reste : essai **au sol**.

## Classification

### CONSERVER

- GPIO / polarité HAT vérifiée ; banc SSH.
- Chaîne BLE native (accueil, Piloter, Tests, halt, Monitoring, status).
- `v2_rl_walk_mujoco.py` comme référence d’effets du mode normal.
- `pi-setup/install.sh` ; wrappers héritage.

### ADAPTER

- `pi-setup` plus tard : absorber `enable_halt_sudo.sh`, `enable_wifi_sudo.sh`, `enable_ble_robot_boot.sh`.
- D-026 à terme : runtime BDXv2 **sous** `pi-setup/` ; `Open_Duck_Mini_Runtime/` reste en référence. **Ne pas migrer maintenant.**
- D-024 reste : `ENERGY_PROBLEM`, hello idle `random_sounds/`, sons Wi‑Fi **en session**.
- D-025 plus tard : liste + choix de robot + mémoire d’adresse (noms `--name` distincts).
- D-028 : USB exclusif locomotion pendant une session marche ; poll STS, démo et Tests `rest_pose` / `walk_pose` cèdent le port.
- Offsets STS : source = `~/duck_config.json` sur le Pi (recalage 2026-12-23).
- D-029 : pieds G=BCM27 D=BCM22 (`feet_contacts.py`).
- D-030 : `imu_upside_down` = **true** sur le Pi (`raw_imu.py`).
- D-031 : bouton **Marche / Arrêter** dans Piloter ; `{type:walk}` ; un process GATT ; USB cédé à l’activation ; **start** seulement si les deux pieds ON.

### REMPLACER

- Manette Xbox produit (D-018) — fichier héritage conservé.
- WebView / proto Figma (D-022) — `android_ui/` gelé.
- Réingénierie large (D-C) — reportée.

### À INVESTIGUER

- Licence runtime amont.
- Restart systemd `bdx-ble-robot` : le process ignore SIGTERM (peut rester coincé jusqu’au SIGKILL). Après SIGKILL, **reconnecter** la tablette (GAP peut survivre, ATT mort).
- Calibration offsets logiciels : zéro Feetech EEPROM = 0 ; offsets **logiciels** recalé 2026-12-23 (sauf yaw 10/20). Discord : offsets = levier fort — à ne retoucher que si la pose visuelle `init_pos` penche encore.
- Marche au sol (2026-12-28) : premier coup ≠ pad / signes / pieds / unités IMU / phase. Notes Discord (`docs/knowledge/discord-bdx.md`) : **mesurer** sag tension avant recâblage ; fusion BNO055 **hors sujet** (on envoie gyro+acc bruts) ; clock stretching = ampli possible, pas le `act0` ; C001 vs C044 **inconnu** ; `phase_frequency_factor_offset` en dernier. Pas un contrat.
