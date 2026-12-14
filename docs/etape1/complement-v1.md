# Étape 1 — Ce qui manque pour la maquette v1 et les premiers essais

Établi le 2026-12-14, après les décisions sur le viseur électronique, la suppression de l'heure, les molettes et l'abandon de la poignée. Prix indicatifs, non vérifiés en direct. À regrouper si possible chez un seul distributeur (Mouser, DigiKey ou TME) pour limiter le port.

## Déjà dans le panier de l'étape 1 (rappel)
Pi Zero 2 W, kit caméra Arducam IMX477 + objectif 6 mm, cartes microSD, chargeur, câble à interrupteur, wattmètre USB, adaptateur série, fils, boutons, LED, barrettes, soudure. À ajouter à la main si ce n'est pas fait : adaptateur mini-HDMI → HDMI.
Le jetable AgfaPhoto (viseur optique) ne sert plus : à annuler s'il n'est pas expédié.

## À acheter maintenant

| Article | Qté | Prix indicatif | Pour quoi |
|---|---|---|---|
| Pied à coulisse numérique 150 mm | 1 | ~15–25 € | Mesurer les pièces reçues avant d'imprimer |
| Câble micro-USB qui transporte les données (câble de téléphone, pas « charge seule ») | 1 | ~5 € (souvent déjà à la maison) | Tester le mode clé USB |
| Grayhill 94HBB16RAT (commutateur codé 16 positions) | 3 | ~5 € pièce | Molettes vitesse, ISO, correction de la maquette |
| Alps SKRNPEE010 (déclencheur à deux étages) | 2 | quelques € (estimation) | Déclencheur à mi-course |
| Omron D2F-01F (microrupteur) | 2 | ~1 € pièce | Déclencheur simple, pour comparer |
| Pistons à bille M3 (lot) | 1 lot | ~10 € | Banc d'essai du clic |
| Bouton souple à visser, filetage standard, **Ø 11 mm max, profil bas** (JJC SRB-C11, Artisan Obscura petit modèle, Vello) ; couleur au choix de la porteuse (il cache l'accent rouge du déclencheur : rouge, ou accent déplacé) | 1 | ~10–25 € | Le choisir, et mesurer le filetage |
| Inserts laiton à chaud M2 et M2,5 (sachets) + vis M2 × 6 et M2,5 × 6 | 1 de chaque | ~15–20 € | Fixer caméra, Pi et pièces dans la coque |
| Waveshare RP2040-Zero | 1 | ~5 € | Microcontrôleur (lecture des molettes) |
| Module IP5306 USB-C, **le modèle de la photo du fichier 3D** (25 × 20 mm) | 2 | ~3–5 € pièce | Charge + 5 V |
| Batterie Ampul.eu Li-Pol 104050 2 400 mAh, protection, PH2.0 | 1 | ~8 € | Place dans la coque, puis essais d'autonomie |
| SparkFun USB-C BOB-17110 | 1 | ~3 $ | Prise USB-C de l'appareil (charge + données) |

**Batterie et module de charge : ne rien brancher** avant la procédure d'essai écrite (étape 2). Ils servent d'abord à vérifier la place et à mesurer leurs cotes.

## À ne pas acheter encore
- **Viseur électronique** : plan mécanique à demander aux vendeurs d'abord.
- Capteurs AS5600, aimants, capteur d'œil VCNL4040, griffe flash : après les essais de la maquette.
- Capot et molettes usinés, cartes électroniques sur mesure : étape 2.

## À imprimer (fichiers préparés par Claude)
- Coque d'essai mise à jour : sans poignée ni appui-pouce, bosse provisoire du viseur, logements réels (RP2040-Zero, module IP5306, batterie avec jeu, Grayhill, déclencheur).
- Capuchons de molettes aux vraies dimensions (vitesse ~20 mm, ISO ~14 mm, roue de correction).
- Banc d'essai du clic (roue crantée + piston à bille).

Ordre : recevoir les pièces → prendre les mesures (support d'objectif, trous de la caméra, vis de blocage, pièces ci-dessus) → imprimer.
