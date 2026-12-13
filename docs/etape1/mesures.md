# Étape 1 — Mesures sur l'appareil

Ces mesures disent si l'approche tient la route **avant** d'acheter le reste. Prends ton temps et note tout, même ce qui te paraît bizarre. Tu me renvoies ensuite les fichiers listés à la fin de chaque procédure.

Préalable : le montage de `montage.md` est fait, la carte est écrite avec l'image que je t'ai envoyée.

## Les fichiers que l'appareil écrit tout seul

Sur le disque **PHOTOS** (quand tu mets la carte dans ton PC ou ton Mac) :

| Fichier | Contenu |
|---|---|
| `DCIM/PT_00001.DNG`, … | Les photos RAW. |
| `boot.log` | Une ligne par démarrage : `app_start_s` = instant où le programme démarre, `ready_s` = instant où l'appareil est prêt. Les deux sont comptés depuis le démarrage du noyau Linux, donc sans les ~1 à 1,5 s du micrologiciel du Pi qui passe avant. |
| `latency.csv` | Une ligne par photo : instant de l'appui, instant de la prise, **délai en millisecondes** (`latency_ms`), vitesse, gains, temps d'écriture. |
| `picturetime.log` | Messages du programme : erreurs, température du processeur toutes les minutes. |
| `picturetime.conf` | **À créer toi-même** quand une procédure le demande (fichier texte). |

Pour changer les réglages, crée ou modifie `picturetime.conf` à la racine du disque PHOTOS (Bloc-notes suffit), par exemple :

```
shutter = 1/125
iso = auto
mode = color
```

Valeurs possibles : `shutter` = `auto`, `1/1000`, `1/500`, `1/250`, `1/125`, `1/60`, `1/30`, `1/15`, `1/8`, `1/4`, `1/2`, `1` ; `iso` = `auto`, `100`, `200`, `400`, `800`, `1600`, `3200`, `6400` ; `preview` = `auto` (aperçu si un écran est branché) ou `off`. Le fichier est lu à chaque démarrage.

> Rappel : quand tu mets la carte dans le PC, Windows propose de formater un disque. **Toujours Annuler.**
> Avant de retirer la carte de l'appareil : coupe le courant **quand la LED est fixe** (pas pendant qu'elle clignote).

## Procédure 1 — Premier démarrage

1. Carte dans le Pi, adaptateur série branché, PuTTY ouvert (115200 bauds).
2. Allume avec l'interrupteur du câble.
3. Au tout premier démarrage, PuTTY doit afficher `firstboot: creating PHOTOS partition`. Ça prend quelques secondes de plus.
4. Attends que la LED s'allume **fixe**. Si elle ne s'allume pas au bout d'une minute, copie tout le texte de PuTTY (clic droit sur la barre de titre → Copy All to Clipboard) et envoie-le-moi.
5. Appuie une fois sur le déclencheur : la LED clignote, puis redevient fixe.
6. Éteins (LED fixe), mets la carte dans le PC : le disque PHOTOS doit contenir `DCIM/PT_00001.DNG`.

**À m'envoyer :** le texte PuTTY du premier démarrage.

## Procédure 2 — Temps de démarrage

