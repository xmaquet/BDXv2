# Décisions

Les identifiants `D-xxx` sont stables. Ne pas les réécrire ailleurs sous une autre formulation.

Statuts : **adoptée** | **proposée** | **reportée**.

---

## D-001 — Nature de BDXv2

**Statut :** adoptée (2026-08-24, PO)

BDXv2 est **à la fois** :

- la continuation / fiabilisation du fork Open Duck Mini **de l’opérateur** (lecture A) ;
- un **produit logiciel** autour de ce robot pour un usage de démonstration (lecture B).

Une **réingénierie large** de la stack (lecture C) n’est **pas** un objectif de la phase actuelle. Elle reste possible plus tard, sans engager l’architecture actuelle.

**Conséquence :** on s’appuie sur l’existant ; on ne réécrit pas pour élégance technique.

---

## D-002 — Utilisateur et contexte de la v1

**Statut :** adoptée (2026-08-24, PO)

L’utilisateur de la première version est **le Product Owner lui-même**.

Contexte : **démonstrations en salon** et **réunions de bot-makers**.

Il n’y a pas, pour la v1, d’autre rôle (public, enfant, technicien distinct) à satisfaire comme utilisateur primaire.

---

## D-003 — Premier critère de succès

**Statut :** adoptée (2026-08-24, PO)

La première version réussit si l’opérateur peut **animer les accessoires autres que la marche** (lumières, sons, et assimilés) sur le robot réel.

La **marche RL n’est pas** le critère de succès du **mode test**.

Amendée par **D-010** : le **mode normal** réintroduit la marche, avec les accessoires en parallèle (comportement des scripts initiaux).

Précisé par **D-007**, **D-008** et **D-010**.

---

## D-004 — Banc de validation v1

**Statut :** adoptée (2026-08-24, PO)

La validation se fait sur **robot physique** et **tablette Android**.

Une preuve uniquement simulée ne suffit pas pour déclarer la v1 réussie.

---

## D-005 — Dépôt canonique

**Statut :** adoptée (2026-08-24, PO)

Le projet se pose sur un **nouveau dépôt** qui rassemble les forks et le développement BDXv2 :

