# Étape 2 — Pièces de l'appareil final (repérage)

But : chiffrer le budget réel et repérer les références **avant** d'acheter. **Rien n'est à commander maintenant** : on attend le verdict de l'étape 1, et deux choix restent ouverts (en fin de document).

**Mise à jour du 2026-12-14 :** la liste à jour des pièces manquantes (viseur électronique, charge, horloge sans pile, molettes, capteurs) est dans `nomenclature.md`. Elle remplace les lignes de ce document qui la contredisent, notamment le viseur optique et le PowerBoost.

Prix relevés en ligne en décembre 2026, indicatifs, hors frais de port. Une ligne marquée « estimation » n'a pas de prix vérifié.

## Déjà achetées à l'étape 1 (rappel)

| Pièce | Prix |
|---|---|
| Raspberry Pi Zero 2 W | ~20–50 € |
| Caméra HQ (C/CS) + nappe Pi Zero | ~62 € |
| Objectif 6 mm CS (≈ 33 mm équivalent) | ~29 € |
| 2 cartes microSD | ~20 € |
| **Sous-total** | **~130–160 €** |

## À acheter à l'étape 2

### Optique

| Pièce | Référence repérée | Prix | Remarque |
|---|---|---|---|
| 2e objectif 8 mm CS (≈ 44 mm éq.) | Arducam 8 mm CS (plusieurs versions : choisir celle « manual focus **and adjustable aperture** », format ≥ 1/2,3") | ~17–25 € | Vérifier qu'il a une vraie bague de diaphragme. |
| ~~Viseur~~ | ~~TTArtisan 35 mm (viseur externe optique, 25 g)~~ | ~~~50 €~~ | Remplacé par un viseur électronique (spec 11.5, `nomenclature.md`). |

### Commandes

| Pièce | Référence repérée | Prix | Remarque |
|---|---|---|---|
| Lecture des 3 molettes (vitesse, ISO, correction) | **Capteur magnétique AS5600** + petit aimant dans l'axe, cran par bille à ressort | ~3 € + ~1 € par molette | Décidé par l'étude d'implantation du 2026-12-04 (`docs/concepts/interieur/`) : les commutateurs Lorlin CK1049 (Ø 27,5 mm) et TE MRJE (34 mm de long) ne tiennent pas sous les molettes. |
| Molettes métal moletées × 4, axe 6 mm | Ex. Cliff FC7254, Kilo International (Farnell, DigiKey) | ~3–15 € pièce | Modèles simples ; des molettes usinées « appareil photo » sur mesure coûteraient plus. |
| Bouton de déclencheur | Microrupteur à clic franc + douille filetée pour bouton souple standard ; boutons souples du commerce (JJC, Artisan Obscura…) | ~2 € + 5–15 € | Le filetage standard des déclencheurs souples est à confirmer sur la pièce choisie. |
| Levier ON/OFF | Micro-interrupteur à levier, monté en collier du déclencheur (pièce imprimée) | ~2 € | |
| Sélecteur couleur / N&B | Micro-interrupteur à glissière | ~1 € | |
| Griffe flash avec contact | Adaptateur « hot shoe → PC sync » type JJC JSC-2, démonté et intégré, + optocoupleur (PC817) | ~5 € + 1 € | L'optocoupleur isole le Pi de la tension du flash. |

### Électronique et énergie

| Pièce | Référence repérée | Prix | Remarque |
|---|---|---|---|
| Microcontrôleur | RP2040-Zero (Waveshare) ou équivalent | ~5 € | Lit les molettes, pilote l'alimentation. |
| Charge USB-C + 5 V | Module IP5306 (2,4 A) ou Waveshare UPS HAT (C) | ~3–5 € / ~20 € | Le PowerBoost 1000C (1 A) est trop juste avec le viseur électronique, voir `nomenclature.md`. |
| Batterie | LiPo 1S ~2 500 mAh avec protection, format 104050 (10 × 40 × 50 mm) | ~10–15 € (estimation) | À confirmer après la mesure de consommation de l'étape 1. |
| ~~Module horloge~~ | ~~DS3231 mini + pile CR1220~~ | ~~~4 €~~ | Retiré le 2026-12-14 : l'heure est gardée par le microcontrôleur (spec 11.6). |
| Divers | Inserts filetés M2/M3, vis, fils, gaine, connecteurs | ~15 € | |

### Boîtier

| Pièce | Prix | Remarque |
|---|---|---|
| Maquette de prise en main (étape C) | ~15–30 € | Une seule pièce pleine, voir `docs/concepts/maquette/`. |
| Impressions d'essai (2 à 4) | ~40–80 € | FDM bon marché ou fablab. |
| Impression finale en nylon MJF (JLC3DP ou équivalent) | ~50–70 € (estimation) | Prix réel donné par le devis en ligne une fois le fichier prêt. |
| Gainage simili-cuir (feuille adhésive, découpe laser ou cutter) | ~10–20 € | |

## Budget total estimé

| | Estimation |
|---|---|
| Étape 1 (pièces qui restent dans l'appareil) | ~130–160 € |
| Optique (8 mm + viseur) | ~70–75 € |
| Commandes | ~40–90 € |
| Électronique et énergie | ~35–65 € |
| Boîtier (maquette, essais, final, gainage) | ~115–200 € |
| **Total** | **~390–590 €** |

L'écart vient surtout de trois postes : le prix du Pi (20 ou 50 €), le choix du module de charge (3 ou 25 €) et le nombre d'essais d'impression. **Tenir sous 500 € est possible**, à condition de prendre le Pi au prix normal s'il revient en stock, des molettes simples et peu d'essais d'impression.

## Le viseur : pas obligé de le récupérer

Quatre possibilités, de la plus sûre à la plus artisanale :

1. **Viseur externe du commerce intégré au boîtier.** Le TTArtisan 35 mm (~50 €, 25 g) est conçu pour se glisser dans une griffe d'appareil. On peut lui faire un logement dans le capot. Ses cadres de 35 mm correspondent presque exactement à l'objectif 6 mm (≈ 33 mm). Optique propre, cadres lumineux, rien à mettre au point. **C'est ma recommandation**, si la focale principale est la 35. Pour la ~45 mm, il faudrait un viseur de 40 ou 50 mm (référence à chercher une fois la focale connue).
2. **Viseur d'appareil jetable.** Les labos photo donnent souvent les jetables usagés. Leur viseur cadre autour de 30–35 mm, il est minuscule et ne coûte presque rien. C'est du plastique, avec un cadrage approximatif. Une très bonne solution pour les maquettes.
3. **Viseur fait maison, deux lentilles.** C'est le principe des viseurs de compacts (viseur dit « Galiléen inversé ») : une lentille divergente à l'avant, une convergente à l'arrière, dans un tube imprimé. Les lentilles coûtent 10 à 20 € (fournisseurs d'optique). C'est faisable, mais il faut tâtonner (distance entre lentilles, flou, cadrage) et le résultat sera moins net qu'un viseur du commerce. Projet sympa, pas indispensable.
4. **Viseur à cadre (« sportif »)** : un cadre en fil à l'avant et un œilleton à l'arrière, tout imprimable. Très simple, mais encombrant et peu élégant sur un compact.

## Choix ouverts (à trancher après l'étape 1)

1. **Molette de vitesse 16 positions.** *(Tranché le 2026-12-04 : capteurs magnétiques pour les trois molettes, voir `docs/concepts/interieur/`. Le texte ci-dessous reste pour mémoire.)* Il n'existe pas de commutateur 16 positions « appareil photo » courant :
   - *Commutateur codé hexadécimal avec petit axe* (Grayhill 94HBB16RAT, ~5 €) : bon marché, mais le cran est probablement léger, façon roue codeuse, et l'axe est court. À tester en main.
   - *Codeur absolu Grayhill 25L* (~19 €) : 16 positions avec axe, mais délai de livraison annoncé de 12 semaines, et le toucher est à vérifier.
   - *Molette sur mesure* : un capteur magnétique (AS5600, ~3 €) lit la position d'un aimant, et le cran vient d'une bille à ressort dans une roue crantée imprimée. Toucher entièrement maîtrisé, n'importe quel nombre de crans, mais c'est de la mise au point mécanique.
   - *Ma proposition* : commander un 94HBB16RAT (5 €) pour juger son cran ; s'il est trop mou, partir sur la molette sur mesure.
2. **Alimentation.** Deux voies :
   - *Notre montage* (microcontrôleur + PowerBoost + DS3231 + batterie 2 500 mAh) : tout est maîtrisé, autonomie choisie, mais plus de câblage.
   - *PiSugar 3* : module tout-en-un pour Pi Zero (charge, horloge, extinction propre, batterie 1 200 mAh), prix actuel non vérifié. Moins de câblage, mais la batterie est petite (environ 3 h estimées, à confirmer par la mesure de consommation) et le format est imposé.
   - Je trancherai avec la consommation mesurée à l'étape 1.

## Sources des prix

- [Grayhill 94HBB16RAT (DigiKey)](https://www.digikey.co.uk/en/products/detail/grayhill-inc/94HBB16RAT/726320)
- [Grayhill 25LB22-H (Future Electronics)](https://www.futureelectronics.com/p/electromechanical--switches--encoder-switches--optical-encoder-switches/25lb22-h-grayhill-1501436)
- [Lorlin 12 positions (RS)](https://uk.rs-online.com/web/p/rotary-switches/7118350)
- [Molettes 6 mm (DigiKey, Cliff FC7254)](https://www.digikey.com/en/products/detail/cliff-electronic-components-ltd/FC7254/21406846)
- [TTArtisan 35 mm (Adorama)](https://www.adorama.com/tta35viewb.html)
- [Arducam 8 mm CS (Arducam)](https://www.arducam.com/product/arducam-cs-mount-lens-for-raspberry-pi-hq-camera-8mm-focal-length-with-manual-focus-and-adjustable-aperture/)
- [JJC JSC-2 (Kamerastore)](https://kamerastore.com/en-us/products/jjc-jsc-2-hot-shoe-adapter-with-pc-sync-socket)
- [Boutons de déclencheur souples (B&H)](https://www.bhphotovideo.com/c/product/1942303-REG/jjc_srb_c11dr_srb_c11_soft_release_button.html)
- [PiSugar 3 (CNX Software)](https://www.cnx-software.com/2025/01/06/pisugar3-is-a-low-cost-raspberry-pi-ups-module-with-rtc-hardware-battery-protection-and-power-management-features/)
- [JLC3DP PA12 MJF](https://jlc3dp.com/help/article/PA12-HP-Nylon)

## Objectifs plus nets (piste du 2026-12-04, à trancher après l'étape 1)

L'objectif 6 mm du kit est un objectif de vidéosurveillance donné pour 3 Mpx : les essais publiés le décrivent net au centre seulement, mou dans les coins. Pistes, toutes en monture C (il faut la bague C-CS de 5 mm, fournie avec la caméra IMX477) :

| Objectif | Focale, ouverture | Donné pour | Taille, poids | Prix |
|---|---|---|---|---|
| Commonlands CIL561 | 6 mm, f/2,4 | 12 Mpx, 1/1,7", pixels 1,85 µm | non publiés | ~149 $ |
| Commonlands CIL562 | 8 mm | 12 Mpx, 1/1,7" | non publiés | ~149 $ |
| VA Imaging VA-LCM-12MP-06MM | 6 mm, f/2,4 | 12 Mpx, 1/1,7" | non relevés | ~175 $ |
| Tamron M117FM06 / M117FM08 | 6 mm / 8 mm (f/2,4 pour le 8 mm) | 1/1,7" (6 Mpx d'après une annonce) | Ø 29 mm, ~39 mm de long, ~50 g | ~250 $ (le 6 mm) |
| *À éviter :* Fujinon HF6XA-5M | 6 mm, f/1,9 | 5 Mpx, 2/3", pixels 3,45 µm | Ø 39 × 51 mm, 100 g | ~400 $ |

Points d'attention :
- **Ouverture :** ces objectifs ouvrent à f/2,4, l'objectif du kit à f/1,2 : environ 2 diaphragmes de lumière en moins, donc des ISO plus hauts la nuit. Plus net, mais moins lumineux.
- **Pixels :** le capteur a des pixels de 1,55 µm. Un objectif industriel donné pour des pixels plus gros (3,45 µm) n'est pas forcément plus net ici ; viser « 12 Mpx » et la plus petite taille de pixel annoncée.
- **Encombrement :** avec la bague de 5 mm, un objectif C dépasse d'environ 10 à 15 mm de plus que l'objectif actuel (estimation) : à reprendre dans la CAO.

Sources : [Commonlands 6 mm](https://commonlands.com/products/6mm-c-mount-lens-12mp-cil561), [Commonlands 8 mm](https://commonlands.com/products/8mm-c-mount-lens-12mp-cil562), [VA Imaging 6 mm](https://va-imaging.com/en-us/products/va-lcm-12mp-06mm-f2-4-017-v2-lens-c-mount-12mp-6mm-f2-4-1-1-7-inch-non-distortion), [Tamron M117FM (catalogue)](https://cdn.shopify.com/s/files/1/0621/0564/9328/files/Machine_Vision_catalog_Tamron.pdf), [Tamron M117FM08](https://tamron-usa.com/IO/IndOp/prod/m117fm08.html), [Fujinon HF6XA-5M](https://thinklucid.com/product/fujinon-c-mount-2-3-6mm-f-1-9/), [avis sur le 6 mm officiel (forum Raspberry Pi)](https://forums.raspberrypi.com/viewtopic.php?t=323926), [bague C-CS (Arducam)](https://docs.arducam.com/Optics-and-Lenses/Types-of-Lenses/C-CS-Mount-Lens/).
