# Produit fini (approximatif)

Une idée de l'appareil fini, à partir du même modèle que la maquette (`cad/maquette.py`), découpé en pièces avec leur matière probable :

| Pièce | Matière envisagée | Fabrication |
|---|---|---|
| Capot (dessus) et plaque de dessous | Aluminium anodisé (argent ou noir) | Usinage CNC |
| Corps (flancs, façade, dos) et châssis intérieur | Nylon PA12 noir | Impression MJF |
| Gainage des flancs et de la poignée | Simili-cuir adhésif | Découpe laser |
| Poignée galbée | Nylon MJF, gainée | Impression |
| Molettes vitesse, ISO, roue de correction | Aluminium moleté | Achat ou usinage |
| Déclencheur | Métal chromé + bouton souple vissé (rouge ici) | Achat |
| Collier OFF · COULEUR · N&B | Aluminium anodisé noir | Usinage ou impression SLA |
| Griffe flash | Acier | Achat (adaptateur démonté) |
| Objectif | Objectif CS 6 mm noir, avec bague d'arrêt et ergot | Achat + pièce imprimée |

## Poids estimé

**Estimation non mesurée : environ 290 à 390 g, probablement autour de 340 g.** Elle remplace l'ancienne estimation de 250 à 300 g, trop optimiste : elle ne comptait pas le métal et sous-estimait l'électronique et les commandes.

| Élément | Estimation | D'où vient le chiffre |
|---|---|---|
| Objectif CS 6 mm | 45 à 55 g | 53 g pour l'objectif officiel ; celui du kit Arducam n'est pas publié |
| Batterie LiPo ~2 500 mAh | 45 à 50 g | densité courante des cellules en sachet |
| Caméra IMX477 avec monture CS | 25 à 30 g | ~30 g pour la caméra HQ officielle |
| Raspberry Pi Zero 2 W | ~10 g | |
| Électronique annexe (charge, alimentation 5 V, horloge, microcontrôleur, fils) | 15 à 25 g | |
| Viseur récupéré (LeBox) | 10 à 15 g | à peser une fois démonté |
| Capot aluminium (20 mm de haut, parois de 1,2 à 1,5 mm) | 30 à 45 g | surface calculée sur le modèle |
| Plaque de dessous aluminium | 15 à 25 g | surface calculée sur le modèle |
| Corps et châssis intérieur en nylon MJF | 45 à 60 g | coque de 2 mm ≈ 28 g (calculée), plus supports et bossages |
| Poignée en nylon | 5 à 8 g | |
| Gainage | 5 à 10 g | |
| Molettes, déclencheur, griffe, commutateurs à crans | 30 à 45 g | |
| Vis, inserts, écrou de trépied | 5 à 8 g | |

Pour comparer : un Ricoh GR III pèse 257 g, un Fujifilm X100V 478 g, un smartphone courant 170 à 220 g.

L'objectif et la batterie font à eux seuls environ 100 g. Pistes pour alléger, si le prototype paraît lourd en main :

- plaque de dessous en nylon avec un écrou de trépied en laiton : environ 10 à 18 g de moins ;
- capot moins haut (rainure à 12 mm du dessus au lieu de 20) : environ 8 à 12 g de moins ;
- batterie de 2 000 mAh : environ 10 g de moins, pour environ 20 % d'autonomie en moins ;
- version tout nylon (sans métal) : environ 255 à 340 g.

Les couleurs et les matières sont indicatives. Le style final (rétro ou cel-shading) reste à choisir.

- Rendus : `produit-trois-quarts.png`, `produit-trois-quarts-dos.png`, `produit-dessus.png`. Ils sont faits avec un outil simple : quelques traits de facettes sont des défauts de rendu.
- Données pour la page 3D : `produit.json`.
- Pour régénérer : `python3 -I cad/produit.py docs/concepts/produit`.
