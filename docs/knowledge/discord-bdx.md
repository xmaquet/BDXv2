# Base de connaissances Discord OpenDuck (BDX)

Document de travail pour un agent. Source : serveur Discord **OpenDuck** (guild `1322992704208113715`), exploré le **2026-12-28**.

Ce fichier **n’est pas** un contrat du dépôt BDXv2. Les affirmations ci-dessous sont des **notes communautaires** : elles peuvent être incomplètes, contradictoires, ou propres à un robot modifié. En cas de conflit, le dépôt, les tests et `docs/current-state.md` priment.

Aucun nom d’auteur. Les dates servent uniquement de contexte temporel.

---

## 0. Comment s’en servir

1. Identifier le **modèle** : Mini / Mini V2, Full Size (Big Duck), Microduck / Pollen, ou robot modifié.
2. Chercher d’abord dans l’**index symptômes** (§2).
3. Lire la fiche thématique. Distinguer :
   - **CONSTAT** : message lu, souvent une question ou un retour d’expérience ;
   - **PISTE** : correctif ou hypothèse communautaire, non vérifié ici ;
   - **QUESTION OUVERTE** : pas de réponse claire dans l’échantillon lu.
4. Ne pas transférer une info Mini ↔ Full Size ↔ Microduck sans le dire.

Mots-clés utiles : `STS3215`, `C001`, `C044`, `C046`, `Waveshare`, `find_soft_offsets`, `find_all_motor_offsets`, `init_pos`, `BNO055`, `BNO085`, `LSM6DS3`, `imu_upside_down`, `BEST_WALK_ONNX_2`, `18650`, `2S`, `8.4V`, `clock stretching`, `foot contact`, `phase_frequency_factor_offset`, `voltage_sag_test`, `share-your-duck`.

---

## 1. Couverture réelle de l’exploration

| Élément | Couverture |
|---------|------------|
| Serveur | OpenDuck, créé ~2024-12-29 |
| `#public-general` | Début atteint : **2025-03-15**. Lecture chronologique complète **non** faite (volume trop grand). Échantillon récent + recherches. |
| `#mini-build` | Début atteint : **2025-03-15**. Lecture partielle du début. |
| `#resources` | Message d’accueil projet lu. |
| `#announcements` | Parcouru pour la carte des salons. |
| `#share-your-duck` | Début atteint : **2025-04-18**. Canal surtout vitrine (~**2401** messages / **97** pages sans filtre). Lecture chronologique complète **non** faite. Début du canal lu ; fil récent déc. 2026 lu ; recherches `walk` (**180** / 8 pages, pages 1–2 partielles), `IMU` (**40** / 2 pages, partielles), `offset` (**25**, tous les résultats lus). |
| Salons souvent absents de la barre latérale | `mini-software`, `open-duck-mini-faq`, `3d-printing-and-modeling`, `full-size-build`, `full-size-software`, `open-duck-full-size-faq` : atteints surtout **via la recherche serveur**. |
| Recherches faites | Serveur : `servo` (~1701), `STS3215` (132), `IMU` (561), `BNO085` (23), `BNO055` (68), `find_soft_offsets` (12), `battery` (877), `ONNX` (206), `heat` (98), `C044` (8). Pages lues : surtout page 1, plus pages 2 de `STS3215` et `BNO055`. `find_soft_offsets` : les 12 résultats. `C044` : les 8 résultats. Canal `#share-your-duck` : voir ligne ci-dessus. |
| Non fait | Lecture intégrale de 21 mois × plusieurs salons ; FAQ dédiées ; fils complets ; pièces jointes / vidéos ; pages 3–8 de `walk` dans `#share-your-duck` ; recherches `battery` / `voltage` / `print` limitées à `#share-your-duck`. |

Conséquence : une absence dans ce document **ne prouve pas** l’absence du sujet sur Discord.

Carte des salons (annonce ~août 2025) : commun `3d-printing-and-modeling` + `share-your-duck` ; Full Size FAQ / build / software ; Mini FAQ / build / software.

---

## 2. Index symptômes → pistes

