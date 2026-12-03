"""Approximate finished product, split into parts with their material (for renders and the 3D page).

Same geometry as cad/maquette.py (body 115 x 70 x 35 mm), but cut into what the real camera
would be made of:
- top and bottom plates in machined aluminium (CNC), body sides wrapped in leatherette;
- black anodised lens, metal dials, chrome shutter button with a red soft-release cap;
- glass in the viewfinder windows; curved 10 mm grip in leatherette.

Usage: python3 -I cad/produit.py <output_dir>
Writes produit.json (quantised triangles per part, for the 3D page) and produit-<view>.png renders.
"""
import base64
import importlib.util
import json
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("maquette", HERE / "maquette.py")
m = importlib.util.module_from_spec(_spec)
_argv, sys.argv = sys.argv, ["maquette"]
_spec.loader.exec_module(m)
sys.argv = _argv

W, D, H = m.W, m.D, m.H
PLATE_SPLIT = 50.3   # the groove between top plate and leatherette is at z = 50
BOTTOM_SPLIT = 4.0   # bottom plate thickness


def big_box(z0, z1):
    return cq.Workplane("XY").box(W + 40, D + 80, z1 - z0, centered=False).translate((-20, -40, z0))


def shell():
    b = m.body()
    b = m.viewfinder_windows(b)
    yc = D + 2.5 - m.WHEEL_D / 2
    slot = (cq.Workplane("XY").workplane(offset=m.WHEEL_Z0 - 0.4)
            .center(m.WHEEL_X, yc + 2).rect(m.WHEEL_D + 1, m.WHEEL_D + 4).extrude(m.WHEEL_T + 1.0))
    b = b.cut(slot)
    b = m.back_details(b)
    b = m.lugs_and_tripod(b)
    return b


def parts():
    s = shell()
    out = {
        "plaque-dessus": ("aluminium", s.intersect(big_box(PLATE_SPLIT, H + 1))),
        "gainage": ("gainage", s.intersect(big_box(BOTTOM_SPLIT, PLATE_SPLIT))),
        "plaque-dessous": ("aluminium", s.intersect(big_box(-1, BOTTOM_SPLIT))),
        "poignee": ("gainage", m.grip(10.0)),
        "objectif": ("anodise-noir", m.lens()),
    }
    # Glass: front element of the lens, viewfinder windows.
    out["verre-objectif"] = ("verre", cq.Workplane("XZ").workplane(offset=28.8)
                             .center(m.LENS_X, m.LENS_Z).circle(9).extrude(0.4))
    out["verre-viseur"] = ("verre", cq.Workplane("XZ").workplane(offset=-0.2)
                           .center(98, 59).rect(15.6, 9.6).extrude(-0.6)
                           .union(cq.Workplane("XZ").workplane(offset=-D + 0.6)
                                  .center(98, 59).rect(12.6, 8.6).extrude(-0.4)))
    ctrl = m.top_controls()            # [collar+tab, button, speed, ISO, shoe]
    out["collier"] = ("anodise-noir", ctrl[0])
    out["declencheur"] = ("chrome", ctrl[1])
    out["bouton-souple"] = ("rouge", cq.Workplane("XY").workplane(offset=H + 6.2)
                            .center(17, 11).circle(4).extrude(1.6).faces(">Z").fillet(1.2))
    out["molette-vitesse"] = ("aluminium", ctrl[2])
    out["molette-iso"] = ("aluminium", ctrl[3])
    out["griffe"] = ("acier", ctrl[4])
    yc = D + 2.5 - m.WHEEL_D / 2
    out["roue-correction"] = ("aluminium", m.knurled_disc(m.WHEEL_D, m.WHEEL_T, ribs=30, depth=0.5)
                              .translate((m.WHEEL_X, yc, m.WHEEL_Z0)))
    return out


def tessellate(shape, tol=0.08, ang=0.2):
    verts, tris = shape.val().tessellate(tol, ang)
    pts = [(v.x, v.y, v.z) for v in verts]
    return pts, tris


def main():
    import numpy as np
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "build/produit")
    out.mkdir(parents=True, exist_ok=True)
    data = []
    meshes = []
    for name, (mat, shape) in parts().items():
        pts, tris = tessellate(shape)
        arr = np.array([pts[i] for t in tris for i in t], dtype=float)
        q = np.round(arr * 20).astype("<i2")
        data.append({"name": name, "mat": mat, "positions": base64.b64encode(q.tobytes()).decode()})
        meshes.append((mat, np.array(pts), np.array(tris)))
    (out / "produit.json").write_text(json.dumps({"scale": 0.05, "parts": data}))
    render(meshes, out)
    print("parts:", len(data))


COLORS = {  # retro style, for the static renders
    "aluminium": (0.80, 0.81, 0.82), "gainage": (0.13, 0.13, 0.13), "anodise-noir": (0.09, 0.09, 0.10),
    "chrome": (0.88, 0.88, 0.89), "rouge": (0.70, 0.15, 0.12), "verre": (0.12, 0.16, 0.22), "acier": (0.62, 0.63, 0.64),
}


def render(meshes, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    allp = np.vstack([p for _, p, _ in meshes])
    mins, maxs = allp.min(0), allp.max(0)
    c, r = (mins + maxs) / 2, (maxs - mins).max() / 2
    for name, elev, azim in (("trois-quarts", 18, -125), ("trois-quarts-dos", 22, 55), ("dessus", 89.9, -90)):
        fig = plt.figure(figsize=(8, 6), dpi=160)
        ax = fig.add_subplot(111, projection="3d", proj_type="ortho")
        e, a = np.radians(elev), np.radians(azim)
        view = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
        light = view + np.array([-0.4, -0.2, 0.8])
        light /= np.linalg.norm(light)
        polys, cols = [], []
        for mat, pts, tris in meshes:
            tri = pts[tris]
            n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
            diff = np.clip(n @ light, 0, 1)
            spec = np.clip(n @ ((light + view) / np.linalg.norm(light + view)), 0, 1) ** 24
            base = np.array(COLORS[mat])
            metal = mat in ("aluminium", "chrome", "acier")
            shade = base * (0.35 + 0.6 * diff[:, None]) + (0.5 if metal else 0.12) * spec[:, None]
            polys.append(tri)
            cols.append(np.clip(np.hstack([shade, np.ones((len(tri), 1))]), 0, 1))
        ax.add_collection3d(Poly3DCollection(np.vstack(polys), facecolors=np.vstack(cols), edgecolors="none"))
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1))
        ax.view_init(elev=elev, azim=azim)
        ax.set_axis_off()
        fig.savefig(out / f"produit-{name}.png", bbox_inches="tight", pad_inches=0.02, facecolor="#efede8")
        plt.close(fig)


if __name__ == "__main__":
    main()
