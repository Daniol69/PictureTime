"""Hand-feel mockup of the PictureTime camera (not a working enclosure).

Same outer dimensions as docs/concepts/echelle.html: body 115 x 70 x 35 mm,
6 mm lens (~30 mm protrusion). Coordinates, seen from the FRONT of the camera:
X to the right, Y towards the back (front face at Y=0), Z up.
From the photographer's side (back), the grip is on the right and the
viewfinder at top left (rangefinder layout for a right eye).

Usage: python3 -I cad/maquette.py <output_dir>
"""
import math
import sys
from pathlib import Path

import cadquery as cq

W, D, H = 115.0, 35.0, 70.0          # body
LENS_X, LENS_Z = 60.0, 33.0          # lens axis on the front face
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "build/cad")


def knurled_disc(diameter, height, ribs=36, depth=0.6):
    """Disc with straight knurling, base on XY plane at z=0."""
    r = diameter / 2
    pts = []
    for i in range(ribs * 2):
        a = math.pi * i / ribs
        rr = r if i % 2 == 0 else r - depth
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    return cq.Workplane("XY").polyline(pts).close().extrude(height).edges(">Z").chamfer(0.4)


def body():
    b = (cq.Workplane("XY").box(W, D, H, centered=False)
         .edges("|Z").fillet(7.0)
         .edges(">Z or <Z").fillet(4.0))
    # Shallow groove marking the top-plate / leatherette boundary.
    groove = (cq.Workplane("XY").box(W + 2, D + 2, 0.6, centered=False)
              .translate((-1, -1, 50.0)))
    shell = cq.Workplane("XY").box(W - 1.2, D - 1.2, 0.6, centered=False).translate((0.6, 0.6, 50.0))
    b = b.cut(groove.cut(shell))
    # Grip footprint engraved on the front (photographer's right): the separate grip is
    # stuck here with double-sided tape.
    outer = cq.Workplane("XZ").center(GRIP_X, GRIP_Z0 + GRIP_H / 2).rect(GRIP_W + 1.0, GRIP_H + 1.0).extrude(0.4)
    inner = cq.Workplane("XZ").center(GRIP_X, GRIP_Z0 + GRIP_H / 2).rect(GRIP_W, GRIP_H).extrude(0.4)
    return b.cut(outer.cut(inner).translate((0, 0.4, 0)))


# Separate, swappable grip: a half-ellipse section bulging forward, almost full height,
# with a shallow groove for the middle finger. Its flat back sits on the front face (Y=0).
GRIP_X, GRIP_W, GRIP_Z0, GRIP_H = 16.0, 18.0, 6.0, 58.0
FINGER_Z = 52.0


def grip(depth):
    g = (cq.Workplane("XY").workplane(offset=GRIP_Z0)
         .center(GRIP_X, 0).ellipseArc(GRIP_W / 2, depth, 180, 360, startAtCurrent=False).close()
         .extrude(GRIP_H))
    g = g.faces(">Z or <Z").edges().fillet(min(3.0, depth - 1.0))
    groove = (cq.Workplane("YZ").workplane(offset=GRIP_X - GRIP_W)
              .center(-depth - 8.0 + 1.5, FINGER_Z).circle(8.0).extrude(2 * GRIP_W))
    return g.cut(groove)


def lens():
    mount = cq.Workplane("XZ").center(LENS_X, LENS_Z).circle(18).extrude(8)
    barrel = (cq.Workplane("XZ").workplane(offset=8).center(LENS_X, LENS_Z).circle(15).extrude(22)
              .faces("<Y").edges().chamfer(1.0))
    # Focus ring ribs.
    ring = None
    for i in range(30):
        a = 2 * math.pi * i / 30
        x, z = LENS_X + 15.2 * math.cos(a), LENS_Z + 15.2 * math.sin(a)
        rib = cq.Workplane("XZ").workplane(offset=14).center(x, z).circle(0.6).extrude(8)
        ring = rib if ring is None else ring.union(rib)
    glass = cq.Workplane("XZ").workplane(offset=29.4).center(LENS_X, LENS_Z).circle(9).extrude(0.6)
    # Focus tab (Leica style), set by feel: pointing down = hyperfocal.
    tab = (cq.Workplane("XZ").workplane(offset=16).center(LENS_X, LENS_Z - 15 - 3).rect(5, 7).extrude(4)
           .edges("|Y").fillet(1.5))
    return mount.union(barrel).union(ring).union(tab).cut(glass)


def viewfinder_windows(b):
    front = cq.Workplane("XZ").center(98, 59).rect(16, 10).extrude(-1.2)          # into the body from the front
    back = cq.Workplane("XZ").workplane(offset=-D).center(98, 59).rect(13, 9).extrude(1.2)
    rim = (cq.Workplane("XZ").workplane(offset=-D).center(98, 59).rect(19, 15).extrude(-1.8)
           .cut(cq.Workplane("XZ").workplane(offset=-D).center(98, 59).rect(13, 9).extrude(-1.8))
           .edges("|Y").fillet(2.0))
    return b.cut(front).cut(back).union(rim)