| Symptôme | Pistes Discord | Section |
|----------|----------------|---------|
| Marche jamais fluide comme le BDX Disney / Unitree | Attendu sur Mini à servos ; s’en rapprocher, pas copier le Big Duck | §3 |
| Politique Mini collée sur un Full Size (ou l’inverse) | Politiques transférables entre Mini **identiques**, pas Mini ↔ Big | §3 |
| Robot ne marche que dans un sens, tombe de l’autre | IMU : axes, `imu_upside_down`, montage 180°, calib | §6 |
| Marche « shuffle », pieds qui frottent | Offsets, `init_pos`, alim, variante servo, politique ONNX | §5, §7 |
| Duck penche en permanence | Offsets joints ; `init_pos` faux ; IMU gravité fausse | §5, §6, §7 |
| Pose de départ déjà penchée / jambe droite « wonky » | Recalage Feetech + offsets ; le script **n’utilise pas** les offsets déjà dans `duck_config.json` | §5 |
| `find_soft_offsets` envoie les chevilles dans une pose bizarre | Essayer `find_all_motor_offsets.py` | §5 |
| Genou à ~90° pendant `soft offsets` | Le script met d’abord les servos au neutre ; support / bracket monté tourné de 90° | §5 |
| Duck penche d’un côté, jambe qui s’affaisse | Mesurer d’abord les tensions servo ; si elles restent égales, offsets ou politique, pas l’alim | §4, §5 |
| Tête qui dépasse le corps, duck qui bascule | Reculer / incliner la tête ; offsets cou / tête ensuite | §5, §8 |
| Batterie trop lourde à l’arrière, chute en arrière | Répartition de masse ; réajuster les offsets après changement de charge | §5, §7 |
| Marche en cercles malgré offsets + IMU + sticks centrés | Servo faible / cassé ; polarité ; politique ; pas un seul levier | §4, §5, §7 |
| Jambe qui s’affaisse, tension qui chute | Alim directe batterie → chaînes servos ; fils trop fins ; jambe coincée | §4 |
| Carte Waveshare / STS qui grille | Jambe bloquée ; puissance moteurs **à travers** la Waveshare | §4 |
| IMU qui « bouge » alors que le robot est immobile | BNO055 + clock stretching Pi ; I2C Pi 4 | §6 |
| Gravité qui dérive, fausse chute, robot qui se penche en marchant | Fusion BNO055 ; certains runtimes n’utilisent que accel/gyro bruts | §6 |
| Détection de chute alors que le duck est debout | Même famille IMU / fusion / axes | §6 |
| Switchs pieds | 2 dims d’obs ; un switch collé/inversé corrompt chaque tick | §7 |
| Servos trop lents | Variante C001 vs C044/C046 ; **pas de consensus lu** | §4.3 |
| Tête / électronique trop chaude | Surtout **Microduck** : caméra, évents, ventilateurs | §9 |
| Manette PS4 | Appairage BT Pi OK ; scripts stock pensés Xbox | §7 |
| Kit tout-en-un 18650 + 5 V | Courant insuffisant ; cellules en parallèle ≠ 2S 7,4 V | §4 |

---

## 3. Modèles, sources, règles serveur

### 3.1 Mini vs Full Size

- **Mini** : environ **35–40 cm**. Servos Feetech du commerce, Raspberry Pi, images préconstruites. Budget souvent cité : **sous 500 $**. Gros du montage : un week-end, puis **des semaines** de réglage. Construire un Mini ne demanderait pas de robotique avancée.
- **Full Size / Big Duck** : environ **55–65 cm**. Moteurs Unitree difficiles à obtenir, PCB custom, pièces CNC. Budget souvent cité : **~10 k$**. Plus cher et plus engagé.
- Un build « Temu / Go2-like » vu en Full Size : tête Feetech au lieu de Dynamixel, impression 3D sauf plaques hip yaw CNC, batterie **Go1**.

### 3.2 Sources officielles citées dans `#resources`

- GitHub : https://github.com/apirrone/Open_Duck_Mini
- BOM : https://docs.google.com/spreadsheets/d/1gq4iWWHEJVgAA_eemkTEsshXqrYlFxXAPwO515KpCJc/edit?usp=sharing
- Print guide (branche `v2`) : https://github.com/apirrone/Open_Duck_Mini/blob/v2/docs/print_guide.md
- Assembly guide (branche `v2`) : https://github.com/apirrone/Open_Duck_Mini/blob/v2/docs/assembly_guide.md
- En cas de blocage : `#mini-build` ou `#open-duck-mini-faq`.

CONSTAT communautaire : seule la **dernière release GitHub** est présentée comme reproductible. Toute modif = risque perso.

### 3.3 Kits et commerce

- Pas de kit officiel complet.
- Vente / promotion de kits complets : **interdit** sur le serveur.
- Revente individuelle et pièces / coques imprimées : autorisées.

### 3.4 Marche et politiques

- Mars 2025 : la marche Mini à servos ne sera probablement **jamais** aussi fluide que le BDX à actionneurs Unitree. Objectif : s’en rapprocher.
- Les politiques fournies peuvent être réentraînées.
- Transfert : robots Mini **identiques** entre eux. Pas Mini ↔ Big Duck.
- Prototype précoce (contexte mars 2025) : électronique proche du papier Disney ; reste imprimé 3D ; pieds mousse uréthane ; base de tête plaque aluminium. Marche encore imparfaite.

### 3.5 Microduck / Pollen

