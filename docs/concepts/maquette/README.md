# Maquette de prise en main

> **Remplacée par la maquette v2** (`docs/concepts/maquette-v2/`), au design retenu le 2026-12-04. Les fichiers ci-dessous restent pour mémoire.

Un boîtier **factice**, en une seule pièce pleine, aux dimensions prévues pour l'appareil. Il sert à ce que ta femme le tienne en main et dise ce qui va ou ne va pas (taille, poignée, place des molettes, du déclencheur, du viseur), **avant** de dessiner le vrai boîtier. Les molettes ne tournent pas, rien ne fonctionne.

- **À faire imprimer (3 pièces) :**
  - `maquette-boitier.stl` : le boîtier, sans poignée (l'emplacement de la poignée est gravé en façade) ;
  - `poignee-6mm.stl` : poignée fine (6 mm de relief) ;
  - `poignee-10mm.stl` : poignée épaisse (10 mm de relief).
  Les poignées se fixent sur l'emplacement gravé avec de l'adhésif double face (type mousse de montage) : on compare les deux en main, puis on garde la préférée.
- `maquette.stl` : l'ensemble monté avec la poignée de 10 mm (pour les vues, pas besoin de l'imprimer).
- `maquette.step` : le même modèle, pour le modifier dans un logiciel de CAO.
- `planche.png` et `rendu-*.png` : les vues.
- Source : `cad/maquette.py` (CadQuery). Pour régénérer : `python3 -I cad/maquette.py docs/concepts/maquette`, puis `python3 -I cad/render.py docs/concepts/maquette/maquette.stl docs/concepts/maquette`.

## Dimensions

| | |
|---|---|
| Boîtier | 115 × 70 × 35 mm |
| Avec objectif, déclencheur et attaches | environ 123 × 67 × 77 mm |

Poignée : galbée (section en demi-ellipse), sur presque toute la hauteur, avec un léger creux pour le majeur en haut ; environ 17 mm de place pour les doigts entre la poignée et l'objectif. Arêtes du dessus et du dessous arrondies à 4 mm.

Disposition, vue de derrière (côté photographe) :
- viseur en haut à gauche ;
- poignée à droite ;
- sur le capot, de droite à gauche : déclencheur avec son collier à 3 positions (OFF · COULEUR · N&B), molette de vitesse (la plus grande), molette ISO, puis la griffe au-dessus du viseur (environ 6 mm entre les commandes) ;
- correction d’exposition : roue posée à plat, affleurant le capot dans l’angle arrière droit et dépassant du dos d’environ 2,5 mm ; le pouce la fait défiler de côté, ses valeurs (gravées sur le dessus) se lisent par-dessus ;
- au dos : oculaire avec rebord, LED, appui-pouce en rampe sous la roue ;
- côtés : attaches de dragonne encastrées ; emplacement de l’USB-C gravé sur la tranche côté poignée, trappe SD gravée dessous ;
- objectif : ergot de mise au point (en bas = hyperfocale) ;
- au dos : oculaire du viseur, LED d'état, et un petit appui-pouce en relief juste sous la roue de correction.

## Poids

Je vise un poids proche de celui de l'appareil fini. **Estimation non mesurée : environ 290 à 390 g, probablement autour de 340 g.** Le détail est dans `docs/concepts/produit/README.md` (section « Poids estimé »).

Pour comparer : un Ricoh GR III pèse 257 g et un Fujifilm X100V 478 g.

Plein à 100 %, la maquette pèserait environ 390 g en PLA. Demande un **remplissage d'environ 40 %**, pèse la maquette reçue, puis complète jusqu'à environ 340 g avec des pièces de monnaie collées dans le creux de la poignée (une pièce de 2 € pèse 8,5 g).

## Faire imprimer

- **Le plus simple :** un fablab, ou un service en ligne en FDM PLA (par exemple JLC3DP, rubrique FDM ; ou Craftcloud, qui compare plusieurs imprimeurs). Matière PLA noir ou gris, remplissage 40 %, couches de 0,2 mm. Prix probable : 15 à 30 € port compris (estimation, le devis en ligne donne le vrai prix).
- **Poignées :** à imprimer posées sur leur dos plat, sans support.
- **Orientation conseillée pour le boîtier :** posée sur le dos, l'objectif vers le haut, pour limiter les supports sous les molettes. L'imprimeur s'en charge en général.
- **Délai typique :** une semaine.

## Ce que j'attends en retour

Qu'elle la prenne en main quelques minutes, en situation : la sortir d'un sac, viser, « déclencher », la tenir d'une main. Ensuite, ses remarques en vrac :
- trop grand, trop petit, trop épais ;
- poignée trop marquée ou pas assez ;
- molettes faciles à atteindre ou non ;
- déclencheur bien placé sous l'index ;
- viseur au bon endroit pour son œil droit.

Des photos d'elle tenant la maquette m'aident beaucoup.
