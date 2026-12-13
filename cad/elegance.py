"""Design study: a more refined version (v2) of the finished product, to compare with produit.py.

Changes from the current model (cad/maquette.py, cad/produit.py), each one a known way to make a
small object look finer without adding features:
- proportions 115 x 66 mm instead of 115 x 70 (ratio 1.74, close to compact classics ~1.8);
- larger end radius in top view (R9 instead of R7): the ends read as round, not boxy
  (R11 was tried: it leaves no room for the battery and the viewfinder in the corners);
- a bright 1.2 mm chamfer around the top plate: a thin line of light outlines the camera;
- leatherette inset 0.5 mm below the metal plates: the metal frames the leather, with a shadow line;
- lower, thinner top plate (15.5 mm) and bottom plate (3 mm); lens axis 2.5 mm lower so its ring clears the seam;
- viewfinder window and its frame kept entirely inside the top plate band;
- grip tapered top and bottom, ending under the top plate instead of crossing the seam;
- polished ring around the lens mount and bright frame around the viewfinder window;
- dials raised on a thin base, so they look set on the plate rather than stuck on it.

Usage: python3 -I cad/elegance.py <output_dir>
Writes elegance-<variant>-<view>.png and the comparison sheet elegance-planche.png.
"""
import importlib.util
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, [name]
    spec.loader.exec_module(mod)
    sys.argv = argv
    return mod


m = _load("maquette")
p = _load("produit")

W, D = 115.0, 35.0
H = 66.0
SEAM = H - 15.5          # top plate from here up
BOTTOM = 3.0             # bottom plate thickness
R_END = 9.0              # vertical edge radius (11 looked better but ate the interior corners)
CHAMFER = 1.2            # bright chamfer on the top plate
INSET = 0.5              # leatherette sits this much below the metal
LENS_X, LENS_Z = 60.0, 30.5   # 2.5 mm lower: the mount ring clears the top plate seam
VF_X, VF_Z = 96.0, H - 8.5   # window and its frame stay inside the top plate band


def slab(z0, z1):
    return cq.Workplane("XY").box(W + 40, D + 80, z1 - z0, centered=False).translate((-20, -40, z0))


def outline(inset=0.0):
    b = (cq.Workplane("XY").box(W - 2 * inset, D - 2 * inset, H, centered=False)
         .translate((inset, inset, 0))
         .edges("|Z").fillet(R_END - inset))
    return b


def outer_body():
    return outline().edges(">Z").chamfer(CHAMFER).edges("<Z").fillet(2.0)


def grip():
    """Tapered grip: elliptic sections lofted, thin at both ends, cut to the front half."""
    gx, half_w = 16.0, 9.0
    levels = [(BOTTOM + 0.5, 6.5, 2.5), (BOTTOM + 10, 9.0, 8.0), (SEAM - 12, 9.0, 8.5), (SEAM - 1.0, 7.0, 3.0)]
    wp = None
    for i, (z, a, b) in enumerate(levels):
        if i == 0:
            wp = cq.Workplane("XY").workplane(offset=z).center(gx, 0).ellipse(a, b)
        else:
            wp = wp.workplane(offset=z - levels[i - 1][0]).ellipse(a, b)
    g = wp.loft(ruled=False)
    keep = cq.Workplane("XY").box(40, 20, H, centered=False).translate((gx - 20, -20 + INSET + 0.05, 0))
    return g.intersect(keep)


def lens():
    lz = LENS_Z
    mount = cq.Workplane("XZ").center(LENS_X, lz).circle(17).extrude(8)
    barrel = (cq.Workplane("XZ").workplane(offset=8).center(LENS_X, lz).circle(15).extrude(21.4)
              .faces("<Y").edges().chamfer(1.0))
    ring = None
    for i in range(30):
        a = 2 * math.pi * i / 30
        rib = (cq.Workplane("XZ").workplane(offset=14)
               .center(LENS_X + 15.2 * math.cos(a), lz + 15.2 * math.sin(a)).circle(0.6).extrude(8))
        ring = rib if ring is None else ring.union(rib)
    tab = (cq.Workplane("XZ").workplane(offset=16).center(LENS_X, lz - 17.5).rect(5, 7).extrude(4)
           .edges("|Y").fillet(1.5))
    glass = cq.Workplane("XZ").workplane(offset=28.8).center(LENS_X, lz).circle(9).extrude(0.6)
    return mount.union(barrel).union(ring).union(tab).cut(glass)


