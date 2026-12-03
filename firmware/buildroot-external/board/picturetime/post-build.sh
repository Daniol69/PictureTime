#!/bin/sh
# Runs after the root filesystem is assembled.
set -e
TARGET_DIR="$1"
mkdir -p "${TARGET_DIR}/data"
mkdir -p "${TARGET_DIR}/boot"
