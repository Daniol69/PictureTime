# Coque d'essai v1 : les pièces choisies le 14 décembre 2026

Elle remplace `docs/concepts/coque-essai/`, dessinée avant le choix des pièces de la v1. Script : `cad/coque_v1.py` (il contrôle aussi que rien ne se chevauche). **À imprimer seulement après les mesures de la fin de ce document.**

![Plan](coque-v1-plan.png)

## Ce qui change par rapport à la coque d'essai précédente

| Sujet | Avant | Maintenant |
|---|---|---|
| Poignée, appui-pouce | Présents | Supprimés (spec 11.11) |
| Viseur | Fenêtres ouvertes | Fenêtres bouchées : pas de viseur en v1, la visée se fait sur la télé |
| Déclencheur | Bouton fileté factice | Microrupteur Omron D2F-01F sur un support réglable, sous un petit poussoir lisse Ø 6 mm qui dépasse de 1,2 mm |
| Molettes vitesse et ISO | Factices, collées au capot | Vraies : axe imprimé, roue crantée, piston à bille M3 × 8, aimant 6 × 2,5 mm, capteur AS5600 dessous |
| Roue de correction | Factice | Tourne, mais n'est pas lue (voir plus bas) |
| Charge | Emplacement vide | Lipo Rider Plus debout derrière la façade, côté gauche vu de face |
| USB-C données | Côté poignée | Adafruit 4090 à plat au fond, prise sur la tranche droite (côté microSD) |
| RP2040-Zero | Non placé | Contre la façade, côté droit |
| Batterie | 104050 générique | AFTERTECH 104050, même place, logement de 54 mm de haut (carte de protection comprise) |
| LED | Absente | LED 3 mm au dos, avec un fourreau |
| Fixations | Vis taraudées dans le plastique | Inserts laiton à chaud : M2 (trous Ø 3,0) pour la caméra, M2,5 (Ø 3,3) pour le Pi |

J'ai aussi corrigé une erreur de la coque précédente : les deux plots du Pi côté microSD et deux languettes du dos tombaient dans l'arrondi des bouts du boîtier. Une fois le dos en place, ils seraient entrés dans la paroi. Les plots sont devenus des blocs tenus par un bras, et les languettes sont maintenant sur le capot et la semelle seulement.

## Ce que j'ai dû changer dans le dessin v3, et pourquoi

- **Molettes déplacées de quelques millimètres.** Les modules AS5600 vendus sur Amazon mesurent environ 23 × 23 mm, la puce au centre, donc sous l'axe. Aux positions v3, la carte sortait de 2 mm par l'avant (vitesse) ou entrait dans l'arrondi du bout (ISO). Vitesse : de (81 ; 12) à (76 ; 14). ISO : de (99 ; 22) à (96 ; 19). Il reste **3 mm entre les deux molettes**, comme en v3. C'est moins que les 5 à 8 mm de la spec : à juger en main.
- **La roue de correction n'est pas lue en v1.** Sous son axe, dans le coin arrière, une carte de 23 mm dépasserait du boîtier d'environ 9 mm, et la batterie occupe déjà la hauteur. La roue tourne et sert à juger la prise en main. Sa lecture viendra avec la carte sur mesure, qui aura la puce seule. Le troisième AS5600 reste en rechange ou sert au banc d'essai du cran.
- **La LED passe de x = 78 à x = 70** pour laisser la place au piston de la molette vitesse.

## Ce que je n'aime pas, et ce que je propose

