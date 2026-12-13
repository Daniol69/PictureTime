"""Interior layout study for the v2 body (cad/elegance.py, 115 x 66 x 35 mm).

Every planned component is an envelope (box or cylinder) with its size and where the size comes from:
- "fiche": manufacturer or distributor figure;
- "estimation": no reliable figure found, sized with margin;
- "à mesurer": depends on a part not yet in hand.

The script checks that each envelope stays inside the usable interior (except parts that are meant to
go through a wall: ports, LED, tripod nut, SD card), and that no two envelopes overlap. It prints the
tightest clearances, then draws a front view and a top view with every component numbered.

Usage: python3 -I cad/interieur.py <output_dir>
"""
import importlib.util
import itertools
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("elegance", HERE / "elegance.py")
e = importlib.util.module_from_spec(_spec)
_argv, sys.argv = sys.argv, ["elegance"]
_spec.loader.exec_module(e)
sys.argv = _argv

W, D, H = e.W, e.D, e.H
WALL = 2.0                      # MJF wall, under the 0.5 mm leather inset
X0, X1 = e.INSET + WALL, W - e.INSET - WALL          # 2.5 .. 112.5
Y0, Y1 = e.INSET + WALL, D - e.INSET - WALL          # 2.5 .. 32.5
Z0, Z1 = e.BOTTOM, H - 2.0                            # floor = bottom plate, ceiling = top plate underside
LX, LZ = e.LENS_X, e.LENS_Z
LAYOUT = sys.argv[2] if len(sys.argv) > 2 else "v2"      # top layout from elegance.LAYOUTS
LAY = e.LAYOUTS[LAYOUT]
VX, VZ = LAY["vf_x"], e.VF_Z
(SPX, SPY, SPD, *_), (ISX, ISY, ISD, *_) = LAY["dials"]["vitesse"], LAY["dials"]["iso"]


def box(x0, x1, y0, y1, z0, z1):
    return {"kind": "box", "x": (x0, x1), "y": (y0, y1), "z": (z0, z1)}


def cyl(cx, cy, d, z0, z1):
    return {"kind": "cyl", "c": (cx, cy), "d": d, "z": (z0, z1)}


# (key, label, envelope, source, crosses_wall)
COMPONENTS = [
    ("camera", "Caméra IMX477 : carte 38 x 38 + monture CS (17,8 mm)",
     box(LX - 19, LX + 19, Y0, Y0 + 17.8, LZ - 19, LZ + 19), "fiche", False),
    ("pi", "Raspberry Pi Zero 2 W, debout, face composants vers le dos",
     box(47, 112, 22.0, 28.0, 14, 44), "fiche (65 x 30) ; épaisseur 6 estimée", False),
    ("sd", "Carte microSD, sort par une fente sur la tranche côté viseur",
     box(101, X1 + 1.5, 20.8, 21.9, 23.5, 34.5), "fiche", True),
    ("batterie", "Batterie LiPo 104050 (~2 500 mAh), debout derrière la poignée",
     box(6, 46, 21.5, 31.5, Z0 + 0.5, Z0 + 50.5), "fiche (format 10 x 40 x 50)", False),
    ("usb", "Prise USB-C (charge + transfert), petite carte contre la tranche",
     box(0, 8, 8, 17, Z0 + 1.5, Z0 + 5.5), "fiche", True),
    ("charge", "Module de charge USB-C + 5 V (type IP5306), debout",
     box(9, 31, Y0 + 1.5, Y0 + 7.5, Z0 + 0.5, Z0 + 19.5), "fiche (19 x 22, selon le vendeur)", False),
    ("mcu", "Microcontrôleur RP2040-Zero, debout",
     box(9, 32.5, Y0 + 8.5, Y0 + 14.2, Z0 + 0.5, Z0 + 18.5), "fiche (23,5 x 18 x 5,7)", False),
    ("rtc", "Horloge DS3231 + pile CR1220",
     box(6, 22, Y0 + 1.5, Y0 + 15.5, 26, 35), "estimation", False),
    ("divers", "Coupure d'alim du Pi + optocoupleur du flash",
     box(25, 36, Y0 + 9.5, Y0 + 17.5, 26, 30), "estimation", False),
    ("viseur", "Bloc viseur récupéré (LeBox), 20 x 11 mm de section visée",
     box(VX - 10, VX + 10, Y0, Y1, VZ - 6, VZ + 5), "à mesurer", False),
    ("griffe", "Épaississement du capot sous la griffe (vis en trous borgnes)",
     box(VX - 9, VX + 9, 8, 26, Z1 - 1.5, Z1), "estimation", False),
    ("declencheur", "Déclencheur + collier OFF/COULEUR/N&B",
     cyl(17, 11, 16, Z1 - 12, Z1), "estimation", False),
    ("vitesse", "Molette vitesse : capteur magnétique + cran à bille",
     cyl(SPX, SPY, SPD - 3, Z1 - 9, Z1), "estimation", False),
    ("iso", "Molette ISO : capteur magnétique + cran à bille",
     cyl(ISX, ISY, ISD - 2, Z1 - 8, Z1), "estimation", False),
    ("roue", "Roue de correction : petit circuit capteur sous la roue",
     box(5, 17, 24, Y1 - 2, Z1 - 8, Z1 - 4), "estimation (circuit à dessiner)", False),
    ("led", "LED d'état au dos",
     {"kind": "ledx", "c": (LAY["led_x"], H - 8), "d": 5, "y": (28.5, D)}, "fiche", True),
    ("trepied", "Écrou de trépied 1/4\" (insert laiton)",
     cyl(LX, 17.5, 10, 0, 9), "fiche", True),
    ("thermique", "Plaque alu de dissipation : Pi -> dos -> semelle métal",
     box(55, 95, 28.6, 30.0, Z0, 40), "estimation", False),
    ("dragonne-g", "Logement de dragonne (côté poignée)",
     box(X0, X0 + 3, 9, 19, H - 16, H - 4), "fiche (modèle v2)", False),
    ("dragonne-d", "Logement de dragonne (côté viseur)",
     box(X1 - 3, X1, 9, 19, H - 16, H - 4), "fiche (modèle v2)", False),
]
if not LAY["lugs"]:
    COMPONENTS = [c for c in COMPONENTS if not c[0].startswith("dragonne")]


