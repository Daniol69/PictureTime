#!/bin/bash
# Builds the PictureTime SD card image with Buildroot.
# Usage: firmware/scripts/build-image.sh            (from the repository root)
# Output: output/picturetime-zero2w.img.xz
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
BR_VERSION="$(cat "$ROOT/firmware/scripts/buildroot-version")"
BR_DIR="$ROOT/build/buildroot-$BR_VERSION"
OUT_DIR="$ROOT/build/output-zero2w"
DL_DIR="$ROOT/build/dl"
EXTERNAL="$ROOT/firmware/buildroot-external"
DEFCONFIG="${DEFCONFIG:-picturetime_zero2w_defconfig}"

# Raspberry Pi kernel commit used by Buildroot's raspberrypizero2w_64_defconfig.
LINUX_SHA="576cc10e1ed50a9eacffc7a05c796051d7343ea4"

mkdir -p "$ROOT/build" "$DL_DIR/linux" "$ROOT/output"

if [ ! -d "$BR_DIR" ]; then
  echo "== Downloading Buildroot $BR_VERSION"
  curl -sSfL -o "$ROOT/build/buildroot-$BR_VERSION.tar.gz" \
    "https://buildroot.org/downloads/buildroot-$BR_VERSION.tar.gz"
  tar -C "$ROOT/build" -xzf "$ROOT/build/buildroot-$BR_VERSION.tar.gz"
fi

# The kernel tarball is not on the Buildroot mirror and GitHub archive downloads
# may be blocked, so build it from a shallow git fetch of the exact commit.
KTAR="$DL_DIR/linux/linux-$LINUX_SHA.tar.gz"
if [ ! -s "$KTAR" ]; then
  echo "== Fetching Raspberry Pi kernel $LINUX_SHA"
  KGIT="$ROOT/build/linux-git"
  rm -rf "$KGIT"
  git init -q "$KGIT"
  git -C "$KGIT" fetch -q --depth 1 https://github.com/raspberrypi/linux "$LINUX_SHA"
  git -C "$KGIT" archive --format=tar --prefix="linux-$LINUX_SHA/" FETCH_HEAD | gzip -n > "$KTAR.part"
  mv "$KTAR.part" "$KTAR"
  rm -rf "$KGIT"
fi

echo "== Configuring ($DEFCONFIG)"
make -C "$BR_DIR" O="$OUT_DIR" BR2_EXTERNAL="$EXTERNAL" BR2_DL_DIR="$DL_DIR" "$DEFCONFIG" >/dev/null

echo "== Building (first build: 1 to 3 hours)"
# Local-source app and board config files: force Buildroot to pick up their changes.
if [ -d "$OUT_DIR/build" ] && ls -d "$OUT_DIR"/build/picturetime-app-* >/dev/null 2>&1; then
  make -C "$BR_DIR" O="$OUT_DIR" BR2_DL_DIR="$DL_DIR" picturetime-app-rebuild rpi-firmware-rebuild
fi
make -C "$BR_DIR" O="$OUT_DIR" BR2_DL_DIR="$DL_DIR"

echo "== Compressing"
xz -T0 -9 -c "$OUT_DIR/images/sdcard.img" > "$ROOT/output/picturetime-zero2w.img.xz"
ls -lh "$ROOT/output/picturetime-zero2w.img.xz"
sha256sum "$ROOT/output/picturetime-zero2w.img.xz"
