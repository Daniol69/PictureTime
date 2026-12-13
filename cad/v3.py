"""v3 top layout (2026-12-13): renders comparing v2 and v3, silver finish.

v3 = viewfinder and hot shoe in the middle, above the lens; speed and ISO dials on the left seen from
the back; compensation wheel and shutter unchanged; no strap lugs; grip and thumb rest optional.

Usage: python3 -I cad/v3.py <output_dir>
Writes v3-<variant>-<view>.png and v3-planche.png.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("elegance", HERE / "elegance.py")
e = importlib.util.module_from_spec(_spec)
_argv, sys.argv = sys.argv, ["elegance"]
_spec.loader.exec_module(e)
sys.argv = _argv

VARIANTS = {
    "v2": ("Avant : v2", dict(layout="v2")),
    "v3": ("v3 sans poignée", dict(layout="v3")),
    "v3-poignee": ("v3 avec poignée", dict(layout="v3", grip=True, rest=True)),
}
VIEWS = (("trois-quarts", 18, -125), ("dos", 15, 70), ("dessus", 89.9, -90))
BG = np.array([0xef, 0xed, 0xe8])


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "build/v3")
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for key, (_, kw) in VARIANTS.items():
        meshes = e.meshes_of(e.parts("argent", **kw))
        for view, elev, azim in VIEWS:
            f = out / f"v3-{key}-{view}.png"
            e.render(meshes, f, elev, azim, 68.0)
            files[(key, view)] = f
    imgs = {k: Image.open(v).convert("RGB") for k, v in files.items()}
    for view, _, _ in VIEWS:   # one crop box per row, so each row keeps the same scale
        boxes = []
        for key in VARIANTS:
            a = np.asarray(imgs[(key, view)]).astype(int)
            ys, xs = np.nonzero((np.abs(a - BG).sum(2) > 30) & (a.sum(2) < 740))
            boxes.append((xs.min(), ys.min(), xs.max(), ys.max()))
        box = (min(b[0] for b in boxes) - 25, min(b[1] for b in boxes) - 25,
               max(b[2] for b in boxes) + 25, max(b[3] for b in boxes) + 25)
        for key in VARIANTS:
            imgs[(key, view)] = imgs[(key, view)].crop(box)
            imgs[(key, view)].save(files[(key, view)])
    cw = max(i.width for i in imgs.values())
    rows = [max(imgs[(k, v)].height for k in VARIANTS) for v, _, _ in VIEWS]
    sheet = Image.new("RGB", (cw * len(VARIANTS), sum(rows) + 90), "#efede8")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 52)
    except OSError:
        font = ImageFont.load_default()
    y = 90
    for col, (key, (title, _)) in enumerate(VARIANTS.items()):
        draw.text((col * cw + 20, 14), title, fill="#222", font=font)
    for r, (view, _, _) in enumerate(VIEWS):
        for col, key in enumerate(VARIANTS):
            im = imgs[(key, view)]
            sheet.paste(im, (col * cw + (cw - im.width) // 2, y + (rows[r] - im.height) // 2))
        y += rows[r]
    sheet.save(out / "v3-planche.png")
    print("ok", len(files))



def export_mockup(out):
    """v3 hand-feel mockup: body (no grip, no thumb rest) solid and with a ballast pocket, plus the grip
    and the thumb rest as separate pieces to tape on, so both versions can be tried in hand."""
    import cadquery as cq
    from functools import reduce
    out.mkdir(parents=True, exist_ok=True)
    ps = e.parts("argent", layout="v3", grip=True, rest=True)
    grip, rest = ps.pop("poignee")[1], ps.pop("appui-pouce")[1]
    for k in ("verre-viseur", "verre-objectif", "led"):
        ps.pop(k)
    body = reduce(lambda a, b: a.union(b), (s for _, s in ps.values()))
    pocket = cq.Workplane("XY").box(82, 25, 35, centered=False).translate((18, 5, -1))
    for name, shape in (("maquette-v3-boitier", body), ("maquette-v3-boitier-lest", body.cut(pocket)),
                        ("maquette-v3-poignee", grip), ("maquette-v3-appui-pouce", rest)):
        cq.exporters.export(shape, str(out / f"{name}.stl"), tolerance=0.05, angularTolerance=0.1)
    cq.exporters.export(body.union(grip).union(rest), str(out / "maquette-v3.step"))


if __name__ == "__main__":
    main()
