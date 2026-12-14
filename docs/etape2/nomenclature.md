# Nomenclature de l'appareil final (v3, viseur électronique)

**Mise à jour du 2026-12-14 (spec 11.9) :** plus d'heure du tout (RV-3028 retirée), déclencheur fileté pour bouton souple (comme les argentiques), bosse de viseur acceptée, mode clé USB automatique au branchement.

Recherche du 2026-12-14. Elle remplace, pour les pièces qu'elle cite, les lignes correspondantes de `pieces.md`, écrites avant le viseur électronique et la disposition v3.

**Rien n'est à commander maintenant.** Trois mesures de l'étape 1 conditionnent les choix : la consommation réelle (procédure 7), la durée de la bascule de mode (procédure 8) et la cote des pièces reçues. Les prix sont relevés en ligne, indicatifs, hors port et douane ; « estimation » veut dire non vérifié.

## Synthèse

| Poste | Référence retenue (à confirmer) | Prix indicatif |
|---|---|---|
| Batterie | Ampul.eu Li-Pol 104050, 2 400 mAh, protection, PH2.0 | ~8 € |
| Viseur électronique | Micro-OLED 0,39" 1024 × 768 avec oculaire et carte HDMI (YX Microdisplay HMX039 ou équivalent) | ~160–190 $ |
| Liaison HDMI interne | Câble plat HDMI à monter soi-même (fiche mini-HDMI coudée Adafruit 3553/3554 + nappe) | ~10–15 € (estimation) |
| Charge USB-C + 5 V | Module IP5306 (2,4 A en sortie), à défaut Waveshare UPS HAT (C) | ~3–5 € / ~20 € (estimation) |
| Coupure du 5 V du Pi | Interrupteur de charge ou MOSFET P piloté par le microcontrôleur | ~1–3 € (estimation) |
| Microcontrôleur | RP2040-Zero (Waveshare) | ~5 € |
| ~~Heure~~ | ~~Puce horloge RV-3028-C7~~ | Retirée le 2026-12-14 (spec 11.9) |
| Prise USB-C (charge + photos) | SparkFun BOB-17110 (USB 2.0, D+/D−) | ~3 $ |
| Lecture des 3 molettes | 3 × AS5600 (ou AS5600L) + 3 aimants diamétraux 6 × 2,5 mm | ~3–8 $ + ~0,6 $ par molette |
| Crans des molettes | Pistons à bille M3 (ou bille Ø 3 mm + ressort dans un logement imprimé) | ~1 € pièce (estimation) |
| Molettes | Les trois gravées et usinées avec le capot ; secours pour la vitesse : bouton alu Ø 20 mm (Adafruit 5528), sans graduations | avec le capot / ~6 $ |
| Déclencheur | Microrupteur Omron D2F-01F + bouton métal usiné avec le capot, fileté au centre (norme ISO 6053) pour un bouton souple | ~0,5–1,2 $ + bouton souple ~10–20 $ |
| Capteur d'œil (optionnel) | Adafruit VCNL4040 (4161) | ~6 $ |
| Griffe flash | Adaptateur JJC JSC-2 démonté + optocoupleur PC817 | ~5 € + ~0,3 € |
| Inserts | Inserts laiton à chaud M2 et M2,5 (CNC Kitchen, vendus par Prusa) ; insert 1/4" pour le trépied | ~10–15 € les sachets (estimation) |
| Gainage | Feuille simili-cuir adhésive pour appareil photo | ~10–20 € |
| Capot alu usiné anodisé | Devis JLCCNC, Hubs ou PCBWay | ~50–100 € (estimation) |

## Détail par pièce

### Batterie