Robot **distinct**. Discussions chaleur, ONNX 61D, DuckSpace, ventilateur de tête : ne pas les coller tels quels sur un Open Duck Mini V2. Pour ce robot, le Discord Pollen est parfois renvoyé.

---

## 4. Alimentation, câblage, servos STS3215

### 4.1 Batterie et tension

- Pack **18650 + parallèle + module 5 V** : jugé **insuffisant** en courant pour les moteurs, et **pas** un 2S / 7,4 V. Un module AliExpress « 18650 + 2S BMS + 5 V + USB-C » a été explicitement recalé : pas assez de courant, cellules en parallèle, et ce n’est pas un vrai 2S BMS.
- CONSTAT Mini : les batteries peuvent délivrer **~8,4 V**. Question ouverte : les STS3215 ont une protection surtension **8 V** par défaut — calibrer à pleine charge ou attendre 7,4 V ? Faut-il changer le firmware de chaque servo ? **Pas de réponse lue.**
- Full Size : questions sur batteries **Go2** / **Go1** ; pas de validation lue.

### 4.2 Câblage puissance

PISTES récurrentes :

- Alimenter les jambes en **12 V / GND** depuis des borniers levier vers le **premier moteur de chaque jambe**, **sans** faire passer la puissance moteurs par la Waveshare.
- « Don’t run power into the waveshare board if you’re taking it straight from the battery. »
- Variante : puissance **directement depuis la batterie**, **un fusible par chaîne** (3 chaînes), seul le **signal** vers la Waveshare ; la Waveshare peut alors vivre sur l’USB.
- Autre formulation : « direct feed from the batteries to the driver (for the servo power) ».
- Fils Dupont d’un kit : doute communautaire — jugés trop fins pour l’alim de 14 servos.
- **Jambe coincée** : peut griller la carte **et** les STS3215 de la chaîne.
- Un Mini a marché après **deux** correctifs : BNO055 monté à **180°**, et **séparation** de l’alim servo (la jambe gauche ne s’affaissait plus à **5,6 V**). Poids cité : **2,64 kg**.
- `#share-your-duck` (déc. 2026) : avant de recâbler, **mesurer**. L’image communautaire « OpenDuck Supercharged 2.6 » cite `scripts/voltage_sag_test.py` : tension de chaque servo au repos et pendant que les genoux bougent sous charge. Exemple lu : gauche **5,6 V**, droite **6,6 V+** ; après séparation, aucun servo sous **7,4 V**. Si les tensions restent **égales**, l’affaissement gauche est attribué aux **offsets** ou à la **politique**, pas à l’alim. Ensuite `python scripts/turn_off.py`.
- Même fil : courant de stall élevé ; puissance **directement depuis la batterie** ; **un fusible par chaîne** (3 chaînes) ; seul le **signal** vers la Waveshare ; la Waveshare peut vivre sur l’USB. Wago puis trois départs. Si la puissance passe par la Waveshare et qu’un servo grille, risque pour la chaîne **et** la carte, sans gain.
- Diagnostic câble : permuter le câble de l’autre côté. Si l’affaissement **suit** le câble, c’est le câble ; sinon, plutôt offsets ou marche entraînée.
- Soupçon lu : la jambe gauche alimentait aussi le cou / la tête, d’où l’affaissement gauche.
- Poids : **3,5 kg** présenté comme tenable seulement en version **12 V**. Même vers **3 kg**, la marche pousse déjà des STS3215 **12 V / 30 kg**.
- Mélange **7,4 V** et **12 V** : complications ; les modèles de marche seraient entraînés pour une config servo donnée.
- Genoux qui ne levaient plus les jambes : remplacement de genoux **19 kg / 7,4 V** par **30 kg / 12 V**. Question batteries 12 V ; **8,4 V** aussi cité. Pas de validation unique lue.
- Servo cheville cassé (nov. 2025) : dur à tourner en torque-off, odeur bizarre, perte de couple, plus « statique ».
- Première vraie marche (nov. 2025) : carte servo non grillée cette fois ; polarité suspectée sur les essais précédents. Recalib + nouveaux offsets → marche plus assurée.

### 4.3 Choix / variantes STS3215

Réponses lues :

- Pour Feetech STS3215 **7,4 V**, une réponse courte à « quel rapport ? » (article BOM indisponible, Australie) : **C-001**.
- Marketing **85 kg** = **85 kg·cm** ≈ **8,3 N·m** au stall. Ne pas travailler près du stall (courant / chaleur).
- STS3215 brushed : plus lent, plus raide, plus bruyant que brushless **SM8524BL** ou **Dynamixel XH540-V150**. Brushless préféré pour le ressort de cou.
- Variante « cheap » évoquée : STS3215 tête/hanche, **STS3250** jambes/cou. Alimentation d’une chaîne STS3250 : **non résolue** dans l’échantillon.
- Marche ~**3 kg** : déjà exigeant pour des STS3215 **12 V / 30 kg**.
- Listing ArmDojo : encodeur 12 bit, **C018** 12/7,4 V.
- Listing WowRobo vu en recherche `C044` : **Feetech STS3215 C044**, 7,4 V, **27,4 kg**, **1/191**.