1. Pose le téléphone pour qu'il filme **à la fois** l'interrupteur du câble et la LED. Mode **ralenti** (240 images par seconde si possible ; sinon 120).
2. Lance l'enregistrement, bascule l'interrupteur sur ON, attends la LED fixe, arrête l'enregistrement.
3. Éteins, attends 5 secondes. Recommence : **5 démarrages** au total.
4. Pour chaque vidéo, avance image par image (sur ordinateur, VLC : touche `E`) et note le numéro d'image de l'appui sur l'interrupteur et celui de l'allumage de la LED. Temps = (écart d'images) ÷ (images par seconde). Si c'est trop pénible, envoie-moi les vidéos.

**À m'envoyer :** les 5 temps (ou les vidéos) et `boot.log`.

## Procédure 3 — Délai au déclenchement et cadence

Pour chaque série, modifie `picturetime.conf`, remets la carte, rallume.

| Série | Réglages | Où | Combien |
|---|---|---|---|
| A | `shutter = 1/125`, `iso = auto` | lumière du jour ou pièce bien éclairée | 20 appuis espacés (une seconde entre chaque) |
| B | `shutter = 1/30`, `iso = 1600` | pièce sombre | 20 appuis espacés |
| C | `shutter = 1/4`, `iso = auto` | n'importe où | 10 appuis espacés (sert à vérifier un détail technique) |
| D | `shutter = auto`, `iso = auto` | n'importe où | 10 appuis **aussi vite que possible** |

Après la série D : vérifie que tu as bien 10 nouvelles photos (aucune perdue).

**À m'envoyer :** `latency.csv` et `picturetime.log`.

## Procédure 4 — Les photos RAW et la coupure de courant

1. Prends 3 photos de jour et 3 de nuit (réglages `auto` / `auto`), mise au point réglée sur la bague de l'objectif.
2. Ouvre-les dans Lightroom (ou darktable, gratuit). Note : message d'erreur ou pas ? Couleurs plausibles ? Dominante rose ou verte ? La balance des blancs « Telle quelle » est-elle correcte ?
3. **Coupure :** déclenche une rafale (série D) et coupe le courant **pendant que la LED clignote**. Mets la carte dans le PC : le disque PHOTOS s'ouvre-t-il ? Les photos d'avant la rafale s'ouvrent-elles ?

**À m'envoyer :** une photo de jour et une de nuit (les DNG), et tes remarques.

## Procédure 5 — Consommation et chaleur

1. Branche le wattmètre USB entre l'alimentation et le câble du Pi.
2. Allume, attends la LED fixe, puis 5 minutes sans toucher : note la puissance (W) ou la tension et l'intensité.
3. Fais une rafale de 10 photos en regardant le wattmètre : note la valeur maximale.
4. Laisse allumé 15 minutes au total, puis éteins : `picturetime.log` contient la température.

**À m'envoyer :** les valeurs du wattmètre et `picturetime.log`.

## Procédure 6 — Obturateur électronique : déformation et bandes sous les lampes

Le capteur n'a pas d'obturateur mécanique : il lit l'image ligne par ligne, de haut en bas (« obturateur déroulant »). Deux effets à mesurer :

1. **Déformation des sujets rapides.** Réglages `shutter = 1/1000`, `iso = auto`. Photographie un ventilateur qui tourne, de face, puis une voiture qui passe à 20–30 km/h, appareil immobile, 3 photos de chaque. Les pales ou les verticales de la voiture paraîtront penchées : plus elles penchent, plus la lecture est lente.
2. **Bandes sous les éclairages artificiels.** Le soir, sous un éclairage LED ou une enseigne au néon, avec `shutter = 1/1000`, puis `1/250`, puis `1/100`, puis `1/50`, même cadrage, 2 photos par réglage. Des bandes horizontales claires et sombres peuvent apparaître aux vitesses rapides et disparaître à 1/100 et 1/50.

**À m'envoyer :** les DNG de ces photos (ou au moins 2 de chaque série).

## Procédure 7 — Aperçu en direct sur une télé (avant d'acheter le viseur électronique)

Le programme affiche l'image de la caméra en direct sur un écran branché sur la sortie mini-HDMI du Pi, comme le fera plus tard le micro-écran de l'oculaire.

**Il faut :** un adaptateur ou câble **mini-HDMI vers HDMI** (absent du panier, quelques euros) et une télé ou un écran HDMI.

1. Branche l'écran **avant** d'allumer : l'appareil ne cherche l'écran qu'au démarrage.
2. Allume. L'image doit apparaître en direct, à peu près quand la LED passe à « prête ». Dans `picturetime.log`, une ligne dit `preview: 1920x1080 on /dev/dri/card0` (taille selon l'écran), ou `preview: off (...)` avec la raison.
3. **Fluidité** : passe la main devant l'objectif. Note si c'est fluide, un peu saccadé ou très saccadé.
4. **Retard de l'image** : fais filmer par la caméra un chronomètre au centième sur ton téléphone, puis prends avec un autre téléphone une photo où l'on voit à la fois le téléphone-chronomètre et la télé. L'écart entre les deux chiffres est le retard de l'aperçu. Trois fois.
5. Refais la **procédure 3** (délai au déclenchement, séries A et B) avec l'écran branché, pour voir si l'aperçu ralentit le déclenchement.
6. **Consommation** : note le wattmètre écran branché, puis écran débranché (redémarrer entre les deux).
7. Pour couper l'aperçu sans débrancher : ajoute `preview = off` dans `picturetime.conf`.

**À m'envoyer :** `picturetime.log`, `latency.csv`, `boot.log`, les photos du chronomètre, les valeurs du wattmètre et ton impression de fluidité.

## Résultats (je remplis ce tableau avec ce que tu m'envoies)

| Mesure | Critère | Résultat | OK ? |
|---|---|---|---|
| Démarrage, moyenne sur 5 | ≤ 5 s (cible 3 s) | | |
| Décomposition : micrologiciel / noyau / programme | — | | |
| Délai au déclenchement, percentile 95 (séries A et B) | < 150 ms | | |
| Cadence | ≥ 1 photo/s sur 10 appuis, aucune photo manquante | | |
| DNG | s'ouvrent sans erreur, couleurs plausibles | | |
| Coupure pendant l'écriture | aucune photo antérieure perdue, disque lisible | | |
| Consommation au repos | relevée (1 à 1,5 W attendus, estimation) | | |
| Consommation en rafale | relevée | | |
| Température après 15 min | relevée | | |
| Durée de lecture du capteur (déformation) | relevée (~90 ms attendus en pleine définition, estimation) | | |
| Bandes sous LED / néon | vitesses touchées relevées | | |
| Aperçu : fluidité | impression notée | | |
| Aperçu : retard de l'image | relevé (≤ 100 ms souhaité, estimation) | | |
| Aperçu : effet sur le délai au déclenchement et la consommation | relevé | | |

### Paliers d'optimisation du démarrage

| Palier | Changement | Démarrage moyen | Remarque |
|---|---|---|---|
| Base | image de départ, non optimisée | | |
| A | micrologiciel et ligne de commande | | |
| B | pilotes intégrés au noyau, démarrage direct du programme | | |
| C | (si nécessaire) | | |

## Verdict

(à remplir à la fin de l'étape : GO / NO-GO, chiffré)
