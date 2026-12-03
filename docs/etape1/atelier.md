# Étape 1 — Mise en route sans soudure (image atelier)

L'image **atelier** (`picturetime-zero2w-atelier.img.xz`) ajoute le Wi-Fi et un accès à distance (SSH) à l'appareil. Avec elle, je peux travailler sur l'appareil depuis ton PC, grâce au contrôle à distance de l'application Claude : lire les journaux, prendre des photos, mettre à jour le programme. **Rien n'est à souder pour commencer.**

- **Voyant :** la petite LED verte du Pi lui-même indique l'état (fixe = prêt, clignotement lent = écriture, clignotement rapide = erreur).
- **Photos :** je peux les déclencher à distance. Le bouton ne sera nécessaire que plus tard, pour mesurer le délai réel au déclenchement et pour l'usage.
- **Réseau :** le Wi-Fi et l'accès SSH démarrent **après** que l'appareil est prêt, pour ne pas fausser la mesure du démarrage.

## Ce qu'il faut

Le Pi Zero 2 W, le kit caméra Arducam branché (voir `montage.md`, section 2), une carte microSD, l'alimentation, ton PC avec l'application Claude (contrôle à distance activé). Rien d'autre.

## 1. Écrire la carte

Comme dans `montage.md`, section 6, mais avec le fichier `picturetime-zero2w-atelier.img.xz`. Avec Raspberry Pi Imager, refuse la « personnalisation de l'OS ».

## 2. Renseigner le Wi-Fi

Après l'écriture, retire et remets la carte dans le PC. Un disque nommé **bootfs** apparaît. Rappel : si Windows propose de formater un autre disque, **Annuler**.

Sur **bootfs**, ouvre `wifi.txt` avec le Bloc-notes et remplace les deux valeurs :

```
ssid=NOM_DE_TON_WIFI
password=TON_MOT_DE_PASSE
```

- Le Pi Zero 2 W ne voit que le **Wi-Fi 2,4 GHz**. Si ta box sépare les réseaux 2,4 et 5 GHz, mets le nom du réseau 2,4 GHz.
- Pas d'espace autour du `=`, pas de guillemets.
- Ce fichier ne quitte pas la carte. Je ne le lis pas et il ne va pas dans le dépôt.

## 3. La clé d'accès SSH

Je m'en occupe par le contrôle à distance, quand tu me donnes accès à ton PC (la carte toujours dans le lecteur) :

- je crée une clé sur ton PC, dans `C:\Users\<toi>\.ssh\picturetime` ;
- je copie sa partie publique dans `ssh_authorized_keys.txt` sur **bootfs**.

L'accès se fait uniquement par cette clé, sans mot de passe.

## 4. Démarrer

1. Éjecte la carte proprement, mets-la dans le Pi, branche l'alimentation.
2. La LED verte du Pi s'allume **fixe** quand l'appareil est prêt (moins d'une minute au tout premier démarrage, qui crée la partition PHOTOS).
3. Le Wi-Fi se connecte dans les secondes qui suivent.
4. Dis-le-moi : je me connecte par ton PC, je retrouve l'appareil sur ton réseau et je fais les vérifications.

## Si ça ne marche pas

| Symptôme | Ce qu'on fait |
|---|---|
| La LED verte ne s'allume jamais fixe | Le programme n'a pas démarré (caméra, carte…). Sans écran ni réseau, il faut l'adaptateur série pour voir pourquoi : soudure de la barrette sur les broches 6, 8 et 10 (`montage.md`, section 4). |
| La LED est fixe, mais l'appareil n'apparaît pas sur le réseau | Vérifier `wifi.txt` (nom exact, 2,4 GHz, mot de passe). Si `reseau.log` existe sur le disque PHOTOS, il indique l'adresse obtenue ou « pas d'adresse ». Sinon, adaptateur série. |
| Tout marche | On fait les mesures de `mesures.md`, en grande partie à distance. |

## Ce que la version atelier ne remplace pas

- **La mesure officielle du temps de démarrage** se fait avec l'image **sans réseau** (`picturetime-zero2w.img.xz`). Le Wi-Fi démarre après l'appareil, mais il occupe quand même le processeur un moment.
- **Le délai au déclenchement** se mesure avec un vrai bouton : le déclenchement à distance passe par le réseau et n'est pas représentatif.