Questions **ouvertes** (oct.–déc. 2026), sans consensus lu :

- Mini V2 : **C001 (1:345)** trop lent ?
- Alternative plus rapide : **C044 (1:191)** ou **C046 (1:147)** ?
- C044 : conso plus haute et dynamique différente → risque pour la politique préentraînée ?
- Datasheet citée : C044 **0,116 s / 60°**, C001 **0,192 s / 60°**. Interprétation « C044 plus fort et plus rapide » : **question**, pas une validation.
- Déc. 2026 : C046 décrit comme **presque deux fois plus rapide** que C001 ; le GitHub ne dirait pas clairement quelle variante utiliser. Tous au même prix dans ce message.
- Mélange de variantes dans un même robot : une jambe plus faible a fait soupçonner un C044/C046 à la place d’un autre modèle. Dans ce même fil, C044/C046 sont présentés comme **plus faibles**, ce qui **contredit** d’autres lectures de datasheet. Ne pas trancher sans mesure.
- Politiques d’origine sans changement logiciel si on change de variante : **sans réponse** dans l’extrait lu.

Entraînement (PISTE) : le « slop » datasheet STS3215 jugé peu fiable (~1,2–1,7) ; randomiser plutôt **0,5–1,8**. STS3250 : plutôt **0,5–0,7**.

### 4.4 Config, baud, debug

- Configurer IDs / baud avec le logiciel Feetech.
- Série Waveshare souvent **1 000 000**. Baud moteur par défaut souvent **0**.
- Script de config type LeRobot ; décaler les moteurs de **180°** pour éviter la zone morte ; régler l’accélération max.
- Si l’exemple Waveshare échoue aussi : problème COM signalé ; `find_soft_offsets.py` cité dans le même contexte.
- SDK Feetech : https://gitee.com/ftservo/FTServo_Python
- Carte debug : https://www.feetechrc.com/specification.html
- Firmware custom (contexte surtout bras) : https://github.com/roboninecom/STS32X-Firmware (GD32F130, PID, compensation gravité).

### 4.5 Simulation (valeurs vues dans des messages Discord)

À recouper dans le dépôt, pas à prendre comme vérité BDXv2 :

- `open_duck_mini_v2.xml` : STS3215 `kp` 13.37, `forcerange` ±3.23 N·m, `damping` 0.56, `frictionloss` 0.068, `armature` 0.027
- joystick `max_motor_velocity` 5.24 rad/s
- runtime jambes : KP par défaut **30**
- BAM : tension d’identification **12 V vs 7,4 V** : question ouverte
- PISTE sim2real : retard servos mesuré ~**40–80 ms** derrière la consigne ; le délai serait le plus gros écart sim → réel (message tronqué)

---

## 5. Calibration mécanique et offsets

### 5.1 Rôle des offsets

PISTE mini-software (déc. 2026) :

- Les `joint offsets` dans `~/duck_config.json` sont le levier **le plus impactant**. Ils déplacent le zéro physique de chaque joint, donc la pose autour de laquelle la politique ajoute un résidu.
- Mauvais offsets = duck qui penche en permanence, la politique ne compense pas.
- `find_soft_offsets.py` sert à les mesurer.

Historique runtime (avr. 2025) : `rustypot_position_hwi.py` avait des `joint_offsets` **en dur**, puis appliqués à `init_pos`. Demande communautaire : les sortir dans un fichier de config pour ne pas les écraser à chaque `git pull`.

### 5.2 `find_soft_offsets` — pièges lus

