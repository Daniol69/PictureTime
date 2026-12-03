# Étape 1 — Liste d'achats

But de l'étape 1 : vérifier sur le vrai matériel que l'appareil démarre vite, déclenche sans délai et produit de bons fichiers RAW, **avant** d'acheter le reste. Tous les articles ci-dessous serviront ensuite dans l'appareil final, sauf ceux marqués « outil », qui restent dans ton atelier.

Les prix sont indicatifs (décembre 2026). Kubii, Gotron, Letmeknow et GoTronic sont des revendeurs officiels Raspberry Pi en France et en Belgique.

## Le cœur de l'appareil

| Article | Qté | Pourquoi | Prix indicatif | Où |
|---|---|---|---|---|
| **Raspberry Pi Zero 2 W**, version **sans connecteurs** (« without headers », pas « WH ») | 1 | Le petit ordinateur de l'appareil. Sans connecteurs, il est plus fin et tu soudes les fils directement. | ~20 € au prix normal, ~50 € sur Amazon | Kubii, Gotron (affichait du stock, à vérifier), précommande Seeed Studio. Sinon Amazon, en choisissant une offre **« expédié par Amazon »**. |
| **Arducam IMX477 Pi HQ Camera avec objectif 6 mm CS** (kit : caméra + objectif 6 mm f/1.2 + nappe 22→22 broches 30 cm + nappe 22→15 broches) | 1 | **Choisie.** Même capteur que la caméra officielle, monture CS, filtre infrarouge fixe (pas la version « NoIR », pas la version « IR-Cut auto »). La nappe 22→22 est celle du Pi Zero 2 W. | ~95,90 € | Amazon |

> Si la caméra est livrée avec une bague « C vers CS » montée, **on la retire** pour visser l'objectif 6 mm, qui est en monture CS directe.
>
> Solution de rechange si ce kit est indisponible : caméra HQ officielle Raspberry Pi version C/CS (~58,50 €, Kubii) + objectif officiel 6 mm (~29,40 €) + nappe Pi Zero 22→15 broches (~4 €).

## Stockage

| Article | Qté | Pourquoi | Prix indicatif | Où |
|---|---|---|---|---|
| **Carte microSD 32 Go**, marquée **A1** (ou A2) et **U3** (ex. SanDisk Extreme, Samsung PRO Plus) | 2 | Une dans l'appareil, une de rechange pour tester une nouvelle version sans effacer l'ancienne. Le marquage A1/A2 compte pour la vitesse de démarrage. | ~10 € pièce | Partout (Fnac, Amazon, LDLC) |
| Lecteur de cartes microSD USB | 1 | **Outil.** Seulement si ton PC n'a pas de lecteur. | ~8 € | Partout |

## Alimentation et mesure

| Article | Qté | Pourquoi | Prix indicatif | Où |
|---|---|---|---|---|
| **Alimentation 5 V, 2,5 A**, sortie **micro-USB** (l'officielle Raspberry Pi convient) | 1 | Le Pi Zero 2 W s'alimente en micro-USB. Un chargeur de téléphone USB-A de 2,4 A ou plus fait aussi l'affaire. | ~10 € | Kubii |
| **Câble micro-USB avec interrupteur** (« câble USB avec bouton on/off ») | 1 | **Outil.** Pour allumer et éteindre proprement, et filmer l'instant exact de l'allumage pendant la mesure du démarrage. | ~4–6 € | Amazon, AliExpress, Kubii |
| **Wattmètre USB** (testeur USB tension/courant, type « USB tester ») | 1 | **Outil.** Pour mesurer ce que consomme l'appareil et dimensionner la batterie. Il faut un modèle USB-A, ou des adaptateurs. | ~10–15 € | Amazon |

## Dépannage et câblage

| Article | Qté | Pourquoi | Prix indicatif | Où |
|---|---|---|---|---|
| **Adaptateur USB vers série 3,3 V** (puce CP2102 ou FT232RL, avec cavalier 3,3 V/5 V) | 1 | **Outil.** Il affiche sur ton PC ce que l'appareil « dit » au démarrage. Indispensable pour diagnostiquer, puisqu'il n'y a pas d'écran. **Il doit fonctionner en 3,3 V** : le 5 V abîmerait le Pi. | ~5–8 € | Amazon, GoTronic |
| Fils dupont **femelle-femelle** (lot) | 1 lot | **Outil.** Pour relier l'adaptateur série sans souder. | ~3 € | Amazon, GoTronic |
| **Bouton-poussoir** à clic franc (6×6 mm ou 12×12 mm, 2 ou 4 broches) | 2 | Le déclencheur provisoire. Un de rechange. | ~1 € | GoTronic, Amazon |
| **LED 3 mm** (verte ou blanche) | 2 | Le voyant « prêt ». | ~0,50 € | GoTronic |
| **Résistance 330 Ω** ¼ W | 2 | Limite le courant de la LED. | ~0,20 € | GoTronic |
| Fil souple fin (AWG 26 à 30), gaine thermorétractable | — | Pour souder le bouton et la LED. Tu as sûrement déjà de quoi faire avec ton matériel de guitare. | ~5 € | — |
| **Barrette mâle sécable 2,54 mm** (un morceau de 3 broches suffit) | 1 | **Nécessaire** : à souder sur les trous 6, 8 et 10 du Pi (sans connecteurs, il n'a que des trous) pour y enficher les fils dupont femelle-femelle de l'adaptateur série. | ~1 € | GoTronic, Amazon |

## Total

| | Prix |
|---|---|
| Pièces qui iront dans l'appareil (Pi à 50 €, kit caméra Arducam avec objectif, 2 cartes, bouton, LED) | ~170 € |
| Outils (alimentation, câble à interrupteur, wattmètre, adaptateur série, fils) | ~35 € |
| **Total étape 1** | **~205 €** (~175 € si tu trouves le Pi à 20 €) |

Sur le budget de l'appareil (400 à 500 €), seuls les ~170 € de pièces comptent. Les outils sont hors budget, comme convenu.

## En parallèle (pas indispensable à l'étape 1, mais utile tôt)

| Article | Qté | Pourquoi | Prix indicatif | Où |
|---|---|---|---|---|
| **Appareil jetable AgfaPhoto LeBox, version « Outdoor » (sans flash)**, objectif 31 mm | 1 | Son viseur sera récupéré pour l'appareil. Faire d'abord les 27 photos, sortir la cartouche (la pellicule est alors entièrement rentrée, rien ne se voile), puis démonter. La version sans flash évite le condensateur haute tension. | ~19 € | Amazon, Fnac, magasins photo |
| **Impression de la maquette de prise en main** (`docs/concepts/maquette/maquette.stl`) | 1 | Juger la taille et la disposition en main avant de dessiner le vrai boîtier. Réglages dans `docs/concepts/maquette/README.md`. | ~15–30 € | Fablab, JLC3DP (FDM), Craftcloud |

## À ne pas acheter maintenant

- Le deuxième objectif, le viseur, la batterie, les molettes : on attend le verdict de l'étape 1.
- La version « M12 » de la caméra HQ, les versions « NoIR » ou « IR-Cut auto », ni la « Camera Module 3 » : ce ne sont pas les bons modules.
- Pour l'appareil final, une nappe 22→22 broches plus courte (5 à 10 cm) sera à prévoir à l'étape 2 : celle de 30 cm du kit est longue pour un boîtier compact.
- Un Pi Zero **W** (première génération, sans « 2 ») : trop lent. Il faut bien le **Zero 2 W**.
- Un kit Pi Zero avec boîtier, alimentation et connecteurs déjà soudés : plus cher, et les connecteurs gênent.
