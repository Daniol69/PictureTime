"""SUPERSEDED by cad/coque_v1.py (v1 parts chosen on 2026-12-14). Kept for history.

Fit-test shell (first 3D print): the v3 body, hollow, with a removable back, holding the real parts.

Positions and fixings come from the official mechanical drawings (docs/etape1/plans/):
- Raspberry Pi Zero 2 W: 65 x 30 mm board, M2.5 holes 3.5 mm from the edges (58 x 23 mm apart);
  mini-HDMI at 12.4 mm, USB at 41.4 mm and power at 54 mm from the SD-card end, on one long edge.
- Arducam IMX477 kit (B0240, from Arducam's own 3D model UC-517): 38 x 38 mm board, 4 holes for M2
  at +-17 mm from the centre (34 mm apart, slotted +-0.5 mm), square lens holder 29 x 29 x 12.5 mm
  in front of the board, components and ribbon connector 4.4 mm behind its front face, 6 mm lens
  30 mm in diameter reaching 29.5 mm in front of the holder. The lens has two lock screws sticking
  out 6 mm: take them out, or they hit the front wall.
Values marked "A_MESURER" must be checked on the real parts with a caliper before printing.

Layout as in cad/interieur.py (v3): camera behind the lens, Pi standing against the back (fixed to
the removable back panel), battery standing behind the grip, its cradle reserved.

Usage: python3 -I cad/coque_essai.py <output_dir>
Writes coque-corps.stl, coque-dos.stl, coque-poignee.stl, coque.step and two renders.
"""
import importlib.util
import sys
from functools import reduce
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("elegance", HERE / "elegance.py")
e = importlib.util.module_from_spec(_spec)
_argv, sys.argv = sys.argv, ["elegance"]
_spec.loader.exec_module(e)
sys.argv = _argv

W, D, H = e.W, e.D, e.H
WALL = 2.0
X0, X1 = e.INSET + WALL, W - e.INSET - WALL        # 2.5 .. 112.5
Y0, Y1 = e.INSET + WALL, D - e.INSET - WALL        # 2.5 .. 32.5
Z0, Z1 = e.BOTTOM, H - 2.0                         # 3 .. 64
LX, LZ = e.LENS_X, e.LENS_Z                        # lens axis 60, 30.5

# Camera: the lens holder rests against the inside of the front wall, so the board's front face is
# 12.5 mm behind it (Arducam 3D model). A_MESURER on the part: the holder height.
CAM_BOARD_Y = Y0 + 12.5
CAM_HOLE = 17.0          # M2 holes at +-17 mm from the lens axis (34 x 34 pattern)
LENS_HOLE_D = 31.5       # the lens (diameter 30) passes through the front wall

# Pi Zero 2 W, standing, components facing the back. Its SD-card end is at the viewfinder end
# (x large), its camera connector towards the camera. Board 1.4 mm thick.
PI_X0, PI_X1 = 47.0, 112.0
PI_Z0, PI_Z1 = 14.0, 44.0
PI_BOARD_Y = 23.2        # front face of the board (its underside components take ~1.2 mm in front)
PI_HOLES_X = (PI_X1 - 3.5, PI_X0 + 3.5)  # SD end first
PI_HOLES_Z = (PI_Z0 + 3.5, PI_Z1 - 3.5)
# Ports on the lower long edge, measured from the SD end: mini-HDMI, USB data, power.
PORTS = {"hdmi": (12.4, 13.0), "usb": (41.4, 11.0), "alim": (54.0, 11.0)}

BATTERY = (6.0, 46.0, 21.5, 31.5, Z0 + 0.5, Z0 + 50.5)   # 104050 standing (x0, x1, y0, y1, z0, z1)


def cavity():
    inset = e.INSET + WALL
    return (cq.Workplane("XY").box(W - 2 * inset, D - 2 * inset, Z1 - Z0, centered=False)
            .translate((inset, inset, Z0)).edges("|Z").fillet(e.R_END - inset))


def boss(x, z, y_from, y_to, d=5.5, hole=2.2):
    """Round standoff along Y between two depths, with a pilot hole for an M2.5 self-tapping screw."""
    y0, y1 = sorted((y_from, y_to))
    post = cq.Workplane("XZ").workplane(offset=-y0).center(x, z).circle(d / 2).extrude(-(y1 - y0))
    pilot = cq.Workplane("XZ").workplane(offset=-y0).center(x, z).circle(hole / 2).extrude(-(y1 - y0))
    return post.cut(pilot)


