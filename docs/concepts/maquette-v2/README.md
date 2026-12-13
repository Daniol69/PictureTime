# Maquette de prise en main, v2 (design « élégance », tout noir)

> **Remplacée par la maquette v3** (`docs/concepts/maquette-v3/`), disposition retenue le 2026-12-13.

Remplace la maquette de `docs/concepts/maquette/` (ancien design 115 × 70). Même usage : sentir la forme, la taille et le poids en main, rien ne fonctionne.

| Fichier | Contenu |
|---|---|
| `maquette-v2-boitier.stl` | Boîtier avec objectif, molettes, déclencheur, griffe (une seule pièce) |
| `maquette-v2-poignee.stl` | Poignée effilée, à coller sur la façade (adhésif double face) |
| `maquette-v2.step` | Le tout assemblé, pour un service d'impression qui préfère le STEP |

Dimensions : 115 × 66 × 35 mm (boîtier), 74 mm de haut molettes comprises, objectif ~30 mm devant.

## Deux façons de l'imprimer

| | Version pleine | Version avec lest (moins chère) |
|---|---|---|
| Fichiers | `maquette-v2-boitier.stl` + `maquette-v2-poignee.stl` | `maquette-v2-boitier-lest.stl` + `maquette-v2-poignee.stl` |
| Remplissage | 100 % | 20 % |
| Plastique | ~350 g de PLA | ~100 g de PLA (estimation) |
| Durée d'impression | ~10 à 15 h (estimation) | ~4 à 6 h (estimation) |
| Poids final | ~350 g directement | ~100 g + lest |

**Version avec lest :** un logement ouvert dessous (82 × 25 × 35 mm) se remplit de rondelles en acier M10 (Ø 20 mm, ~4 g pièce ; une soixantaine pour ~250 g, quelques euros en magasin de bricolage), puis se ferme avec du ruban adhésif. On ajuste le poids à volonté. C'est la version à choisir si l'impression est payée au temps ou au poids, ou si le fablab limite la durée des impressions.

## Réglages d'impression

- FDM, PLA noir (ou n'importe quelle couleur : c'est une maquette), couches de 0,2 mm, 3 périmètres.
- **Boîtier posé sur sa semelle.** L'objectif dépasse de 30 mm à l'avant : activer les **supports « sur le plateau uniquement »**. Le plafond du logement de lest (25 mm de portée) s'imprime en pont, sans support.
- **Poignée posée sur son dos plat**, sans support. Elle se colle sur la façade avec de l'adhésif double face (sur la maquette seulement : dans l'appareil final, elle fait partie du corps).

## Ce qu'il faut regarder en main

- La poignée plus courte (elle s'arrête sous le capot) : est-ce que le majeur se cale bien dessous ?
- La hauteur de 66 mm : est-ce que l'auriculaire trouve sa place sous l'appareil ?
- La roue de correction et l'appui-pouce au dos.