# Top layouts. v2: viewfinder at the end (rangefinder style), dials next to the shutter.
# v3 (2026-12-13, her feedback): viewfinder in the middle, above the lens; speed and ISO dials on the left
# (seen from the back); compensation wheel unchanged; no strap lugs; grip and thumb rest optional.
LAYOUTS = {
    "v2": dict(vf_x=96.0, dials={"vitesse": (43, 16, 23, 6, 24, 0.8), "iso": (71, 17, 17, 3.6, 48, 0.4)},
               grip=True, rest=True, lugs=True, led_x=70),
    "v3": dict(vf_x=58.0, dials={"vitesse": (81, 12, 21, 6, 24, 0.8), "iso": (99, 22, 14, 3.6, 40, 0.4)},
               grip=False, rest=False, lugs=False, led_x=78),
}


def parts(finish="argent", layout="v2", **over):
    L = dict(LAYOUTS[layout], **over)
    VF_X = L["vf_x"]
    plate = "aluminium" if finish == "argent" else "alu-noir"
    body = outer_body()
    # Viewfinder windows, wheel slot, strap pockets, tripod: cut in the outer body before splitting.
    front_win = cq.Workplane("XZ").center(VF_X, VF_Z).rect(15, 9.5).extrude(-1.2)
    back_win = cq.Workplane("XZ").workplane(offset=-D).center(VF_X, VF_Z).rect(12, 8).extrude(1.2)
    yc = D + 2.5 - m.WHEEL_D / 2
    wz0 = H - m.WHEEL_T
    slot = (cq.Workplane("XY").workplane(offset=wz0 - 0.4).center(m.WHEEL_X, yc + 2)
            .rect(m.WHEEL_D + 1, m.WHEEL_D + 4).extrude(m.WHEEL_T + 1.0))
    body = body.cut(front_win).cut(back_win).cut(slot)
    for x0, x1 in ((-1, 4), (W - 4, W + 1)) if L["lugs"] else ():
        body = body.cut(cq.Workplane("XY").box(x1 - x0, 7, 10, centered=False).translate((x0, 14 - 3.5, H - 15)))
    body = body.cut(cq.Workplane("XY").center(LENS_X, 17.5).circle(3.2).extrude(4))

    leather = outline(INSET).intersect(slab(BOTTOM, SEAM))
    leather = leather.cut(cq.Workplane("XZ").center(LENS_X, LENS_Z).circle(17.2).extrude(-2))

    out = {
        "plaque-dessus": (plate, body.intersect(slab(SEAM, H + 1))),
        "gainage": ("gainage", leather),
        "plaque-dessous": (plate, body.intersect(slab(-1, BOTTOM))),
        "objectif": ("anodise-noir", lens()),
    }
    if L["grip"]:
        out["poignee"] = ("gainage", grip())
    # Polished ring around the lens mount, bright frame around the viewfinder window.
    out["bague-monture"] = ("chrome", cq.Workplane("XZ").center(LENS_X, LENS_Z).circle(18.4).circle(17.2)
                            .extrude(1.0).translate((0, INSET, 0)))
    out["cadre-viseur"] = ("chrome", cq.Workplane("XZ").center(VF_X, VF_Z).rect(17, 11.5).rect(15, 9.5)
                           .extrude(0.5))
    out["verre-viseur"] = ("verre", cq.Workplane("XZ").workplane(offset=-0.4).center(VF_X, VF_Z)
                           .rect(14.6, 9.1).extrude(-0.6))
    out["verre-objectif"] = ("verre", cq.Workplane("XZ").workplane(offset=28.6).center(LENS_X, LENS_Z)
                             .circle(9).extrude(0.4))
    rim = (cq.Workplane("XZ").workplane(offset=-D).center(VF_X, VF_Z).rect(17, 12.5).extrude(-1.8)
           .cut(cq.Workplane("XZ").workplane(offset=-D).center(VF_X, VF_Z).rect(12, 8).extrude(-1.8))
           .edges("|Y").fillet(2.0))
    out["oeilleton"] = ("anodise-noir", rim)
    # Thumb rest under the compensation wheel, kept below the top plate (leather, not metal).
    if L["rest"]:
        out["appui-pouce"] = ("gainage", cq.Workplane("XZ").workplane(offset=-D + INSET).center(24, SEAM - 6)
                              .rect(16, 9).extrude(-3.0).edges("|Y").fillet(3.5).faces(">Y").edges().fillet(1.2))
    # Top controls: same places as the current model, dials raised on a thin base.
    SX, SY = 17, 11
    collar = cq.Workplane("XY").workplane(offset=H).center(SX, SY).circle(9).extrude(2.2)
    tab = (cq.Workplane("XY").workplane(offset=H).center(SX + 6.5, SY - 8.5).rect(5, 9).extrude(2.4)
           .edges("|Z").fillet(1.5))
    out["collier"] = ("anodise-noir", collar.union(tab))
    out["declencheur"] = ("chrome", cq.Workplane("XY").workplane(offset=H + 2.2).center(SX, SY)
                          .circle(5).extrude(4).faces(">Z").fillet(1.5))
    out["bouton-souple"] = ("rouge", cq.Workplane("XY").workplane(offset=H + 6.2).center(SX, SY)
                            .circle(4).extrude(1.6).faces(">Z").fillet(1.2))
    for name, (x, y, d, h, ribs, depth) in L["dials"].items():
        base = cq.Workplane("XY").workplane(offset=H).center(x, y).circle(d / 2 - 2).extrude(1.0)
        out[f"socle-{name}"] = ("anodise-noir", base)
        out[f"molette-{name}"] = ("aluminium", m.knurled_disc(d, h, ribs=ribs, depth=depth)
                                  .translate((x, y, H + 1.0)))
    shoe = cq.Workplane("XY").workplane(offset=H).center(VF_X, 17).rect(18.6, 18).extrude(3)
    out["griffe"] = ("acier", shoe.cut(cq.Workplane("XY").workplane(offset=H + 1).center(VF_X, 17)
                                       .rect(12.5, 20).extrude(2)))
    out["roue-correction"] = ("aluminium", m.knurled_disc(m.WHEEL_D, m.WHEEL_T, ribs=30, depth=0.5)
                              .translate((m.WHEEL_X, yc, wz0)))
    out["led"] = ("verre", cq.Workplane("XZ").workplane(offset=-D + 0.1).center(L["led_x"], H - 8).circle(1.5).extrude(0.3))
    return out