def build():
    ps = e.parts("argent", layout="v3", grip=True, rest=True)
    grip, rest = ps.pop("poignee")[1], ps.pop("appui-pouce")[1]
    wheel = ps.pop("roue-correction")[1]
    for k in ("verre-viseur", "verre-objectif", "led", "objectif"):  # the real lens goes in its place
        ps.pop(k)
    outer = reduce(lambda a, b: a.union(b), (s for _, s in ps.values()))
    shell = outer.cut(cavity())

    # Openings: lens, USB-C (grip end), microSD (viewfinder end), Pi ports from below.
    shell = shell.cut(cq.Workplane("XZ").center(LX, LZ).circle(LENS_HOLE_D / 2).extrude(-Y0 - 1).translate((0, 1, 0)))
    shell = shell.cut(cq.Workplane("XY").box(6, 10, 4.5, centered=False).translate((-1, 7.5, Z0 + 1.2)))
    shell = shell.cut(cq.Workplane("XY").box(10, 4, 14, centered=False).translate((W - 7, 19.5, (PI_Z0 + PI_Z1) / 2 - 7)))
    for name, (from_sd, width) in PORTS.items():
        x = PI_X1 - from_sd
        shell = shell.cut(cq.Workplane("XY").box(width, 9, PI_Z0 + 1, centered=False)
                          .translate((x - width / 2, 22.0, -1)))

    # Camera standoffs on the front wall.
    for dx in (-CAM_HOLE, CAM_HOLE):
        for dz in (-CAM_HOLE, CAM_HOLE):
            shell = shell.union(boss(LX + dx, LZ + dz, Y0 - 0.5, CAM_BOARD_Y, d=4.5, hole=1.6))
    # Battery cradle: two low ribs keep it in place (foam or tape does the rest).
    bx0, bx1, by0, by1, bz0, bz1 = BATTERY
    for y in (by0 - 1.2, by1):
        shell = shell.union(cq.Workplane("XY").box(bx1 - bx0, 1.2, 6, centered=False).translate((bx0, y, Z0 - 0.5)))

    # Split: everything behind the inside of the back wall is the removable back panel.
    behind = cq.Workplane("XY").box(W + 40, 20, H + 40, centered=False).translate((-20, Y1, -20))
    back = shell.intersect(behind).union(wheel).union(rest)
    body = shell.cut(behind)

    # Back panel: Pi standoffs, and four tabs that slide into the body to locate it.
    pi_front_of_top = PI_BOARD_Y + 1.4
    for x in PI_HOLES_X:
        for z in PI_HOLES_Z:
            back = back.union(boss(x, z, pi_front_of_top, Y1 + 0.5))
    tab = lambda x, z, w, h: cq.Workplane("XY").box(w, 3, h, centered=False).translate((x, Y1 - 3, z))
    clear = 0.25
    for t in (tab(X0 + clear, 30, 1.6, 10), tab(X1 - clear - 1.6, 30, 1.6, 10),
              tab(80, Z1 - clear - 1.6, 12, 1.6), tab(80, Z0 + 8, 12, 1.6)):
        back = back.union(t)
    return body, back, grip


def render_cutaway(body, back, out):
    """Two looks: the open body from behind with the real parts as blocks, and the back panel's inside."""
    inside = {
        "corps": ("aluminium", body),
        "support": ("verre", cq.Workplane("XY").box(29, 12.5, 29, centered=False)
                    .translate((LX - 14.5, Y0, LZ - 14.5))),
        "camera": ("rouge", cq.Workplane("XY").box(38, 4.4, 38, centered=False)
                   .translate((LX - 19, CAM_BOARD_Y, LZ - 19))),
        "objectif": ("anodise-noir", cq.Workplane("XZ").workplane(offset=-Y0).center(LX, LZ).circle(15)
                     .extrude(29.5)),
        "batterie": ("acier", cq.Workplane("XY").box(40, 10, 50, centered=False).translate((6, 21.5, Z0 + 0.5))),
    }
    e.render(e.meshes_of(inside), out / "coque-corps-ouvert.png", 28, 62, 70.0)
    dos = {
        "dos": ("gainage", back),
        "pi": ("rouge", cq.Workplane("XY").box(PI_X1 - PI_X0, 1.4, PI_Z1 - PI_Z0, centered=False)
               .translate((PI_X0, PI_BOARD_Y, PI_Z0))),
    }
    e.render(e.meshes_of(dos), out / "coque-dos-interieur.png", 15, -105, 62.0)


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "build/coque")
    out.mkdir(parents=True, exist_ok=True)
    body, back, grip = build()
    for name, shape in (("coque-corps", body), ("coque-dos", back), ("coque-poignee", grip)):
        cq.exporters.export(shape, str(out / f"{name}.stl"), tolerance=0.05, angularTolerance=0.1)
    cq.exporters.export(body.union(back), str(out / "coque.step"))
    render_cutaway(body, back, out)
    print("ok")


if __name__ == "__main__":
    main()