- Le script **n’utilise pas** les valeurs déjà présentes dans `duck_config.json`.
- Un cas : `find_soft_offsets` a bougé vers une pose bizarre, **surtout les chevilles**. Recalage avec **`find_all_motor_offsets.py`** → marche nettement meilleure.
- Erreur de parsing sur `find_soft_offsets` : présentée comme **pas** un problème de câblage.
- Autre stratégie vue : offsets écrits dans l’**EEPROM moteur**, et offsets config laissés à **0**. Ne pas mélanger les deux sans savoir lequel le runtime lit.
- `#share-your-duck` : `find_soft_offsets` met d’abord **tous les servos au neutre**. Un genou gauche à **90°** pendant le script a été expliqué par un **bracket monté tourné de 90°**.
- Question lue : faut-il un alignement propre pour `find_soft_offsets` / `duck_config.json`, et aussi `configure_all_motors.py` ? Un autre build dit avoir marché **sans** avoir lancé ces deux scripts. Pas de consensus.
- Stand de calib : sans stand, le réglage des offsets serait **très difficile**. Un stand « Park » est décrit comme conçu pour mettre le robot dans la bonne pose. Si les pieds **ne touchent pas** les patins du stand, le problème serait plutôt le **montage**.
- Pose de calib lue (juil. 2026) : duck sur stand, d’équerre et droit, pieds à plat dans les plateaux, corps d’équerre avec le plateau haut, cou et tête pitch droits. Malgré ça, un penchement avant persistait ; hip / knee / ankle pitch suspectés.
- Ajustement manuel des offsets **hip roll** et **chevilles** : un peu plus stable, sans dépasser `action` **0,2** dans ce retour. Genou droit qui chauffait en même temps.
- Tête : au début, l’avant de la tête dépassait le corps et le duck basculait ; après **recul / inclinaison** de la tête, plus stable. Offsets cou / tête ensuite seulement pour l’aspect.
- Après **remontage**, refaire offsets **et** calib IMU.
- Batterie un peu lourde sur le dos → chute **en arrière** ; jambes un peu de travers ; offsets à réajuster. Antennes « folles » attribuées à du **bruit servo** dans ce message, sans correctif lu.
- Avr. 2025 : après calib offsets, pose de départ (jambe droite) encore bizarre ; plus tard, retouche des offsets config → équilibre, marche avant, shuffle à droite ; offsets **hanche droite** pas calibrés correctement.
- Réentraînement / nouvelle politique : question ouverte si les offsets et la manette doivent être reconfigurés, ou si on peut juste lancer le test.
- Un script custom de **fine-tuning d’offset en mouvement** est mentionné, sans procédure lue.
- Coque arrière custom : imprimer une coque de référence pour caler le robot sur le stand, régler les offsets, puis remettre la coque d’origine si le dessous diffère un peu.

### 5.3 `init_pos`

- `init_pos` n’est **pas** seulement une pose de démarrage.
- Chaque tick : l’obs contient `dof_pos - init_pos`, et la sortie est `init_pos + action * action_scale`.
- Ça doit coller à l’accroupi d’entraînement. Le changer décale **entrée et sortie** du réseau → penchement ou dérive.

---

## 6. IMU

### 6.1 Rôle dans la politique

- L’IMU donne la **pose** du robot, pas le chemin / l’odométrie.
- Beaucoup de runtimes Mini n’utilisent que **gyro + accel bruts** comme observations. La fusion BNO055 (Euler / quaternion) n’est alors **pas** l’entrée de la politique.

### 6.2 BNO055 (BOM Mini)

- BOM Mini : **BNO055**. BNO085 jugé meilleur mais plus cher ; les deux marcheraient sur Mini.
- Modules AliExpress étiquetés BNO055 (réf. type 5754 / 4646) : « si c’est un vrai BNO055, ça devrait marcher ».
- Article d’alerte clones / mauvais module : https://gr33nonline.wordpress.com/2019/04/19/dont-get-the-wrong-bno055/
- Jumpers **PS0 / PS1** : les combinaisons changent le mode.
- Calibration : script du dépôt duck (`calibrate_imu`), **IMU déjà montée dans le duck**. Procédure Adafruit « dance » / positions :  
  https://learn.adafruit.com/adafruit-bno055-absolute-orientation-sensor/device-calibration  
  https://learn.adafruit.com/adafruit-bno055-absolute-orientation-sensor/bno055-sensor-calibration-circuitpython#dance-step-one-the-figure-eight-3158047  
  Le script sauve un fichier de calib relu au runtime.
- Montage : un Mini a marché seulement après avoir **retourné** le BNO055 monté à 180°. `imu_upside_down` + calibration sont cités comme le correctif typique de « marche dans un sens, tombe de l’autre ».
- `#share-your-duck` : IMU tournée de **180°** → problèmes sans fin ; après correction, le mouvement est allé dans le bon sens. BNO085 **2 axes inversés** : une presque-marche ressemblait à un problème de répartition de masse ; des semaines de réentraînement inutiles jusqu’au bug IMU.
- Question lue : **2 IMU** ou **1** suffit ? Pas de réponse tranchée dans l’échantillon.
- `imu_server.py` après calib réussie : attente ~**5 minutes**, rien ne s’est passé. Cause non lue.
- HAT / PCB avec IMU (AliExpress, type Radxa) cités ; une carte custom n’était **que** de la distribution de puissance, sans IMU. Un HAT Microduck-kissy n’est **pas** un Mini.
- Pi 3 : BNO055 décrit comme fluide ; Pi 3 jugé assez proche du Zero 2W pour GPIO / BNO055. Pi 4 : retours de galère **I2C / UART** ; un message dit que le **Pi 4 a besoin du BNO055 en UART**. Pi 5 : « works out of the box » dans un autre retour. À traiter comme retours isolés.
- **Clock stretching** BNO055 mal géré par le Pi : l’IMU peut reporter du mouvement alors qu’il n’y en a pas.
- LSM6DS3 : ~1/8 du prix d’un BNO055, câblage « comme le stock » selon un builder. Un autre a abandonné le BNO055 pour un **LSM6DS3** 6 axes ~**200 Hz**, offset gyro au boot + calib à plat.

