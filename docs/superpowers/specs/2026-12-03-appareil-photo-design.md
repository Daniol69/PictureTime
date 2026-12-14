# PictureTime — appareil photo numérique « esprit argentique » — conception

Date : 2026-12-03
Statut : validé le 2026-12-03 (à confirmer plus tard : logiciel RAW, focale principale)

## 1. Intention

Fabriquer un petit appareil photo numérique pour la femme du porteur de projet. Elle possède déjà un boîtier semi-pro avec de gros objectifs : celui-ci ne cherche pas à le remplacer en qualité d'image. Il doit lui rendre la prise en main, l'authenticité et la simplicité de l'argentique, dans un objet qu'elle glisse dans son sac et sort sans réfléchir.

Usage principal : photo de rue, de jour comme de nuit (préférence pour la nuit), contrastes forts, noir et blanc. Référence d'inspiration : le TimeLens (appareil numérique sans écran façon jetable), mais avec une vraie qualité d'image, du RAW et des réglages manuels.

Le fait de le fabriquer fait partie de la valeur du projet. Un appareil du commerce équivalent (Leica M11-D, Pixii Max) coûte des milliers d'euros. Un Fujifilm X-Pro3 d'occasion s'en approche, mais garde un écran. Ces options ont été écartées en connaissance de cause.

## 2. Objectifs

- Aucun écran visible : on cadre avec un viseur optique, on ne revoit pas les photos sur l'appareil.
- RAW (DNG) enregistré à chaque prise, plus un JPEG couleur ou noir et blanc selon un sélecteur.
- Commandes physiques crantées façon argentique : molette vitesse (poses longues et pose B comprises), molette ISO, molette de correction d'exposition, sélecteur couleur / N&B. L'ouverture et la mise au point se font sur les bagues de l'objectif.
- Deux objectifs interchangeables à vis (monture CS), environ 35 mm et environ 45 mm en équivalent 24×36.
- Démarrage à froid le plus rapide possible : objectif 3 s entre le levier d'allumage et la première photo possible, plafond 5 s.
- Compact : il doit tenir dans un sac à main et se prendre d'une main.
- Look rétro (années 60-70) dessiné sur mesure.
- Fiable : pas de photo perdue ni de carte corrompue quand on éteint.

## 3. Non-objectifs (version 1)