def interior():
    """Usable interior: the v2 outline (rounded ends) moved in by the leather inset and the wall."""
    inset = e.INSET + WALL
    return (cq.Workplane("XY").box(W - 2 * inset, D - 2 * inset, Z1 - Z0, centered=False)
            .translate((inset, inset, Z0)).edges("|Z").fillet(e.R_END - inset).val())


def solid(env):
    if env["kind"] == "box":
        (x0, x1), (y0, y1), (z0, z1) = env["x"], env["y"], env["z"]
        return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0)).val()
    if env["kind"] == "cyl":
        (cx, cy), (z0, z1) = env["c"], env["z"]
        return cq.Workplane("XY").workplane(offset=z0).center(cx, cy).circle(env["d"] / 2).extrude(z1 - z0).val()
    (cx, cz), (y0, y1) = env["c"], env["y"]
    return cq.Workplane("XZ").workplane(offset=-y0).center(cx, cz).circle(env["d"] / 2).extrude(-(y1 - y0)).val()


def bounds(env):
    s = solid(env).BoundingBox()
    return (s.xmin, s.xmax, s.ymin, s.ymax, s.zmin, s.zmax)


def check():
    shapes = {k: solid(env) for k, _, env, _, _ in COMPONENTS}
    inside = interior()
    problems, tight = [], []
    for k, label, env, src, crosses in COMPONENTS:
        if not crosses:
            outside = shapes[k].cut(inside).Volume()
            if outside > 0.01:
                problems.append(f"{k} sort du volume utile ({outside:.1f} mm3 dehors)")
    for (a, sa), (b, sb) in itertools.combinations(shapes.items(), 2):
        inter = sa.intersect(sb)
        if inter.Volume() > 0.01:
            problems.append(f"{a} et {b} se chevauchent ({inter.Volume():.1f} mm3)")
            continue
        dmin = sa.distance(sb)
        if dmin < 1.5:
            tight.append((dmin, a, b))
    return problems, sorted(tight)