### 6.3 Fusion BNO055 — dérive

PISTE détaillée (déc. 2026) :

- La fusion interne BNO055 dérivait en marchant : jusqu’à ~**20°** de faux penchement nez-bas en une minute. La politique « corrigeait » en se penchant en arrière.
- Détection de chute alors que le duck était **debout**. Après une vraie chute, l’estimation restait **9–14°** à côté. Rotations rapides → faux tilt. Un axe gyro était aussi capricieux.
- Correctif décrit : **ne plus faire confiance** à la fusion. Le Pi calcule le tilt : intégrer le gyro, corriger lentement avec l’accel brut (constante ~**1,5 s**), seulement si l’accélération totale est proche de **1 g**.
- Ensuite, LSM6DS3 : plus de faux penchements ni de fausses chutes ; marche plus stable.

### 6.4 BNO085

- Full Size : BNO085 « works well ». IMU caméra utilisée par le mapping / SLAM. RealSense 435i a une IMU interne, moins bonne que le BNO085, utilisable en complément. ADIS16470 : question posée, **pas d’essai lu**.
- Mini : BNO055 **ou** BNO085 ; BNO085 meilleur mais plus cher. Passage BNO085 : changements logiciels nécessaires.
- Mini : orientation BNO085 fausse (2 axes inversés) → presque-marche, puis semaines de réentraînement inutiles jusqu’au bug IMU.
- I2C bus 1, Pi 4, BNO085 à **0x4A**, lib `adafruit-circuitpython-bno08x`, thread fond **50 Hz**.
- Bug signalé : gels IMU en cours de run, obs figées plusieurs secondes (`gyro_std=0.000`), ~50 % des runs sur une boucle 50 Hz Pi 4.

### 6.5 Autres IMU

- IMU « wonky » remplacée → le duck remarche, encore un peu saccadé.
- Puce déjà limite, a fini par lâcher.
- IMU supplémentaires chevilles / pieds : jugées peu utiles sur Mini, faute d’articulation de cheville.

---

## 7. Marche, runtime, ONNX

### 7.1 Ce qui se règle vs ce qui est figé

Réglable côté runtime (PISTE) :

- offsets joints ;
- IMU (`imu_upside_down` + calib + axes) ;
- `phase_frequency_factor_offset` (config, et croix ±0,05 en live) : cadence. Horloge **open-loop** sur compteur entier, pas wall-clock. Sprint LB × **1,3** ;
- switchs pieds : **2** des **101** dims d’obs. Switch collé / mal câblé = obs corrompue à chaque tick ;
- `init_pos` (voir §5.3).

Non réglable sans réentraîner : longueur de pas, timing, clearance, stratégie d’équilibre — tout est dans le checkpoint ONNX. Le runtime ne fait que scaler / filtrer / recadrer.

Les films ONNX de mouvement de tête peuvent dépasser les limites sûres de marche.

### 7.2 Checkpoints et plateformes