- Autofocus, stabilisation, vidéo.
- Revoir les photos sur l'appareil.
- Wi-Fi ou transfert sans fil vers le téléphone (possible plus tard ; le Pi Zero 2 W a le Wi-Fi).
- Simulations de pellicule multiples (possible plus tard par logiciel ; le RAW permet tout a posteriori).
- Flash intégré (écarté par le porteur). À la place, la v1 a une griffe pour mini-flash externe (voir 7.2). La synchronisation avec un capteur à obturateur déroulant impose des poses lentes (de l'ordre de 1/10 s, à mesurer). Le logiciel de synchro flash peut venir après la v1 ; la griffe et son câblage, eux, sont prévus dès le boîtier v1.
- Téléobjectif : sans écran, la mise au point à l'estime n'est pas fiable au-delà d'environ 50 mm équivalent.

## 4. Anti-objectifs (échec même si « ça marche »)

- Un écran visible de l'extérieur, ou des menus.
- Un démarrage qui fait rater les photos de rue (au-delà de 5 s).
- Un retard au déclenchement perceptible (objectif : moins de 150 ms entre l'appui et la capture).
- Des photos perdues ou une carte corrompue à l'extinction.
- Un objet fragile, bricolé d'apparence, ou trop gros pour être emporté au quotidien.

## 5. Contraintes

- Budget : 400 à 500 € maximum au total, essais ratés compris.
- Outils : fer à souder (le porteur a de l'expérience, sur du matériel de guitare : traversant, point à point). Pas d'imprimante 3D. Un fablab est peut-être accessible, mais ce n'est pas garanti : on prévoit des services d'impression en ligne.
- Le porteur débute en CAO et en logiciel embarqué. La conception, la CAO et le code sont produits avec Claude ; le porteur assemble, soude et teste.
- Approvisionnement : le Raspberry Pi Zero 2 W est en rupture chez les revendeurs officiels depuis mi-2026. On le trouve à environ 50 € sur Amazon. Solution de repli : le Raspberry Pi 3 A+, même famille de processeur, mais une carte plus grande (65 × 56 mm).

## 6. Approches considérées

### Plateforme électronique

| Option | Verdict |
|---|---|
| **Raspberry Pi Zero 2 W + caméra HQ (IMX477)** | **Retenue.** DNG natif et couleurs calibrées (libcamera), petite carte, énorme documentation. |
| Luckfox Pico (RV1106) + IMX415 | Écartée. Démarrage rapide non garanti (6 à 8 s mesurés avec l'image standard), aucune chaîne DNG, capteur plus petit au format 16:9, IMX415 non confirmé officiellement. |
| ESP32-S3 | Écarté. Capteurs 2 à 5 Mpx, pas de RAW utile, qualité « jouet ». |
| ESP32-P4 | Écarté pour l'instant. Pilotes IMX communautaires seulement (IMX219/IMX708, pas d'IMX477), chaîne d'image limitée à environ 1920 px de large. Piste à surveiller. |
| Arduino | Impossible : pas assez de mémoire ni de puissance pour un capteur photo moderne. |
| Radxa / Orange Pi / Banana Pi | Écartées. Support caméra bien plus faible que libcamera sur Pi : on perdrait le DNG calibré. |
| Capteur 1 pouce (IMX283, OneInchEye) | Écarté. Il impose un Pi 5 ou un module Compute (plus gros, plus gourmand), coûte 300 à 400 € pour le capteur seul, et son pilote est encore en développement. Surtout, en mise au point à l'estime, il faut fermer d'environ 2 crans pour garder la même zone de netteté, ce qui annule l'essentiel de son avantage de nuit. |

### Forme de l'appareil

| Option | Verdict |
|---|---|
| **Boîtier sur mesure au style rétro** | **Retenue.** Permet les objectifs interchangeables et la compacité. |
| Conversion d'un compact argentique en panne (ex. Yashica Electro 35) | Écartée par choix. Authentique, mais le viseur est fixé à environ 45 mm (donc objectifs interchangeables illusoires), le télémètre est découplé et chaque appareil est un cas unique. On garde l'idée de **récupérer des pièces** sur des appareils cassés (surtout le viseur). |
| Conversion d'un reflex ou d'un télémétrique à objectifs interchangeables | Impossible avec ce capteur : un 50 mm argentique y devient un ~280 mm. |
| Achat d'un appareil du commerce | Écarté : hors budget, ou avec un écran. |

### Fabrication du boîtier

| Option | Verdict |
|---|---|
| **A. Impression 3D en ligne** : essais en plastique standard (FDM), version finale en nylon noir MJF, gainage simili-cuir découpé au laser, molettes métal | **Retenue.** Seule option dans le budget qui donne des formes arrondies et un vrai look rétro. |
| B. Achat d'une imprimante 3D (~250 €) | Écartée pour le budget. À reconsidérer si les allers-retours d'essais deviennent trop lents ou trop chers. |
| C. Plaques empilées découpées au laser | Écartée : forme en boîte, plus épaisse, viseur et molettes plus délicats à intégrer. |

## 7. Conception retenue

### 7.1 Vue d'ensemble

```
 Levier ON/OFF ─┐   Molettes vitesse, ISO, correction   Sélecteur couleur/N&B   Déclencheur
                ▼            ▼                        ▼                  ▼
          ┌───────────────────────── Microcontrôleur (toujours alimenté, veille µA) ─┐
          │ lit les commandes, pilote l'alim du Pi, mesure la batterie              │
          └───────────────┬───────────────────────────────┬──────────────────────────┘
                          │ liaison série (UART) + GPIO   │ commande d'alimentation
                          ▼                               ▼
   Batterie LiPo 1S ─► charge USB-C ─► convertisseur 5 V ─► Raspberry Pi Zero 2 W ─► carte microSD
                                                             │ nappe CSI
                                                             ▼
                                                   Caméra HQ (IMX477, monture CS) ◄─ objectif 6 mm / 8 mm
   LED d'état (prêt / écriture / batterie faible)      Viseur optique récupéré (indépendant)
```

### 7.2 Matériel

**Calcul et capteur**
- Raspberry Pi Zero 2 W (version sans connecteur soudé). Repli : Pi 3 A+.
- Caméra Raspberry Pi HQ, version **monture C/CS** (pas la version M12). On garde le filtre infrarouge d'origine.
- Nappe CSI au format Pi Zero (22 broches vers 15 broches), longueur choisie selon l'implantation.

**Objectifs** (monture CS, pas de bague C/CS à manipuler)
- ~6 mm (≈ 33 mm équivalent), par exemple l'objectif 6 mm officiel Raspberry Pi.
- ~8 mm (≈ 44 mm équivalent).
- Le choix exact des modèles revient au constructeur. Critères : couverture correcte du capteur 1/2,3", bague d'ouverture et bague de mise au point réelles, encombrement court. Prévoir de comparer 2 ou 3 modèles bon marché si le budget le permet.
- **Point clé : les objectifs CS de vidéosurveillance n'ont en général ni échelle de distances ni valeurs d'ouverture gravées.** Or la mise au point à l'estime en dépend. Il faut étalonner chaque objectif (distance réelle selon la position de la bague, ouverture selon la position) puis ajouter une **bague-échelle imprimée ou gravée** clipsée sur chaque objectif, avec des repères de profondeur de champ. Ordre de grandeur : à 6 mm et f/2, tout est net d'environ 1,8 m à l'infini quand on règle sur l'hyperfocale (environ 3,6 m).

**Alimentation et gestion**
- Batterie LiPo 1 cellule en sachet plat, environ 2 000 à 3 000 mAh, avec protection. Elle se loge **dans le corps, debout derrière la poignée** (la poignée galbée n'offre qu'environ 8 cm³ ; une 2 500 mAh fait ~24 cm³). La profondeur intérieure (~31 mm pour un boîtier de 35 mm) impose une cellule de 30 mm de large au plus, sinon le boîtier passe à 37–38 mm d'épaisseur : à trancher avec la cellule choisie.
- Module de charge USB-C avec convertisseur élévateur 5 V (ou un module « UPS » pour Pi Zero si l'encombrement convient). Le choix revient au constructeur ; critère : courant de sortie suffisant pour le Pi et la caméra en pointe (≥ 1,5 A sous 5 V).
- Microcontrôleur toujours alimenté en veille basse consommation (par exemple un RP2040 en petit format, un ATtiny ou un STM32 ; au choix du constructeur). Il a quatre rôles :
  1. **Alimentation.** Levier sur ON : il alimente le Pi. Levier sur OFF : il prévient le Pi, attend qu'il confirme la fin des écritures (délai maximal d'environ 10 s), puis coupe le courant.
  2. **Commandes.** Il lit les molettes (commutateurs rotatifs câblés en échelle de résistances sur ses entrées analogiques), le sélecteur et le déclencheur, avec anti-rebond, puis transmet l'état au Pi par liaison série.
  3. *(L'heure n'est plus gardée par le microcontrôleur : voir « Horloge » ci-dessous.)*
  4. **Batterie.** Il mesure la tension et signale une batterie faible.
- Le déclencheur peut aussi être câblé directement sur une broche du Pi si cela réduit la latence. Le constructeur tranche après mesure.

**Horloge (décidé par le porteur)**
- Module horloge temps réel DS3231 avec pile bouton CR1220, sur le bus I2C du Pi (GPIO2/GPIO3, overlay `i2c-rtc,ds3231`). Il garde l'heure même batterie principale vide, pendant des années ; dérive de l'ordre d'une minute par an. Au démarrage, l'horloge système est réglée depuis le module.
- Fuseau horaire : réglable dans le fichier de configuration (par défaut `Europe/Paris`), heure d'été gérée automatiquement. Le module stocke l'heure UTC.
- **Réglage de l'heure par fichier :** quand l'appareil est branché à un ordinateur (mode clé USB), on crée un fichier nommé `HEURE` (vide, n'importe quelle extension tolérée) à la racine de PHOTOS. Au démarrage suivant, l'appareil lit la date de modification de ce fichier (écrite par l'ordinateur), la convertit en UTC, règle le module horloge et l'horloge système, puis supprime le fichier. Précision : quelques secondes. À faire à la mise en service et après un changement de pile.
- Le constructeur vérifie la façon dont macOS et Windows écrivent l'heure des fichiers exFAT (champ de décalage UTC) pour que la conversion soit juste sur les deux.

**Autonomie et usage (choix de Claude, à valider)**
- Usage visé : elle allume l'appareil pour une scène ou une balade, pas en permanence. Il peut rester allumé pendant une sortie de nuit de 2 à 3 h.
- Objectif d'autonomie : au moins 3 h allumé, capteur actif, et 300 photos par charge. Consommation estimée avec le capteur actif en continu : 1 à 1,5 W, donc une batterie d'environ 2 500 mAh. Cela pèse sur la taille de la poignée et doit être vérifié à l'étape 1.
- Extinction automatique après 10 min sans action (durée réglable dans le fichier de configuration) pour ne pas vider la batterie au fond d'un sac. Le levier reste sur ON. Un appui sur le déclencheur (ou un aller-retour du levier) relance le démarrage à froid.
- Chaleur : environ 1,5 W dans un boîtier en nylon fermé. Prévoir un chemin thermique (pastille thermique vers une plaque ou le capot) et mesurer la température au prototype.

**Transfert des photos (choix de Claude, à valider)**
- Port USB-C unique, qui sert à la charge **et** au transfert. Branché sur un ordinateur, l'appareil apparaît comme une clé USB ne contenant que les photos (mode « USB gadget » du Pi Zero). Les lignes de données USB doivent donc être reliées au port USB OTG du Pi en plus du circuit de charge.
- On ne peut pas photographier pendant qu'il est branché en mode transfert.
- Raison : retirer la carte microSD, qui contient aussi le système, expose à des messages « formater ce disque » sous Windows et à des manipulations hasardeuses. La trappe SD reste une solution de secours, pas le moyen normal.

**Commandes**
- **Molette vitesse (16 positions) :** A, B, 4 s, 2 s, 1 s, 1/2, 1/4, 1/8, 1/15, 1/30, 1/60, 1/125, 1/250, 1/500, 1/1000 (15 crans utilisés, 1 libre). Commutateur 16 positions à axe, par exemple un commutateur codé en binaire (4 fils) lu par le microcontrôleur ; prix probable 20 à 40 €, à vérifier. **B (pose longue)** : l'exposition dure tant que le déclencheur est maintenu (déclencheur souple à câble possible grâce au filetage), avec un plafond à fixer par le constructeur selon les limites du capteur.
- **Molette ISO :** A, 100, 200, 400, 800, 1600, 3200, 6400.
- **Disposition (décidée par le porteur : molettes séparées, pas de molettes empilées en v1) :** vitesse (Ø 23 × 7 mm, moletage gros) et ISO (Ø 17 × 4 mm, moletage fin, cran plus dur, décalée vers la griffe) sur le capot côté droit, pour les distinguer au toucher, 5 à 8 mm entre commandes ; griffe flash au-dessus du viseur ; LED d'état au dos, au centre-gauche (décidé par le porteur) ; appui-pouce en rampe (16 × 10 mm, 3 mm de relief, centre ~20 mm sous le capot) sous la roue de correction, pour que le pouce au repos ne la tourne pas ; correction d'exposition en **roue horizontale** (axe vertical, Ø 15 mm) **affleurant le capot** dans l'angle supérieur arrière droit, dépassant du dos d'environ 2,5 mm, à ≥ 3 mm du collier, défilée latéralement par le pouce comme la molette arrière de la plupart des appareils (décidé par le porteur ; valeurs gravées **sur le dessus** de la roue, repère fixe sur le capot, lisibles par-dessus ; cran plus marqué à 0 EV, butées à −2 et +2 ; commutateur 12 positions axe vertical sous le capot ; levier à secteur et inverseur 3 positions envisagés puis écartés par le porteur au profit de la roue, pour garder 9 demi-crans) ; collier du déclencheur à 3 positions (OFF · COULEUR · N&B) avec une languette nervurée de 5 mm dont le bout est à ~13–14 mm de l'axe, 30° entre positions, cran plus ferme sur OFF ; attaches de dragonne en barrettes encastrées, avancées (~13 mm de l'avant) ; oculaire avec rebord arrondi de 1,5–2 mm ; USB-C sur la tranche côté poignée, en bas ; trappe SD sous l'appareil. Placement exact fixé sur la maquette imprimée.
- **Molette de correction d'exposition :** −2, −1,5, −1, −0,5, 0, +0,5, +1, +1,5, +2 (9 crans, commutateur 12 positions avec butée). Agit dès que la vitesse ou les ISO sont sur A ; sans effet en tout manuel.
- **Sélecteur couleur / N&B :** intégré au collier du déclencheur, qui a 3 positions : OFF · COULEUR · N&B (proposé par Claude, le porteur a laissé la main ; un commutateur à glissière 3 positions ou rotatif 3 positions sous le collier).
- **Déclencheur :** une seule course (pas de mi-course en v1), microrupteur à clic franc sous un poussoir. Le dessus du poussoir est taraudé au filetage standard des déclencheurs souples, pour y visser un bouton décoratif du commerce.
- **Collier du déclencheur (allumage + mode) :** mécanique, trois positions (OFF · COULEUR · N&B). Passer de COULEUR à N&B ne coupe pas l'appareil.
- **LED d'état discrète,** visible depuis l'arrière ou le dessus : en démarrage, prête, écriture, batterie faible.
- **Retour sonore ou vibrant** au déclenchement : optionnel, désactivable.
- **Commutateurs :** commutateurs rotatifs de qualité à cran franc (5 à 15 € pièce) surmontés de molettes métal (aluminium ou laiton) achetées toutes faites. La gravure des valeurs se fait sur la molette ou sur le capot.

**Viseur**
- Bloc viseur optique récupéré sur un compact argentique en panne, cadrant environ 35 à 45 mm. Le boîtier est dessiné autour du viseur réellement obtenu, donc **on l'achète avant de figer la CAO**.
- Le viseur montre le cadrage d'un objectif. Pour l'autre, on ajoute si possible un repère de cadre, sinon on l'accepte comme approximatif. La correction de parallaxe en vue rapprochée se fait par des repères.

**Divers**
- Carte microSD de qualité (classe A1/U3), 32 à 64 Go.
- Écrou 1/4" de trépied (insert fileté), attaches de dragonne.
- Griffe porte-accessoire métallique sur le capot. Son contact central de synchronisation (X-sync) est relié à une broche du Pi via un optocoupleur, qui isole le Pi de la tension du flash. Coût : environ 5 à 10 €.
- Port USB-C (charge et transfert) accessible sans outil. Trappe d'accès à la carte SD pour le dépannage.

### 7.3 Logiciel

**Système**
- Image Linux minimale construite sur mesure (Buildroot ou équivalent) : noyau réduit, aucun service inutile, l'application de l'appareil lancée directement au démarrage. On n'utilise pas Raspberry Pi OS.
- Système de fichiers en lecture seule. Les photos vont sur une partition de données séparée, lisible depuis un ordinateur (FAT32 ou exFAT), écrites avec synchronisation explicite.
- Objectif de démarrage : environ 3 s du levier à « prête », mesurées et décomposées (micrologiciel du Pi, noyau, initialisation caméra). La phase du micrologiciel du Pi (≈ 1 à 1,5 s) est un plancher difficilement compressible.

**Application**
- Écrite en **C++, directement sur libcamera**, en s'inspirant du code de capture DNG de `rpicam-apps`. Pas de Python, à cause du temps de démarrage.
- Le capteur tourne en continu sans affichage. Cela permet à l'exposition et à la balance des blancs automatiques de converger avant l'appui, et de capturer sans délai de changement de mode. Objectif : moins de 150 ms entre l'appui et la capture. Le compromis entre mode plein capteur en continu, consommation et latence revient au constructeur, après mesure.
- À chaque prise :
  - **DNG** pleine définition (12 Mpx), toujours ;
  - **JPEG** couleur ou noir et blanc selon le sélecteur.
- **Rendu N&B :** courbe de tons contrastée. Par défaut, la courbe se durcit quand les ISO montent, pour imiter une pellicule poussée. Ce comportement doit pouvoir se désactiver par un fichier de configuration sur la carte.
- **Exposition :**
  - Vitesse et ISO manuelles : appliquées telles quelles.
  - Vitesse sur A : vitesse automatique selon la mesure.
  - ISO sur A : ISO automatique.
  - Les deux sur A : tout automatique.
  - Correction d'exposition : décale la cible de l'automatisme du nombre de crans choisi (ex. −1 = un cran plus sombre que la mesure), dès qu'au moins une des deux molettes est sur A.
  - Pose B : l'exposition commence à l'appui et se termine au relâchement (capture en mode pose longue du capteur, pas depuis le flux continu).
  - L'ouverture est mécanique sur l'objectif ; l'appareil ne la connaît pas.
  - Mesure par défaut : pondérée centrale avec protection des hautes lumières (scènes de nuit avec sources lumineuses). Le choix fin revient au constructeur.
- Données EXIF : date et heure (horloge système, réglée au démarrage depuis le module horloge), vitesse, ISO. La focale et l'ouverture sont inconnues et laissées vides.
- **Extinction :** sur demande du microcontrôleur, on termine l'écriture en cours, on synchronise, on confirme, puis on s'arrête.
- **Cadence :** au moins une photo par seconde en rafale manuelle. Une file d'écriture en mémoire évite de bloquer le déclencheur pendant l'écriture du DNG (~24 Mo).

### 7.4 Boîtier

- Fabrication selon l'option A (section 6). La CAO est produite au format STEP/STL, idéalement paramétrique (par exemple CadQuery ou OpenSCAD, versionnés dans ce dépôt) pour itérer facilement.
- Encombrement visé, à confirmer après la première maquette : environ 115 × 70 × 35 mm pour le boîtier, plus 25 à 35 mm d'objectif.
- Implantation de départ, au style télémétrique :
  - objectif décalé d'un côté de la façade ;
  - viseur en haut, du côté opposé à la poignée ;
  - batterie dans la poignée ;
  - Pi Zero 2 W à plat derrière le capteur ;
  - molettes et déclencheur sur le capot supérieur, côté main droite ;
  - levier d'allumage autour du déclencheur ou sur le capot ;
  - trappe SD et USB-C accessibles sans outil.
- La caméra HQ est fixée par ses 4 trous M2,5 (carré de 30 mm) sur un support rigide. Le plan du capteur doit rester parallèle à la façade.
- **Finition :** nylon MJF noir mat, gainage simili-cuir découpé au laser, capot supérieur imprimé (une version aluminium usiné est une évolution possible hors budget v1), molettes métal.
- **Style :** le look exact (proportions, forme du capot, matériaux, gravures) se décide avec la future utilisatrice sur la base de maquettes visuelles, avant la version finale. Deux pistes sont sur la table :
  - **Rétro années 60-70 :** nylon noir, gainage simili-cuir, molettes métal.
  - **Cel-shading** (style bande dessinée, façon jeu Borderlands, comme sur certaines voitures ou certains casques) : aplats de couleur, ombres peintes et contours noirs épais. Cette piste a deux conséquences sur la CAO. D'abord, des formes à arêtes et facettes nettes, pour que les contours suivent des arêtes réelles. Ensuite, des contours modélisés comme de fines rainures, remplies de peinture noire puis essuyées : les traits restent nets et résistent à l'usure d'un appareil transporté tous les jours dans un sac. Il faut alors une impression en matière claire peignable (nylon naturel ou résine), une peinture des aplats et un vernis dur mat. Prévoir 20 à 40 € de peinture et de vernis, compensés par l'absence de simili-cuir.
  - La piste doit être choisie avant la CAO finale du boîtier (étape 5). Elle n'a aucune influence sur les étapes 1 à 4.

### 7.5 Budget prévisionnel

| Poste | Estimation |
|---|---|
| Pi Zero 2 W (au prix Amazon actuel) | ~50 € |
| Caméra HQ + nappe | ~60 € |
| 2 objectifs CS | 60–100 € |
| Batterie, charge USB-C, alimentation 5 V, microcontrôleur | ~35 € |
| 4 commutateurs rotatifs (dont un 16 positions) + molettes métal | ~100–120 € |
| Viseur récupéré | 20–30 € |
| Déclencheur, levier, LED, microSD, visserie, fils, inserts | ~30 € |
| Module horloge DS3231 + pile CR1220 | ~5 € |
| Impressions d'essai (2 à 4) | 40–80 € |
| Impression finale MJF + simili-cuir | 50–70 € |
| **Total estimé** | **~450–580 €** |

Le budget dépasse probablement le plafond de 500 € depuis l'ajout de la molette de correction et du commutateur 16 positions (estimation). Marges de manœuvre : un seul objectif au départ, le fablab pour les essais, des molettes plus simples, ou des molettes métal achetées sans gravure (valeurs gravées sur le capot imprimé).

## 8. Ordre de réalisation (risques d'abord)

1. **Prouver le démarrage rapide et la capture.** Acheter seulement le Pi, la caméra HQ et un objectif. Construire l'image minimale, mesurer le démarrage et la latence de déclenchement, produire un DNG correct. Si on n'atteint pas 5 s, revoir l'approche avant d'acheter le reste.
2. Microcontrôleur et alimentation : extinction propre, lecture des molettes ; module horloge et réglage de l'heure par fichier.
3. Rendu JPEG couleur et N&B ; étalonnage des objectifs et bagues-échelles.
4. Achat du viseur, puis maquette de boîtier en impression d'essai (vérifier que tout rentre et que la prise en main convient).
5. Maquettes visuelles du style avec elle, puis version finale du boîtier, gainage et molettes.

## 9. Ce qui a été décidé, et par qui

**Décidé par le porteur (et sa femme)**
- Pas d'écran, viseur optique, RAW, molettes crantées, objectifs interchangeables, compact.
- Démarrage à froid accepté (quelques secondes), mais il doit être le plus rapide possible.
- Sélecteur réduit à couleur / noir et blanc.
- Boîtier sur mesure au style rétro, plutôt qu'une conversion d'appareil existant. Récupération de pièces sur des appareils cassés acceptée.
- Fabrication option A (impression 3D en ligne).
- Budget 400 à 500 € maximum.
- Pas de flash intégré : griffe pour flash externe uniquement.
- Molette de correction d'exposition (−2 à +2) en v1.
- Molette de vitesse 16 positions, avec 2 s, 4 s et pose B.
- Pas de compteur de vues, de retardateur, de faux levier d'armement ni de mode « 36 vues ».
- Repères d'exposition dans le viseur (LED −/ok/+) : possible en v2 si le besoin se fait sentir.

**Choix faits par Claude (à contester si besoin)**
- Raspberry Pi Zero 2 W + caméra HQ ; abandon du Luckfox, de l'ESP32 et du capteur 1 pouce.
- Deux objectifs (~33 et ~44 mm équivalent), pas de téléobjectif.
- Microcontrôleur de gestion d'alimentation et de lecture des commandes.
- Application en C++ sur libcamera, système Linux minimal sur mesure.
- Courbe N&B qui se durcit avec les ISO (désactivable).
- Valeurs des crans de vitesse et d'ISO.
- Crans de la correction d'exposition par demi-valeur (−2 à +2).
- Pas de Wi-Fi, de flash ni de simulations de pellicule en v1.
- Autonomie visée (3 h allumé, 300 photos) et extinction automatique après 10 min d'inactivité.
- Transfert des photos par USB-C, l'appareil apparaissant comme une clé USB.

**Laissé au constructeur**
- Références exactes des objectifs, du module de charge et du microcontrôleur.
- Mode de fonctionnement continu du capteur, selon les mesures de latence et de consommation.
- Méthode de mesure de l'exposition.
- Outil de CAO paramétrique et outil de construction de l'image Linux.

**À décider plus tard avec elle**
- Style visuel du boîtier (maquettes à l'appui).
- Ordre des positions du collier : OFF · COULEUR · N&B, ou OFF · N&B · COULEUR (son mode préféré à un cran).

## 10. Réponses du porteur et points en suspens

- **Date limite :** aucune. On garde l'ordre « risques d'abord ».
- **Budget :** les 400 à 500 € visent l'appareil. Les petits outils de développement, les frais de port et les pièces de test peuvent s'y ajouter.
- **Ordinateurs :** elle utilise un Mac, et un PC Windows est disponible. Claude fournit l'image système prête à écrire, par exemple avec Raspberry Pi Imager, qui fonctionne sur les deux. La partition photos en mode clé USB doit être lisible nativement par macOS et Windows (exFAT ou FAT32).
- **Logiciel RAW :** probablement Lightroom, **à confirmer**. Les DNG sont validés dans Lightroom, avec darktable en contrôle secondaire.
- **Prise en main :** pas de lunettes, œil droit, droitière. La disposition télémétrique classique convient : viseur en haut à gauche vu de l'arrière, poignée à droite. Le nez se retrouve à côté du boîtier, pas contre l'arrière.
- **Focale principale :** inconnue, **à confirmer**. Astuce : dans Lightroom, le filtre « Métadonnées > Focale » de la Bibliothèque montre les focales qu'elle utilise le plus avec son boîtier actuel. Cela ne bloque pas l'étape 1, qui se fait avec un seul objectif de test (le 6 mm, le moins cher). Le viseur à récupérer doit cadrer selon cette focale principale. **Il faut donc la connaître avant l'achat du viseur (étape 4).**

## 11. Revue de conception indépendante (2026-12-03)

Un relecteur indépendant (regard de designer d'appareils photo) a revu le concept et la maquette. Suites données :

**Appliqué à la maquette** : roue de correction affleurant le capot (valeurs lisibles par-dessus) et à ≥ 3 mm du collier ; languette du collier agrandie ; molettes vitesse et ISO différenciées et mieux espacées ; appui-pouce remonté et en rampe ; ergot de mise au point sur l'objectif ; attaches de dragonne encastrées et avancées ; rebord d'oculaire ; emplacements USB-C et trappe SD ; 4 mm d'air entre la fenêtre du viseur et la ligne du gainage ; planche à l'échelle mise à jour.

**Exigences notées pour la conception finale** :
- Molette de vitesse avec **butées mécaniques** : A à une extrémité, B à l'autre, pour qu'un cran de travers ne fasse jamais passer de A à B, et pour régler « à fond » dans le noir. 16ᵉ position : butée ou 1/2000. Beaucoup de commutateurs codés 16 positions tournent sans fin : vérifier, ou cran sur mesure.
- Objectif : bague d'arrêt serrée sur chaque objectif, pour qu'il s'arrête toujours au même angle (échelle de distances en haut), et **ergot de mise au point** (~6 mm, en bas = hyperfocale).
- Déclencheur : 1 à 1,5 mm de pré-course sur ressort, puis déclenchement sous ≤ 2 N (pas un microrupteur sec), pour ne pas bouger au 1/8 s.
- Objectif et viseur : le coin du champ du viseur passe à ~2 mm du fût. Pas de pare-soleil (ou ≤ 5 mm), et ne pas rapprocher l'objectif du viseur. À tester avec un tube de carton sur la maquette.
- Gravures ≥ 2 mm remplies de blanc ; dans le noir, les butées et les crans comptés font le travail.
- ISO 3200 et 6400 dépassent le gain analogique du capteur (~ISO 2 200) : ce sont des ISO « poussés », c'est-à-dire un éclaircissement numérique (le DNG est le même, seule la balise d'exposition change). À marquer en couleur sur la molette, ou à supprimer.
- Cadrage du 8 mm : le viseur LeBox n'a pas de cadre ; un viseur externe 40 mm dans la griffe est la solution simple.
- Bouchon d'objectif emboîtable fin, attaché par un cordon.

**En attente d'une décision du porteur** : ordre du collier ; LED logée dans un chanfrein de l'arête arrière du capot (même position horizontale, mais visible de dessus) ; style rétro ou cel-shading (le relecteur juge le rétro noir plus cohérent avec l'authenticité et plus discret la nuit) ; épaisseur du boîtier selon la batterie.

### 11.1 Design v2 et implantation intérieure (2026-12-04)

- **Décidé par le porteur :** design v2 « élégance », version noire (capot et semelle aluminium anodisé noir avec chanfreins polis, gainage en retrait, poignée effilée). Boîtier 115 × 66 × 35 mm, bouts arrondis R9. Voir `docs/concepts/elegance/`. Conséquence : le capot doit être usiné CNC (un chanfrein poli n'est pas possible sur de la tôle pliée).
- **Étude d'implantation** (`docs/concepts/interieur/`, script `cad/interieur.py`) : tout le matériel prévu tient, avec ~1 mm de marge aux points serrés. Changements qui en découlent :
  - molettes lues par **capteurs magnétiques AS5600** et crans à bille (les commutateurs rotatifs repérés sont trop gros) ;
  - Pi debout contre le dos, batterie 104050 debout derrière la poignée, électronique d'alimentation devant elle ;
  - carte microSD accessible par une fente sur la tranche côté viseur (au lieu d'une trappe dessous) ; USB-C en bas de la tranche côté poignée ;
  - conditions : bloc viseur ≤ ~20 × 11 mm de section, batterie au format 104050 au plus, module de charge ≤ ~22 × 19 mm.
- Les fixations détaillées se dessinent une fois les pièces reçues et mesurées.
- **Poignée (confirmé par le porteur) :** dans l'appareil final, elle fait partie du corps imprimé en MJF (une seule pièce, pas de pièce collée). Séparée seulement sur les maquettes, pour l'essayer et l'imprimer sans support. Gainage de la poignée : une pièce à part découpée à son contour, car le simili-cuir adhésif épouse mal les formes bombées dans deux directions.

### 11.2 Obturateur électronique (2026-12-04)

Le capteur IMX477 n'a pas d'obturateur mécanique : obturateur électronique déroulant, lecture ligne par ligne en ~90 ms environ en pleine définition (estimation, mesurée par la procédure 6 de l'étape 1). Conséquences et réponses :
- **Sujets rapides et filé** : verticales penchées. Accepté en v1 ; un mode rapide en définition réduite (capteur en 2 × 2, ~3 Mpx, lecture ~3 fois plus rapide) est une option logicielle à évaluer après mesure.
- **Bandes sous les éclairages LED et néon** (fréquent la nuit en ville) : en mode automatique, l'exposition automatique choisit de préférence des durées multiples de 1/100 s (anti-scintillement de libcamera, période 10 ms en Europe). En vitesse manuelle rapide, les bandes restent possibles : c'est à documenter dans la notice.
- **Flash** : il n'éclaire toute l'image que si la pose dure plus longtemps que la lecture, donc vers 1/8 s ou plus lent (déjà noté en section 4). Le Pi déclenche le flash au moment où toutes les lignes sont en pose.
- **Silence total** au déclenchement : un atout pour la photo de rue. Le clic du microrupteur du déclencheur donne le retour au doigt.
- Ajouter un vrai obturateur mécanique (obturateur central récupéré, placé entre l'objectif et le capteur) est écarté pour la v1 : place très réduite (12,5 mm de tirage en monture CS), commande électrique à concevoir, risque élevé. La caméra Raspberry Pi à obturateur global (1,6 Mpx) a une définition trop faible.

### 11.3 Disposition v3 (retours de la porteuse, 2026-12-13)

- Viseur et griffe au milieu, au-dessus de l'objectif ; molettes vitesse (Ø 21) et ISO (Ø 14) à gauche vu de derrière ; roue de correction et déclencheur inchangés à droite.
- Pas de dragonne. Poignée et appui-pouce : à trancher sur la maquette v3, où ils sont amovibles.
- Finition préférée : argent (aluminium anodisé incolore, pour garder la teinte sans traces d'oxydation).
- Voir `docs/concepts/v3/`. L'implantation intérieure reste valide.

### 11.4 Mise au point sans voir l'image (question du 2026-12-13, à trancher)

Le viseur optique montre le cadrage, pas la netteté. Pistes, de la plus simple à la plus lourde :
- **Repères de distance et de profondeur de champ** sur la bague (déjà prévu). Objectif 6 mm, cercle de confusion 0,005 mm : hyperfocale 2,6 m à f/2,8 (net de 1,3 m à l'infini), 3,6 m à f/2 (1,8 m à l'infini), 6 m à f/1,2 (3 m à l'infini). La mise au point à l'estime suffit pour la rue ; le point faible est le sujet proche, la nuit, à pleine ouverture.
- **Témoin de netteté dans le viseur (proposé)** : une petite LED visible au bord du champ du viseur s'allume quand le centre de l'image est net. Le Pi calcule la netteté sur le flux 640 × 480 qui tourne déjà. Coût de quelques euros, consommation négligeable, pas d'écran. À prototyper à l'étape 1 avec la LED de la carte.
- **Viseur électronique** (micro-écran OLED 0,39" et lentille d'oculaire, dans le viseur central de la v3) : montre l'image réelle, agrandissement possible pour la mise au point, plus lumineux la nuit. Contre : c'est un écran, environ 85 à 220 $ le module avec sa carte (annonces, non vérifié), place et consommation à vérifier, charge de calcul en plus pour le Pi. Option si le témoin ne suffit pas.
- **Viseur reflex à miroir : impossible ici.** Le tirage de la monture CS (12,5 mm) ne laisse pas la place d'un miroir, et l'image du capteur (6 × 5 mm) serait minuscule et sombre dans un viseur.

### 11.5 Viseur électronique (décision de principe du porteur, 2026-12-13)

- Le témoin de netteté est écarté. Le porteur accepte un écran **dans l'oculaire** (viseur électronique), pour voir la netteté et la profondeur de champ. Pas d'écran au dos : l'appareil reste « sans écran » de l'extérieur.
- Pièce repérée : micro-écran OLED 0,39" 1024 × 768 avec oculaire déjà monté et carte d'entrée HDMI (par exemple YX Microdisplay HMX039). Module ~50 × 16 × 2 mm, carte HDMI ~37,5 × 15 mm, consommation de 0,15 à 0,8 W selon les sources (à mesurer). Prix des annonces : environ 85 à 220 $ (non vérifié).
- Il remplace le viseur optique récupéré : plus de parallaxe du tout, image plus lumineuse que la réalité la nuit.
- Fonctions visées : image en direct, loupe ×4 à ×8 au centre (recadrage du flux d'aperçu, la photo reste en pleine définition), surlignage des zones nettes (« focus peaking »). Revoir les photos : non par défaut, pour garder la surprise (à confirmer avec elle).
- Points à mesurer avant de l'adopter :
  1. **Fluidité contre réactivité.** Le capteur ne lit l'image complète qu'environ 10 fois par seconde : l'aperçu serait saccadé. Un mode réduit (2 × 2) monte vers 40 images/s mais il faut rebasculer en pleine définition à l'appui, ce qui ajoute du délai. Piste : un déclencheur sensible au toucher qui rebascule dès que le doigt se pose.
  2. **Autonomie** : quelques dixièmes de watt en plus sur ~1,5 W ; un capteur de proximité à l'oculaire peut éteindre l'écran quand l'œil n'y est pas.
  3. **Démarrage** : l'initialisation de l'affichage peut ajouter du temps.
  4. **Place** : un oculaire est plus volumineux que le bloc du LeBox ; sa position (milieu ou coin) se décide avec la pièce réelle.
- Premier test sans rien acheter de spécial : afficher l'aperçu sur une télé par la sortie mini-HDMI du Pi (adaptateur mini-HDMI vers HDMI nécessaire), et mesurer fluidité, délai et consommation.

### 11.6 Plus de module horloge à pile (décision du porteur, 2026-12-14)

- La porteuse ne tient pas à l'horodatage : le module DS3231 et sa pile CR1220 sont retirés (remplace la partie « Horloge » de 7.2).
- L'heure est gardée sans pièce de plus par le microcontrôleur, qui reste alimenté par la batterie même appareil éteint (horloge interne du RP2040) ; il la transmet au Pi au démarrage. Elle n'est perdue que si la batterie se vide complètement ou est débranchée.
- Dans ce cas, l'appareil repart de la dernière heure enregistrée sur la carte : les dates sont fausses, mais les photos restent dans l'ordre (le nom des fichiers, PT_00001, PT_00002…, ne dépend pas de l'heure).
- Le réglage de l'heure par le fichier `HEURE` reste possible, pour qui voudrait des dates justes.

### 11.7 Viseur électronique fluide (exigence du porteur, 2026-12-14)

- Exigence : un aperçu à 30 images/s au moins ; 10 images/s est jugé trop saccadé.
- Le capteur IMX477 sur un Pi (2 voies CSI) donne 10 images/s en pleine définition, 40 images/s en 2028 × 1520 (2 × 2), 50 en 2028 × 1080, 120 en 1332 × 990. L'aperçu fluide impose donc un mode réduit pendant la visée.
- Trois voies, à départager par la mesure à l'étape 1 :
  1. **Visée en mode réduit (40 img/s), bascule en pleine définition à l'appui.** Même matériel. Inconnue : la durée de la bascule sur le Pi Zero 2 W ; si elle dépasse ~0,2 s, le délai au déclenchement devient gênant pour la rue. Atténuation : déclencheur sensible au toucher qui bascule dès que le doigt se pose.
  2. **Tout en mode réduit : photos de 3 Mpx**, fluides et instantanées, moins de bruit la nuit (pixels regroupés) mais définition limitée.
  3. **Changer de plateforme** (Pi 5 ou Compute Module 5, connecteur 4 voies) avec un capteur plus rapide et plus grand : IMX585 (8 Mpx, 1/1,2", ~30 img/s en pleine définition d'après une source, à vérifier, carte StarlightEye plus vendue) ou IMX283 (20 Mpx, 1", ~18 img/s seulement). Conséquences estimées : 4 à 6 W au lieu de ~1,5 W, batterie 3 à 4 fois plus grosse, boîtier vers 130 × 75 × 45 mm et ~500 g, refroidissement, nouveaux objectifs, +250 à 450 €.
- Ordre retenu : mesurer la voie 1 sur le matériel de l'étape 1 avant toute décision d'achat.

### 11.8 Heure sans pile, correction de 11.6 (2026-12-14)

- Garder l'heure avec l'horloge interne du RP2040 oblige à le laisser tourner à l'arrêt : environ 1 à 2 mA (estimation, avec le régulateur et la LED de la carte RP2040-Zero), soit une batterie de 2 400 mAh vide en un à trois mois dans un tiroir. En veille profonde, il consomme beaucoup moins, mais son horloge s'arrête.
- Proposition : RP2040 en veille profonde, réveillé par le collier ; heure gardée par une puce RV-3028-C7 (~45 nA) alimentée directement par la batterie principale. Aucune pile bouton, conformément à 11.6.
- Charge et 5 V : avec le viseur électronique, la pointe est estimée à 1 à 1,2 A sous 5 V ; les cartes limitées à 1 A (PowerBoost 1000C, bq25185) sont écartées. Candidats : module IP5306 (2,4 A, à tester au branchement du câble) ou Waveshare UPS HAT (C). Détail dans `docs/etape2/nomenclature.md`.
- Le viseur électronique (oculaire estimé à 18–24 mm de diamètre) ne tient probablement pas dans la bande du capot au-dessus de la caméra (~11 à 14 mm de haut). Position à trancher avec le plan mécanique du vendeur.

### 11.9 Simplifications (décisions du porteur, 2026-12-14)

- **Bosse de viseur acceptée** sur le capot si l'oculaire du viseur électronique ne tient pas dans la bande. Forme à dessiner avec le plan mécanique du vendeur.
- **Plus d'heure du tout** (remplace 11.6 et 11.8) : ni module horloge, ni puce RV-3028, ni RP2040 qui tourne pour l'heure. Le Pi repart de la dernière heure enregistrée sur la carte : dates fausses, photos dans l'ordre. Le RP2040 reste en veille profonde à l'arrêt, uniquement pour l'extinction propre (attendre la fin de l'écriture de la photo avant de couper le Pi) ; consommation à l'arrêt estimée à quelques centaines de µA. Le fichier `HEURE` reste possible en option logicielle, sans matériel.
- **Mode clé USB automatique :** brancher le câble suffit, même appareil éteint. Le RP2040 voit le 5 V du câble, allume le Pi, qui démarre directement en mode clé USB (environ 5 à 10 s, estimation, avant que le disque apparaisse sur l'ordinateur). Débrancher après éjection éteint le Pi. Collier sur ON pendant le branchement : l'appareil passe aussi en mode clé USB (on ne photographie pas branché, cf. 7.x).
- **Déclencheur fileté, comme sur les argentiques** (révisé le même jour, la porteuse ne voulait pas d'un bouton en caoutchouc, ce qui n'en est pas un) : bouton métal usiné (accent rouge) avec un filetage de déclencheur au centre, pour visser un bouton souple du commerce, voire un déclencheur souple à câble. Filetage normalisé par ISO 6053 (conique) : cotes à obtenir (norme ~44 CHF, ou mesure d'un bouton souple acheté) ; à défaut d'usinage possible, intégrer un bouton fileté de récupération ou de rechange.
- **Molettes :** gravées et usinées avec le capot pour une finition homogène ; un bouton alu du commerce (Adafruit 5528) reste une solution de secours pour la vitesse, sans graduations.


### 11.10 Cartes électroniques sur mesure (décision de principe du porteur, 2026-12-14)

- But : supprimer le câblage volant entre modules et placer chaque capteur exactement où la mécanique l'attend.
- Deux cartes, contours tirés de la CAO du boîtier :
  1. **Carte du dessus**, sous le capot : capteurs des molettes centrés sous leurs axes (AS5600 ou Grayhill 94H), déclencheur (Alps SKRN à deux étages ou Omron D2F), capteurs du collier, LED, contact de la griffe et son optocoupleur.
  2. **Carte principale**, contre le Pi : microcontrôleur, charge et 5 V, coupure du Pi, prise USB-C (charge + données), connecteur batterie, liaison au Pi et à la carte du dessus (nappe souple).
- Démarche en deux temps :
  - **Version « liaison »** d'abord : les modules déjà validés (RP2040-Zero, module de charge) sont soudés sur la carte comme des composants. Peu de risque, la carte remplace surtout les fils.
  - **Version intégrée** ensuite, seulement si la place l'exige : puces soudées directement (charge, microcontrôleur). La partie charge de batterie reprend alors à l'identique un schéma de référence du fabricant.
- Préalable : valider chaque fonction avec les modules du commerce (étape 2), puis dessiner les cartes. Fabrication et montage des composants par un service en ligne (JLCPCB ou équivalent), commande passée par le porteur. Prévoir au moins deux tours de fabrication.

### 11.11 Pas de poignée, prise à deux mains (décision de la porteuse, 2026-12-14)

- Ni poignée ni appui-pouce : inutiles sur un appareil petit et léger.
- Prise : une main de chaque côté, pouces dessous, doigts dessus. Conséquences : index droit sur le déclencheur ; doigts de la main gauche sur les molettes vitesse et ISO (cohérent avec la disposition v3) ; dessous lisse et arrondi, sans ouverture sous les pouces (prises sur les tranches, insert de trépied centré) ; roue de correction au dos à juger sur la maquette (le pouce droit doit remonter pour l'atteindre).
