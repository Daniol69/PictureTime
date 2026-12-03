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

Les couleurs et les matières sont indicatives. Le style final (rétro ou cel-shading) reste à choisir.

- Rendus : `produit-trois-quarts.png`, `produit-trois-quarts-dos.png`, `produit-dessus.png`. Ils sont faits avec un outil simple : quelques traits de facettes sont des défauts de rendu.
- Données pour la page 3D : `produit.json`.
- Pour régénérer : `python3 -I cad/produit.py docs/concepts/produit`.
