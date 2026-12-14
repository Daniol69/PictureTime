# Étape 1 — Panier Amazon (version avec soudure)

**Remplacé le 2026-12-14 par `liste-complete-v1.md`** (liste complète de la v1, sans le jetable AgfaPhoto).

Préparé le 2026-12-03. Tu as déjà : multimètre, fer à souder, lecteur microSD.

## Lien d'ajout groupé

En étant connecté à Amazon, ouvre ce lien : il propose d'ajouter tous les articles ci-dessous d'un coup à ton panier. **Vérifie ensuite chaque ligne du panier avant de payer** (vendeur, variante, prix). Je n'ai pas pu vérifier en direct le stock, le prix exact ni le vendeur de chaque article.

https://www.amazon.fr/gp/aws/cart/add.html?ASIN.1=B09KLVX4RT&Quantity.1=1&ASIN.2=B09X7C7LL1&Quantity.2=2&ASIN.3=B07JB6W1KR&Quantity.3=1&ASIN.4=B01GY84NHC&Quantity.4=1&ASIN.5=B0BGPNFDVS&Quantity.5=1&ASIN.6=B0D8Q7GL7K&Quantity.6=1&ASIN.7=B01J7K6HK0&Quantity.7=1&ASIN.8=B0GCJ9S9TC&Quantity.8=1&ASIN.9=B07YG8C4P1&Quantity.9=1&ASIN.10=B09T5YMQQG&Quantity.10=1&ASIN.11=B0BPPD9SP7&Quantity.11=1&ASIN.12=B073CVR26V&Quantity.12=1&ASIN.13=B0FRG1W822&Quantity.13=1&ASIN.14=B000L9PLEK&Quantity.14=1

## À ajouter à la main

- **Kit caméra Arducam IMX477 avec objectif 6 mm CS** (~95,90 €), depuis la page que tu as trouvée : je n'ai pas réussi à retrouver son identifiant Amazon. Vérifie qu'il contient bien la nappe 22→22 broches et qu'il s'agit de la version avec filtre infrarouge (pas « NoIR », pas « IR-Cut auto »).

- **Adaptateur ou câble mini-HDMI vers HDMI** (quelques euros, ajouté le 2026-12-13) : pour tester l'aperçu en direct sur une télé (procédure 7 de `mesures.md`). N'importe quel modèle « mini HDMI mâle vers HDMI femelle » convient.

## Détail

| Article | Qté | Prix indicatif |
|---|---|---|
| [Raspberry Pi Zero 2 W (sans connecteurs)](https://www.amazon.fr/dp/B09KLVX4RT) | 1 | ~24 € (vendeur tiers : vérifier) |
| [SanDisk Extreme 64 Go microSDXC A2 U3 V30](https://www.amazon.fr/dp/B09X7C7LL1) | 2 | ~30–40 € pièce |
| [Chargeur secteur USB-A 5 V 2,4 A (CONECTICPLUS)](https://www.amazon.fr/dp/B07JB6W1KR) | 1 | ~21 € (inutile si tu as un chargeur de téléphone 5 V ≥ 2,4 A) |
| [Câble USB-A → micro-USB avec interrupteur](https://www.amazon.fr/dp/B01GY84NHC) | 1 | ~5 € |
| [Wattmètre USB-A (Aideepen, écran couleur)](https://www.amazon.fr/dp/B0BGPNFDVS) | 1 | ~10–15 € |
| [Adaptateur USB-série CP2102 3,3 V (Heevhas, lot de 2, avec câbles)](https://www.amazon.fr/dp/B0D8Q7GL7K) | 1 | ~9 € |
| [Fils dupont 20 cm, 3 en 1 (femelle-femelle, mâle-femelle, mâle-mâle)](https://www.amazon.fr/dp/B01J7K6HK0) | 1 | ~7 € |
| [Boutons-poussoirs 6×6 mm (lot de 20)](https://www.amazon.fr/dp/B0GCJ9S9TC) | 1 | ~5 € |
| [Assortiment LED 3 mm + résistances (dont 330 Ω, à vérifier)](https://www.amazon.fr/dp/B07YG8C4P1) | 1 | ~10 € |
| [Barrettes mâles 2,54 mm 1×40 (lot de 5)](https://www.amazon.fr/dp/B09T5YMQQG) | 1 | ~5 € |
| [Fil à souder 0,6 mm 50 g sans plomb (Sn99,3 Cu0,7)](https://www.amazon.fr/dp/B0BPPD9SP7) | 1 | ~9 € |
| [Tresses à dessouder (lot de 6 largeurs, EDI-TRONIC)](https://www.amazon.fr/dp/B073CVR26V) | 1 | ~11 € |
| [Fil silicone 28 AWG (rouge/noir) + gaine thermo](https://www.amazon.fr/dp/B0FRG1W822) | 1 | ~10 € |
| [Jetable AgfaPhoto LeBox (choisir la variante « Outdoor » sans flash sur la page)](https://www.amazon.fr/dp/B000L9PLEK) | 1 | ~19 € |

## Points à vérifier dans le panier

- **Pi Zero 2 W** : la fiche principale est vendue par un vendeur tiers (Barium Electronics). Acceptable, mais vérifie la note du vendeur.
- **Jetable AgfaPhoto** : sur la page, choisis la variante **Outdoor** (sans flash) si elle est proposée. Les fiches Amazon de la gamme LeBox sont confuses entre Outdoor et Flash.
- **Chargeur** : retire-le si tu as déjà un chargeur de téléphone USB-A de 5 V et au moins 2,4 A.
- **Cartes microSD** : 2 × 64 Go. Si le prix te paraît élevé, des 32 Go de la même gamme suffisent.
- **Soudure sans plomb** : elle fond plus haut que la soudure au plomb habituelle en guitare. Règle le fer vers 350 °C.
