# Alternatives au Pi Zero 2 W et à la caméra IMX477 (2026-12-14)

Question : existe-t-il des plateformes ou des capteurs plus adaptés, en particulier pour un viseur électronique fluide (≥ 30 images/s) ?

## Le calcul (le « cerveau »)

| Plateforme | Pour | Contre |
|---|---|---|
| **Raspberry Pi Zero 2 W** (actuel) | Le plus économe (≈ 0,6 à 1,2 W au minimum), minuscule, la meilleure chaîne logicielle caméra du monde hobby (libcamera, RAW/DNG, réglages des capteurs). | Connecteur caméra 2 voies : 10 img/s en pleine définition avec l'IMX477 ; 512 Mo de mémoire. |
| **Raspberry Pi 5 / Compute Module 5** | Connecteur 4 voies, processeur d'image récent, 2 à 3 fois plus rapide, ouvre les grands capteurs (1", 4/3). | ≈ 2,3 à 2,7 W au repos, jusqu'à ~6,7 W en charge (CM5) : batterie 3 à 4 fois plus grosse, refroidissement. Le Pi 5 est encombrant (ports) ; le CM5 est compact mais demande une carte support, à faire concevoir. |
| **Rockchip RV1126** (puce de caméra de surveillance) | Fait pour ça : traitement d'image jusqu'à 14 Mpx, deux entrées 4 voies, démarrage annoncé très rapide. | Peu de cartes accessibles (carte d'évaluation ~700 $), outils et documentation difficiles, pas de libcamera : tout le logiciel serait à refaire. Pas raisonnable ici. |
| **Arduino, ESP32** | Très économes, simples. | Beaucoup trop faibles pour un capteur de 12 Mpx en RAW. Ils restent utiles pour les commandes (c'est le rôle du microcontrôleur RP2040 prévu). |

Conclusion : pour un appareil compact et autonome, le Pi Zero 2 W reste le meilleur compromis. Le seul cran au-dessus réaliste est un **Compute Module 5**, au prix d'un appareil plus gros, plus gourmand et d'une carte électronique à concevoir.

## Le capteur

| Capteur | Taille | Définition | Vitesse en pleine définition | Plateforme |
|---|---|---|---|---|
| **IMX477** (actuel) | 1/2,3" | 12 Mpx | ≈ 10 img/s (40 en 3 Mpx) | Pi Zero 2 W |
| IMX585 | 1/1,2" | 8 Mpx | ≈ 30 img/s (une source, à vérifier) | Pi 5 / CM ; la carte StarlightEye n'est plus vendue |
| IMX283 | 1" | 20 Mpx | ≈ 18 img/s | Pi 5 / CM (kit Arducam, Kurokesu) |
| **IMX294** (FourThirdsEye) | 4/3" (Micro 4/3) | 10,7 Mpx | ≈ 58 img/s en 4144 × 2184 (9 Mpx, 16:9) avec surcadençage ; sans, la limite d'≈ 380 Mpix/s donne ≈ 35 img/s en 10,7 Mpx (calcul) | Pi 5 / CM4, ≈ 399 $ |

Le plus intéressant est l'**IMX294** : un capteur Micro 4/3, environ 8 fois la surface du nôtre, très bon la nuit (pixels de 4,6 µm), a priori assez rapide pour un viseur à plus de 30 images/s **sans bascule** (à vérifier), et surtout une **monture Micro 4/3**.

## Les objectifs

- **Avec le capteur actuel :** objectifs de vidéosurveillance (CS) ou industriels (C). Les meilleurs, annoncés pour 12 Mpx, coûtent 150 à 250 $ (voir `docs/etape2/pieces.md`).
- **Avec un capteur Micro 4/3 :** de vrais objectifs photo manuels, avec bague de diaphragme crantée et mise au point douce, pensés pour la photo et non pour la surveillance. Par exemple le TTArtisan 17 mm f/1,4 (≈ 35 mm équivalent), autour de 120 à 160 €. Et tout le parc d'objectifs anciens par bagues d'adaptation.

## Ce que coûterait la voie « Micro 4/3 » (estimations)

- Compute Module 5 + carte support à faire concevoir + FourThirdsEye : de l'ordre de +400 à 600 € par rapport au projet actuel.
- Consommation 4 à 6 W : batterie de 15 à 20 Wh pour 3 h, refroidissement.
- Un boîtier nettement plus gros : un objectif Micro 4/3 seul dépasse souvent 4 cm, et le capteur se monte à 19,25 mm de la face avant. Plutôt le gabarit d'un hybride compact (≈ 120 × 75 × 50 mm, 450 à 550 g, objectif compris).
- Le logiciel de capture actuel se réutilise en grande partie (même libcamera), mais le pilote du capteur vient d'un projet indépendant.

C'est une **version 2 possible**, pas un ajustement de la version actuelle.

## Et le FourThirdsEye sur le Pi Zero 2 W ? (2026-12-14)

- **Pas directement.** Le module demande un connecteur caméra **4 voies** ; celui du Pi Zero 2 W n'en câble que **2**. Le câble se branche (même connecteur 22 broches), mais il manque deux voies de données.
- Même si le capteur et son pilote acceptaient de tourner sur 2 voies (rien ne l'indique : le pilote est écrit pour 4 voies), la cadence tomberait au mieux à la moitié environ : on retomberait sous les 30 images/s visées.
- **Le compromis intéressant est le Compute Module 4 (pas 5)** : il a une entrée caméra 4 voies, et il utilise **la même électronique caméra que le Pi Zero 2 W** (même récepteur, même processeur d'image), sur laquelle FourThirdsEye a été testé. Notre programme fonctionnerait tel quel. Il consomme plus que le Zero mais moins que le CM5, et la carte fait 55 × 40 mm. Il faut toujours une petite carte support à concevoir.
- À vérifier avant toute décision, auprès du concepteur du FourThirdsEye : la cadence obtenue en pleine définition sur CM4, la consommation du module, ses dimensions.

## Sources

- [FourThirdsEye (Hackster)](https://hackster.io/news/will-whang-s-fourthirdseye-puts-a-sony-imx294-sensor-on-your-raspberry-pi-5-or-compute-module-4-db7af9ea10a2), [lancement à 399 $](https://www.hackster.io/news/will-whang-launches-the-fourthirdeye-giving-the-raspberry-pi-5-micro-four-thirds-support-for-399-dc0001c607cc), [caractéristiques et cadences (Electronics-lab)](https://www.electronics-lab.com/news/fourthirdeye-v1-0-micro-four-thirds-m4-3-camera-module-for-raspberry-pi-5-and-cm4-with-imx294-sensor-and-open-source-design/), [CNX Software](https://www.cnx-software.com/2025/03/27/fourthirdseye-is-an-open-source-hardware-10-7mp-imx294-camera-module-for-the-raspberry-pi-5-cm4/)
- [IMX283 sur Pi 5 (Kurokesu)](https://wiki.kurokesu.com/books/raspberry-pi-and-imx283-and-imx477-csi-2-cameras-how-to/export/html), [StarlightEye IMX585](https://www.tindie.com/products/will123321/starlighteye/)
- [Modes de l'IMX477 (TechOverflow)](https://techoverflow.net/2023/07/24/libcamera-hello-output-for-the-raspberry-pi-hq-camera-imx477-sensor)
- [CM5 : consommation (Tom's Hardware)](https://www.tomshardware.com/raspberry-pi/raspberry-pi-compute-module-5-review), [Jeff Geerling](https://www.jeffgeerling.com/blog/2024/raspberry-pi-cm5-2-3x-faster-drop-upgrade-mostly/), [modes basse consommation (Raspberry Pi)](https://www.raspberrypi.com/news/reducing-raspberry-pis-carbon-footprint-with-the-right-low-power-modes/)
- [RV1126 (CNX Software)](https://cnx-software.com/2021/01/22/rockchip-rv1126-ai-camera-soc-features-2-0-tops-npu-promises-250ms-fast-boot)
- [TTArtisan 17 mm f/1,4 M43 (Clifton Cameras)](https://cliftoncameras.co.uk/ttartisan-17mm-f14-aps-c-lens/lens-fitting/m43-mount)