COLORS = dict(p.COLORS)
COLORS.update({"alu-noir": (0.10, 0.10, 0.11), "poli": (0.86, 0.87, 0.88)})
VIEWS = (("trois-quarts", 18, -125), ("trois-quarts-dos", 22, 55), ("face", 0.1, -90))


def meshes_of(part_dict):
    import numpy as np
    out = []
    for name, (mat, shape) in part_dict.items():
        verts, tris = shape.val().tessellate(0.05, 0.12)
        pts = np.array([(v.x, v.y, v.z) for v in verts])
        out.append((name, mat, pts, np.array(tris)))
    return out


def render(meshes, path, elev, azim, lim=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    allp = np.vstack([pt for _, _, pt, _ in meshes])
    mins, maxs = allp.min(0), allp.max(0)
    c = (mins + maxs) / 2
    r = lim or (maxs - mins).max() / 2
    fig = plt.figure(figsize=(6, 4.5), dpi=300)
    ax = fig.add_subplot(111, projection="3d", proj_type="ortho")
    e, a = np.radians(elev), np.radians(azim)
    view = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    light = view + np.array([-0.4, -0.2, 0.8])
    light /= np.linalg.norm(light)
    half = (light + view) / np.linalg.norm(light + view)
    polys, cols = [], []
    for name, mat, pts, tris in meshes:
        tri = pts[tris]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        base = np.tile(np.array(COLORS[mat]), (len(tri), 1))
        metal = np.full(len(tri), mat in ("aluminium", "chrome", "acier", "alu-noir"))
        if name == "plaque-dessus":
            # The 45 degree chamfer band is cut bright (diamond cut through the anodising).
            ch = (n[:, 2] > 0.45) & (n[:, 2] < 0.9)
            base[ch] = COLORS["poli"]
        diff = np.clip(n @ light, 0, 1)
        spec = np.clip(n @ half, 0, 1) ** 24
        shade = base * (0.35 + 0.6 * diff[:, None]) + np.where(metal, 0.5, 0.12)[:, None] * spec[:, None]
        polys.append(tri)
        cols.append(np.clip(np.hstack([shade, np.ones((len(tri), 1))]), 0, 1))
    fc = np.vstack(cols)
    ax.add_collection3d(Poly3DCollection(np.vstack(polys), facecolors=fc, edgecolors=fc, linewidths=0.15))
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_facecolor("#efede8")
    fig.savefig(path, bbox_inches="tight", pad_inches=0.02, facecolor="#efede8")
    plt.close(fig)


def main():
    from PIL import Image, ImageDraw, ImageFont
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "build/elegance")
    out.mkdir(parents=True, exist_ok=True)
    variants = {
        "actuel": meshes_of(p.parts()),
        "v2-argent": meshes_of(parts("argent")),
        "v2-noir": meshes_of(parts("noir")),
    }
    lim = 68.0  # same scale for every image, so the size difference shows
    files = {}
    for vname, meshes in variants.items():
        for view, elev, azim in VIEWS:
            f = out / f"elegance-{vname}-{view}.png"
            render(meshes, f, elev, azim, lim)
            files[(vname, view)] = f
    # Comparison sheet: one column per variant, one row per view.
    import numpy as np
    imgs = {k: Image.open(v).convert("RGB") for k, v in files.items()}
    for view, _, _ in VIEWS:
        boxes = []
        for vname in variants:
            a = np.asarray(imgs[(vname, view)]).astype(int)
            mask = (np.abs(a - np.array([0xef, 0xed, 0xe8])).sum(2) > 30) & (a.sum(2) < 740)
            ys, xs = np.nonzero(mask)
            boxes.append((xs.min(), ys.min(), xs.max(), ys.max()))
        box = (min(b[0] for b in boxes) - 25, min(b[1] for b in boxes) - 25,
               max(b[2] for b in boxes) + 25, max(b[3] for b in boxes) + 25)
        for vname in variants:
            im = imgs[(vname, view)].crop(box)
            im.save(files[(vname, view)])
            imgs[(vname, view)] = im
    cw = max(i.width for i in imgs.values())
    ch = max(i.height for i in imgs.values())
    titles = {"actuel": "Actuel 115 x 70", "v2-argent": "V2 argent 115 x 66", "v2-noir": "V2 noir"}
    sheet = Image.new("RGB", (cw * 3, ch * len(VIEWS) + 90), "#efede8")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 56)
    except OSError:
        font = ImageFont.load_default()
    for col, vname in enumerate(variants):
        draw.text((col * cw + 20, 10), titles[vname], fill="#222", font=font)
        for row, (view, _, _) in enumerate(VIEWS):
            im = imgs[(vname, view)]
            sheet.paste(im, (col * cw + (cw - im.width) // 2, 90 + row * ch + (ch - im.height) // 2))
    sheet.save(out / "elegance-planche.png")
    print("ok", len(files))


if __name__ == "__main__":
    main()


def export_mockup(out):
    """Hand-feel mockup of the v2: one body (everything but the grip) and the grip, to print in FDM."""
    from functools import reduce
    ps = parts("noir")
    grip_shape = ps.pop("poignee")[1]
    for k in ("verre-viseur", "verre-objectif", "led"):
        ps.pop(k)
    body = reduce(lambda a, b: a.union(b), (s for _, s in ps.values()))
    out.mkdir(parents=True, exist_ok=True)
    cq.exporters.export(body, str(out / "maquette-v2-boitier.stl"), tolerance=0.05, angularTolerance=0.1)
    cq.exporters.export(grip_shape, str(out / "maquette-v2-poignee.stl"), tolerance=0.05, angularTolerance=0.1)
    cq.exporters.export(body.union(grip_shape), str(out / "maquette-v2.step"))
    bb = body.union(grip_shape).val().BoundingBox()
    print(f"maquette v2 : {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm hors tout")


def export_mockup_ballast(out):
    """Same mockup with a pocket open underneath, to print at low infill and fill with steel washers.

    Cheaper and about twice as fast to print than a solid body; the pocket (82 x 25 x 35 mm, ~72 cm3)
    takes ~250 g of washers to reach the weight of the finished camera.
    """
    from functools import reduce
    ps = parts("noir")
    ps.pop("poignee")
    for k in ("verre-viseur", "verre-objectif", "led"):
        ps.pop(k)
    body = reduce(lambda a, b: a.union(b), (s for _, s in ps.values()))
    pocket = cq.Workplane("XY").box(82, 25, 35, centered=False).translate((18, 5, -1))
    body = body.cut(pocket)
    cq.exporters.export(body, str(out / "maquette-v2-boitier-lest.stl"), tolerance=0.05, angularTolerance=0.1)


def export_viewer_json(out):
    """produit.json (v2 black, with the polished chamfer as its own part) and maquette.json (v2 mockup)
    for the 3D page docs/concepts/maquette/viewer/."""
    import base64
    import json
    import numpy as np
    from functools import reduce

    def quant(shape):
        verts, tris = shape.val().tessellate(0.08, 0.2)
        arr = np.array([(verts[i].x, verts[i].y, verts[i].z) for t in tris for i in t], dtype=float)
        return base64.b64encode(np.round(arr * 20).astype("<i2").tobytes()).decode(), len(tris)

    ps = parts("noir")
    # Polished chamfer ring: the top plate's outer 1.3 mm band at the very top edge.
    ring = ps["plaque-dessus"][1].intersect(slab(H - CHAMFER - 0.05, H + 1)).cut(
        outline(CHAMFER + 0.1))
    ps["plaque-dessus"] = ("anodise-noir", ps["plaque-dessus"][1].cut(ring))
    ps["chanfrein-poli"] = ("chrome", ring)
    data = []
    for name, (mat, shape) in ps.items():
        mat = {"alu-noir": "anodise-noir"}.get(mat, mat)
        pos, _ = quant(shape)
        data.append({"name": name, "mat": mat, "positions": pos})
    (out / "produit.json").write_text(json.dumps({"scale": 0.05, "parts": data}))

    data = []
    for name, (mat, shape) in parts("argent").items():
        pos, _ = quant(shape)
        data.append({"name": name, "mat": mat, "positions": pos})
    (out / "produit-argent.json").write_text(json.dumps({"scale": 0.05, "parts": data}))

    mq = parts("noir")
    for k in ("verre-viseur", "verre-objectif", "led"):
        mq.pop(k)
    body = reduce(lambda a, b: a.union(b), (s for _, s in mq.values()))
    pos, n = quant(body)
    (out / "maquette.json").write_text(json.dumps({"scale": 0.05, "count": n * 3, "positions": pos}))
