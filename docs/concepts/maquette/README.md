# Maquette de prise en main

Un boîtier **factice**, en une seule pièce pleine, aux dimensions prévues pour l'appareil. Il sert à ce que ta femme le tienne en main et dise ce qui va ou ne va pas (taille, poignée, place des molettes, du déclencheur, du viseur), **avant** de dessiner le vrai boîtier. Les molettes ne tournent pas, rien ne fonctionne.

- `maquette.stl` : le fichier à faire imprimer.
- `maquette.step` : le même modèle, pour le modifier dans un logiciel de CAO.
- `planche.png` et `rendu-*.png` : les vues.
- Source : `cad/maquette.py` (CadQuery). Pour régénérer : `python3 -I cad/maquette.py docs/concepts/maquette`, puis `python3 -I cad/render.py docs/concepts/maquette/maquette.stl docs/concepts/maquette`.

## Dimensions

| | |
|---|---|
| Boîtier | 115 × 70 × 35 mm |
| Avec objectif, déclencheur et attaches | environ 123 × 67 × 77 mm |

Disposition, vue de derrière (côté photographe) :
- viseur en haut à gauche ;
- poignée à droite ;
- sur le capot, de droite à gauche : déclencheur avec son collier à 3 positions (OFF · COULEUR · N&B), molette de vitesse (la plus grande), molette ISO, puis la griffe au-dessus du viseur (environ 6 mm entre les commandes) ;
- correction d’exposition : roue encastrée dans le dos, en haut à droite, qui dépasse d’environ 2,5 mm sous le pouce (valeurs gravées sur sa tranche) ;
- au dos : oculaire du viseur, LED d'état, et un petit appui-pouce en relief juste sous la roue de correction.

## Poids

Je vise un poids proche de celui de l'appareil fini. **Estimation non mesurée : 250 à 300 g.** Le détail :

| Élément | Poids estimé |
|---|---|
| Objectif 6 mm | ~53 g |
| Batterie | ~45 g |
| Caméra HQ | ~30 g |
| Viseur | ~25 g |
| Molettes métal | ~20 g |
| Coque en nylon | ~70 g |
| Divers | ~30 g |

Pour comparer : un Ricoh GR III pèse 257 g et un Fujifilm X100V 478 g.

Plein à 100 %, la maquette pèserait environ 390 g en PLA, trop lourd. Demande donc un **remplissage d'environ 40 %**, et ajuste avec quelques pièces de monnaie collées dans le creux de la poignée si elle paraît trop légère.

## Faire imprimer

- **Le plus simple :** un fablab, ou un service en ligne en FDM PLA (par exemple JLC3DP, rubrique FDM ; ou Craftcloud, qui compare plusieurs imprimeurs). Matière PLA noir ou gris, remplissage 40 %, couches de 0,2 mm. Prix probable : 15 à 30 € port compris (estimation, le devis en ligne donne le vrai prix).
- **Orientation conseillée :** posée sur le dos, l'objectif vers le haut, pour limiter les supports sous les molettes. L'imprimeur s'en charge en général.
- **Délai typique :** une semaine.

## Ce que j'attends en retour

Qu'elle la prenne en main quelques minutes, en situation : la sortir d'un sac, viser, « déclencher », la tenir d'une main. Ensuite, ses remarques en vrac :
- trop grand, trop petit, trop épais ;
- poignée trop marquée ou pas assez ;
- molettes faciles à atteindre ou non ;
- déclencheur bien placé sous l'index ;
- viseur au bon endroit pour son œil droit.

Des photos d'elle tenant la maquette m'aident beaucoup.