def top_controls():
    parts = []
    # Shutter button with ON/OFF collar (photographer's right = small X).
    # Shutter towards the front edge, where the index finger falls.
    SX, SY = 17, 11
    collar = cq.Workplane("XY").workplane(offset=H).center(SX, SY).circle(9).extrude(2.2)
    # Collar tab: OFF / COLOUR / B&W (3 positions). Points to the front corner, away from the speed dial.
    # Bigger, ribbed tab: tip ~13.5 mm from the axis, findable blind.
    tab = (cq.Workplane("XY").workplane(offset=H).center(SX + 6.5, SY - 8.5).rect(5, 9).extrude(2.4)
           .edges("|Z").fillet(1.5))
    button = cq.Workplane("XY").workplane(offset=H + 2.2).center(SX, SY).circle(5).extrude(4).faces(">Z").fillet(1.5)
    parts += [collar.union(tab), button]
    # Speed dial (largest) and ISO dial.
    parts.append(knurled_disc(23, 7, ribs=24, depth=0.8).translate((43, 16, H)))   # speed: big, coarse knurl
    parts.append(knurled_disc(17, 4, ribs=48, depth=0.4).translate((71, 17, H)))   # ISO: low, fine knurl
    # Hot shoe, right above the viewfinder (as on many rangefinders).
    shoe = cq.Workplane("XY").workplane(offset=H).center(96, 17).rect(18.6, 18).extrude(3)
    shoe = shoe.cut(cq.Workplane("XY").workplane(offset=H + 1).center(96, 17).rect(12.5, 20).extrude(2))
    parts.append(shoe)
    return parts


# Exposure compensation: horizontal thumb dial (axis vertical) at the top-back corner on the
# photographer's right, like the rear command dial of most cameras. Its rim sticks out of the
# back by ~2.5 mm; values engraved on the rim are read from above. Thumb swipes sideways.
WHEEL_X, WHEEL_D, WHEEL_T = 10.0, 15.0, 5.0
WHEEL_Z0 = H - WHEEL_T  # flush with the top plate: values engraved on its top face read from above


def thumbwheel(b):
    yc = D + 2.5 - WHEEL_D / 2
    slot = (cq.Workplane("XY").workplane(offset=WHEEL_Z0 - 0.4)
            .center(WHEEL_X, yc + 2).rect(WHEEL_D + 1, WHEEL_D + 4).extrude(WHEEL_T + 1.0))
    wheel = knurled_disc(WHEEL_D, WHEEL_T, ribs=30, depth=0.5).translate((WHEEL_X, yc, WHEEL_Z0))
    return b.cut(slot).union(wheel)


def back_details(b):
    led = cq.Workplane("XZ").workplane(offset=-D).center(70, 62).circle(1.5).extrude(0.8)
    # Colour / B&W is no longer a back switch: it is part of the shutter collar (OFF / COLOUR / B&W).
    # Thumb rest just below the compensation wheel: the thumb parks here, so the wheel is only
    # turned on purpose.
    rest = (cq.Workplane("XZ").workplane(offset=-D).center(24, 50).rect(16, 10).extrude(-3.0)
            .edges("|Y").fillet(3.5).faces(">Y").edges().fillet(1.2))
    return b.cut(led).union(rest)


def lugs_and_tripod(b):
    # Recessed strap bars (nothing sticks out to snag in a bag), slightly forward
    # because the lens makes the camera nose-heavy.
    for x0, x1 in ((-1, 4), (W - 4, W + 1)):
        pocket = cq.Workplane("XY").box(x1 - x0, 7, 10, centered=False).translate((x0, 13 - 3.5, 55))
        bar = cq.Workplane("XY").workplane(offset=55).center((x0 + x1) / 2 + (0.5 if x0 < 0 else -0.5), 13).circle(1.1).extrude(10)
        b = b.cut(pocket).union(bar)
    tripod = cq.Workplane("XY").center(LENS_X, 17.5).circle(3.2).extrude(4)
    # Engraved outlines: USB-C on the grip-side end (low, near the battery), SD hatch underneath.
    usb = cq.Workplane("YZ").workplane(offset=-0.1).center(17.5, 12).rect(10, 4).extrude(0.5)
    sd = (cq.Workplane("XY").workplane(offset=-0.1).center(92, 17.5).rect(18, 14).extrude(0.5)
          .cut(cq.Workplane("XY").workplane(offset=-0.1).center(92, 17.5).rect(17, 13).extrude(0.5)))
    return b.cut(tripod).cut(usb).cut(sd)


def build(grip_depth=10.0):
    b = body()
    b = viewfinder_windows(b)
    b = b.union(lens())
    for p in top_controls():
        b = b.union(p)
    b = back_details(b)
    b = thumbwheel(b)
    b = lugs_and_tripod(b)
    if grip_depth:
        b = b.union(grip(grip_depth))
    return b


def build_parts():
    """Printable parts: body without grip, and the two grip variants."""
    return {"maquette-boitier": build(grip_depth=0), "poignee-6mm": grip(6.0), "poignee-10mm": grip(10.0)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    model = build()  # assembled with the 10 mm grip, for views and the 3D page
    cq.exporters.export(model, str(OUT / "maquette.step"))
    cq.exporters.export(model, str(OUT / "maquette.stl"), tolerance=0.05, angularTolerance=0.1)
    for name, part in build_parts().items():
        cq.exporters.export(part, str(OUT / f"{name}.stl"), tolerance=0.05, angularTolerance=0.1)
    views = {
        "face": (0, -1, 0), "dessus": (0, 0, 1), "dos": (0, 1, 0),
        "trois-quarts": (-1.0, -1.6, 0.9), "trois-quarts-dos": (1.2, 1.6, 0.9),
    }
    for name, direction in views.items():
        cq.exporters.export(model, str(OUT / f"maquette-{name}.svg"),
                            opt={"projectionDir": direction, "showHidden": False,
                                 "width": 900, "height": 600, "strokeWidth": 0.35})
    bb = model.val().BoundingBox()
    vol_cm3 = model.val().Volume() / 1000
    print(f"bbox {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, volume {vol_cm3:.0f} cm3")


if __name__ == "__main__":
    main()