[https://github.com/xmaquet/BDXv2](https://github.com/xmaquet/BDXv2)

Mode d’inclusion : **D-009** (copie dans le monorepo, Git imbriqués abandonnés).

---

## D-006 — Marche hors périmètre immédiat

**Statut :** amendée (2026-08-24, PO — D-010)

La locomotion n’est **pas** le livrable du mode test.

Le **mode normal** doit faire les actions d’expression **en parallèle de la marche**, conformément aux scripts initiaux. Le code de marche est conservé et sera branché dans ce mode.

---

## D-007 — Accessoires de la v1

**Statut :** adoptée (2026-08-24, PO)

La tablette doit pouvoir **actionner** :

- les yeux ;
- le projecteur ;
- le haut-parleur (sons) ;
- les antennes.

Tout le reste (caméra, micro, tête, etc.) **vient après**. Ce n’est pas un oubli : c’est hors périmètre v1.

---

## D-008 — Mode d’animation

**Statut :** adoptée (2026-08-24, PO)

Les deux modes existent :

1. **Live** — l’opérateur déclenche depuis l’UI tablette ;
2. **Séquences** — petite chorégraphie start/stop.

Le **live tablette d’abord**. Les séquences suivent, dans la même phase produit, sans précéder le pupitre.

**Précision D-010 :** le live se matérialise d’abord par le **mode test** (fonctions une à une). Les « séquences » ne sont pas le mode normal : le mode normal = expressions **pendant** la marche, comme les scripts d’origine.

**Avancement (2026-08-30) :** hello au démarrage de `bdx-ble-robot` (3 clignements, 4 oscillations d’antennes, `happy1.wav`), **in-process** GATT. Contournement : `--no-hello`. Dès que la pub BLE est active : `BLE_OKAY_mini_BDX.wav`, puis attente Wi‑Fi défaut (NM, ~20 s) : `WIFI_OKAY` si associé, sinon `WIFI_PROBLEM` (connexion via l’UI). Autostart : `scripts/enable_ble_robot_boot.sh`.

---

## D-009 — Monorepo : copie, un seul Git

**Statut :** adoptée (2026-08-24, PO)

Les dépôts initiaux ne sont plus la source de vérité. Leurs sources sont **copiées** dans `xmaquet/BDXv2`. Les `.git` imbriqués sont **retirés**.

Les dépôts GitHub `xmaquet/Open_Duck_Mini` et `xmaquet/Open_Duck_Mini_Runtime` ne sont **pas** supprimés automatiquement sur GitHub ; ils ne sont plus le lieu du développement BDXv2.

Provenance figée au moment de l’aplatissement :

- Runtime : `518d53bf2257f682be45a017db499fb94326d267` (`feature/bdx_webui`)
- Mini : `5c8e06442e5848239e5b0bc856b1d80e07d4a44c` (`v2`)

---

## D-010 — Deux modes UI tablette : test et normal

**Statut :** adoptée (2026-08-24, PO)

L’application Android expose deux modes :

- **Test** : l’opérateur lance **une fonction à la fois** (yeux, projecteur, HP, antennes).
- **Normal** : le droid exécute ces actions **en parallèle de la marche**, effet réaliste, **conforme aux scripts initiaux**.

Le mode test est le premier objectif logiciel après que le Pi soit installé et joignable. Le mode normal vient ensuite.

**Précision D-018 (2026-08-27) :** le « mode test » est un **sous-menu Tests** de l’app Android, **indépendant de la marche**. La commande opérateur n’est **plus** une manette Xbox (physique ou virtuelle comme produit).

---

## D-011 — HAT opérateur, GPIO d’origine, 2N2222

**Statut :** adoptée (2026-08-24, PO)

L’opérateur a réalisé un **HAT** pour le Pi Zero 2W.

Les lumières (yeux, projecteur) sont commutées via des **2N2222**. Les **broches GPIO restent celles d’origine** du runtime (`eyes.py` : D23 / D24 ; `projector.py` : D25). **Pieds :** mapping **D-029** (pas le câblage upstream Open Duck Mini).

Les **servos d’oreilles** (antennes) sont branchés.

**Hypothèse technique (à vérifier sur le HAT) :** commande GPIO active-high vers la base du NPN, lumière allumée quand le GPIO est à 1 — compatible avec le code actuel. À confirmer au premier test GPIO.

**Vérifié (2026-08-25, PO, banc SSH D-016) :** polarité **active-high** confirmée pour le projecteur **D25** et les yeux **D23 / D24** (fixe ON/OFF et clignotement nominaux).

**Antennes (2026-12-26, PO, pad) :** G/D inversés sur le robot vs le runtime amont. Canon BDXv2 : oreille gauche = BCM **12**, droite = BCM **13**. Pad : tenir = oscillation 1 Hz ; relâché = PWM off.

---

## D-012 — Script d’installation Pi comme livrable

**Statut :** adoptée (2026-08-24, PO)

Après une install OS neuve, l’opérateur doit pouvoir lancer **un script d’install complet** sur le Pi.

Les scripts existants sont un point de départ (**ADAPTER**, pas réécrire sans besoin).

**Avancement (2026-08-27) :** canon = **`pi-setup/install.sh`** (D-019). Les anciens chemins `Open_Duck_Mini_Runtime/install.sh`, `scripts/bdx_full_install.sh` et `scripts/install_bdx_runtime.sh` **délèguent**. **Pas exécuté** sur le Pi : séquence **D-020**.

---

## D-013 — Pilotage SSH par l’agent après l’OS

**Statut :** adoptée (2026-08-24, PO)

Une fois l’OS réinstallé, l’agent se connecte au Pi en **SSH** pour piloter installation, tests et actions.

**Avancement (2026-08-25) :** OS posé ; SSH joignable. IP **DHCP** : **2026-12-23 `192.168.1.111`** (auparavant `10.160.173.117`, `192.168.10.132`, `192.168.10.131`). La clause « pas de SSH avant l’OS » est **satisfaite**.

---

## D-014 — Programmation STS3215 via FT SCServo Debug

**Statut :** adoptée (2026-08-24, PO)

Les servos corps / tête **STS3215** se programment avec le logiciel **FT SCServo Debug v1.9.8.1** (un servo à la fois, IDs du projet).

Ce n’est **pas** le même bus que les servos d’oreilles (PWM GPIO D12/D13 dans `antennas.py`).

**Avancement (2026-08-30) :** les 14 IDs sont **déclarés programmés** (offset EEPROM 0, D=0, Lock=1). Bus **lu sur robot** (2026-08-28, PO) : 14/14, ~7,7 V (pyserial, accueil BLE). **Zéro mécanique posé dans FT SCServo Debug** : `~/duck_config.json` / `example_config.json` gardent `joints_offsets` **tous à 0**. Ce n’est pas un oubli. Script `find_soft_offsets_interactive.py` reste disponible si un axe dérive plus tard. Pas de marche.

---

## D-015 — Tablette APK + BLE bidirectionnel ; vidéo plus tard

**Statut :** adoptée (2026-08-25, PO)

Le volet tablette est une **application Android (APK)** plus un **module sur le BDX** (Pi).

Les **commandes** circulent en **Bluetooth Low Energy dans les deux sens** (tablette ↔ robot).

La **vidéo** (Picam déjà en place) est un objectif **ultérieur**, pas le critère du premier livrable BLE.

**Avancement (2026-08-30) :** APK **native 1.3.23** (D-022). BLE TX/RX, Tests, halt, statut STS, Monitoring, Wi‑Fi banc **sur robot**. Hello init : `BLE_OKAY` puis `WIFI_OKAY` / `WIFI_PROBLEM` (`124aeb1`, pull Pi). Vidéo toujours plus tard, hors GATT.

---

## D-016 — Banc de test SSH (fonctions virtuelles, hors UI)

**Statut :** adoptée (2026-08-25, PO)

Pour tester les accessoires **sans** l’UI tablette : menu texte en SSH qui lance de **mini-scripts**.

Menu figé (2026-08-25) : `1` yeux fixe, `2` yeux clignotement, `3` projecteur, `4` HP, `5` antennes, `0`/`q` quitter.

**Inclus :** fonctions d’expression hors locomotion (yeux, projecteur, HP, antennes / oreilles PWM).

**Exclus :** marche RL, bus **STS3215**.

**Avancement :** banc SSH **clos** (2026-08-25, PO) — projecteur `3`, yeux `1`/`2`, HP `4`, antennes `5`/`6`. Pi : clone Git `~/BDXv2` (venv conservé).

---

## D-017 — Mini-outils SSH + pas de docs sur le robot

**Statut :** adoptée (2026-08-25, PO)

Les tests / réglages passent par un **menu principal** (`run_bdx_lab.sh`) qui lance des mini-scripts **choisis un par un**. Aucune entrée n’est ajoutée par scan du dépôt : seulement sur demande explicite du PO. Premier outil : banc d’expression (D-016).

Le checkout Git **sur le Pi** n’inclut pas `docs/` (inutile à l’exécution). Les docs restent dans le dépôt GitHub / le workspace PC.

---

## D-018 — Commande = app Android BLE ; Xbox hors produit ; Tests dans l’app

**Statut :** adoptée (2026-08-27, PO)

Dans **cette** version BDXv2 :

- la **commande opérateur** passe par l’**application Android** connectée en **BT BLE** au BDX ;
- le chemin **manette Xbox** (Bluetooth HID / pygame joystick) est **abandonné** comme surface produit ;
- l’app comporte un **sous-menu Tests** : fonctions d’accessoires **indépendantes de la marche** (yeux, projecteur, HP, antennes), complémentaires du banc SSH (D-016).

Le code héritage `xbox_controller.py` **n’est pas à supprimer** (référence / marche amont). Il n’est **pas** un prérequis d’install ni d’UI.

Le protocole JSON interne reste aligné sur `ControllerFrame` v1 ; l’UI **Piloter** n’est **pas** une manette Xbox. Mapping libellés → champs : `Open_Duck_Mini_Runtime/docs/protocol.md`. **2026-12-26, PO :** slider = **latéral** (pas le lacet Xbox) ; lacet = stick Marche G/D.

**Conséquence install :** extra pip **`[ble]`** et **`[hardware]`** ; **pas** `[control]` / appairage Xbox. pygame via **apt** (`python3-pygame`) pour **l’audio** (`sounds.py`), pas pour une manette.

---

## D-019 — Orchestration Pi dans `pi-setup/`

**Statut :** adoptée (2026-08-27, PO)

L’installation post-OS vit dans **`pi-setup/`** à la racine du monorepo. Ce n’est **pas** un deuxième runtime Python : le paquet reste `Open_Duck_Mini_Runtime/` (`pip install -e .`).

**Clone neuf sur le Pi :** sparse checkout `Open_Duck_Mini_Runtime` + `pi-setup` (pas de `Open_Duck_Mini/` CAO, pas de `docs/` — D-017). Un clone **déjà complet** n’est **pas** réduit.

**Idempotence :** venv, overlay I2S, `~/duck_config.json`, groupes et clone Git existants sont réutilisés. Pas d’écrasement de config. Pas de reboot automatique (I2S : reboot manuel si overlay nouvellement écrit).

Les scripts héritage sous `Open_Duck_Mini_Runtime/` restent des **wrappers**.

**Cible à terme :** **D-026** (le runtime BDXv2 vivra sous `pi-setup/` ; ceci décrit l’état **actuel**).

---

## D-020 — Le robot sert de banc de dev ; install complète plus tard

**Statut :** adoptée (2026-08-27, PO)

Le BDX est **à la fois** plateforme de développement et de production. L’install post-OS (`pi-setup/install.sh`) **n’est pas** à lancer tant que les développements propres à cette version n’ont **pas commencé** — en particulier l’**app de commande** (lot 3) — afin de les **tester en place** sur le robot.

Une **réinstallation complète** reste possible **en fin de cycle**, pour vérifier que le script d’install (D-012) reconstitue un Pi propre.

Le banc SSH actuel (D-016) et le venv minimum **restent** le socle de travail jusqu’à ce go.

---

## D-021 — Arrêt système depuis l’UI tablette

**Statut :** adoptée (2026-08-27, PO)

L’app de commande doit permettre d’**éteindre le Raspberry Pi proprement**, pour éviter les coupures d’alimentation sauvages (carte SD).

**Ce n’est pas un accessoire** (hors D-007). Ce n’est **pas** une entrée du sous-menu Tests. Ce n’est **pas** `safety.estop` (estop = commande neutre, pas halt Linux).

**UI :** action à part, libellé du type « Éteindre le robot », **confirmation obligatoire** avant envoi.

**Protocole :** message **dédié**, écrit dans `protocol.md` avant implémentation. **Interdit** de le camoufler en bouton Xbox / champ `ControllerFrame`.

**Comportement :** `poweroff` / halt (rangement). **Pas** un reboot comme action par défaut. Un reboot banc pourra venir plus tard.

**Limite physique :** l’arrêt OS **ne coupe pas** la batterie. GPIO / servos peuvent rester dans leur dernier état jusqu’au débranchement. Rituel opérateur : éteindre → attendre que le Pi soit mort → couper l’alim. Couper le couple STS avant halt = raffinement ultérieur.

**Après halt :** le BLE tombe. L’UI affiche un état « robot éteint », pas une pluie d’erreurs de connexion.

**Filet :** SSH `sudo poweroff` reste valable tant que l’app ne le fait pas, et ensuite comme secours.

**Contrat (2026-08-27) :** figé dans `Open_Duck_Mini_Runtime/docs/protocol.md` — `{ "type": "halt", "v": 1, "confirm": true }`. Réponse `{ "type": "halt_ack", ... }`. Droit sudo Pi : `scripts/enable_halt_sudo.sh` (hors `pi-setup/install.sh`, à intégrer plus tard D-012).

**Séquence de lot :** ne pas en faire le premier dump TX/RX ; **réserver le contrat** dès qu’on touche au protocole.

---

## D-022 — UI produit native ; WebView / proto Figma abandonnés comme surface

**Statut :** adoptée (2026-08-27, PO)

L’application tablette est une **UI Android native**. La WebView Capacitor (proto Figma / `android_ui` React) **n’est plus** la surface produit. Cause : la WebView ne peignait pas sur le banc ; le lien BLE natif, lui, tient.

**Accueil :** menus **distincts**, pas une manette unique :
- **Piloter BDXv2** — commande / lien BLE (pas d’UI Xbox, D-018)
- **Tests** — accessoires D-007, hors marche (D-018)
- **Mode démo** — tête + expressions, robot sur support (D-027)
- **Vidéo** — plus tard, **hors BLE**
- **Monitoring** — santé Pi + Wi‑Fi robot (D-023 ; anciennement « Paramètres »)
- **Éteindre le robot** — D-021, hors Tests, confirmation obligatoire

**Vidéo (deux temps, pas maintenant) :**
1. **Basique** : afficher ce que voit le robot (caméra → tablette).
2. **Avancé** : interpréter l’image **sur la tablette** (pseudo-mode IA) pour lancer des actions et donner du naturel au bot. Ce n’est **pas** un flux collé sur RX GATT.

**`android_ui/` :** gelé (héritage proto). Ne pas y recoller Tests / halt / vidéo.

**Capacitor :** hôte du plugin BLE uniquement, jusqu’à un éventuel retrait technique. Pas un chantier prioritaire.

**Halt / Tests actionnables :** l’écran d’accueil peut exister **avant** le contrat. Aucun halt ni action Tests n’est envoyé tant que `protocol.md` n’a pas le schéma correspondant (D-021).

---

## D-023 — Paramètres app ; Wi‑Fi robot via BLE

**Statut :** adoptée (2026-08-29, PO)

L’accueil comporte une zone **Monitoring** (carte, avant Éteindre ; anciennement « Paramètres ») pour regrouper des fonctions pratiques. Première fonction : **Wi‑Fi du robot** via le lien BLE déjà établi (D-015), afin de voir le réseau configuré, l’état, les SSID visibles, et de **changer de réseau** sans câble ni Wi‑Fi « maison ».

**Hors Tests, hors halt.** La **vidéo reste hors BLE** (D-022).

**Comportement :** plusieurs profils Wi‑Fi mémorisés (on n’écrase pas l’ancien) ; réseau ouvert autorisé avec confirmation ; échec d’association affiché. Un SSID peut être marqué **par défaut** : s’il est visible au scan, le robot s’y associe en priorité (profil NetworkManager déjà connu, sans redemander le mot de passe). Pi Zero 2W = **2,4 GHz seulement**.

**Protocole :** message dédié `{ "type": "wifi", ... }` dans `Open_Duck_Mini_Runtime/docs/protocol.md`. Mot de passe en TX uniquement, jamais en RX / logs.

**Pi :** wrapper `bdx-wifi` + `scripts/enable_wifi_sudo.sh` (une fois, hors `pi-setup/install.sh`, D-020).

**Avancement (2026-08-30) :** déployé sur le banc ; clone Pi @ `124aeb1`.

**Avancement (2026-09-05) :** `join` rafraîchit le cache `nmcli` ; si le profil NM est figé (BSSID / 5 GHz), le wrapper desserre puis retente le BSS 2,4 GHz.

L’écran Monitoring affiche aussi la **santé Pi** (CPU, RAM, température, disque, uptime) via `{ "type": "sys" }`, poll ~8 s seulement tant que l’écran est ouvert. Pas de charge extra ailleurs.

---

## D-024 — Sons événementiels ; hello aléatoire d’inactivité

**Statut :** adoptée (2026-08-29, PO) — **partielle**.

- **Init (fait, 2026-08-30)** — après `BLE_OKAY` : `WIFI_OKAY` si le profil défaut NM est associé (~20 s), sinon `WIFI_PROBLEM` (Monitoring / Wi‑Fi). WAV **suivis Git** et **sur le Pi**.
- **Plus tard (ne pas coder maintenant)** :
  - rejouer `WIFI_*` en **session** (join / perte de lien) ;
  - `ENERGY_PROBLEM_mini_BDX.wav` — événement énergie / tension ;
  - `random_sounds/` — hello **aléatoire** + mimiques + yeux après **inactivité durable** (seuil à définir ; chargeur récursif requis).

Ce n’est **pas** un son Tests à la demande. L’idle `random_sounds/` n’est **pas** le hello de boot (D-008).

---

## D-025 — Choix de robot BLE (liste + mémoire d’adresse)

**Statut :** adoptée (2026-08-30, PO) — **implémentation plus tard, ne pas coder maintenant**.

Quand plusieurs BDX exposent le **même** service GATT, l’app doit afficher une **liste** (noms annoncés) et laisser l’opérateur **choisir**, puis **mémoriser l’adresse Bluetooth** pour s’y reconnecter.

L’UUID reste l’identifiant de **famille** (dialecte BDX), pas d’un robot. Un nom annoncé distinct par machine (`--name`) est requis pour que la liste soit lisible. Aujourd’hui : premier appareil vu ; nom par défaut `Open Duck Mini`.

**Hors ce livrable :** pairing / liaison BLE (PIN, bond) ; UUID différent par robot.

**Ouvert au moment du lot :** reconnecter tout seul au dernier robot, ou toujours montrer la liste (avec « Changer de robot »).

---

## D-026 — Runtime BDXv2 sous `pi-setup/` (cible)

**Statut :** adoptée (2026-08-30, PO) — **à terme, ne pas migrer maintenant**.

Tout le **code utile** qui constitue le **runtime de cette version** (BDXv2) devra vivre sous **`pi-setup/`**. L’install post-OS (D-012) trouvera alors **tout** à cet endroit.

Les **arbres d’origine** (`Open_Duck_Mini_Runtime/`, et le reste amont) **restent** dans le monorepo pour **mémoire ou référence**. On ne les efface pas pour « faire propre ».

**Aujourd’hui (D-019) :** `pi-setup/` n’orchestre que l’install ; le paquet Python est encore `Open_Duck_Mini_Runtime/`.

**Hors ce chantier tant qu’il n’est pas ouvert :** déplacer le code, changer le sparse checkout, réécrire `install.sh` pour un nouveau layout. L’app Android tablette n’est **pas** implicitement déplacée sous `pi-setup/` (ce n’est pas le runtime Pi).

---

## D-027 — Mode démo (tête + expressions, robot sur support)

**Statut :** adoptée (2026-09-04, PO)

Quand le BDX est **sur son support** (pas en marche), l’app lance un **mode démo** : chorégraphies **tête** (IDs 30–33) synchronisées avec **yeux / projecteur / antennes** et **WAV**. Ce n’est **pas** la marche, **pas** Piloter (`ControllerFrame`), **pas** un remplacement de Tests.

**Contrat :** `{ "type": "demo", ... }` dans `Open_Duck_Mini_Runtime/docs/protocol.md`. Presets : `nod`, `look_around`, `curious`, **`idle` (attente, mix d’effets)**, **`idle_mix` (les 3 presets dans un ordre aléatoire)**. Pause entre salves : `period_s` (défaut 30, clamp 5–300), réglée dans Monitoring. **Attente / Attente mix : oscillation d’antennes à chaque salve.** L’app déclenche ; le Pi joue. Pas de stream d’angles.

**Limites banc :** clamp via `DuckConfig` (`joints_gravity_rest`, `joints_limits_viable`). Roll asymétrique tant que les horns ne sont pas recalés. Stop → repos gravité (pitch ≈ +0,05 rad). Uniquement les servos tête sous couple (kp 12–16). **Cou (ID 30) :** jamais commandé hors repos gravité (2026-09-05) — le look-up « Curieux » est `head_pitch` seulement. Après salve / Stop, le repos est réécrit ~0,7 s avant couple OFF.

**Exclusivité :** démo en cours → `ControllerFrame` ignoré ; Tests accessoires refusés. Poll STS en pause (même port série).

**UI :** carte d’accueil **Mode démo**.

**Avancement (2026-09-05) :** correctif cou coincé en arrière (servo 30) dans `ble_demo.py`. Self-test : toutes les keyframes `neck_pitch == rest`.

---

## D-028 — USB Waveshare exclusif dès que la marche existe

**Statut :** adoptée (2026-09-13, PO) — **contrainte d’intégration lot 4, ne pas coder maintenant**.

Lorsque la **marche** sera disponible, le **USB du Pi** doit être **100 % consacré** à l’adaptateur **Waveshare** (bus STS, `/dev/ttyACM0`). Pas d’autre périphérique USB en concurrence. Pas de **deuxième client logiciel** sur ce port en même temps que la locomotion (`RLWalk` / `HWI`).

**Aujourd’hui (hors marche), accès produit justifiés :**

1. **Télémétrie accueil** — `StsBusMonitor` (pyserial, poll **30 s**) : badges 14/14 et tension bus. C’est la seule raison d’ouvrir le Waveshare au boot GATT, sans commander les servos.
2. **Mode démo (D-027)** — `rustypot` / tête 30–33. Le poll STS est **déjà mis en pause** pour libérer le port.
3. **Tests `rest_pose` / `walk_pose` (2026-12-26, PO)** — 14 STS. Repos = `rest_software` ; attente marche = `init_pos`. Couple ON tant que le bouton est actif (un seul à la fois). Poll STS en pause. Marche / démo / halt libèrent le port.

**N’utilisent pas le Waveshare :** hello, yeux, projecteur, antennes (GPIO / PWM), HP (I2S), BLE, Wi‑Fi, `{type:sys}`, halt, Tests **hors** `rest_pose` / `walk_pose`.

**Banc seulement (pas le produit) :** scripts SSH (`scan_sts_servos`, offsets, configure, etc.).

**À l’intégration marche :** télémétrie et démo **cèdent** le port (même schéma que `sts.pause()`). Un seul maître : la marche.

**Avancement (2026-12-23) :** `WalkMode` pause le poll STS à `start`, le reprend à `stop` ; démo refusée pendant la session.

---

## D-029 — Switchs pieds : GPIO BDXv2 (inversé vs upstream)

**Statut :** adoptée (2026-12-23, PO) — vérifié sur le robot.

`feet_contacts.py` (Open Duck Mini upstream) : gauche `board.D22`, droit `board.D27`, pull-up, appui = niveau bas.

**Câblage réel BDXv2** (appui pied **droit** physique → GPIO 22 ; **gauche** → GPIO 27) :

| Pied | BCM | `board` |
|------|-----|---------|
| Gauche | 27 | `D27` |
| Droit | 22 | `D22` |

Ne pas « corriger » le HAT : le logiciel suit le robot. Source : `mini_bdx_runtime/feet_contacts.py`.

---

## D-030 — IMU BNO055 montée à l’envers (`imu_upside_down: true`)

**Statut :** adoptée (2026-12-23, PO) — vérifié sur le robot.

Montage : sous le corps, à l’opposé du Waveshare, connecteurs vers l’avant — comme les photos du guide (`Open_Duck_Mini/docs/assembly_guide.md`, section *Mount the IMU*, montage documenté *upside down*).

**Canon marche :** `mini_bdx_runtime/raw_imu.py` (gyro + accéléro, I2C). Ne pas confondre avec `imu.py` (quaternion, `imu_server`).

**Flag :** `imu_upside_down` = **`true`** dans `~/duck_config.json` **sur le Pi** (pas le `example_config.json` Git, qui reste `false` comme défaut générique).

**Preuves (2026-12-23), script marche, robot sur support :**

| Flag | Accel repos (approx.) |
|------|------------------------|
| `false` | Z ≈ **−9,6** |
| `true` | Z ≈ **+9,6** ; Y change de signe ; X inchangé |

Inclinaison **tout le robot** nez vers le sol (`true`) : X monte (2,2 → 7–9), Z baisse (9,6 → 6–7). X = avant, Z = haut.

**I2C :** `dtparam=i2c_arm=on` dans `/boot/firmware/config.txt` ; `/dev/i2c-1` présent. Extra venv `adafruit-circuitpython-bno055` (et deps typing) requis pour `raw_imu.py`.

**Calib NDOF (2026-12-26) :** `~/imu_calib_data.pkl` écrit (offsets acc / gyro / mag). Chargé au start marche.

---

## D-031 — Marche : activation par action UI (pas au boot GATT)

**Statut :** adoptée (2026-12-23, PO)

La locomotion **ne part pas** avec `bdx-ble-robot` au boot. Le GATT reste : hello, pub BLE, télémétrie STS, Tests, démo, halt.

La marche **démarre uniquement** sur une **action UI explicite** de l’opérateur (tablette).

**Inchangé :**
- Halt = arrêt Linux (D-021), pas le bouton marche.
- Stop Piloter = `safety.estop` = trame **neutre**, pas halt.
- Pause (`buttons.A`) = pause **d’une session marche déjà active** (comportement actuel de `RLWalk`). Ce n’est **pas** le bouton « lancer la marche ».

**UI (2026-12-23, PO) :** bouton dans l’écran **Piloter**, en haut **à côté du titre**. Libellés : **Marche** / **Arrêter**. Confirmation avant couple ON.

**Contrat :** `{ "type": "walk", "v": 1, "action": "start"|"stop"|"status" }` — voir `protocol.md`. Pas un champ `ControllerFrame`. Pause (A) inchangée.

**Implémentation (lot câblage) :** un process — le GATT démarre/arrête `RLWalk` dans le même programme, pad = `AndroidBridgeController`. USB cédé (D-028) à l’activation.

**Verrou pieds (2026-12-24, PO) :** `start` seulement si les **deux** switchs sont ON (D-029 : appui = True, G=BCM27 D=BCM22). Le **Pi** refuse, couple pas allumé. `stop` sans condition. Un pied levé **en cours de marche** ne coupe pas (un pas est normal). Pas de bypass. Ce n’est pas une preuve « au sol dans la pièce » : compresser les deux semelles à la main passe le verrou. GPIO lus puis libérés avant que `RLWalk` ouvre `FeetContacts`.

**Principe (2026-12-26, PO) :** le robot est **construit à l’identique** du projet Open Duck Mini → `BEST_WALK_ONNX_2` **doit** permettre une marche fluide. Tant que ce n’est pas le cas, chercher l’écart dans **notre** chaîne (GATT / obs / consignes / IMU / signes), **pas** un nouvel ONNX.

**Alignement amont (2026-12-27) :** GATT ne passe plus `cutoff_frequency=40` ; rampe consignes 0,6 s **retirée**.

**Rampe pose marche (2026-12-28, PO) :** la mise en `init_pos` (Tests `walk_pose` et `HWI.turn_on` au start marche) ne doit plus être une consigne unique. Consigne = pose actuelle **avant** le couple ; rampe cosine **3 s** à P=8 ; P 8→30 en 1 s. **Ce n’est pas** la rampe consignes vx/yaw retirée le 27. `rest_pose` emprunte la même rampe. **Validé PO** (SSH `walk_pose_ramp.py`). GATT relancé **2026-12-28 11:45**. Redéploiement : `docs/deploy.md`.

**Bench pad vs Xbox (2026-12-27, PO) :** mêmes axes `lx,ly,rx` → `last_commands[:3]` **différents**. Xbox : stick X = latéral, stick D X = lacet **±1**. Tablette : stick X = lacet ±0,2, slider = latéral, un axe, échelles, rampe 0,25 s. Mode essai `{ "type":"test", "action":"pad_xbox" }` (APK 1.3.39) : maths **identiques** à `xbox_controller.py`, y compris lacet ±1. **Pas** le produit (D-018). `pad_tablet` pour revenir. Autorisé pendant la marche (pas d’USB).

---

## Reporté

- **D-C** — Réingénierie large de la stack : phase ultérieure éventuelle, pas engagée.
