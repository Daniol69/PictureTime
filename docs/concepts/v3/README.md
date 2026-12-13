# Disposition v3 (retours du 2026-12-13)

Demandé après la présentation :

- viseur au milieu plutôt qu'à gauche (vu de derrière) ;
- molettes vitesse et ISO à gauche (vu de derrière) ;
- roue de correction inchangée, à droite ;
- pas de dragonne ; poignée et appui-pouce peut-être inutiles ;
- préférence pour la finition argent.

Ce qui change dans le modèle (`cad/elegance.py`, disposition `v3`) :

- viseur et griffe centrés au-dessus de l'objectif (x = 58 mm, l'objectif est à 60 mm) : plus de décalage horizontal entre ce que montre le viseur et la photo ;
- molette vitesse Ø 21 mm et molette ISO Ø 14 mm (au lieu de 23 et 17) pour tenir côte à côte à gauche, décalées en profondeur ;
- plus de logements de dragonne ;
- poignée et appui-pouce en option : la planche montre la v3 avec et sans.

L'implantation intérieure tient toujours (`docs/concepts/interieur/interieur-plan-v3.png`, `python3 -I cad/interieur.py docs/concepts/interieur v3`) : le viseur passe au-dessus de la caméra, avec 2 mm de marge.

Rendus : `v3-planche.png` (v2, v3 sans poignée, v3 avec poignée ; trois-quarts, dos, dessus avec l'avant en bas). Pour régénérer : `python3 -I cad/v3.py docs/concepts/v3`.