1. **La prise de charge est sous l'appareil**, côté gauche vu de face. Le Lipo Rider fait 41 mm de long et sa prise USB-C est sur un petit côté. Couché, il heurterait la caméra (il ne reste que 38,5 mm entre la paroi et la caméra). Il est donc debout, prise vers le bas. Cela contredit la spec 11.11 (dessous lisse, sans ouverture sous les pouces). Pour la v1 c'est acceptable, mais pas pour l'appareil final.
2. **Deux prises USB-C** (charge à gauche dessous, données à droite sur la tranche) : on se trompera de prise. Une meilleure solution existe : **une seule prise**, l'Adafruit 4090, dont le VBUS et la masse alimentent l'entrée du Lipo Rider, et dont D+ et D− vont au Pi. On charge et on vide la carte avec un seul câble. Le prix à payer est une soudure sur l'entrée du Lipo Rider, plus délicate. À trancher avant la carte sur mesure. Pour la v1, je garde les deux prises : c'est ce qui a été décidé.
3. **L'interrupteur du Lipo Rider** sert d'interrupteur marche/arrêt en v1, par une fente dans la tranche gauche. Il est en retrait d'environ 2 mm : il faudra un ongle ou la pointe d'un stylo. Si c'est pénible, j'ajoute une petite rallonge imprimée.
4. **Le déclencheur a très peu de course** : le D2F déclenche après 0,5 mm au plus, et la butée du poussoir est réglée à 0,55 mm. Avec les tolérances d'une impression FDM, ce réglage ne peut pas être juste du premier coup. C'est pourquoi le support du D2F est vissé dans deux fentes verticales (± 1 mm) : on le monte jusqu'à toucher le poussoir sans entendre le clic, puis on serre.
5. **Les emplacements du Lipo Rider viennent d'une photo du produit**, pas d'un plan coté. Seeed ne publie qu'une archive de fichiers de carte, que je n'ai pas pu télécharger d'ici. La position de la prise USB-C et de l'interrupteur est à mesurer avant tout.

## À mesurer au pied à coulisse avant d'imprimer

Envoie-moi les chiffres (ou une photo avec le pied à coulisse posé) : je corrige le script et je refais les fichiers. Entre parenthèses, la variable du script concernée.

**Lipo Rider Plus** (le plus important)
1. Longueur et largeur de la carte (25 × 41 attendus), épaisseur de la carte (1,6 ?) et hauteur totale, prise USB-A comprise (`LRP_TALL`, 7,4 estimés).
2. Distance entre le bord long côté interrupteur et l'axe de la prise USB-C (`LRP_USBC_X`). J'ai mis 15 mm (19 − 4).
3. De combien la prise USB-C dépasse du bord de la carte.
4. Distance entre le petit côté USB-C et le milieu de l'interrupteur, et de combien la manette dépasse du bord long (`LRP_SWITCH_Z`, 28 à 36 mm estimés).
5. Confirmer que la prise JST est bien sur la même face que l'USB-C, côté interrupteur (d'après la photo).

**Adafruit 4090**
6. Carte : 20,4 × 14,2 mm attendus. De combien la prise dépasse du bord, et la hauteur de l'axe de la prise au-dessus du dessous de la carte (`UC_CONN_Z`, 3,2 mm estimés).

**AS5600 (les 3)**
7. Taille de la carte (23 × 23 ?) et épaisseur.
8. Position des trous : distance du centre de chaque trou au centre de la carte (`AS_HOLE_OFF`, 9 mm supposés) et leur diamètre (3,7 ?).
9. La puce est-elle bien au centre ? Hauteur de la puce (1,5 ?). Les modules ont-ils des composants près des trous, côté puce ?
10. Aimants : diamètre et épaisseur (6 × 2,5 attendus).

**Omron D2F-01F**
11. Corps : 12,8 × 5,8 × 6,5 mm attendus. Hauteur du centre des trous au-dessus du dessous du corps.
12. Position du piston le long du corps : est-il au milieu entre les deux trous ? (Le poussoir a un téton de Ø 5 mm, qui tolère ± 2,5 mm.)

**Batterie AFTERTECH 104050**
13. Épaisseur, largeur, longueur, **carte de protection et fils compris** (logement : 10 × 40 × 54 mm), et de quel côté sortent les fils.

**RP2040 (copie Binghe)**
14. Longueur, largeur, épaisseur avec la prise USB-C (23,5 × 18 × ~5 attendus).

