#!/usr/bin/env python3
"""Check a DNG written by PictureTime. Exit 0 if every requested property matches.

Run with `python3 -I`. Needs: rawpy (pip), exiftool (apt libimage-exiftool-perl).
"""
import argparse
import subprocess
import sys

import rawpy


def exif(path, tag):
    out = subprocess.run(["exiftool", "-n", "-s3", "-" + tag, path],
                         capture_output=True, text=True, check=True).stdout.strip()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--width", type=int)
    ap.add_argument("--height", type=int)
    ap.add_argument("--cfa", help="e.g. RGGB")
    ap.add_argument("--black", type=float)
    ap.add_argument("--baseline-exposure", type=float)
    ap.add_argument("--exposure-time", type=float, help="seconds")
    ap.add_argument("--iso", type=int)
    ap.add_argument("--bits", type=int, help="BitsPerSample of the raw image")
    ap.add_argument("--max-bytes", type=int, help="upper bound for the file size")
    ap.add_argument("--pixel", action="append", default=[], help="x,y,value")
    a = ap.parse_args()

    errors = []
    with rawpy.imread(a.path) as raw:
        img = raw.raw_image
        h, w = img.shape
        if a.width is not None and w != a.width:
            errors.append(f"width {w} != {a.width}")
        if a.height is not None and h != a.height:
            errors.append(f"height {h} != {a.height}")
        if a.cfa:
            desc = raw.color_desc.decode()
            pat = "".join(desc[i] for i in raw.raw_pattern.flatten())
            if pat != a.cfa:
                errors.append(f"cfa {pat} != {a.cfa}")
        if a.black is not None:
            bl = list(raw.black_level_per_channel)
            if any(abs(b - a.black) > 0.5 for b in bl):
                errors.append(f"black {bl} != {a.black}")
        for spec in a.pixel:
            x, y, v = (int(t) for t in spec.split(","))
            if int(img[y, x]) != v:
                errors.append(f"pixel ({x},{y}) = {int(img[y, x])} != {v}")

    if a.baseline_exposure is not None:
        v = float(exif(a.path, "BaselineExposure") or "nan")
        if not abs(v - a.baseline_exposure) < 1e-3:
            errors.append(f"BaselineExposure {v} != {a.baseline_exposure}")
    if a.exposure_time is not None:
        v = float(exif(a.path, "ExposureTime") or "nan")
        if not abs(v - a.exposure_time) < 1e-6:
            errors.append(f"ExposureTime {v} != {a.exposure_time}")
    if a.iso is not None:
        v = exif(a.path, "ISO")
        if v != str(a.iso):
            errors.append(f"ISO {v!r} != {a.iso}")

    if a.bits is not None:
        v = exif(a.path, "BitsPerSample")
        if v != str(a.bits):
            errors.append(f"BitsPerSample {v!r} != {a.bits}")
    if a.max_bytes is not None:
        import os
        size = os.path.getsize(a.path)
        if size > a.max_bytes:
            errors.append(f"file size {size} > {a.max_bytes}")

    for e in errors:
        print("MISMATCH:", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
