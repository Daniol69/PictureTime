# Coque d'essai : première impression, pour y monter le vrai matériel

> **Remplacée le 2026-12-15 par `docs/concepts/coque-v1/`** (pièces de la v1 choisies le 14 décembre). Ne pas imprimer celle-ci : deux plots du Pi et deux languettes du dos entrent dans la paroi.

C'est la v3 en coque creuse, avec un dos amovible. Elle reçoit les pièces réelles : on vérifie qu'elles tiennent, on branche, on fait des photos avec, et on la prend en main avec le vrai poids des pièces.

| Fichier | Contenu |
|---|---|
| `coque-corps.stl` | Le corps, ouvert à l'arrière : façade, côtés, capot avec les molettes factices, semelle |
| `coque-dos.stl` | Le dos amovible : oculaire, roue de correction, appui-pouce, et les 4 plots du Pi |
| `coque-poignee.stl` | La poignée, à coller ou non sur la façade, pour essayer avec et sans |
| `coque.step` | L'ensemble, pour un service d'impression |

Rendus : `coque-corps-ouvert.png` (le corps vu de derrière, avec les pièces en couleur) et `coque-dos-interieur.png` (le dos vu de l'intérieur, avec le Pi).

## D'où viennent les cotes

- **Caméra et objectif** : le modèle 3D d'Arducam (fichier UC-517, kit B0240). Carte de 38 × 38 mm, 4 trous M2 espacés de 34 mm (en lumières de ± 0,5 mm), support d'objectif carré de 29 mm et 12,5 mm de haut, connecteur à l'arrière, objectif de 30 mm de diamètre qui dépasse de 29,5 mm devant le support.
- **Raspberry Pi Zero 2 W** : le plan officiel (`docs/etape1/plans/`). Carte de 65 × 30 mm, 4 trous M2,5 à 3,5 mm des bords, ports sur un grand côté.
- **Batterie** : son format (104050 : 10 × 40 × 50 mm). Elle n'est pas encore achetée : son logement est réservé, tenu par deux petites nervures.
- Pas encore de place pour le viseur électronique, la charge USB-C ni le circuit des molettes : ces pièces ne sont pas choisies. Leurs volumes restent libres (voir `docs/concepts/interieur/`).

## Ce qu'elle permet

- **Caméra** vissée sur 4 plots derrière la façade, l'objectif sortant par le trou de façade.
- **Pi** vissé sur 4 plots du dos amovible, face composants vers le dos.
- **Ouvertures** : trous sous l'appareil pour brancher le mini-HDMI (aperçu sur la télé) et l'alimentation micro-USB du Pi ; fente de la carte microSD sur la tranche côté viseur ; emplacement de la prise USB-C côté poignée.
- **Dos** tenu par 4 languettes qui s'emboîtent ; un morceau de ruban adhésif suffit pour un essai.

## Avant d'imprimer : à vérifier sur les pièces (pied à coulisse)

1. **La hauteur du support d'objectif** de la caméra : 12,5 mm attendus.
2. **L'écartement des trous** de la caméra : 34 mm attendus d'axe en axe.
3. **Les deux vis de blocage de l'objectif** (molettes sur le côté de l'objectif) : elles dépassent de 6 mm et toucheraient la façade. Les dévisser et les mettre de côté.

Un pied à coulisse numérique coûte 15 à 25 € et servira pour toute la suite. Si une cote diffère, je corrige le modèle en deux minutes avant l'impression.

## Visserie et impression

- 4 vis **M2 × 6** pour la caméra, 4 vis **M2,5 × 6** pour le Pi. Elles se taraudent directement dans le plastique (avant-trous prévus).
- PLA, couches de 0,2 mm, 3 périmètres, remplissage 20 %. Corps posé sur sa semelle, supports activés (sous le plafond du capot et autour de la façade). Dos posé sur sa face extérieure, supports sous l'oculaire, l'appui-pouce et la roue.
- Poids : ~80 g de plastique ; avec caméra, objectif et Pi, environ 165 g (estimation), et ~210 g une fois la batterie en place.
