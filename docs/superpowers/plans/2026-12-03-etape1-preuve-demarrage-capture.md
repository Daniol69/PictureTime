# Étape 1 — Preuve du démarrage rapide et de la capture DNG : plan d'implémentation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Objectif :** prouver, sur un Raspberry Pi Zero 2 W équipé de la caméra HQ, trois choses : un démarrage du levier à « prête » en 5 s au plus (cible 3 s), une latence de déclenchement inférieure à 150 ms, et des fichiers DNG corrects. On le prouve avant d'acheter le reste du matériel.

**Architecture :**
- Une application C++17 (`picturetime`) tourne dans une image Linux minimale construite avec Buildroot (arbre externe dans ce dépôt). Elle pilote le capteur en continu via libcamera, attend l'appui sur un bouton (GPIO, libgpiod), prend la première image dont l'exposition commence après l'appui, et l'écrit en DNG depuis un fil d'écriture séparé, sur une partition exFAT `PHOTOS`.
- Elle journalise les instants de démarrage et les latences, pour que les mesures soient chiffrées et non estimées.
- La logique pure (configuration, exposition, nommage, file d'écriture, DNG) est testée sur PC. Le reste est validé sur l'appareil par le porteur, selon des procédures écrites.

**Tech Stack :** C++17, CMake, GoogleTest (tests sur PC), libcamera (pipeline `rpi/vc4`), libgpiod v2, libtiff, Buildroot 2025.02.x LTS (`raspberrypizero2w_64_defconfig`), Python 3 + rawpy et exiftool (contrôle des DNG sur PC uniquement).

**Spec :** `docs/superpowers/specs/2026-12-03-appareil-photo-design.md` (sections 7.2, 7.3, 8 étape 1)

## Contraintes globales

- Démarrage du levier à « prête » : plafond 5 s, cible environ 3 s, mesuré et décomposé (micrologiciel du Pi, noyau, initialisation caméra).
- Latence de déclenchement : moins de 150 ms entre l'appui et le début d'exposition (percentile 95).
- Un DNG pleine définition (4056 × 3040) à chaque prise.
- Application en C++ directement sur libcamera. Pas de Python sur l'appareil.
- Matériel : Raspberry Pi Zero 2 W + caméra Raspberry Pi HQ (IMX477), monture C/CS, objectif CS 6 mm.
- Système de fichiers racine en lecture seule. Photos sur une partition séparée exFAT nommée `PHOTOS`, lisible nativement sur Mac et Windows.
- Au moins une photo par seconde en rafale manuelle, sans bloquer le déclencheur pendant l'écriture.
- Aucune photo déjà écrite perdue en cas d'extinction : `fsync` du fichier et du dossier après chaque écriture.
- Paramètres lus dans `/data/picturetime.conf` (sur la partition PHOTOS) :
  - `shutter` : `auto`, `1/1000`, `1/500`, `1/250`, `1/125`, `1/60`, `1/30`, `1/15`, `1/8`, `1/4`, `1/2`, `1`
  - `iso` : `auto`, `100`, `200`, `400`, `800`, `1600`, `3200`, `6400`
  - `mode` : `color` ou `bw`
  - `bw_push` : `on` ou `off`
- ISO 100 = gain total 1,0. Le gain analogique est plafonné à 22,26 (maximum de l'IMX477) ; le reste devient un gain numérique. Dans le DNG, ce gain numérique est stocké dans `BaselineExposure = log2(gain numérique)`, et les pixels ne sont pas modifiés.
- Vitesse automatique : exposition maximale de 1/30 s ; au-delà, c'est le gain qui monte.
- Code et identifiants en anglais ; documents destinés au porteur en français, sans jargon inutile.
- Les étapes marquées **[PORTEUR]** sont faites par le porteur sur le matériel réel, sous Windows. Les autres sont faites dans l'environnement de développement (Linux).

## Points d'attention en revue

1. **Courant coupé pendant une écriture (débranchement).** Les photos précédentes doivent rester intactes, et la partition doit rester montable sur Mac et Windows. → Tâche 3 (`fsync` du fichier et du dossier, écriture via fichier temporaire puis renommage) et Tâche 7, essai sur l'appareil.
2. **Partition pleine.** Pas de plantage ni de fichier tronqué : le DNG n'est pas pris et la LED passe en erreur. → Tâche 2, `enough_space`, et Tâche 4.
3. **Appuis plus rapides que l'écriture.** Aucun appui perdu en silence : la file bloque, puis reprend. → Tâche 3, test `PushBlocksWhenFullThenResumes`.
4. **Fichier de configuration absent ou erroné.** Valeurs par défaut (auto, auto, couleur, push activé) et démarrage normal. → Tâche 2, tests du parseur.
5. **Pose longue (1/4 s, 1 s).** L'attente de l'image ne doit pas expirer avant la fin de la pose. → Tâche 2, test de `frame_wait_timeout`.

---

## Structure des fichiers

```
firmware/
  app/
    CMakeLists.txt                 # bibliothèque pt_core (pure, testée sur PC) + exécutable picturetime (matériel)
    src/settings.h/.cpp            # Settings, parse_settings
    src/exposure.h/.cpp            # iso_to_gain, parse_shutter, frame_wait_timeout, exposure_started_after
    src/storage.h/.cpp             # next_photo_index, photo_filename, enough_space
    src/shot_log.h/.cpp            # ShotRecord, csv_header, to_csv_line, boot_line
    src/writer_queue.h/.cpp        # WriterQueue (fil d'écriture borné)
    src/dng_writer.h/.cpp          # RawImage, DngMetadata, write_dng (adapté de rpicam-apps, BSD-2)
    src/hw/capture.h/.cpp          # CaptureSession (libcamera)
    src/hw/gpio.h/.cpp             # ShutterButton, StatusLed (libgpiod v2)
    src/main.cpp                   # assemblage, boucle principale, signaux
    tests/*.cpp                    # GoogleTest
  buildroot-external/
    external.desc, external.mk, Config.in
    configs/picturetime_zero2w_defconfig
    board/picturetime/{config.txt, cmdline.txt, genimage.cfg, post-build.sh, post-image.sh, linux-fastboot.fragment}
    board/picturetime/rootfs-overlay/etc/{inittab, init.d/S10firstboot, init.d/S50picturetime, fstab}
    package/picturetime-app/{Config.in, picturetime-app.mk}
  scripts/build-image.sh           # clone Buildroot à la version figée, build, compresse l'image
  scripts/buildroot-version        # une ligne : tag Buildroot figé
tools/check_dng.py                 # contrôle d'un DNG sur PC (rawpy + exiftool)
docs/etape1/achats.md              # liste d'achats de l'étape 1
docs/etape1/montage.md             # câblage et soudure, pas à pas
docs/etape1/mesures.md             # procédures de mesure + tableau de résultats
```

---

### Tâche 1 : liste d'achats et guide de montage

À livrer en premier : les délais de livraison sont les plus longs du projet.

**Fichiers :**
- Créer : `docs/etape1/achats.md`, `docs/etape1/montage.md`

**Interfaces :**
- Produit : les broches utilisées par toutes les tâches suivantes.
  - Déclencheur : GPIO17 (broche physique 11) vers la masse (broche 9), pull-up interne.
  - LED : GPIO27 (broche 13) → résistance 330 Ω → LED → masse (broche 14).
  - Console série : TX GPIO14 (broche 8), RX GPIO15 (broche 10), masse (broche 6), en 3,3 V.

- [ ] **Étape 1 : écrire `docs/etape1/achats.md`**

Un tableau article / quantité / pourquoi / prix indicatif / où l'acheter. Articles :
- Pi Zero 2 W sans connecteurs (Kubii, Gotron, précommande Seeed ; sinon Amazon, « expédié par Amazon »).
- Caméra Raspberry Pi HQ, version **C/CS**.
- Nappe caméra pour Pi Zero (22 broches vers 15 broches), 15 cm.
- Objectif CS 6 mm (l'objectif officiel Raspberry Pi 6 mm).
- 2 cartes microSD 32 Go A1/U3 et un lecteur USB de microSD si besoin.
- Alimentation 5 V 2,5 A en micro-USB, et un câble micro-USB avec interrupteur (pour mesurer le démarrage).
- Adaptateur USB-série 3,3 V (CP2102 ou FT232) et des fils dupont femelle.
- Wattmètre USB.
- Un bouton-poussoir, une LED 3 mm, une résistance 330 Ω et du fil fin.

Ajouter une ligne de total (environ 150 à 180 € avec le Pi à 50 €). Préciser que tous ces achats restent utiles pour l'appareil final, sauf l'outillage.

- [ ] **Étape 2 : écrire `docs/etape1/montage.md`**

Contenu, pas à pas :
- Branchement de la nappe : sens des contacts côté Pi et côté caméra, verrou à soulever.
- Soudure de fils directement sur les pastilles GPIO listées ci-dessus, sans connecteur 40 broches. Ajouter un schéma ASCII des broches 1 à 14.
- Installation de PuTTY, réglage à 115200 bauds, et repérage du port COM dans le Gestionnaire de périphériques.
- Écriture de l'image avec Raspberry Pi Imager : « Use custom », image `.img.xz`.
- Avertissement : en insérant la carte dans un PC Windows, une fenêtre propose de formater une partition illisible. Il faut **toujours annuler**.

- [ ] **Étape 3 : relecture**

Vérifier que les numéros de broches sont identiques dans `montage.md`, dans la section Interfaces ci-dessus et dans la Tâche 4.

- [ ] **Étape 4 : commit**

```bash
git add docs/etape1/achats.md docs/etape1/montage.md
git commit -m "docs: liste d'achats et guide de montage de l'étape 1"
```

---

### Tâche 2 : logique pure (configuration, exposition, nommage, journal)

**Fichiers :**
- Créer : `firmware/app/CMakeLists.txt`, `src/settings.{h,cpp}`, `src/exposure.{h,cpp}`, `src/storage.{h,cpp}`, `src/shot_log.{h,cpp}`
- Tests : `firmware/app/tests/{settings_test,exposure_test,storage_test,shot_log_test}.cpp`

**Interfaces (namespace `pt`) :**
- Produit :
  - `enum class ColorMode { Color, BW };`
  - `struct Settings { std::optional<int> shutter_us; std::optional<int> iso; ColorMode mode = ColorMode::Color; bool bw_push = true; };` (`nullopt` = auto)
  - `struct ParseResult { Settings settings; std::vector<std::string> warnings; };`
  - `ParseResult parse_settings(std::string_view text);` : lignes `clé = valeur`, `#` pour les commentaires, espaces ignorés. Une clé inconnue ou une valeur invalide produit un avertissement et garde la valeur par défaut.
  - `std::optional<int> parse_shutter(std::string_view)` : `"1/125"` → 8000 µs, `"1"` → 1 000 000 µs. Seules les valeurs de la liste des contraintes globales sont acceptées.
  - `struct GainSplit { float analogue; float digital; };` `GainSplit iso_to_gain(int iso);` avec `constexpr float kMaxAnalogueGain = 22.26f;`
  - `std::chrono::milliseconds frame_wait_timeout(uint32_t exposure_us);` = max(1000 ms, 3 × exposition + 200 ms)
  - `struct FrameInfo { uint64_t sensor_ts_ns; uint32_t exposure_us; uint64_t sequence; };`
  - `bool exposure_started_after(const FrameInfo&, uint64_t press_ts_ns);` : vrai si `sensor_ts_ns - exposure_us*1000 >= press_ts_ns`. Hypothèse : `SensorTimestamp` de libcamera sur Pi correspond au début de lecture de la trame, c'est-à-dire à la fin d'exposition de la première ligne. L'hypothèse est vérifiée sur matériel à la Tâche 6, étape 3. Si elle est fausse, on retire la soustraction ici et dans `to_csv_line`, et on met les tests à jour.
  - `int next_photo_index(const std::vector<std::string>& filenames);` : 1 + le plus grand `N` des noms `PT_NNNNN.DNG` (insensible à la casse) ; 1 s'il n'y en a aucun ; lève `std::runtime_error` au-delà de 99999.
  - `std::string photo_filename(int index);` → `"PT_00042.DNG"`
  - `bool enough_space(uint64_t free_bytes);` : vrai si l'espace libre est d'au moins `kMinFreeBytes = 64 * 1024 * 1024`.
  - `struct ShotRecord { int index; uint64_t press_ts_ns; uint64_t sensor_ts_ns; uint32_t exposure_us; float analogue_gain; float digital_gain; uint32_t write_ms; };`
  - `std::string csv_header();` → `"index,press_ns,sensor_ns,latency_ms,exposure_us,analogue_gain,digital_gain,write_ms"`
  - `std::string to_csv_line(const ShotRecord&);` : `latency_ms` = (sensor − exposition − appui) / 1e6, avec 1 décimale ; gains avec 2 décimales.
  - `std::string boot_line(double app_start_s, double ready_s);` → `"app_start_s=1.234 ready_s=2.345"` (3 décimales)

- [ ] **Étape 1 : écrire les tests en échec**

```cpp
TEST(Settings, EmptyTextGivesDefaults) {
  auto r = pt::parse_settings("");
  EXPECT_FALSE(r.settings.shutter_us); EXPECT_FALSE(r.settings.iso);
  EXPECT_EQ(r.settings.mode, pt::ColorMode::Color); EXPECT_TRUE(r.settings.bw_push);
  EXPECT_TRUE(r.warnings.empty());
}
TEST(Settings, ParsesAllKeys) {
  auto r = pt::parse_settings("# c\nshutter = 1/125\niso=1600\nmode=bw\nbw_push=off\n");
  EXPECT_EQ(*r.settings.shutter_us, 8000); EXPECT_EQ(*r.settings.iso, 1600);
  EXPECT_EQ(r.settings.mode, pt::ColorMode::BW); EXPECT_FALSE(r.settings.bw_push);
}
TEST(Settings, InvalidValueWarnsAndKeepsDefault) {
  auto r = pt::parse_settings("iso=250\nfoo=bar\n");
  EXPECT_FALSE(r.settings.iso); EXPECT_EQ(r.warnings.size(), 2u);
}
TEST(Exposure, ShutterValues) {
  EXPECT_EQ(*pt::parse_shutter("1/1000"), 1000); EXPECT_EQ(*pt::parse_shutter("1/4"), 250000);
  EXPECT_EQ(*pt::parse_shutter("1"), 1000000); EXPECT_FALSE(pt::parse_shutter("1/100"));
}
TEST(Exposure, IsoSplitsGain) {
  auto g100 = pt::iso_to_gain(100); EXPECT_FLOAT_EQ(g100.analogue, 1.0f); EXPECT_FLOAT_EQ(g100.digital, 1.0f);
  auto g1600 = pt::iso_to_gain(1600); EXPECT_FLOAT_EQ(g1600.analogue, 16.0f); EXPECT_FLOAT_EQ(g1600.digital, 1.0f);
  auto g6400 = pt::iso_to_gain(6400); EXPECT_FLOAT_EQ(g6400.analogue, 22.26f); EXPECT_NEAR(g6400.digital, 64.0f / 22.26f, 1e-4);
}
TEST(Exposure, WaitTimeoutCoversLongExposures) {
  EXPECT_EQ(pt::frame_wait_timeout(8000).count(), 1000);
  EXPECT_EQ(pt::frame_wait_timeout(1000000).count(), 3200);
}
TEST(Exposure, StartedAfterPress) {
  pt::FrameInfo f{ /*sensor*/ 1'000'000'000, /*exp*/ 10'000, 1 };
  EXPECT_TRUE(pt::exposure_started_after(f, 990'000'000));
  EXPECT_FALSE(pt::exposure_started_after(f, 990'000'001));
}
TEST(Storage, NextIndex) {
  EXPECT_EQ(pt::next_photo_index({}), 1);
  EXPECT_EQ(pt::next_photo_index({"PT_00007.DNG", "pt_00012.dng", "notes.txt", "PT_00003.DNG.tmp"}), 13);
  EXPECT_THROW(pt::next_photo_index({"PT_99999.DNG"}), std::runtime_error);
}
TEST(Storage, FilenameAndSpace) {
  EXPECT_EQ(pt::photo_filename(42), "PT_00042.DNG");
  EXPECT_FALSE(pt::enough_space(64ull * 1024 * 1024 - 1)); EXPECT_TRUE(pt::enough_space(64ull * 1024 * 1024));
}
TEST(ShotLog, CsvLine) {
  pt::ShotRecord r{5, 1'000'000'000, 1'060'000'000, 10'000, 4.0f, 1.0f, 820};
  EXPECT_EQ(pt::to_csv_line(r), "5,1000000000,1060000000,50.0,10000,4.00,1.00,820");
  EXPECT_EQ(pt::boot_line(1.2341, 2.5), "app_start_s=1.234 ready_s=2.500");
}
```

- [ ] **Étape 2 : vérifier l'échec**

Lancer : `cmake -S firmware/app -B build/host -DPT_HOST_ONLY=ON && cmake --build build/host && ctest --test-dir build/host`
Attendu : échec de compilation (symboles `pt::` non définis).

- [ ] **Étape 3 : implémenter**

Écrire les quatre modules avec les signatures ci-dessus. `CMakeLists.txt` :
- une bibliothèque statique `pt_core` (settings, exposure, storage, shot_log, plus writer_queue et dng_writer à la Tâche 3) ;
- avec l'option `PT_HOST_ONLY=ON` : GoogleTest via `FetchContent`, et pas d'exécutable `picturetime` ;
- avec `PT_HOST_ONLY=OFF` (Buildroot) : l'exécutable `picturetime`, lié à libcamera, libgpiod et libtiff, installé dans `bin/`.

- [ ] **Étape 4 : vérifier le succès**

Même commande. Attendu : `100% tests passed`.

- [ ] **Étape 5 : commit**

```bash
git add firmware/app
git commit -m "feat(app): configuration, exposition, nommage et journal"
```

---

### Tâche 3 : file d'écriture et écriture DNG

**Fichiers :**
- Créer : `src/writer_queue.{h,cpp}`, `src/dng_writer.{h,cpp}`, `tools/check_dng.py`
- Tests : `tests/writer_queue_test.cpp`, `tests/dng_writer_test.cpp`

**Interfaces :**
- Consomme : rien de la Tâche 2.
- Produit :
  - `class WriterQueue { public: explicit WriterQueue(size_t capacity); void push(std::function<void()> job); void drain(); size_t pending() const; ~WriterQueue(); };`
    - Un seul fil d'exécution ; les tâches s'exécutent dans l'ordre.
    - `push` bloque tant que `pending() >= capacity`. `pending` compte aussi la tâche en cours.
    - `drain` attend que la file soit vide.
    - Le destructeur exécute les tâches restantes avant de rejoindre le fil.
    - Une exception dans une tâche est attrapée et journalisée (stderr), et la file continue.
  - `enum class BayerOrder { RGGB, GRBG, GBRG, BGGR };`
  - `struct RawImage { uint32_t width, height, stride; BayerOrder order; int bits; bool csi2_packed; const uint8_t* data; };`
  - `struct DngMetadata { uint32_t exposure_us; float analogue_gain; float digital_gain; std::array<float, 2> colour_gains /* R,B */; std::array<float, 9> ccm; uint32_t black_level; std::string datetime /* "YYYY:MM:DD HH:MM:SS" */; };`
  - `void write_dng(const std::string& final_path, const RawImage&, const DngMetadata&);`
    - Écrit d'abord `final_path + ".tmp"`, fait `fsync`, renomme en `final_path`, puis fait `fsync` du dossier.
    - Lève `std::runtime_error` en cas d'échec, et ne laisse pas de `.tmp` derrière.

- [ ] **Étape 1 : écrire les tests en échec**

```cpp
TEST(WriterQueue, RunsJobsInOrder)              // pousse 1, 2, 3 ; drain ; le vecteur vaut {1, 2, 3}
TEST(WriterQueue, PushBlocksWhenFullThenResumes)
  // capacité 1 ; la tâche A attend une promesse ; un push(B) dans un autre fil ne retourne pas avant 100 ms ;
  // on libère A ; B s'exécute ; pending() == 0 après drain
TEST(WriterQueue, DestructorFinishesPendingJobs) // 3 tâches poussées, destruction, compteur == 3
TEST(WriterQueue, ThrowingJobDoesNotStopQueue)   // la 1re lève une exception, la 2e s'exécute
TEST(DngWriter, WritesReadableFileAtomically)
  // image 64x48 RGGB 12 bits non compressée (dégradé), black_level 256, digital_gain 2.0
  // après write_dng : le fichier existe, pas de .tmp ;
  // `python3 -I tools/check_dng.py <fichier> --width 64 --height 48 --cfa RGGB --black 256 --baseline-exposure 1.0`
  // renvoie 0
TEST(DngWriter, FailureLeavesNoTempFile)         // dossier inexistant → lève une exception ; aucun .tmp créé
```

`tools/check_dng.py` charge le fichier avec `rawpy`. Il vérifie les dimensions, le motif CFA et le niveau de noir, puis lit `BaselineExposure` avec `exiftool -n -BaselineExposure`. Il renvoie 0 si tout correspond, 1 sinon, en affichant l'écart. Le lancer avec `python -I`.

- [ ] **Étape 2 : vérifier l'échec**

Lancer : `cmake --build build/host && ctest --test-dir build/host -R "WriterQueue|DngWriter"`
Attendu : échec de compilation.

- [ ] **Étape 3 : implémenter**

- `WriterQueue` : `std::thread` + `std::mutex` + deux `std::condition_variable` (place libre, file vide).
- `write_dng` : adapter `image/dng.cpp` de rpicam-apps (licence BSD-2-Clause, garder l'en-tête de licence et l'attribution).
  - Garder la conversion du format CSI-2 compacté 12 bits vers 16 bits.
  - Garder les balises CFA, la matrice couleur calculée à partir de `ccm` et `colour_gains`, le niveau de noir et le niveau de blanc 4095.
  - Ajouter `BaselineExposure = log2(digital_gain)`.
  - Supprimer la vignette.
  - Écrire `Make = "PictureTime"`, `Model = "PT-1"`, `DateTime = datetime`, plus la vitesse et l'ISO EXIF : ISO = arrondi(100 × gain analogique × gain numérique).
- Installer sur la machine de développement : `pip install rawpy` et `apt-get install -y libimage-exiftool-perl libtiff-dev`.

- [ ] **Étape 4 : vérifier le succès**

Lancer : `ctest --test-dir build/host`
Attendu : `100% tests passed`.

- [ ] **Étape 5 : commit**

```bash
git add firmware/app tools/check_dng.py
git commit -m "feat(app): file d'écriture bornée et écriture DNG atomique"
```

---

### Tâche 4 : parties matérielles et application complète

Ces parties ne se testent pas sur PC. On vérifie qu'elles compilent ici, puis la vérification fonctionnelle se fait à la Tâche 6.

**Fichiers :**
- Créer : `src/hw/capture.{h,cpp}`, `src/hw/gpio.{h,cpp}`, `src/main.cpp`

**Interfaces :**
- Consomme : toutes les interfaces des Tâches 2 et 3.
- Produit :
  - `struct CapturedFrame { std::vector<uint8_t> pixels; RawImage image /* data pointe vers pixels */; FrameInfo info; DngMetadata md; };`
  - `class CaptureSession { public: explicit CaptureSession(const Settings&); void start(); std::optional<CapturedFrame> wait_frame_after(uint64_t press_ts_ns, std::chrono::milliseconds timeout); void stop(); };`
  - `class ShutterButton { public: ShutterButton(const char* chip, unsigned line); std::optional<uint64_t> wait_press(std::chrono::milliseconds timeout); };` : horodatage de l'événement en ns, horloge `CLOCK_MONOTONIC`.
  - `enum class LedState { Off, Ready, Writing, Error };` `class StatusLed { public: StatusLed(const char* chip, unsigned line); void set(LedState); };`

- [ ] **Étape 1 : implémenter `CaptureSession`**

Configuration :
- Deux flux : `Raw` (4056 × 3040, `SRGGB12_CSI2P`) et `Viewfinder` (640 × 480, `YUV420`). Le second sert seulement à faire tourner l'ISP, donc la mesure d'exposition et la balance des blancs automatiques.
- 4 tampons par flux, requêtes remises en file en continu.

Commandes libcamera selon `Settings` :
- Vitesse fixe : `ExposureTime`.
- ISO fixe : `AnalogueGain = iso_to_gain(iso).analogue`. Le gain numérique reste à 1 dans le flux : il ne sert qu'au DNG.
- Vitesse sur auto : `FrameDurationLimits` limité pour une exposition d'au plus 33 333 µs.
- Avec une vitesse longue fixe, `FrameDurationLimits` doit autoriser cette durée.

`wait_frame_after` :
- Prend la première requête terminée dont `exposure_started_after(info, press)` est vrai.
- Copie le tampon Raw dans `pixels`.
- Remplit `md` à partir de la métadonnée de la requête : `ExposureTime`, `AnalogueGain`, `ColourGains`, `ColourCorrectionMatrix`, `SensorBlackLevels[0] >> 4` (rapporté à 12 bits). `digital_gain` vient de `iso_to_gain` si l'ISO est fixe, sinon 1.
- Remplit `info.sensor_ts_ns` à partir de `SensorTimestamp`.

- [ ] **Étape 2 : implémenter `ShutterButton` et `StatusLed`**

- `ShutterButton` : libgpiod v2, `/dev/gpiochip0`, ligne 17, entrée, pull-up, front descendant, anti-rebond 5 ms, horloge d'événement `GPIOD_LINE_CLOCK_MONOTONIC`.
- `StatusLed` : ligne 27 en sortie, et un fil de clignotement.

| État | Comportement de la LED |
|---|---|
| `Off` | éteinte |
| `Ready` | allumée fixe |
| `Writing` | clignote à 4 Hz tant que `WriterQueue::pending() > 0` |
| `Error` | clignote à 10 Hz pendant 2 s, puis retour à l'état précédent |

Si le paquet Buildroot ne fournit que libgpiod v1, utiliser l'API v1 (`gpiod_line_request_both_edges_events_flags` + `gpiod_line_event_read`) avec la même interface publique.

- [ ] **Étape 3 : implémenter `main.cpp`**

Séquence au démarrage :
1. Écrire dans `boot.log` le moment de lancement de l'application (horloge `CLOCK_BOOTTIME`).
2. Lire `/data/picturetime.conf` ; s'il est absent, prendre les valeurs par défaut. Les avertissements vont sur stderr.
3. Ouvrir la LED, le bouton et la caméra, puis lancer `start()`.
4. Attendre 3 requêtes terminées, le temps que l'exposition automatique converge.
5. Passer la LED en `Ready` et écrire `boot_line(...)` dans `/data/boot.log`.
6. Créer `WriterQueue(3)`.

Boucle de prise de vue :
1. `wait_press`.
2. Vérifier l'espace libre de `/data` avec `statvfs` et `enough_space`. S'il manque de la place : LED `Error`, et on reprend la boucle.
3. `wait_frame_after(press, frame_wait_timeout(exposition))`.
4. Calculer l'index avec `next_photo_index` sur le contenu de `/data/DCIM` au démarrage, puis l'incrémenter en mémoire.
5. `push` d'une tâche qui fait `write_dng` dans `/data/DCIM/PT_NNNNN.DNG`, puis ajoute une ligne `to_csv_line` à `/data/latency.csv` (en-tête si le fichier est nouveau) et fait `fsync`.

Toutes les 60 s, écrire dans `picturetime.log` la température du processeur, lue dans `/sys/class/thermal/thermal_zone0/temp`.

Sur `SIGTERM` ou `SIGINT` : `stop`, `drain`, `sync`, puis sortie avec le code 0.

- [ ] **Étape 4 : vérifier que l'ensemble compile pour la cible**

C'est fait à la Tâche 5, étape 4 (build Buildroot du paquet). Ici, vérifier seulement que les tests PC passent toujours :

Lancer : `ctest --test-dir build/host`
Attendu : `100% tests passed`.

- [ ] **Étape 5 : commit**

```bash
git add firmware/app/src
git commit -m "feat(app): capture libcamera, GPIO et boucle principale"
```

---

### Tâche 5 : image Buildroot de base et livraison

**Fichiers :**
- Créer : tout `firmware/buildroot-external/`, `firmware/scripts/build-image.sh`, `firmware/scripts/buildroot-version` (contenu : `2025.02.1`, à remplacer par le dernier tag `2025.02.x` existant au moment de l'exécution)

**Interfaces :**
- Consomme : l'exécutable `picturetime` (Tâche 4), les broches (Tâche 1).
- Produit : `output/picturetime-zero2w.img.xz`. Partitions :
  - p1 : `bootfs`, vfat, 64 Mo ;
  - p2 : racine ext4 montée en lecture seule, 256 Mo ;
  - p3 : `PHOTOS`, exFAT, créée au premier démarrage sur le reste de la carte.

- [ ] **Étape 1 : écrire l'arbre externe**

Defconfig dérivé de `raspberrypizero2w_64_defconfig`, avec en plus :
- `BR2_PACKAGE_LIBCAMERA=y`, `BR2_PACKAGE_LIBCAMERA_PIPELINE_RPI_VC4=y`
- `BR2_PACKAGE_LIBTIFF=y`, `BR2_PACKAGE_LIBGPIOD2=y` (sinon `LIBGPIOD`)
- `BR2_PACKAGE_EXFATPROGS=y`, `BR2_PACKAGE_UTIL_LINUX_SFDISK` et `PARTX`
- `BR2_PACKAGE_PICTURETIME_APP=y`
- `BR2_TARGET_GENERIC_GETTY_PORT="ttyS0"`, `BR2_ROOTFS_OVERLAY`, les scripts post-build et post-image
- Pas d'OpenSSH ni de Wi-Fi.

Paquet `picturetime-app` : `cmake-package`, source locale `$(BR2_EXTERNAL_PICTURETIME_PATH)/../app`, option `-DPT_HOST_ONLY=OFF`.

`config.txt` de départ (non optimisé) : `dtoverlay=imx477`, `camera_auto_detect=0`, `enable_uart=1`, `arm_64bit=1`, `kernel=Image`.

`cmdline.txt` : `root=/dev/mmcblk0p2 rootfstype=ext4 ro rootwait console=serial0,115200`

`S10firstboot` : si `/dev/mmcblk0p3` n'existe pas, créer la partition avec `sfdisk --append` sur le reste de la carte, puis `partx -a`, `mkfs.exfat -L PHOTOS`.

`fstab` : `/dev/mmcblk0p3 /data exfat noatime 0 0`. Le script crée aussi `/data/DCIM`.

`S50picturetime` : `modprobe -a imx477 bcm2835-unicam bcm2835-isp`, puis lance `picturetime` en arrière-plan. Il journalise vers `/data/picturetime.log`, ou vers la console si `/data` n'est pas monté.

- [ ] **Étape 2 : écrire `build-image.sh`**

Le script :
1. Clone Buildroot au tag de `buildroot-version` dans `build/buildroot` (pas de reclonage s'il est déjà présent).
2. Lance `make BR2_EXTERNAL=firmware/buildroot-external picturetime_zero2w_defconfig`, puis `make`.
3. Compresse `sdcard.img` avec `xz -T0 -9` vers `output/picturetime-zero2w.img.xz`.
4. Affiche la taille et le SHA-256.

- [ ] **Étape 3 : lancer le build**

Lancer : `firmware/scripts/build-image.sh 2>&1 | tail -20` (en arrière-plan : compter 1 à 3 h la première fois).
Attendu : `output/picturetime-zero2w.img.xz` existe ; le binaire est présent dans `build/buildroot/output/target/usr/bin/picturetime`.

- [ ] **Étape 4 : vérifier le contenu de l'image**

Lancer : `file build/buildroot/output/target/usr/bin/picturetime && ls build/buildroot/output/target/usr/lib/libcamera/ipa/`
Attendu : `ELF 64-bit ... ARM aarch64`, et un module IPA `ipa_rpi_vc4.so`. Noter si un fichier de signature `.sign` est présent : sans signature, l'IPA tourne dans un processus isolé, ce qui ralentit le démarrage. À traiter à la Tâche 7.

- [ ] **Étape 5 : livrer l'image au porteur**

Envoyer `output/picturetime-zero2w.img.xz` avec l'outil d'envoi de fichiers de la session. Si l'envoi échoue (taille), découper en morceaux de 90 Mo (`split -b 90M`), les committer sur une branche dédiée `images/etape1`, et documenter dans `docs/etape1/montage.md` comment les recoller sous Windows avec `copy /b`. Ne jamais committer l'image sur la branche de développement.

- [ ] **Étape 6 : commit**

```bash
git add firmware/buildroot-external firmware/scripts .gitignore   # .gitignore : build/ et output/
git commit -m "feat(image): image Buildroot de base pour Pi Zero 2 W"
```

---

### Tâche 6 : premières mesures sur l'appareil

**Fichiers :**
- Créer : `docs/etape1/mesures.md` (procédures + tableau de résultats, rempli au fur et à mesure)

**Interfaces :**
- Consomme : l'image de la Tâche 5, le montage de la Tâche 1.
- Produit : des chiffres de référence (démarrage, latence, cadence, DNG) qui pilotent la Tâche 7.

- [ ] **Étape 1 : écrire `docs/etape1/mesures.md`**

Quatre procédures numérotées, en français simple.

1. **Premier démarrage (création de PHOTOS).** Brancher la console série et vérifier dans PuTTY la création de la partition, puis l'allumage fixe de la LED.
2. **Temps de démarrage.**
   - Filmer au ralenti avec un téléphone (240 i/s) l'interrupteur du câble et la LED. Compter les images entre l'action sur l'interrupteur et l'allumage de la LED.
   - Faire 5 démarrages et relever chaque valeur.
   - Relever aussi `/data/boot.log`.
   - La part « micrologiciel » vaut : temps filmé − `ready_s`.
3. **Latence et cadence.**
   - Avec `shutter=1/125` et `iso=auto`, 20 appuis espacés.
   - Avec `shutter=1/30` et `iso=1600` dans une pièce sombre, 20 appuis.
   - Avec `shutter=1/4`, 10 appuis (sert à vérifier le sens de l'horodatage du capteur).
   - Puis 10 appuis aussi rapides que possible.
   - Récupérer `/data/latency.csv`.
4. **Contrôle des DNG.**
   - Ouvrir 3 photos de jour et 3 de nuit dans Lightroom (ou darktable).
   - Vérifier : pas de message d'erreur, couleurs plausibles, pas de dominante rose, balance des blancs « telle que prise » correcte.
   - Débrancher l'alimentation pendant une rafale, puis vérifier que la carte se monte sur le PC et que les photos précédentes s'ouvrent.
5. **Consommation et chaleur.** Wattmètre USB entre l'alimentation et le Pi : relever la puissance au repos (appareil prêt, capteur actif) après 5 min, et pendant une rafale. La température du processeur est lue dans `picturetime.log` après 15 min.

Tableau des résultats, avec une colonne « critère » :

| Mesure | Critère |
|---|---|
| Démarrage, moyenne sur 5 | ≤ 5 s (cible 3 s) |
| Latence, percentile 95 | < 150 ms |
| Cadence | ≥ 1 photo/s sur 10 appuis, aucune photo manquante |
| DNG | s'ouvrent sans erreur |
| Coupure | aucune photo antérieure perdue |
| Consommation au repos | relevée (en W), pour dimensionner la batterie (spec : 1 à 1,5 W attendus) |
| Température après 15 min | relevée (°C), comme référence avant de fermer le boîtier |

- [ ] **Étape 2 [PORTEUR] : exécuter les quatre procédures**

Renvoyer `boot.log`, `latency.csv`, `picturetime.log`, la sortie console du premier démarrage et 2 DNG (un de jour, un de nuit).

- [ ] **Étape 3 : analyser et remplir le tableau**

Calculer le percentile 95 de la colonne `latency_ms` sur les 40 appuis espacés. Vérifier que toutes les latences sont positives et inférieures à 1 s ; sinon, les horloges du bouton et du capteur ne sont pas dans le même domaine, et il faut corriger l'horloge GPIO. Comparer ensuite les latences à 1/4 s et à 1/125 s : si celles à 1/4 s sont décalées d'environ 250 ms vers le négatif, ou s'il y a des images prises avant l'appui, l'hypothèse sur `SensorTimestamp` (Tâche 2) est fausse et il faut la corriger. Lancer `tools/check_dng.py` sur les 2 DNG.

- [ ] **Étape 4 : commit**

```bash
git add docs/etape1/mesures.md
git commit -m "docs: résultats des mesures de référence de l'étape 1"
```

---

### Tâche 7 : optimisation du démarrage

On procède par paliers : chaque palier demande au porteur de réécrire une carte et de refaire la procédure de démarrage (5 démarrages). On ne garde un changement que s'il améliore le temps sans casser la capture. On s'arrête dès qu'on atteint 3 s.

**Fichiers :**
- Modifier : `board/picturetime/config.txt`, `cmdline.txt`, `linux-fastboot.fragment`, `rootfs-overlay/etc/inittab` et `init.d/*`, le defconfig, `docs/etape1/mesures.md`

**Interfaces :**
- Consomme : les mesures de référence de la Tâche 6.
- Produit : une image optimisée, et une ligne par palier dans le tableau de `mesures.md`.

- [ ] **Étape 1 : palier A, micrologiciel et ligne de commande**

`config.txt` : ajouter `boot_delay=0`, `disable_splash=1`, `dtoverlay=disable-bt`, `dtoverlay=disable-wifi`, `dtparam=audio=off`, `display_auto_detect=0`.

`cmdline.txt` : ajouter `quiet loglevel=0 fastboot`, et `console=` seulement dans une variante de débogage (`picturetime_zero2w_debug_defconfig`).

Reconstruire et livrer (Tâche 5, étapes 3 à 5).

- [ ] **Étape 2 [PORTEUR] : mesurer le palier A**

Procédure 2 de `mesures.md`, plus une photo de contrôle. Noter le résultat dans le tableau.

- [ ] **Étape 3 : palier B, noyau et init**

- `linux-fastboot.fragment` : `CONFIG_VIDEO_IMX477=y`, `CONFIG_VIDEO_BCM2835_UNICAM=y`, `CONFIG_VIDEO_ISP_BCM2835=y` et leurs dépendances en `=y`. Désactiver le son, le Bluetooth, le Wi-Fi (`brcmfmac`), le DRM/affichage et les systèmes de fichiers inutiles (garder vfat, ext4, exfat).
- Retirer le `modprobe` de `S50picturetime`.
- Lancer `picturetime` directement depuis `inittab` (`::respawn:`) avant les autres scripts. Le montage de `/data` se fait en parallèle, et l'application attend `/data` seulement au moment de la première écriture.
- Si l'IPA n'était pas signé (Tâche 5, étape 4), activer la signature des IPA dans Buildroot, sinon autoriser l'IPA non isolé.

Reconstruire et livrer.

- [ ] **Étape 4 [PORTEUR] : mesurer le palier B**

Même procédure, plus 20 appuis de latence pour vérifier l'absence de régression.

- [ ] **Étape 5 : palier C, seulement si le résultat dépasse encore 3 s**

À choisir selon la décomposition mesurée : noyau non compressé ou compressé selon le plus rapide, `initramfs` contenant l'application, réduction de la taille du noyau, carte microSD A2. Un essai par changement.

- [ ] **Étape 6 : verdict de l'étape 1**

Écrire dans `mesures.md` une conclusion « GO / NO-GO » chiffrée, rapportée aux critères. Si le démarrage dépasse 5 s ou la latence 150 ms, rédiger les options possibles pour en discuter avec le porteur avant tout autre achat.

- [ ] **Étape 7 : commit**

```bash
git add firmware docs/etape1/mesures.md
git commit -m "perf(image): optimisation du démarrage et verdict de l'étape 1"
```