**Caméra** (déjà demandé, toujours valable)
15. Hauteur du support d'objectif (12,5 mm) et entraxe des trous (34 mm). Dévisser les deux vis de blocage de l'objectif : elles toucheraient la façade.

**Pistons à bille M3 × 8**
16. Longueur totale, bille comprise, et de combien la bille dépasse.

**LED**
17. Diamètre de la LED (3 mm d'après la liste ; si c'est une 5 mm, le trou passe à 5,2).

## Fichiers

| Fichier | Contenu | Impression |
|---|---|---|
| `coque-v1-corps.stl` | Corps ouvert à l'arrière : façade, côtés, capot, semelle, tous les plots | Dos ouvert posé sur le plateau, supports sous le plafond du capot |
| `coque-v1-dos.stl` | Dos amovible : plots du Pi (inserts M2,5), fourreau de LED, 3 languettes | Face extérieure sur le plateau |
| `coque-v1-poussoir.stl` | Poussoir du déclencheur | Tête en bas |
| `coque-v1-support-declencheur.stl` | Support réglable du D2F (2 vis M2 × 6) | À plat, picots vers le haut |
| `coque-v1-molette-vitesse.stl`, `coque-v1-molette-iso.stl` | Molette + axe Ø 4 avec méplat | Molette à plat, axe vers le haut |
| `coque-v1-roue-crantee-vitesse.stl`, `coque-v1-roue-crantee-iso.stl` | Roue crantée (16 et 8 crans) avec le logement de l'aimant | Logement de l'aimant vers le haut |
| `coque-v1-roue-correction.stl` | Roue de correction et son axe (non lue en v1) | Axe vers le haut |
| `coque-v1.step` | Corps + dos, pour un service d'impression | |

Les fichiers sont dans la position de montage : le trancheur doit les tourner.

## Montage (dans l'ordre)

1. Inserts : 4 × M2 dans les plots caméra, 4 × M2,5 dans le dos.
2. Tarauder les deux trous des pistons à bille au M3 (ou visser le piston doucement, il se fait son filet), bille vers la roue.
3. Molettes : passer l'axe par le capot, enfiler la roue crantée par dessous (méplat), coller. Aimant pressé dans la roue, une goutte de colle. Régler le piston jusqu'à sentir le cran.
4. AS5600 : enfiler sur les deux picots, puce vers l'aimant, fils soudés directement sur la carte (sans barrette, pour la hauteur), un point de colle chaude.
5. D2F sur son support, support vissé sans serrer, poussoir en place : monter le support jusqu'au contact sans clic, serrer.
6. Lipo Rider glissé dans ses deux rails par le haut, USB-C dans le trou du dessous. RP2040 et Adafruit 4090 : ruban adhésif double face (le 4090 a une butée arrière pour l'effort de branchement ; un point de colle chaude contre l'arrachement).
7. Batterie : **ne rien brancher avant la procédure d'essai**, polarité du JST à vérifier (liste de courses).
8. Pi vissé sur le dos, nappe caméra branchée, dos emboîté.

PLA ou PETG, couches de 0,2 mm, 3 périmètres, remplissage 20 %. Plastique : 61 cm³ de volume (41 pour le corps, 15 pour le dos, 5 pour les petites pièces), soit environ 60 à 75 g en PLA selon le remplissage (estimation).

## D'où viennent les cotes

- D2F : fiche Omron (`docs/etape2/plans/omron-d2f.pdf`). Trous de Ø 2 à 6,5 mm d'entraxe, position de déclenchement 5,5 ± 0,3 mm, précourse 0,5 mm au plus, surcourse 0,25 mm au moins.
- Lipo Rider Plus : 25 × 41 mm d'après le wiki Seeed ; emplacement des prises d'après la photo du produit.
- Adafruit 4090 : 20,4 × 14,2 × 5,0 mm (fiche du produit).
- AS5600 : environ 23 × 23 mm, puce au centre, aimant à 0,5 à 3 mm (vendeurs). J'ai mis 1,5 mm.
- Caméra, Pi : comme la coque précédente (modèle Arducam, plan Raspberry Pi).