- `BEST_WALK_ONNX_2.onnx` stock : un retour dit qu’il tourne **tel quel** sur Pi 3 A+ (monté dans le coffre).
- Pi Zero 2W : un Mini fait tourner marche + sons + face tracking + détection de symboles + **16** ONNX + logs + lien téléphone, plus mémoire GRU.
- Politique alternative : https://github.com/dk5426/open-duck-curation — un builder dit que le stock ne faisait que frotter les pieds. Non vérifié ici.
- Image communautaire citée : « OpenDuck Supercharged 2.6 ».
- `#share-your-duck` : marche sur stratifié, puis moquette épaisse, puis stratifié. Rotation sur place et pas de côté ; marche arrière moins bonne. Des soucis d’attitude IMU restaient.
- Face tracking **debout**, avant la marche, vu sur un build.
- Servos **7,4 V** déjà près des limites. +~**100 g** : la répartition de masse compterait ; un réentraînement complet peut être nécessaire. La politique `dk5426/open-duck-curation` serait un peu moins sujette aux chutes. Moteurs déjà proches des limites.
- Duck **sur stand** : vérifier si une jambe peut bouger son propre poids, pour distinguer une politique qui ne génère pas assez d’action genou d’un couple insuffisant.
- Entraînement v2 d’origine : MuJoCo aurait autorisé **30 kg** de couple sur des servos **7,4 V** capables de **19 kg** seulement. La politique pousserait les servos aux limites. Lien possible avec une casse de genou droit : **trop tôt pour trancher** dans le message lu.
- Politique custom, **500 millions** de pas MuJoCo, résultats sim corrects : duck réel encore très instable, balancement avant/arrière, pas de pas de côté d’un côté, plongeon avant au démarrage. Stance neutre jugée correcte en calib et `soft offsets`. Cause mécanique suspectée, non isolée.
- Politique plus riche (hauteur variable, tête en marchant, pitch/yaw/roll du tronc) : offsets peut-être encore faux, duck encore bancal.
- ESP32 dans la tête pour les expressions via Feetech : pas assez de bande passante pour marcher **et** commander les 14 servos plus les expressions ; ensuite alim prise sur un servo et UART vers le Pi Zero.
- Manette **8BitDo Pro 2** : croix + appuis longs → **8** expressions.
- Runtime stock : le micro **n’est pas** utilisé ; ajout au niveau OS. SPH0645 + MAX98357A sur le même I2S : BCLK GPIO18 pin 12 ; LRCLK GPIO19 pin 35 ; mic DOUT GPIO20 pin 38 ; amp DIN GPIO21 pin 40 ; mic SEL à GND (canal gauche) ou 3,3 V. Overlay `max98357a` = lecture seule ; `dtoverlay=googlevoicehat-soundcard` pour lecture + capture, seulement **S32_LE / 2 ch / 48 kHz**. `/etc/asound.conf` avec dmix + softvol + plug ; renommer le `~/.asoundrc` de l’image s’il force un autre format. Nom de carte via `aplay -l` (exemple `sndrpigooglevoi`). Reboot, jouer un son, puis `amixer -c sndrpigooglevoi sset PCM 100%` ; `sudo alsactl store`. Test micro : `arecord -D plughw:sndrpigooglevoi -c 2 -r 48000 -f S32_LE -d 5 test.wav`.
- Stack custom décrite (sept. 2026) : Pi Zero 2 W ne ferait tourner que la marche 50 Hz amont + politique d’équilibre, plus un démon manette ; caméra / décision hors robot. Perception YOLO / HSV, pas de LLM local. À ne pas confondre avec le runtime Mini stock.
- Avr. 2025 : runtime latest + `duck_config.json` dans le home du Pi ; branche `v2` ; `BEST_WALK` du README. Pas de faute de frappe dans `duck_config.json` ; le runtime demande confirmation s’il tourne **sans** config.
- Test banc sans batterie : jambes alimentées + manette Xbox + laptop.
- Mac : le GUI Feetech officiel n’était pas jugé nécessaire ; les scripts Python servo tourneraient sur n’importe quel OS.

### 7.3 Contrôleurs

- Manette **PS4** : s’appaire en BT sur le Pi. Scripts stock : **Xbox**. Remap nécessaire.
- PR runtime **29** (non mergée à l’époque du message) : autodétection manette / axes.
- Mapping peut être sauvé en local pour ne faire l’assistant qu’une fois.

### 7.4 Microduck / outils navigateur (ne pas confondre)

- DuckSpace : https://duckspace.org/?lang=en — MuJoCo + ONNX dans le navigateur. Layout cité : **61D obs → 14 joints**. Ce n’est **pas** le layout 101D du Mini V2.

---

## 8. Impression, assemblage, accessoires

- Diffuseur : **PETG transparent**.
- CAD Onshape : export cob / diffuseur / haut-parleur. Le guide d’assemblage initial ne couvrait pas encore ces pièces.
- Mini Park-style : coque PETG-CF / PLA+.
- Panneau e-stop : trous d’inserts chaleur dans la boîte batterie. Vis dissipatrices et support métal aussi mentionnés.
- Fichiers STL/3MF Noël (elfe / père Noël) partagés : hors cœur BDX.
- `#share-your-duck` début (avr. 2025) : pièces cosmétiques imprimées en qualité standard à **166 %** ; reprint cosmétique en fin une fois le robot assemblé / qui marche. Qualité max : chaque pièce très longue.
- Mini marche préliminaire : pas d’expression, pas de bas de tête / haut de corps, batterie au sol, pas de semelle TPU, remplacée par du caoutchouc type gomme.
- Yeux **WS2812B** ; diffuseur découpé dans une ampoule LED.
- Park-style déc. 2026 : PETG-CF + PLA+, image Supercharged 2.6, yeux LED WS2812, projecteur, antennes, haut-parleur, micro. Poids **2,64 kg**.
- HAT Pi PCB commandé chez JLCPCB, jugé plus propre / plus permanent.
- Redesign vu : batterie amovible type grosse batterie Go1 ; caches jambe / pied séparés.

---

## 9. Chaleur et calculateur

