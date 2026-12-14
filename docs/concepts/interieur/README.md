# Implantation intérieure (étude du 2026-12-04)

Question : est-ce que tout le matériel prévu tient dans le boîtier v2 (115 × 66 × 35 mm) ?

**Réponse : oui, avec 1 mm de marge aux endroits les plus serrés, et à trois conditions** (plus bas). Plan : `interieur-plan.png`. Pour refaire le contrôle : `python3 -I cad/interieur.py docs/concepts/interieur`.

Le script place chaque composant comme un volume (boîte ou cylindre), vérifie qu'il reste dans le volume utile (parois de 2 mm, gainage en retrait, **bouts arrondis compris**), qu'aucun volume n'en chevauche un autre, et liste les marges de moins de 1,5 mm. Chaque dimension est marquée « fiche » (constructeur ou distributeur), « estimation » ou « à mesurer ».

## L'implantation

- **Au centre, derrière l'objectif :** la caméra (38 × 38 mm, 17,8 mm de profondeur avec la monture CS).
- **Derrière la caméra, contre le dos :** le Pi Zero 2 W debout, face composants vers le dos. Une plaque d'aluminium relie sa puce à la semelle métal pour évacuer la chaleur (~1,5 W).
- **Côté poignée, au fond :** la batterie 104050 (~2 500 mAh) debout.
- **Côté poignée, devant :** la prise USB-C, le module de charge et le microcontrôleur, debout côte à côte (le microcontrôleur garde aussi l'heure : plus de module horloge à pile depuis le 2026-12-14).
- **Côté viseur, en haut :** le bloc viseur, sous la griffe.
- **Sous le capot :** les capteurs des molettes, le déclencheur et son collier.

## Ce que l'étude a changé

1. **Le viseur dépassait de la bande du capot** (bien vu) : la fenêtre et son cadre sont maintenant entièrement dans le capot, et le viseur est décalé de 2 mm vers le centre.
2. **Bouts arrondis : rayon 9 mm au lieu de 11.** Avec 11, les coins arrondis mangeaient la place de la batterie et du viseur (le contrôle le détecte : 225 mm³ de batterie hors du boîtier). À 9 mm, l'effet « bouts ronds » reste.
3. **Molettes : capteurs magnétiques au lieu de commutateurs rotatifs.** C'est le changement le plus important. Les commutateurs repérés sont trop gros pour tenir sous des molettes de 15 à 23 mm :
   - Lorlin CK1049 (12 positions) : 27,5 mm de diamètre.
   - TE MRJE (12 positions) : 12 × 12 mm mais 34 mm de long, il descendrait jusque dans la caméra.
   - À la place : un petit aimant dans l'axe de chaque molette, lu par un capteur AS5600 (~3 €) posé 1 à 2 mm dessous, et un cran mécanique par bille à ressort dans une roue crantée. Hauteur totale sous le capot : ~8 à 9 mm. Avantage en plus : le nombre de crans et leur dureté se choisissent librement (16 pour la vitesse, 8 pour les ISO, 9 pour la correction), au lieu de dépendre d'un commutateur du commerce.
   - Le capteur donne une tension selon l'angle, lue par le microcontrôleur. Le RP2040 a 4 entrées analogiques : 3 molettes + la tension de batterie, c'est juste suffisant. Sinon, la version AS5600L se lit par le bus I2C.
4. **USB-C :** sur la tranche côté poignée, en bas (≈ 6 mm du dessous), sur une petite carte séparée qui transmet la charge et les données.
5. **Carte microSD :** elle sort par une fente sur la tranche côté viseur, et non plus par une trappe dessous, parce que le Pi est debout. C'est un accès de secours, protégé par un petit cache.
6. **Axe de l'objectif 2,5 mm plus bas**, pour que sa bague ne touche pas la jointure du capot.

## Les trois conditions

1. **Le bloc viseur récupéré doit faire au plus ~20 mm de large et ~11 mm de haut** autour de son axe optique (la griffe est vissée au-dessus, dans un capot épaissi localement). Si le vrai bloc est plus grand, on remonte le capot de 1 à 2 mm. À mesurer sur le LeBox démonté.
2. **La batterie doit être au format 104050 (10 × 40 × 50 mm) ou plus petite.** Une 2 500 mAh plus épaisse ne passe pas.
3. **Le module de charge doit faire au plus ~22 × 19 mm**, et les cartes doivent être soudées sans connecteurs à broches (pas de barrette sur le Pi dans l'appareil final).

## Marges serrées (≈ 1 mm)

Pi / batterie, caméra / batterie, charge / microcontrôleur, prise USB-C / module de charge. C'est normal pour un appareil compact, mais ça veut dire que les fixations se dessinent **avec les pièces réelles mesurées**, pas avec les fiches.

## Faut-il dessiner tout l'intérieur maintenant ?

En deux temps :

- **Maintenant :** l'implantation (cette étude). Elle valide que l'extérieur est possible et fixe les volumes réservés. C'est fait.
- **Quand les pièces sont là :** les fixations détaillées (bossages et inserts pour les vis, glissières pour les cartes, berceau de la batterie, passage des nappes et des fils, vis du capot et de la semelle). Avec 1 mm de marge, un écart de 1 mm entre la fiche et la pièce réelle suffit à tout faire rater. On mesure d'abord, on dessine ensuite, puis on fait un essai d'emboîtement en impression FDM bon marché avant le MJF.

## Sources des dimensions

- [Arducam IMX477 (B0249), fiche](https://www.welectron.com/mediafiles/productimg/arducam/Amazon/B0249_IMX477_HQ_Camera_for_Jetson_Datasheet.pdf) ; [caméra HQ Raspberry Pi](https://www.raspberrypi.com/products/raspberry-pi-high-quality-camera/)
- [Raspberry Pi Zero 2 W](https://www.raspberrypi.com/documentation/computers/zero.html)
- [RP2040-Zero](https://www.waveshare.com/rp2040-zero.htm)
- [Modules IP5306 USB-C](https://tindie.com/products/climateguard/battery-charge-board-with-i2c-control-on-an-ip5306)
- [Lorlin CK (RS)](https://uk.rs-online.com/web/p/rotary-switches/7118350), [TE MRJE (RS)](https://uk.rs-online.com/web/p/rotary-switches/0327945)
- [Modules AS5600](https://www.tinytronics.nl/en/sensors/magnetic-field/as5600-magnetic-angle-sensor-encoder-module)
- [AgfaPhoto LeBox, dimensions](https://www.mediamarkt.be/en/product/_agfaphoto-disposable-camera-lebox-flash-601020-disposable-camera-2077725.html)
