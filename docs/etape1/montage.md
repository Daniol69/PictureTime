# Étape 1 — Montage et mise en route

Il y a trois choses à brancher : la caméra (nappe, sans soudure), le déclencheur et la LED (soudés), et l'adaptateur série pour le dépannage (soudé ou en fils dupont). Compte une heure.

## 1. Repérer les broches

Le Pi Zero 2 W a 40 pastilles percées, en deux rangées. Pose la carte **composants vers toi, la fente microSD à gauche**. La pastille **1** est celle qui a un contour **carré**, en haut à gauche de la double rangée. Les numéros vont de 1 à 40, en zigzag :

```
   rangée du haut (bord de la carte) : 2   4   6   8  10  12  14 ...
   rangée du bas                    : 1   3   5   7   9  11  13 ...
                                      ^ pastille carrée
```

On n'utilise que les broches 1 à 14 :

```
 Broche  Fonction             On y branche
 ------  -------------------  -----------------------------------------
   6     Masse (GND)          adaptateur série : GND
   8     GPIO14 (TX)          adaptateur série : RX   (croisé !)
   9     Masse (GND)          déclencheur : patte 2
  10     GPIO15 (RX)          adaptateur série : TX   (croisé !)
  11     GPIO17               déclencheur : patte 1
  13     GPIO27               résistance 330 Ω -> patte longue (+) de la LED
  14     Masse (GND)          patte courte (-) de la LED
```

Ne branche **rien** sur les broches 2 et 4 (5 V). Un fil en 5 V sur une broche GPIO détruit le Pi.

## 2. Brancher la caméra

Avec le kit Arducam, utilise la **nappe de 30 cm à 22 broches des deux côtés** (les deux bouts étroits). La nappe 22→15 broches ne sert pas.

1. Sur la caméra, soulève doucement le petit verrou du connecteur.
2. Glisse un bout de la nappe, **contacts métalliques tournés vers le circuit de la caméra**, jusqu'au fond. Rabaisse le verrou.
3. Sur le Pi Zero, tire doucement le petit verrou du connecteur caméra (au bout de la carte, à l'opposé de la fente microSD).
4. Glisse l'autre bout, **contacts métalliques tournés vers la carte du Pi**. Repousse le verrou.
5. Si une bague « C vers CS » est vissée sur la caméra, retire-la, puis visse l'objectif 6 mm. Ouvre son diaphragme (bague vers la plus petite valeur f/).

Toujours **débrancher l'alimentation** avant de toucher à la nappe. Si la caméra n'est pas détectée au premier démarrage, la cause la plus fréquente est une nappe à l'envers à l'un des deux bouts : éteins, retourne ce bout, réessaie.

## 3. Souder le déclencheur et la LED

Tu as l'habitude, juste quelques précautions propres au Pi :
- Pas plus de 2 à 3 secondes de chauffe par pastille. Les pastilles sont petites et proches les unes des autres : vérifie qu'aucun pont de soudure ne relie deux broches voisines.
- Fils de 10 à 15 cm. On raccourcira à l'intégration dans le boîtier.

Le câblage :
- **Déclencheur :** une patte à la broche **11**, l'autre à la broche **9**. Sur un bouton à 4 pattes, prends deux pattes **en diagonale** pour être sûr qu'elles ne sont pas reliées en permanence. Pas de résistance : le Pi a la sienne en interne.
- **LED :** broche **13** → résistance **330 Ω** → patte **longue** de la LED. Patte **courte** → broche **14**. Gaine thermorétractable sur la résistance.

## 4. Brancher l'adaptateur série (dépannage)

1. Mets le cavalier de l'adaptateur sur **3,3 V** (« 3V3 »), surtout pas sur 5 V.
2. Trois fils seulement, **jamais le fil VCC/3V3/5V** de l'adaptateur :
   - GND de l'adaptateur → broche **6**
   - RX de l'adaptateur → broche **8** (TX du Pi)
   - TX de l'adaptateur → broche **10** (RX du Pi)
   - Les fils sont **croisés** : ce que l'un émet (TX), l'autre le reçoit (RX).
3. **D'abord**, souder un morceau de barrette mâle de 3 broches dans les trous 6, 8 et 10 (alignés sur la rangée du bord de la carte) : le Pi sans connecteurs n'a que des trous, et les fils dupont femelle-femelle ont besoin de broches mâles des deux côtés. L'adaptateur a en général déjà ses broches mâles.

## 5. Préparer le PC (Windows)

1. **Pilote de l'adaptateur :** branche-le en USB. S'il n'apparaît pas tout seul, installe le pilote « CP210x » (Silicon Labs) ou « FTDI VCP » selon la puce.
2. **Trouver son port :** clic droit sur Démarrer → Gestionnaire de périphériques → « Ports (COM et LPT) ». Note le numéro (ex. COM5).
3. **PuTTY** (gratuit, putty.org) : type de connexion **Serial**, ligne `COM5` (ton numéro), vitesse **115200**. Clique Open. La fenêtre noire affichera les messages de l'appareil.
4. **Raspberry Pi Imager** (gratuit, raspberrypi.com/software).

## 6. Écrire le système sur la carte

1. Je t'envoie un fichier `picturetime-zero2w.img.xz`. Ne le décompresse pas.
2. Dans Raspberry Pi Imager : « Choisir le modèle » → Raspberry Pi Zero 2 W ; « Choisir l'OS » → tout en bas, **« Utiliser une image personnalisée »** → le fichier ; « Choisir le stockage » → la carte microSD.
3. Si Imager propose de « personnaliser les réglages de l'OS » : réponds **Non**. Ces réglages ne s'appliquent pas à notre système.
4. Écrire, attendre la vérification, éjecter.

> **Important :** quand tu insères cette carte dans un PC Windows, une fenêtre propose de **formater** un disque illisible. Il faut **toujours cliquer sur Annuler**. C'est la partition système de l'appareil : Windows ne sait pas la lire, mais elle est normale. Les photos sont sur le disque nommé **PHOTOS**, lisible sur Windows et Mac.

## 7. Premier allumage

1. Carte dans le Pi, adaptateur série branché, PuTTY ouvert.
2. Branche l'alimentation via le câble à interrupteur, puis allume.
3. Au **tout premier** démarrage, l'appareil crée la partition PHOTOS, ce qui prend quelques secondes de plus. PuTTY affiche des messages.
4. La LED s'allume **fixe** : l'appareil est prêt. Appuie sur le déclencheur : la LED clignote pendant l'écriture.

Ensuite, suis `docs/etape1/mesures.md` (je te l'enverrai avec le système).

## En cas de problème

| Symptôme | Cause probable |
|---|---|
| Rien dans PuTTY | TX et RX inversés, mauvais port COM, mauvaise vitesse (doit être 115200). |
| Caractères bizarres dans PuTTY | Mauvaise vitesse. |
| La LED ne s'allume jamais | LED à l'envers (pattes longue/courte), ou caméra non détectée. Envoie-moi ce qu'affiche PuTTY. |
| La LED clignote très vite (erreur) | Carte pleine ou erreur d'écriture. Envoie-moi `picturetime.log` (sur PHOTOS). |
| Photos floues | Bague de mise au point de l'objectif. Tourne-la en visant un objet lointain. |
