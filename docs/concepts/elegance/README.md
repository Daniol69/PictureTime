# Étude « élégance » : version v2 du design

**Retenue le 2026-12-04 en version noire** (capot et semelle anodisés noirs, chanfreins polis). Maquette à imprimer : `docs/concepts/maquette-v2/`.

Le modèle actuel paraît un peu « bloc ». Cette étude cherche ce qui donne de la finesse aux compacts réputés élégants, et l'applique à notre modèle **sans ajouter de fonction ni de faux détail**.

Planche comparative : `elegance-planche.png` (actuel, v2 argent, v2 noir ; mêmes vues, même échelle).
Pour régénérer : `python3 -I cad/elegance.py docs/concepts/elegance`.

## Ce que disent les références

| Appareil | Largeur × hauteur × épaisseur | Rapport L/H |
|---|---|---|
| Leica M6 | 138 × 77 × 33,5 mm | 1,79 |
| Contax T2 | 119 × 66 × 33 mm | 1,80 |
| Ricoh GR III | 109 × 62 × 33 mm (26,5 mm hors objectif) | 1,77 |
| Olympus 35 RC | 110 × 70 × 50 mm | 1,57 |
| **PictureTime actuel** | **115 × 70 × 35 mm** | **1,64** |
| **PictureTime v2** | **115 × 66 × 35 mm** | **1,74** |

Constats :

- Notre épaisseur (35 mm) est déjà celle des références. Le côté « bloc » ne vient donc pas de la taille, mais surtout des surfaces : arêtes toutes pareilles, poignée plaquée, aucune ligne fine pour accrocher la lumière.
- Les compacts jugés fins sont un peu plus allongés (rapport ~1,8). Le nôtre est un peu haut.
- Chez Leica, le capot et la semelle sont usinés dans la masse puis polis à la main : la finition des arêtes métalliques fait une grande partie de l'effet.

## Les changements de la v2

1. **Hauteur 66 mm au lieu de 70.** Rapport 1,74. *À confirmer* : il faut que la batterie (debout, au plus ~58 mm de haut) et le bloc viseur récupéré tiennent dedans. On le saura une fois la batterie choisie et le viseur mesuré.
2. **Bouts plus arrondis** (rayon 9 mm au lieu de 7) : vu de dessus, l'appareil a des extrémités rondes au lieu de coins de boîte. Un rayon de 11 mm a été essayé : il ne laisse plus la place pour la batterie et le viseur (voir `docs/concepts/interieur/`).
3. **Chanfrein poli de 1,2 mm** tout autour du dessus du capot. Sur un capot noir, la coupe à travers l'anodisation laisse un fin trait d'aluminium brillant qui dessine le contour. C'est le changement le plus visible pour le moins d'effort. **Limite :** ce n'est possible qu'avec un capot usiné CNC ; un capot en tôle pliée a des arêtes arrondies par le pliage.
4. **Gainage en retrait de 0,5 mm** sous le métal : le capot et la semelle encadrent le cuir, avec une fine ligne d'ombre. Ça donne l'impression de pièces ajustées plutôt que collées.
5. **Capot moins haut (15,5 mm) et semelle plus fine (3 mm).** La fenêtre du viseur et son cadre restent entièrement dans la bande du capot.
6. **Poignée effilée** en haut et en bas, qui s'arrête sous le capot au lieu de déborder sur le métal. *Compromis :* elle est plus courte (~46 mm au lieu de 58). Le majeur vient se caler sous son épaulement haut, comme sur certains compacts. À valider en main sur la maquette.
7. **Bague polie autour de l'objectif** et **cadre brillant autour de la fenêtre du viseur** : deux points de lumière fins en façade. L'axe de l'objectif descend de 2,5 mm pour que la bague ne touche pas la jointure du capot.
8. **Molettes posées sur un petit socle** de 1 mm : elles paraissent posées sur le capot et non collées dessus.

## Autres pistes, non modélisées

- **Gravure fine** : « PictureTime » en petit sur la façade du capot, et un numéro « Nº 001 » ou ses initiales sous la semelle. Gravure laser remplie de peinture blanche. Effet fort, coût faible.
- **Une seule couleur vive** : garder le rouge du bouton souple comme seul accent (éventuellement un point rouge sur le « A » de la molette de vitesse), et rien d'autre.
- **Gainage à grain fin** plutôt que gros grain : il paraît plus précis.

## À éviter

- Une fausse fenêtre de télémètre ou des enjoliveurs chromés qui n'ont pas de fonction : ça contredit l'authenticité recherchée.
- Plus de trois matières visibles (métal, cuir, verre suffisent).
- Les finitions brillantes partout : le brillant doit rester réservé aux arêtes fines.

## Sources

- [Leica M6, fiche technique](https://leica-camera.com/en-US/photography/cameras/m/m6/technical-specs) et [Wikipédia](https://en.wikipedia.org/wiki/Leica_M6)
- [Contax T2 (Kamerastore)](https://kamerastore.com/products/contax-t2-3)
- [Ricoh GR III, caractéristiques](https://www.ricoh-imaging.co.jp/english/products/gr-3/spec/)
- [Olympus 35RC (Wikipédia)](https://en.wikipedia.org/wiki/Olympus_35RC)
- [Leica M10 : conception et fabrication](https://leica-camera.com/en-GB/photography/cameras/m/m10-silver/designed-and-made-germany)
- [Chanfreins et congés en design produit](https://firstmold.com/tips/fillets-and-chamfers/), [perception des formes (IDSA)](https://www.idsa.org/wp-content/uploads/2022/09/Visser-Paper_Breaking_the_rules_of_Visual_Perception.pdf)