- **Microduck** : caméra active → jusqu’à **86 °C**. Évents insuffisants. Sans caméra : ~**65–75 °C**. Ventilateur envisagé. Pollen Microduck : ventilateur de tête.
- PISTE chaleur tête : 2 ventilateurs, un devant pour aspirer, un derrière pour extraire.
- Pi Zero 2W parfois en rupture. Question Pi 5 4 Go : le CAD a déjà les trous ; GPIO / chaleur / poids / alim 5 V (D24V50F5 5 V 5 A) — **pas de validation** lue pour la politique de marche.

---

## 10. Full Size — notes éparses

- IMU : BNO085 souvent citée ; question ADIS16470 vs BNO085.
- Câblage tête : 24 V depuis la batterie, Dynamixel, Orin, etc. Peu de procédure lue.
- Duckstrip, IMU, tests de longueur de câbles tête : notes de build.
- `#share-your-duck` avr. 2025 : Full Size déjà en marche. Tests de chute avec sandow, moins agressif qu’un cordon précédent. Un Mini hors de contrôle peut mordre ; les moteurs Full Size peuvent couper des doigts. Espace de test sûr jugé vital.
- Moteurs Full Size cités : Unitree **Go1** et **A1**, comme les ducks Disney d’origine. Unitree annoncé avec encodeurs absolus (pas moins cher ; éviter le démarrage sur position connue ; stand encore utilisé). Moteurs moins chers : couple insuffisant, ou ~**50 %** plus lourds. Hors US : outlet usine Unitree sur Taobao ; moteur Go2 ~**120 $** première commande ; copies **26 Nm** de MIT mini cheetah ; Unitree aurait ajouté un capteur de température.
- Calculateur Full Size cité : Nvidia **Jetson Orin Nano** ou **NX**. Fichiers sur un drive Patreon ; dossier mods sous un build Go1/A1.

---

## 11. Grille de diagnostic marche (ordre communautaire)

À utiliser comme **checklist de recherche**, pas comme procédure BDXv2 validée.

1. Le robot est-il un Mini V2 **proche du stock** ? Sinon, la politique stock peut ne pas coller.
2. Alim : tension sous charge (`voltage_sag_test` si dispo), jambe qui s’affaisse, puissance moteurs hors Waveshare, section de fils, fusibles. Si les tensions restent **égales**, passer aux offsets / politique.
3. Servos : IDs, baud, variante C001/C044/C046 **homogène**, pas de servo faible isolé. Servo dur en torque-off, odeur, perte de couple : suspecter une casse. Permuter un câble pour voir si l’affaissement suit.
4. Zéros mécaniques Feetech, puis offsets logiciels (`find_soft_offsets` / `find_all_motor_offsets`), sans double correction EEPROM + config. Stand de calib ; pieds sur les patins ; bracket non tourné de 90°. Après remontage : offsets **et** IMU.
5. Pose visuelle à `init_pos` : le duck est-il dans l’accroupi d’entraînement ? Tête trop en avant, batterie trop lourde à l’arrière, penchement avant malgré calib sur stand.
6. IMU : vrai BNO055, montage, `imu_upside_down`, axes, calib **dans le robot**, I2C vs UART selon le Pi, fusion vs brut.
7. Switchs pieds : polarité, collage, inversion G/D.
8. Checkpoint ONNX et layout d’obs (101D Mini vs 61D Microduck).
9. Seulement ensuite : cadence (`phase_frequency_factor_offset`), puis réentraînement.

---

## 12. Écarts connus vs dépôt BDXv2

Ne pas « corriger » BDXv2 à partir de Discord sans mesure.

Faits dépôt (pour contraste, pas issus de Discord), d’après `docs/current-state.md` au 2026-12-28 :

- Pi Zero 2W ;
- BNO055 sous le corps, montage à l’envers, `imu_upside_down=true` ;
- bus STS lu ~7,7 V ;
- politique `BEST_WALK_ONNX_2.onnx` ;
- offsets dans `~/duck_config.json` sur le Pi ;
- switchs pieds : GPIO G/D inversés vs amont (BCM 27 / 22) ; L/R dans l’obs **validé non inversé** le 2026-12-28 ;
- marche encore non fluide.

Pistes Discord **particulièrement pertinentes** pour une marche Mini qui ne cycle pas : offsets / `init_pos`, axes IMU, fusion BNO055, clock stretching, alim jambe, variante servo. Ce sont des **hypothèses de recherche**, pas des diagnostics BDXv2.

---

## 13. Suite possible (hors de ce lot)

- Relire `#open-duck-mini-faq` et `#mini-software` en entier.
- Paginer `STS3215`, `battery`, `ONNX`, `IMU`, `heat`.
- Dans `#share-your-duck` : pages 3–8 de `walk` ; recherches `battery` / `voltage` / `print` / `find_soft_offsets`.
- Extraire les FAQ Full Size.
- Recouper chaque PISTE contre le code runtime avant tout changement robot.
