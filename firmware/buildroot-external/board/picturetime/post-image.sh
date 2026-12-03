#!/bin/bash
# Builds sdcard.img: p1 bootfs (vfat), p2 rootfs (ext4). p3 PHOTOS is created on first boot.
set -e
BOARD_DIR="$(dirname "$0")"
GENIMAGE_CFG="${BINARIES_DIR}/genimage.cfg"
GENIMAGE_TMP="${BUILD_DIR}/genimage.tmp"

# Workshop image: put the two settings templates on the boot partition (editable on the PC).
if [ -x "${TARGET_DIR}/usr/sbin/dropbear" ]; then
	cp "${BOARD_DIR}/atelier/wifi.txt" "${BOARD_DIR}/atelier/ssh_authorized_keys.txt" "${BINARIES_DIR}/rpi-firmware/"
else
	rm -f "${BINARIES_DIR}/rpi-firmware/wifi.txt" "${BINARIES_DIR}/rpi-firmware/ssh_authorized_keys.txt"
fi

FILES=()
for i in "${BINARIES_DIR}"/*.dtb "${BINARIES_DIR}"/rpi-firmware/*; do
	FILES+=( "${i#${BINARIES_DIR}/}" )
done
KERNEL=$(sed -n 's/^kernel=//p' "${BINARIES_DIR}/rpi-firmware/config.txt")
FILES+=( "${KERNEL}" )
BOOT_FILES=$(printf '\\t\\t\\t"%s",\\n' "${FILES[@]}")
sed "s|#BOOT_FILES#|${BOOT_FILES}|" "${BOARD_DIR}/genimage.cfg.in" > "${GENIMAGE_CFG}"

trap 'rm -rf "${ROOTPATH_TMP}"' EXIT
ROOTPATH_TMP="$(mktemp -d)"
rm -rf "${GENIMAGE_TMP}"
genimage --rootpath "${ROOTPATH_TMP}" --tmppath "${GENIMAGE_TMP}" \
	--inputpath "${BINARIES_DIR}" --outputpath "${BINARIES_DIR}" --config "${GENIMAGE_CFG}"