- **Retenue : [Ampul.eu 104050, 2 400 mAh](https://ampul.eu/en/battery/5331-li-pol-battery-2400mah-37v-104050-ph20)**, protection intégrée, connecteur PH2.0, 8,02 €. C'est exactement le format prévu dans le plan d'implantation (10 × 40 × 50 mm).
- **À corriger dans la CAO :** le logement fait aujourd'hui pile 10 × 40 × 50 mm, sans jeu. Une LiPo dépasse souvent un peu sa cote et gonfle en vieillissant : il faut au moins 0,5 à 1 mm de jeu par face.
- Alternatives : [Kiwi Electronics 2 500 mAh](https://www.kiwi-electronics.com/en/power-302/lithium-polymer-li-po-battery-3-7v-2500mah-1044) (62,5 × 50,5 × 8,1 mm, ne tient pas debout derrière la poignée), [Adafruit 2 500 mAh](https://www.adafruit.com/products/328) (50 × 60 × 7,3 mm, 14,95 $).
- **Autonomie (estimation) :** environ 7,5 Wh utiles. Sans viseur électronique, la consommation était estimée vers 1,5 W, soit ~5 h. Avec le viseur allumé et la visée à 40 images/s, plutôt 2 à 3 W, soit **~2,5 à 3,5 h d'utilisation continue**. D'où l'intérêt du capteur d'œil, qui éteint l'écran quand l'œil n'est pas là. Chiffres à remplacer par la mesure de l'étape 1.

### Viseur électronique

- **Candidat principal : [YX Microdisplay, module viseur 0,39"](https://www.yxmicrodisplay.com/products/0-39-micro-oled-electronic-viewfinder-module)** avec oculaire monté et carte HDMI, ~189 $. Variante sans oculaire dédié : [écran + carte HDMI](https://www.yxmicrodisplay.com/products/0-39-inch-micro-oled-display-1024x768-hdmi-cvbs), ~157 $.
- Alternatives : [Tindie, avec optique](https://www.tindie.com/products/oled-module/micro-oled-display-039-1024x768-ar-vr-screen/) (163 $), [Hicenda](https://www.hicendadisplay.com/products/0-39-inch-oled-microdisplay-module-rgb-1024x768-integrated-kits-for-ar) (184 à 286 $), [annonce Amazon avec carte HDMI 37,5 × 15 mm](https://www.amazon.com/Display-Resolution-1000nits-Brightness-Adapter/dp/B0H239TXJL). Une version LVDS à ~63 $ existe, mais elle ne se branche pas sur le Pi.
- **Vérifier avant d'acheter :** que l'oculaire est bien inclus, l'entrée (HDMI, pas seulement CVBS) et le connecteur de la carte.
- **Point dur : la place.** Aucune annonce ne donne les dimensions de l'oculaire. La puce fait ~12 × 8 mm, mais un oculaire de viseur mesure typiquement 18 à 24 mm de diamètre (estimation). La bande prévue pour le viseur, au milieu au-dessus de la caméra, n'a qu'environ 11 à 14 mm de haut. **Il est probable que le viseur électronique ne tienne pas à cet endroit sans relever le capot ou ajouter une bosse.** Il faut le plan mécanique du vendeur (à demander avant l'achat) pour trancher. Le coin, au-dessus du Pi, offre plus de hauteur.
- **Liaison au Pi :** un câble mini-HDMI ordinaire est trop raide pour l'intérieur. La solution habituelle est un câble plat à monter : [fiche mini-HDMI coudée Adafruit 3553](https://www.adafruit.com/products/3553) ou [3554](https://adafruit.com/product/3554), nappe plate et fiche côté écran, selon le connecteur de la carte du viseur. Adafruit précise que ces câbles marchent en 1080p sur un Pi, mais qu'ils sont moins blindés qu'un câble du commerce.

### Charge USB-C et alimentation 5 V

Besoin estimé du Pi, de la caméra et du viseur : **1 à 1,2 A sous 5 V en pointe** (estimation). Les cartes limitées à 1 A sont donc trop justes.

| Carte | Sortie 5 V | Entrée | Pour | Contre |
|---|---|---|---|---|
| **Module IP5306** (plusieurs vendeurs) | ~2,4 A | USB-C sur certains modules | Puissant, minuscule, ~3–5 € | Coupure brève du 5 V quand on branche ou débranche le câble : le Pi peut redémarrer (un gros condensateur atténue, [done.land](https://done.land/components/power/powersupplies/battery/chargers/charge-discharge/ip5306/)). S'éteint tout seul à très faible charge. Allumage par impulsion sur une broche « KEY ». |
| [Waveshare UPS HAT (C)](https://www.waveshare.com/wiki/UPS_HAT_(C)) | ~1,8 A batterie pleine, moins ensuite | micro-USB | Fait pour le Pi Zero (65 × 30 mm), jauge de batterie INA219, charge pendant l'utilisation | Entrée micro-USB (à câbler depuis notre prise USB-C), batterie fournie de 1 000 mAh à remplacer |
| [PiSugar 3](https://www.tindie.com/products/pisugar/pisugar3-battery-for-raspberry-pi-zero) | 3 A annoncés | non confirmée | Tout-en-un (extinction propre, horloge) | Batterie 1 200 mAh, format imposé, prix non vérifié |
| [Adafruit PowerBoost 1000C](https://www.adafruit.com/product/2465) | 1 A | micro-USB | Broche EN, charge pendant l'utilisation | **Trop juste** avec le viseur |
| [Adafruit bq25185 + boost 5 V](https://learn.adafruit.com/adafruit-bq25185-usb-dc-solar-charger-with-5v-boost-board) | 1 A | USB-C | Propre, USB-C, broche d'activation | **Trop juste** avec le viseur ; charge coupée au bout de 6 h |

**Proposition :** essayer d'abord un module IP5306 à entrée USB-C (quelques euros) et vérifier sur table si le Pi survit au branchement du câble. Sinon, le Waveshare UPS HAT (C).

### Coupure du Pi, microcontrôleur et heure

- **Microcontrôleur :** RP2040-Zero (~5 €), déjà prévu. Il lit les molettes et le collier, et pilote l'alimentation du Pi.
- **Coupure du 5 V du Pi :** un interrupteur de charge ou un MOSFET P commandé par le RP2040, sur une petite plaque à trous. Référence à fixer avec le module de charge choisi.
- **Correction de ma réponse sur l'heure.** J'avais dit que le RP2040 garderait l'heure sans pièce en plus. C'est vrai, mais au prix d'une consommation à l'arrêt probablement de 1 à 2 mA (estimation : horloge du RP2040 qui tourne, régulateur et LED de la carte). Avec 2 400 mAh, un appareil rangé dans un tiroir serait vide en **un à trois mois**. En veille profonde, le RP2040 ne consomme presque plus rien, mais son horloge s'arrête.
- **Proposition :** RP2040 en veille profonde, réveillé par le collier, plus une puce horloge **RV-3028-C7** alimentée directement par la batterie principale. Elle consomme environ 45 nA, ne demande **aucune pile bouton**, et l'heure reste juste tant que la batterie n'est pas à plat. Ça respecte la décision « pas de pile », et l'appareil tient des mois à l'arrêt. Prix du module (Pimoroni ou autre) à vérifier, ~3–10 € (estimation).

### Prise USB-C (charge et transfert des photos)

- **Retenue : [SparkFun BOB-17110](https://www.sparkfun.com/usb-2-0-type-c-connector-breakout-board.html)** (2,95 $) : D+ et D− séparés. Le +5 V va au module de charge, D+ et D− au port USB du Pi, pour le mode clé USB.
- **À éviter : SparkFun BOB-15100**, dont D+ et D− sont reliés entre eux sur la carte d'après un commentaire d'acheteur. Alternatives : [Adafruit 4090](https://shop.pimoroni.com/products/adafruit-usb-c-breakout-board-downstream-connection) (~2,50 £), [Pololu usb07b](https://www.pololu.com/product/3411).
- À vérifier : la présence des résistances de 5,1 kΩ sur les broches CC. Sans elles, un chargeur USB-C ne fournit pas de courant.

### Molettes (vitesse, ISO, correction)

- **Capteur : AS5600**, puce seule [~3,17 $ chez DigiKey](https://www.digikey.com/en/products/detail/ams-osram-usa-inc/AS5600-ASOM-SOIC8-LF-T-RDP/4914333) (délai annoncé 21 semaines) ou [carte Adafruit](https://www.jameco.com/z/6357-Adafruit-Industries-Adafruit-AS5600-Magnetic-Angle-Sensor_2884663.html) (~7,75 $, détecte l'aimant jusqu'à 3 mm).
- **Piège :** les trois AS5600 ont la même adresse I2C (0x36), donc on ne peut pas les brancher sur le même bus. Deux solutions : lire leur sortie analogique sur trois entrées analogiques du RP2040, ou prendre la version [AS5600L](https://ie.rs-online.com/web/p/motion-sensor-ics/2009478), dont l'adresse se change.
- **Aimant :** [Radial Magnets 9042](https://azcus.digikey.com/en/products/detail/radial-magnets-inc/9042/5640338), néodyme 6 × 2,5 mm à aimantation diamétrale, ~0,60 $.
- **Cran :** pistons à bille M3 ([RS](https://fr.rs-online.com/web/c/materiaux-de-construction-et-materiel-industriel/boutons-leviers-et-poignees/poussoirs-a-ressort-et-verrous-d-indexation/), [Kipp K0310](https://www.kippusa.com/doc/ca/fr/did.219196/K0310_Metric_Datasheet_24050_oussoir_ressort_avec_fente_et_bille_mod_le_long_Inox_ressort_standard--fr.pdf), lots génériques ~11 $ les 10) sur une roue crantée. Une bille de 3 mm et un petit ressort dans un logement imprimé coûtent moins cher, mais demandent des essais.
- **Boutons :** [Adafruit 5528](https://www.jameco.com/z/5528-Adafruit-Industries-Anodized-Aluminum-Machined-Knob-Silver-20mm-Diameter_2525375.html), alu usiné anodisé argent, Ø 20 mm, 12,5 mm de haut, axe 6 mm à vis. Il convient à la vitesse (prévue à 21 mm : je passerai la CAO à 20 mm). Pour l'ISO (Ø 14 mm) et la roue de correction, je n'ai pas trouvé de pièce du commerce : **les faire usiner dans la même commande que le capot** donnerait la même finition partout.

### Déclencheur et collier

- **Microrupteur : Omron D2F-01F** ([LCSC](https://www.lcsc.com/datasheet/lcsc_datasheet_1912111437_Omron-Electronics-D2F-01F_C403989.pdf), [TME](https://www.tme.eu/lt/en/details/d2f-01f/microswitches-snap-action/omron-electronic-components/)) : ~0,5 à 1,2 $, clic net, force 0,74 N, un million de déclenchements.
- **Bouton souple vissé :** les boutons du commerce (Artisan Obscura, Vello, JJC, Clever Supply) se vissent dans un filetage de déclencheur « standard ». Je n'ai pas trouvé de douille filetée vendue seule. Option : la faire usiner avec le capot, ou renoncer au bouton souple.
- **Collier OFF / COULEUR / N&B :** un aimant dans le collier et deux capteurs à effet Hall (type DRV5032, moins de 1 € pièce, estimation) lus par le RP2040. Pas de contact qui s'use, et la position OFF réveille le RP2040.

### Capteur d'œil (optionnel)

- **[Adafruit VCNL4040](https://learn.adafruit.com/adafruit-vcnl4040-proximity-sensor)** (4161, ~5,95 $) : détection de proximité de 0 à 200 mm en I2C, à placer près de l'oculaire derrière une petite fenêtre transparente aux infrarouges. Il éteint l'écran quand l'œil s'éloigne, c'est le premier levier d'autonomie. Stock incertain chez Pimoroni.

### Griffe flash

- **Adaptateur [JJC JSC-2](https://kamerastore.com/en-us/products/jjc-jsc-2-hot-shoe-adapter-with-pc-sync-socket)**, démonté pour récupérer la griffe et son contact central, plus un optocoupleur PC817 qui isole le Pi de la tension du flash. Un flash ancien peut envoyer plusieurs centaines de volts sur le contact ([DIY Photography](https://www.diyphotography.net/?p=174013)) : l'optocoupleur n'est pas optionnel.

### Visserie et inserts

- **Inserts laiton à chaud** M2 (caméra) et M2,5 (Pi) : [CNC Kitchen M2 court](https://www.prusa3d.com/product/heat-set-inserts-m2-short-100-pcs/) et [M2,5](https://www.prusa3d.com/product/heat-set-inserts-m2-5-standard-100-pcs/), vendus par Prusa par 100 ; prix non relevés, ~10–15 € les deux sachets (estimation).
- **Trépied :** insert laiton 1/4"-20 à chaud ou à coller (~1–3 € pièce, estimation).
- Vis M2 × 6 et M2,5 × 6 (déjà listées pour la coque d'essai), vis M2 pour le capot.

### Gainage

- Feuille simili-cuir adhésive pour appareil photo : [feuille anglaise 22 × 15 cm](https://ebay.com/itm/174837244536) (~10 £), [Japan Hobby Tool](https://www.ebay.com/p/1453821645) (~19 $). Aki-Asahi, la référence historique, semble ne plus expédier de façon fiable ([Photrio](https://www.photrio.com/forum/threads/aki-asahi-leica-m3-camera-leather-replacement-kit-new.185020)).
- Un acheteur trouve la colle trop faible : maintenir sous pression le temps du séchage.

### Capot en aluminium

- Usinage et anodisation : devis instantané sur [JLCCNC](https://jlccnc.com/capabilities/cnc-machining-service) (alu 6061 ou 7075, anodisation au choix, microbillage à cocher à part), [Hubs](https://www.hubs.com/cnc-machining/metal/aluminum/) (port et douane inclus dans le devis) ou PCBWay. Pas de prix publié pour une petite pièce : il faut déposer le fichier. Mon estimation reste 50 à 100 € pour le capot, plus les molettes si on les ajoute à la commande.

## Ce que ça change au budget

| | Avant (étape 2, `pieces.md`) | Avec ces choix (estimation) |
|---|---|---|
| Viseur | Optique TTArtisan ~50 € | Électronique ~150–180 € + port et douane |
| Charge | 3 à 25 € | ~3–20 € |
| Heure | DS3231 retiré | RV-3028 ~3–10 € |
| Capteurs d'œil, USB-C, liaison HDMI | — | ~20–30 € |

Le budget estimé passe d'environ 500–750 € à **environ 620–900 €**. Le viseur électronique représente à lui seul l'essentiel de la hausse.

## Ordre conseillé

1. **Étape 1 d'abord**, avec le matériel déjà commandé : consommation, bascule, aperçu sur la télé. Ces mesures décident du module de charge et confirment le besoin d'un viseur fluide.
2. **Demander le plan mécanique du viseur électronique** au vendeur, puis je vérifie dans la CAO où il tient. C'est le choix qui peut changer la forme du boîtier.
3. Ensuite seulement, commander : viseur, charge, batterie, capteurs, et faire chiffrer le capot.

## Piste : pièces d'un vieil argentique (2026-12-14)

Un boîtier « pour pièces » (hors d'usage) peut fournir molette de vitesse, déclencheur fileté (ce qui règle la question de la norme ISO 6053), griffe flash, voire molette ISO (« ASA ») ou de correction selon le modèle. À garder : la pièce visible et son axe ; on ajoute dessous l'aimant, le capteur AS5600 et un cran à bille, car le cran d'origine est le plus souvent dans le mécanisme de l'appareil. Le logiciel s'adapte aux graduations (table angle → valeur par molette). À éviter : démonter un appareil qui fonctionne encore. Objectifs et viseur optique de l'argentique : inutilisables ici (champ ×5,6 environ, pas de mise au point visible). La CAO sera adaptée aux cotes des pièces récupérées.

## Pièces du commerce à cotes connues (pour dessiner la maquette sur du réel)

Principe (décision du porteur, 2026-12-14) : acheter le maximum de pièces dont le fabricant publie un modèle 3D ou un plan coté, et ne dessiner sur mesure que ce qui n'existe pas. Fichiers rangés dans `docs/etape2/plans/`.

| Pièce | Référence | Source des cotes | Cotes retenues | État |
|---|---|---|---|---|
| Pi Zero 2 W | Raspberry Pi | Plan officiel (`docs/etape1/plans/`) | 65 × 30, trous M2,5 à 58 × 23 | Exact |
| Caméra | Arducam IMX477 B0240 | Modèle 3D fourni par le porteur | Carte 38 × 38, trous M2 à 34 mm | Exact |
| Microcontrôleur | Waveshare RP2040-Zero | Modèle 3D officiel (`waveshare-rp2040-zero.step.xz`) + plan coté | 18,0 × 24,7 × 5,3 mm (avec USB-C) | Exact |
| Charge + 5 V (option A) | Waveshare UPS HAT (C) | Modèle 3D officiel (`waveshare-ups-hat-c.step`) | 65 × 30, trous 3,0 mm, se fixe sous le Pi par ressorts de contact | Carte exacte ; hauteur des ressorts et du connecteur à mesurer (le modèle 3D est plat) |
| Charge + 5 V (option B) | Module IP5306 USB-C | Annonces de vendeurs, variables | ~19 × 22 à 20 × 25 mm | **Pas de plan fiable** : à mesurer à réception |
| Déclencheur | Omron D2F-01F | Fiche Omron (`omron-d2f.pdf`) ; modèle 3D téléchargeable chez Omron | 12,7 × 5,7 mm, trous Ø 2 mm à 6,5 mm d'entraxe, course 0,5 mm | Exact |
| Molette vitesse (secours) | Adafruit 5528 | Fiche produit | Ø 20 × 12,5 mm, alésage 6 mm, vis 2 mm | Exact (fiche) |
| Molette ISO (secours) | Same Sky SAK-023 (ou SAK-003/004) | Plan sur la fiche DigiKey | Ø ~14,5–14,9 × 12,65–14 mm, axe 6 mm méplat | Plan à relever |
| Molette 16 crans toute faite (essai) | Grayhill 94HBB16RAT, codée 16 positions, cran intégré | Plan Grayhill | ~10,9 × 10,2 × 7,2 mm, broches au pas de 2,54 | Plan à relever ; toucher à juger |
| Piston à bille (cran) | Kipp K0310 M3 / M4 ou RS | Plan fabricant | Selon longueur choisie | Exact |
| Aimant | Radial Magnets 9042 | Fiche | Ø 6 × 2,5 mm | Exact |
| Capteurs AS5600 / VCNL4040 | Adafruit | Fichiers de circuit publiés par Adafruit | ~25 × 18 mm (format habituel, à relever) | À relever |
| Prise USB-C | SparkFun BOB-17110 | Plan SparkFun | à relever | À relever |
| Batterie | Ampul 104050 2 400 mAh | Annonce | 10 × 40 × 50 nominal (+ jeu 0,5–1 mm par face) | Cotes nominales ; mesurer à réception |
| Griffe flash | Norme ISO 518 ; JJC JSC-2 | Norme payante ; pas de plan JJC | Rainure ~18,6 × 2 mm, contact central Ø 5 mm | À mesurer sur la pièce |
| Viseur électronique | YX Microdisplay HMX039 | **Aucun plan publié** | — | Plan à demander au vendeur |

Restent à dessiner sur mesure, faute de pièce du commerce : capot (avec bosse), faces gravées des molettes si l'on n'utilise pas les boutons du commerce, roues crantées (tôle inox découpée au laser), axes des molettes, déclencheur fileté.

## Compléments du 2026-12-14 (soir)

- **Module IP5306 :** modèle 3D simplifié trouvé par le porteur (`plans/ip5306-module-mutz.stl`, auteur MUTZ sur Printables, licence CC BY-NC 4.0 : usage personnel seulement). Carte 25 × 20 mm, 4 mm de haut avec la prise USB-C, qui dépasse de 1 mm. Valable seulement si le module acheté est celui de la photo du modèle. Sa prise USB-C ne transporte sans doute que le courant : la prise de l'appareil reste la carte SparkFun (5 V vers l'entrée du module, D+/D− vers le Pi).
- **Référence qui valide notre base :** le projet EVFCamera (github.com/werksmini/EVFCamera) utilise Pi Zero 2 W + caméra HQ IMX477 + micro-OLED HDMI 0,4" 1280 × 960 à 60 Hz avec oculaire ×12,5, alimentés par un Adafruit bq25185 (boost 5 V de 1 A). Modèle d'écran, dimensions et consommation non publiés. Son déclencheur : Alps SKRNPEE010, contacteur à deux étages (mi-course + déclenchement).
- **Viseurs électroniques candidats** (aucun ne publie de plan, à demander) : YX Microdisplay HMX039 (1024 × 768, oculaire, HDMI, ~189 $) ; Tindie (1024 × 768 + optique, 163 $) ; Hicenda (184–286 $) ; Displayman 0,40" 1440 × 1080, carte mini-HDMI, dégagement oculaire 25 mm, champ 32°, sur devis ; micro-OLED 0,39–0,4" 1280 × 960 HDMI avec oculaire (type EVFCamera), vendeur à trouver.
- **Griffe flash :** au sommet de la bosse du viseur, au-dessus de l'objectif (disposition des appareils à viseur central).
- **Molettes à 16 positions Grayhill pour les trois molettes :** possible si chaque molette a au plus 16 positions (correction : ±2 IL au tiers ou ±3 IL au demi = 13 positions). Rotation sans butée : butée à ajouter dans notre molette si besoin. Supprime capteurs AS5600, aimants et pistons à bille. À juger en main (~5 € la pièce).

## Ce qu'on retient du projet EVFCamera (lecture du 2026-12-14)

Pas de licence publiée : le code n'est pas réutilisable tel quel, seules les idées le sont.
- Même stratégie que notre voie 1 : visée en mode réduit 2028 × 1520 (pixels regroupés), affichage 1280 × 960 par DRM/KMS, bascule de mode du capteur pour chaque photo (`switch_mode`) puis retour. Aucun chiffre publié de délai, de cadence, de démarrage ni de consommation.
- Forçage du mode de l'écran dans `cmdline.txt` : `video=HDMI-A-1:1280x960@60D`, utile si la carte du viseur annonce mal ses modes.
- Mode « loupe » 5× / 10× sur le centre de l'image pour faire la mise au point : à reprendre (un bouton, image agrandie dans le viseur).
- Informations superposées dans le viseur (vitesse, ISO…) rafraîchies 5 fois par seconde : option possible, à discuter (l'idée de départ est un viseur sans informations).
- Jauge de batterie MAX17048 (Adafruit 5580) et capteur d'œil VCNL4040 prévus plus tard ; charge Adafruit bq25185 + boost 5 V (6106).
- Objectifs monture C d'occasion de vidéosurveillance : Fujinon-TV 9 mm f/1,4 (≈ 50 mm équivalent) et 17 mm f/1,7.
- Carte mère maison (KiCad, 110,5 × 55 mm) portant le Pi sur connecteur, la charge, la jauge et les boutons : piste pour une v2 avec moins de fils.

## Molettes : avis sur les encodeurs « à cran dur »

- Grayhill 94H : cran discret et léger (petit commutateur réglé au tournevis), comme on s'y attendait. Bon pour la maquette, pas pour le toucher final.
- Encodeurs Bourns PEC11H, Alps EC11E « fort couple », Grayhill 62AG : beau cran, mais **incrémentaux** (ils comptent des pas, ne connaissent pas leur position). Molette tournée appareil éteint ou batterie vide = gravure et réglage décalés. Écartés pour des molettes gravées.
- Retenu : position absolue (AS5600 + aimant, ou Grayhill 94H) **plus** notre propre cran à bille sur une roue métal sous une molette métal. Variante simple : Grayhill 94H pour la lecture + cran à bille extérieur aligné sur ses 16 positions, qui masque son cran léger.