def draw(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

    colors = plt.get_cmap("tab20").colors
    fig = plt.figure(figsize=(16, 10.5), dpi=150)
    axes = [fig.add_axes([0.03, 0.40, 0.46, 0.52]), fig.add_axes([0.52, 0.40, 0.46, 0.52])]
    views = (("Vu de face, en transparence (Z vers le haut)", "x", "z"),
             ("Vu de dessus, en transparence (avant en bas)", "x", "y"))
    for ax, (title, ha, va) in zip(axes, views):
        ax.set_title(title, fontsize=12)
        if va == "z":
            ax.add_patch(FancyBboxPatch((0, 0), W, H, boxstyle="round,pad=0,rounding_size=2", fc="#f4f2ee", ec="#222", lw=1.5))
            ax.add_patch(Rectangle((X0, Z0), X1 - X0, Z1 - Z0, fc="none", ec="#999", ls="--", lw=0.8))
            ax.axhline(e.SEAM, color="#bbb", lw=0.8)
            ax.text(W + 1, e.SEAM, "capot", fontsize=8, va="center", color="#777")
            ax.add_patch(Circle((LX, LZ), 18.4, fc="none", ec="#bbb", lw=0.8))
            ax.set_ylim(-12, H + 10)
        else:
            ax.add_patch(FancyBboxPatch((0, 0), W, D, boxstyle=f"round,pad=0,rounding_size={e.R_END}", fc="#f4f2ee", ec="#222", lw=1.5))
            r_in = e.R_END - e.INSET - WALL
            ax.add_patch(FancyBboxPatch((X0, Y0), X1 - X0, Y1 - Y0, boxstyle=f"round,pad=0,rounding_size={r_in}",
                                        fc="none", ec="#999", ls="--", lw=0.8))
            ax.add_patch(Rectangle((LX - 15, -30), 30, 30, fc="#ddd", ec="#888", lw=0.8))
            ax.text(LX, -15, "objectif", ha="center", va="center", fontsize=8, color="#555")
            ax.set_ylim(-34, D + 8)   # front (y=0) at the bottom
        for i, (k, label, env, src, _) in enumerate(COMPONENTS):
            col = colors[i % 20]
            x0, x1, y0, y1, z0, z1 = bounds(env)
            a0, a1 = x0, x1
            b0, b1 = (z0, z1) if va == "z" else (y0, y1)
            if env["kind"] == "cyl" and va == "y":
                patch = Circle(env["c"], env["d"] / 2, fc=col, ec="#333", alpha=0.55, lw=0.8)
            elif env["kind"] == "ledx" and va == "z":
                patch = Circle(env["c"], env["d"] / 2, fc=col, ec="#333", alpha=0.55, lw=0.8)
            else:
                patch = Rectangle((a0, b0), a1 - a0, b1 - b0, fc=col, ec="#333", alpha=0.45, lw=0.8)
            ax.add_patch(patch)
            ax.text((a0 + a1) / 2, (b0 + b1) / 2, str(i + 1), ha="center", va="center", fontsize=8, weight="bold")
        ax.set_xlim(-8, W + 14)
        ax.set_aspect("equal")
        ax.set_xticks(range(0, 121, 20))
        ax.tick_params(labelsize=7)
        ax.grid(alpha=0.15)
    lines = [f"{i + 1:>2}. {label}  [{src}]" for i, (k, label, env, src, _) in enumerate(COMPONENTS)]
    half = (len(lines) + 1) // 2
    fig.text(0.03, 0.36, "\n".join(lines[:half]), fontsize=9, va="top")
    fig.text(0.52, 0.36, "\n".join(lines[half:]), fontsize=9, va="top")
    fig.text(0.03, 0.05, "Les formes qui se recouvrent sur un dessin sont à des hauteurs ou profondeurs différentes : "
             "le contrôle des chevauchements est fait en 3D par le script.", fontsize=9, color="#555")
    fig.suptitle(f"PictureTime {LAYOUT} (115 x 66 x 35 mm) : implantation intérieure. Pointillés : volume utile.", fontsize=13)
    fig.savefig(out / ("interieur-plan.png" if LAYOUT == "v2" else f"interieur-plan-{LAYOUT}.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "build/interieur")
    out.mkdir(parents=True, exist_ok=True)
    print(f"volume utile : x {X0}..{X1}, y {Y0}..{Y1}, z {Z0}..{Z1}")
    problems, tight = check()
    print("PROBLÈMES :" if problems else "Aucun chevauchement, tout est dans le volume utile.")
    for p in problems:
        print("  -", p)
    print("Marges les plus serrées (< 1,5 mm) :")
    for d, a, b in tight:
        print(f"  {d:4.1f} mm  {a} / {b}")
    draw(out)


if __name__ == "__main__":
    main()
