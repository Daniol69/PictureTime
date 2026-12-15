"""Fit-test shell for the v1 working prototype (decisions of 2026-12-14), replacing cad/coque_essai.py.

What changed from cad/coque_essai.py (which predates the v1 parts list):
- no grip, no thumb rest (spec 11.11); no viewfinder in v1: its windows are filled;
- shutter: Omron D2F-01F microswitch on an adjustable printed support, under a small plain printed
  push button (no thread, no soft release, decision of 2026-12-14, replaces spec 11.9);
- speed and ISO dials read by generic AS5600 modules (about 23 x 23 mm, chip in the centre), with a
  printed shaft, a notched wheel and an M3 x 8 ball plunger; the 6 x 2.5 mm diametral magnet is
  pressed into the bottom of the notched wheel's hub;
- the compensation wheel is mechanical only in v1: a 23 mm AS5600 board cannot sit under its axis in
  the back corner (it would stick out of the body by about 9 mm);
- charge: Seeed Lipo Rider Plus standing behind the front wall at the left end (seen from the front),
  its USB-C (charge only) through the bottom, its ON/OFF slide switch through the left end wall;
- data: Adafruit 4090 USB-C breakout lying at the bottom of the right end, its USB-C through the end wall;
- RP2040-Zero (Binghe copy) against the front wall at the right end, AFTERTECH 104050 battery standing
  behind the left end as before, 3 mm status LED in the back, heat-set inserts for camera and Pi.

Coordinates as cad/elegance.py: X along the body (0..115, seen from the front X goes right), Y from the
front face (0) to the back (35), Z up (0..66). Every value marked A_MESURER is taken from a datasheet,
a product photo or an estimate, and must be checked with a caliper on the real part before printing:
the list is in docs/etape1/coque-v1.md.

Usage: python3 -I cad/coque_v1.py <output_dir>
Prints the collision check, writes the STL of every printed part, coque-v1.step and renders.
"""
import importlib.util
import itertools
import math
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
m = e.m

W, D, H = e.W, e.D, e.H                            # 115 x 35 x 66
WALL = 2.0
X0, X1 = e.INSET + WALL, W - e.INSET - WALL        # 2.5 .. 112.5
Y0, Y1 = e.INSET + WALL, D - e.INSET - WALL        # 2.5 .. 32.5
Z0, Z1 = e.BOTTOM, H - 2.0                         # 3 .. 64 (underside of the 2 mm top)
LX, LZ = e.LENS_X, e.LENS_Z                        # lens axis 60, 30.5
R_IN = e.R_END - e.INSET - WALL                    # 6.5: inner radius of the rounded ends

# ---------------------------------------------------------------------------------------------
# Parts and where they sit (envelopes). Sources: datasheet ("fiche"), product photo, estimate.
# ---------------------------------------------------------------------------------------------
# Arducam IMX477 (UC-517 3D model): board 38 x 38, M2 holes at +-17 mm, holder 12.5 mm deep. A_MESURER.
CAM_BOARD_Y = Y0 + 12.5
CAM_HOLE = 17.0
LENS_HOLE_D = 31.5

# Raspberry Pi Zero 2 W standing against the back panel (unchanged from coque_essai).
PI_X0, PI_X1, PI_Z0, PI_Z1 = 47.0, 112.0, 14.0, 44.0
PI_BOARD_Y = 23.2
PI_HOLES_X = (PI_X1 - 3.5, PI_X0 + 3.5)
PI_HOLES_Z = (PI_Z0 + 3.5, PI_Z1 - 3.5)
PORTS = {"hdmi": (12.4, 13.0), "usb": (41.4, 11.0), "alim": (54.0, 11.0)}   # from the SD end

# AFTERTECH 104050: cell 10 x 40 x 50 nominal + about 4 mm of protection board at one end. A_MESURER.
BATT = (6.4, 46.0, 21.8, 31.8, Z0 + 0.2, Z0 + 54.2)

# Seeed Lipo Rider Plus: board 25 x 41 (fiche). From the product photo: USB-C and JST on one short edge,
# USB-A on the other, slide switch on the long edge on the JST side near the USB-A end, pin header
# along the other long edge. Standing, USB-C down, components towards the front wall. A_MESURER.
LRP_X0, LRP_X1 = 4.0, 29.0
LRP_PCB_Y = 12.0                  # front (component) face of the board; board 1.6 thick behind it
LRP_Z0 = Z0                      # bottom edge of the board, standing on the floor
LRP_TALL = 7.4                    # tallest part on the front face (USB-A), estimate
LRP_USBC_X = 19.0                 # centre of its USB-C, from the photo
LRP_SWITCH_Z = (31.0, 39.0)       # slide switch along the left edge, from the photo

# Adafruit 4090 USB-C breakout: 20.4 x 14.2 x 5.0 (fiche), USB-C on a short edge. Lying on the floor at the
# right end, connector towards the end wall.
UC_X1 = X1 - 1.0                  # board edge; the connector overhangs it by ~1 mm into the wall
UC_X0 = UC_X1 - 20.4
UC_Y0, UC_Y1 = 6.5, 20.7
UC_Z0 = Z0 + 1.0                  # on two pads
UC_CONN_Z = UC_Z0 + 1.6 + 1.6     # connector axis (board 1.6 + half the 3.2 mm shell). A_MESURER.
UC_CONN_Y = (UC_Y0 + UC_Y1) / 2

# RP2040-Zero copy: 23.5 x 18 (Waveshare figure; the copy is not guaranteed identical). A_MESURER.
RP_BOX = (84.0, 107.5, Y0 + 0.5, Y0 + 7.0, 12.0, 30.0)

# Omron D2F-01F (fiche): body 12.8 x 5.8 x 6.5, two 2 mm mounting holes 6.5 apart, operating position
# 5.5 +-0.3 mm above the holes' axis, pretravel 0.5 max, overtravel 0.25 min.
SX, SY = 17.0, 11.0               # button axis (layout v3)
BTN_CAP_D, BTN_CAP_H = 6.0, 1.2   # small plain button, 1.2 mm proud of the top
BTN_FLANGE_D, BTN_FLANGE_T = 9.0, 1.4
BTN_NUB_D, BTN_NUB_L = 5.0, 1.4
BTN_TRAVEL = 0.55                 # pretravel (<= 0.5) + a little overtravel, then the flange hits the support
FLANGE_BOT = Z1 - BTN_FLANGE_T    # 62.6 at rest
PLUNGER_FREE = FLANGE_BOT - BTN_NUB_L       # 61.2
D2F_HOLE_Z = PLUNGER_FREE - 5.8   # OP 5.5 + ~0.3 pretravel
D2F_BODY = (SX - 6.4, SX + 6.4, SY - 2.9, SY + 2.9, D2F_HOLE_Z - 3.4, D2F_HOLE_Z + 3.1)   # A_MESURER
SUP_Y0, SUP_Y1 = 6.0, SY - 2.9    # support plate, between the front-wall bosses and the switch
SUP_BOSS_X, SUP_BOSS_Z = (8.0, 26.0), 57.0

# Dials. Positions moved from layout v3 (speed 81,12 -> 76,14; ISO 99,22 -> 96,19) so that a 23 mm
# AS5600 board fits under each axis inside the walls and the rounded end.
AS_SIZE, AS_T, AS_CHIP = 23.0, 1.6, 1.5      # A_MESURER (board size from the sellers, thickness assumed)
AS_HOLE_OFF, AS_HOLE_D = 9.0, 3.7            # A_MESURER: holes assumed 2.5 mm from the edges
MAG_D, MAG_T, GAP = 6.0, 2.5, 1.5            # magnet; air gap magnet -> chip (sellers: 0.5 to 3 mm)
SHAFT_D = 4.0
WHEEL_TOP = Z1 - 1.8                         # notched wheel just under the bushing
WHEEL_T = 3.0
DIALS = {
    # name: x, y, knob diameter, knob height, knurl ribs, knurl depth, notched wheel diameter, notches,
    #       hub bottom (sets the sensor height), board hanger corners (signs)
    "vitesse": dict(x=76.0, y=14.0, d=21.0, h=6.0, ribs=24, depth=0.8, wd=16.0, notches=16,
                    hub_bot=56.5, corners=((-1, 1), (1, -1))),
    "iso": dict(x=96.0, y=19.0, d=14.0, h=3.6, ribs=40, depth=0.4, wd=9.0, notches=8,
                hub_bot=53.9, corners=((1, -1), (-1, 1))),
}
for _d in DIALS.values():
    _d["chip_top"] = _d["hub_bot"] - GAP
    _d["board_top"] = _d["chip_top"] - AS_CHIP
    _d["board_bot"] = _d["board_top"] - AS_T
PLUNGER_L = 8.0                   # M3 x 8 ball plunger, ball towards the wheel, slot towards the open back

LED = (70.0, H - 8.0, 3.2)        # 3 mm LED in the back panel (x, z, hole). Moved from x=78 (plunger boss).


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def _cyl(r, p, dvec, length):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, length, cq.Vector(*p), cq.Vector(*dvec)))


def cylz(x, y, d, z0, z1):
    return _cyl(d / 2, (x, y, z0), (0, 0, 1), z1 - z0)


def cyly(x, z, d, y0, y1):
    return _cyl(d / 2, (x, y0, z), (0, 1, 0), y1 - y0)


def cylx(y, z, d, x0, x1):
    return _cyl(d / 2, (x0, y, z), (1, 0, 0), x1 - x0)


def union_all(shapes):
    return reduce(lambda a, b: a.union(b), shapes)


# Envelopes checked for overlaps: (key, label, shape, may cross the shell)
def envelopes():
    out = [
        ("camera", "Caméra IMX477 : support d'objectif 29 x 29", box(LX - 14.5, LX + 14.5, Y0, CAM_BOARD_Y, LZ - 14.5, LZ + 14.5), False),
        ("camera-carte", "Caméra IMX477 : carte 38 x 38 et connecteur",
         box(LX - 19, LX + 19, CAM_BOARD_Y, CAM_BOARD_Y + 4.4, LZ - 19, LZ + 19)
         .cut(union_all([cyly(LX + a, LZ + b, 3.4, CAM_BOARD_Y - 1, CAM_BOARD_Y + 5) for a in (-CAM_HOLE, CAM_HOLE) for b in (-CAM_HOLE, CAM_HOLE)])), False),
        ("pi", "Pi Zero 2 W (composants des deux faces)",
         box(PI_X0, PI_X1, 22.0, 28.0, PI_Z0, PI_Z1)
         .cut(union_all([cyly(x, z, 6.4, 21, 29) for x in PI_HOLES_X for z in PI_HOLES_Z]))
         .cut(union_all([box(PI_HOLES_X[0] - 3.2, PI_X1 + 1, 24.5, 29, z - 3.1, z + 3.1) for z in PI_HOLES_Z])), False),
        ("batterie", "Batterie 104050 + carte de protection", box(*BATT), False),
        ("lipo", "Lipo Rider Plus : carte", box(LRP_X0, LRP_X1, LRP_PCB_Y, LRP_PCB_Y + 1.6, LRP_Z0, LRP_Z0 + 41), False),
        ("lipo-composants", "Lipo Rider Plus : composants (prise USB-A en haut, JST en bas à gauche)",
         box(LRP_X0 + 1.5, LRP_X1 - 1.5, LRP_PCB_Y - LRP_TALL, LRP_PCB_Y, LRP_Z0, LRP_Z0 + 41 + 2.0), False),
        ("lipo-usbc", "Prise USB-C du Lipo Rider (dépasse sous la carte)",
         box(LRP_USBC_X - 4.5, LRP_USBC_X + 4.5, LRP_PCB_Y - 3.2, LRP_PCB_Y, LRP_Z0 - 1.0, LRP_Z0), True),
        ("usb-data", "Carte USB-C Adafruit 4090", box(UC_X0, UC_X1, UC_Y0, UC_Y1, UC_Z0, UC_Z0 + 5.0), False),
        ("usb-data-prise", "Prise USB-C données (dépasse de la carte)",
         box(UC_X1, UC_X1 + 1.0, UC_CONN_Y - 4.5, UC_CONN_Y + 4.5, UC_CONN_Z - 1.6, UC_CONN_Z + 1.6), True),
        ("rp2040", "RP2040-Zero", box(*RP_BOX), False),
        ("d2f", "Microrupteur D2F", box(*D2F_BODY), False),
        ("d2f-piston", "Poussoir du D2F", box(SX - 1, SX + 1, SY - 1, SY + 1, D2F_BODY[5], PLUNGER_FREE), False),
    ]
    for name, d in DIALS.items():
        h = AS_SIZE / 2
        out.append((f"as5600-{name}", f"AS5600 {name} (carte + puce)",
                    box(d["x"] - h, d["x"] + h, d["y"] - h, d["y"] + h, d["board_bot"], d["board_top"]), True))
        out.append((f"puce-{name}", f"Puce AS5600 {name}",
                    box(d["x"] - 2.5, d["x"] + 2.5, d["y"] - 3, d["y"] + 3, d["board_top"], d["chip_top"]), False))
        out.append((f"roue-{name}", f"Roue crantée + aimant {name}", cylz(d["x"], d["y"], d["wd"], d["hub_bot"], WHEEL_TOP), False))
        out.append((f"piston-{name}", f"Piston à bille {name}",
                    cyly(d["x"], WHEEL_TOP - WHEEL_T / 2, 3.0, d["y"] + d["wd"] / 2 - 0.5, d["y"] + d["wd"] / 2 - 0.5 + PLUNGER_L), True))
    return out


# ---------------------------------------------------------------------------------------------
# Shell
# ---------------------------------------------------------------------------------------------
def cavity():
    inset = e.INSET + WALL
    return (cq.Workplane("XY").box(W - 2 * inset, D - 2 * inset, Z1 - Z0, centered=False)
            .translate((inset, inset, Z0)).edges("|Z").fillet(e.R_END - inset))


def insert_boss(axis, a, b, c0, c1, d, hole):
    """Standoff with a hole for a heat-set insert (or a pilot hole for a self-tapping screw)."""
    mk = {"y": cyly, "z": cylz, "x": cylx}[axis]
    return mk(a, b, d, c0, c1).cut(mk(a, b, hole, c0 - 0.01, c1 + 0.01))


def outer():
    dials = {n: (d["x"], d["y"], d["d"], d["h"], d["ribs"], d["depth"]) for n, d in DIALS.items()}
    ps = e.parts("argent", layout="v3", grip=False, rest=False, dials=dials)
    keep = ("plaque-dessus", "gainage", "plaque-dessous", "bague-monture") + tuple(k for k in ps if k.startswith("socle-"))
    o = union_all([ps[k][1] for k in keep])
    # No viewfinder in v1: fill its two windows.
    o = o.union(box(e.LAYOUTS["v3"]["vf_x"] - 7.6, e.LAYOUTS["v3"]["vf_x"] + 7.6, 0.0, 2.0, e.VF_Z - 4.9, e.VF_Z + 4.9))
    o = o.union(box(e.LAYOUTS["v3"]["vf_x"] - 6.1, e.LAYOUTS["v3"]["vf_x"] + 6.1, D - 2.0, D, e.VF_Z - 4.1, e.VF_Z + 4.1))
    return o


def build():
    shell = outer().cut(cavity())

    # --- openings ---
    shell = shell.cut(cyly(LX, LZ, LENS_HOLE_D, -1, Y0 + 1))
    # Lipo Rider USB-C through the bottom (plug overmold ~12.3 x 6.5).
    shell = shell.cut(box(LRP_USBC_X - 6.5, LRP_USBC_X + 6.5, LRP_PCB_Y - 1.6 - 3.75, LRP_PCB_Y - 1.6 + 3.75, -1, Z0 + 0.6))
    # Lipo Rider slide switch through the left end wall.
    shell = shell.cut(box(-1, X0 + 0.6, LRP_PCB_Y - 4.0, LRP_PCB_Y + 0.5, *LRP_SWITCH_Z))
    # Data USB-C through the right end wall.
    shell = shell.cut(box(X1 - 0.5, W + 1, UC_CONN_Y - 6.5, UC_CONN_Y + 6.5, UC_CONN_Z - 3.75, UC_CONN_Z + 3.75))
    # microSD slot (right end) and Pi ports from below, as in coque_essai.
    shell = shell.cut(box(W - 7, W + 3, 19.5, 23.5, (PI_Z0 + PI_Z1) / 2 - 7, (PI_Z0 + PI_Z1) / 2 + 7))
    for name, (from_sd, width) in PORTS.items():
        x = PI_X1 - from_sd
        shell = shell.cut(box(x - width / 2, x + width / 2, 22.0, 31.0, -1, PI_Z0 + 1))
    # Shutter button hole and dial shaft holes (through the top and the dial bases).
    shell = shell.cut(cylz(SX, SY, BTN_CAP_D + 0.4, Z1 - 1, H + 3))

    adds = []
    # --- camera standoffs, for M2 x 4 heat-set inserts (OD 3.2) ---
    for dx in (-CAM_HOLE, CAM_HOLE):
        for dz in (-CAM_HOLE, CAM_HOLE):
            adds.append(insert_boss("y", LX + dx, LZ + dz, Y0 - 0.5, CAM_BOARD_Y, 5.2, 3.0))
    # --- battery cradle: two low ribs ---
    bx0, bx1, by0, by1, bz0, _ = BATT
    for y in (by0 - 1.2, by1):
        adds.append(box(bx0, bx1, y, y + 1.2, Z0 - 0.5, Z0 + 6))
    # --- Lipo Rider: two slotted rails holding the board edges ---
    py0, py1 = LRP_PCB_Y - 0.15, LRP_PCB_Y + 1.75
    for xa, xb, xs0, xs1, ztop in ((X0, LRP_X0 + 1.2, LRP_X0 - 0.3, LRP_X0 + 1.2, LRP_Z0 + 24),
                                   (LRP_X1 - 1.2, LRP_X1 + 2.0, LRP_X1 - 1.2, LRP_X1 + 0.3, LRP_Z0 + 16)):
        rail = box(xa, xb, py0 - 1.5, py1 + 1.5, LRP_Z0 + 12, ztop).cut(box(xs0, xs1, py0, py1, LRP_Z0, ztop + 1))
        adds.append(rail)
    # --- data USB-C: two pads, a back stop and two side ribs ---
    for x in (UC_X0 + 1, UC_X1 - 5):
        adds.append(box(x, x + 4, UC_Y0 + 1, UC_Y1 - 1, Z0 - 0.5, UC_Z0))
    adds.append(box(UC_X0 - 1.5, UC_X0 - 0.2, UC_Y0 + 1, UC_Y1 - 1, Z0 - 0.5, UC_Z0 + 3))
    for y0 in (UC_Y0 - 1.4, UC_Y1 + 0.2):
        adds.append(box(UC_X0 + 2, UC_X1 - 6, y0, y0 + 1.2, Z0 - 0.5, UC_Z0 + 2.5))
    # --- RP2040: a ledge under it (double-sided tape against the front wall) ---
    rx0, rx1, ry0, ry1, rz0, _ = RP_BOX
    adds.append(box(rx0 + 2, rx1 - 4, Y0 - 0.5, ry1 - 1, rz0 - 2, rz0))
    # --- shutter: two front-wall bosses (M2 self-tapping, pilot 1.6) for the adjustable support ---
    for x in SUP_BOSS_X:
        adds.append(insert_boss("y", x, SUP_BOSS_Z, Y0 - 0.5, SUP_Y0, 5.5, 1.6))
    # --- dials: bushing, AS5600 hangers, ball plunger boss ---
    for name, d in DIALS.items():
        x, y = d["x"], d["y"]
        adds.append(cylz(x, y, 9.0, WHEEL_TOP + 0.3, Z1 + 0.5))
        for sx, sy in d["corners"]:
            hx, hy = x + sx * AS_HOLE_OFF, y + sy * AS_HOLE_OFF
            adds.append(cylz(hx, hy, 6.0, d["board_top"], Z1 + 0.5))
            adds.append(cylz(hx, hy, AS_HOLE_D - 0.3, d["board_bot"] - 1.0, d["board_top"] + 0.1))
        zc = WHEEL_TOP - WHEEL_T / 2
        yb0 = y + d["wd"] / 2 + 1.0                  # 1.5 mm in front of the ball tip
        yb1 = yb0 + PLUNGER_L - 2.0
        adds.append(cyly(x, zc, 7.0, yb0, yb1).union(box(x - 3.5, x + 3.5, yb0, yb1, zc, Z1 + 0.5)))
    # --- compensation wheel: axle boss under its slot, tied to the left wall ---
    wy = D + 2.5 - m.WHEEL_D / 2
    adds.append(cylz(m.WHEEL_X, wy, 7.0, BATT[5] + 0.8, m.WHEEL_Z0 - 0.4))
    adds.append(box(X0 - 0.5, m.WHEEL_X, wy - 1.5, wy + 1.5, BATT[5] + 0.8, m.WHEEL_Z0 - 0.4))

    shell = shell.union(union_all(adds))
    # Holes that must go through the bosses just added.
    for name, d in DIALS.items():
        shell = shell.cut(cylz(d["x"], d["y"], SHAFT_D + 0.3, WHEEL_TOP - 0.5, H + 3))
        zc = WHEEL_TOP - WHEEL_T / 2
        shell = shell.cut(cyly(d["x"], zc, 2.6, d["y"], Y1 + 0.1))           # M3 tapped in the print
        shell = shell.cut(cylz(d["x"], d["y"], d["wd"] + 1.0, d["hub_bot"] - 0.5, WHEEL_TOP + 0.3))  # wheel room
    shell = shell.cut(cylz(m.WHEEL_X, wy, 3.1, BATT[5], m.WHEEL_Z0))

    # Split: everything behind the inside of the back wall is the removable back panel.
    behind = box(-20, W + 20, Y1, Y1 + 20, -20, H + 20)
    back = shell.intersect(behind)
    body = shell.cut(behind)

    # Back panel: Pi standoffs for M2.5 x 5 inserts (OD 3.5), LED holder, locating tabs.
    pi_front_of_top = PI_BOARD_Y + 1.4
    lx, lz, lhole = LED
    back_adds = [insert_boss("y", PI_HOLES_X[1], z, pi_front_of_top, Y1 + 0.5, 6.0, 3.3) for z in PI_HOLES_Z]
    # The SD-end holes (x = 108.5) are in the rounded end: a straight standoff would go through the end
    # wall. Each one becomes a block held by an arm that reaches the flat part of the back wall.
    x = PI_HOLES_X[0]
    for z in PI_HOLES_Z:
        # Block kept within x >= 105.4: the mini-HDMI socket on the board's back face ends near x = 105.2.
        block = box(x - 3.1, x + 2.0, pi_front_of_top, 28.6, z - 3.0, z + 3.0)
        arm = box(x - 8.5, x - 2.6, 28.4, Y1 + 0.5, z - 3.0, z + 3.0)
        back_adds.append(block.union(arm).cut(cyly(x, z, 3.3, pi_front_of_top - 0.1, 28.6)))
    back_adds.append(cyly(lx, lz, 6.0, Y1 - 3.0, Y1 + 0.5))
    tab = lambda x, z, w, h: box(x, x + w, Y1 - 3, Y1 + 0.1, z, z + h)
    clear = 0.25
    # Only along the flat top and floor: the ends are rounded (inner radius 6.5) right up to the back wall.
    back_adds += [tab(30, Z1 - clear - 1.6, 12, 1.6), tab(45, Z1 - clear - 1.6, 12, 1.6),
                  tab(78, Z0 + clear, 12, 1.6)]
    back = back.union(union_all(back_adds)).cut(cyly(lx, lz, lhole, Y1 - 4, D + 1))
    return body, back


# ---------------------------------------------------------------------------------------------
# Small printed parts (in their assembled position)
# ---------------------------------------------------------------------------------------------
def button():
    cap = cylz(SX, SY, BTN_CAP_D, Z1, H + BTN_CAP_H)
    cap = cap.faces(">Z").edges().fillet(0.5)
    flange = cylz(SX, SY, BTN_FLANGE_D, FLANGE_BOT, Z1)
    nub = cylz(SX, SY, BTN_NUB_D, PLUNGER_FREE, FLANGE_BOT)
    return cap.union(flange).union(nub)


def switch_support():
    """Plate screwed to the two front-wall bosses through vertical slots (+-1 mm of adjustment).
    Its top face is the button's end stop; the D2F sits on two 1.9 mm pins through its holes."""
    top = FLANGE_BOT - BTN_TRAVEL
    plate = box(SUP_BOSS_X[0] - 3.2, SUP_BOSS_X[1] + 3.2, SUP_Y0, SUP_Y1, D2F_BODY[4] - 2.5, top)
    for x in SUP_BOSS_X:   # slot for an M2 screw
        slot = (cq.Workplane("XZ").workplane(offset=-SUP_Y0 + 0.01).center(x, SUP_BOSS_Z)
                .slot2D(2.3 + 2.0, 2.3, angle=90).extrude(-(SUP_Y1 - SUP_Y0) - 0.1))
        plate = plate.cut(slot)
    for x in (SX - 3.25, SX + 3.25):
        plate = plate.union(cyly(x, D2F_HOLE_Z, 1.9, SUP_Y1 - 0.1, SUP_Y1 + 2.6))
    return plate


def knob(name):
    d = DIALS[name]
    k = m.knurled_disc(d["d"], d["h"], ribs=d["ribs"], depth=d["depth"]).translate((d["x"], d["y"], H + 1.0))
    shaft = cylz(d["x"], d["y"], SHAFT_D, WHEEL_TOP - WHEEL_T + 0.3, H + 1.1)
    flat = box(d["x"] + SHAFT_D / 2 - 0.6, d["x"] + 3, d["y"] - 3, d["y"] + 3, WHEEL_TOP - WHEEL_T, WHEEL_TOP + 0.3)
    return k.union(shaft.cut(flat))


def notched_wheel(name):
    d = DIALS[name]
    x, y = d["x"], d["y"]
    w = cylz(x, y, d["wd"], WHEEL_TOP - WHEEL_T, WHEEL_TOP)
    r = d["wd"] / 2
    for i in range(d["notches"]):
        a = 2 * math.pi * i / d["notches"] + math.pi / 2      # one notch faces the plunger (+Y) at rest
        w = w.cut(cylz(x + (r + 0.4) * math.cos(a), y + (r + 0.4) * math.sin(a), 2.0, WHEEL_TOP - WHEEL_T - 1, WHEEL_TOP + 1))
    hub = cylz(x, y, MAG_D + 2.4, d["hub_bot"], WHEEL_TOP - WHEEL_T + 0.01)
    w = w.union(hub)
    bore = cylz(x, y, SHAFT_D + 0.2, WHEEL_TOP - WHEEL_T + 0.3, WHEEL_TOP + 0.1)
    flat_keep = box(x + SHAFT_D / 2 - 0.6 + 0.1, x + 3, y - 3, y + 3, WHEEL_TOP - WHEEL_T, WHEEL_TOP + 0.2)
    w = w.cut(bore.cut(flat_keep))
    return w.cut(cylz(x, y, MAG_D + 0.15, d["hub_bot"] - 0.01, d["hub_bot"] + MAG_T + 0.05))


def comp_wheel():
    wy = D + 2.5 - m.WHEEL_D / 2
    wheel = m.knurled_disc(m.WHEEL_D, m.WHEEL_T, ribs=30, depth=0.5).translate((m.WHEEL_X, wy, m.WHEEL_Z0))
    return wheel.union(cylz(m.WHEEL_X, wy, 3.0, BATT[5] + 1.0, m.WHEEL_Z0 + 0.1))


def printed_parts():
    out = {"poussoir": button(), "support-declencheur": switch_support(), "roue-correction": comp_wheel()}
    for n in DIALS:
        out[f"molette-{n}"] = knob(n)
        out[f"roue-crantee-{n}"] = notched_wheel(n)
    return out


# ---------------------------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------------------------
def check(body, back, parts):
    env = envelopes()
    shapes = {k: s.val() for k, _, s, _ in env}
    printed = body.union(back).val()
    problems, tight = [], []
    inside = cavity().val()
    for k, label, s, crosses in env:
        if not crosses:
            outside = shapes[k].cut(inside).Volume()
            if outside > 0.05:
                problems.append(f"{k} sort du volume intérieur ({outside:.1f} mm3)")
            hit = shapes[k].intersect(printed).Volume()
            if hit > 0.05:
                problems.append(f"{k} touche la coque ({hit:.1f} mm3)")
    for (a, sa), (b, sb) in itertools.combinations(shapes.items(), 2):
        if a.split("-")[-1] == b.split("-")[-1] and ("puce" in a + b or "piston" in a + b or "roue" in a + b):
            continue  # a dial's own parts stack on purpose
        v = sa.intersect(sb).Volume()
        if v > 0.05:
            problems.append(f"{a} et {b} se chevauchent ({v:.1f} mm3)")
        else:
            dmin = sa.distance(sb)
            if dmin < 1.0:
                tight.append((dmin, a, b))
    v = body.val().intersect(back.val()).Volume()
    if v > 0.05:
        problems.append(f"le dos et le corps se chevauchent ({v:.1f} mm3)")
    for (a, sa), (b, sb) in itertools.combinations(parts.items(), 2):
        v = sa.val().intersect(sb.val()).Volume()
        if v > 0.05:
            problems.append(f"pièces {a} et {b} se chevauchent ({v:.1f} mm3)")
    # Printed moving parts against the shell (with their clearances they must not touch).
    for k, s in parts.items():
        v = s.val().intersect(printed).Volume()
        if v > 0.05:
            problems.append(f"pièce {k} touche la coque ({v:.1f} mm3)")
    for k, s in parts.items():
        for k2, _, s2, _ in env:
            if k == "poussoir" and k2 == "d2f-piston":
                continue
            if k.startswith(("roue-crantee", "molette")) and (k2.startswith("roue-") or k2.startswith("piston-")):
                continue
            if k == "support-declencheur" and k2 == "d2f":
                continue
            v = s.val().intersect(s2.val()).Volume()
            if v > 0.05:
                problems.append(f"pièce {k} et {k2} se chevauchent ({v:.1f} mm3)")
    return problems, sorted(tight)


def render_views(body, back, parts, out):
    colors = {"camera": "rouge", "pi": "rouge", "batterie": "acier", "lipo": "verre", "usb-data": "verre",
              "rp2040": "verre", "d2f": "anodise-noir"}
    inside = {"corps": ("aluminium", body)}
    for k, _, s, _ in envelopes():
        base = k.split("-")[0]
        if base in colors or k.startswith("as5600"):
            inside[k] = (colors.get(base, "verre"), s)
    for k, s in parts.items():
        inside[k] = ("chrome" if k.startswith("molette") or k.startswith("roue") else "anodise-noir", s)
    e.render(e.meshes_of(inside), out / "coque-v1-ouverte.png", 28, 62, 70.0)
    e.render(e.meshes_of({"dos": ("gainage", back)}), out / "coque-v1-dos-interieur.png", 15, -105, 62.0)
    whole = {"corps": ("gainage", body), "dos": ("gainage", back)}
    whole.update({k: ("aluminium", s) for k, s in parts.items()})
    e.render(e.meshes_of(whole), out / "coque-v1-trois-quarts.png", 18, -125, 68.0)
    e.render(e.meshes_of(whole), out / "coque-v1-dessous.png", -35, -60, 68.0)


def draw_plan(out):
    """Front and top views (see-through) of every envelope, numbered, with the usable interior dashed."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, Rectangle

    env = [(k, label, s.val().BoundingBox()) for k, label, s, _ in envelopes()]
    colors = plt.get_cmap("tab20").colors
    fig = plt.figure(figsize=(16, 11), dpi=150)
    axes = [fig.add_axes([0.03, 0.42, 0.46, 0.50]), fig.add_axes([0.52, 0.42, 0.46, 0.50])]
    for ax, (title, va) in zip(axes, (("Vu de face, en transparence", "z"), ("Vu de dessus, en transparence (avant en bas)", "y"))):
        ax.set_title(title, fontsize=12)
        if va == "z":
            ax.add_patch(FancyBboxPatch((0, 0), W, H, boxstyle="round,pad=0,rounding_size=2", fc="#f4f2ee", ec="#222", lw=1.5))
            ax.add_patch(Rectangle((X0, Z0), X1 - X0, Z1 - Z0, fc="none", ec="#999", ls="--", lw=0.8))
            ax.set_ylim(-6, H + 8)
        else:
            ax.add_patch(FancyBboxPatch((0, 0), W, D, boxstyle=f"round,pad=0,rounding_size={e.R_END}", fc="#f4f2ee", ec="#222", lw=1.5))
            ax.add_patch(FancyBboxPatch((X0, Y0), X1 - X0, Y1 - Y0, boxstyle=f"round,pad=0,rounding_size={R_IN}",
                                        fc="none", ec="#999", ls="--", lw=0.8))
            for n, d in DIALS.items():
                ax.add_patch(plt.Circle((d["x"], d["y"]), d["d"] / 2, fc="none", ec="#555", lw=1.0, ls=":"))
            ax.add_patch(plt.Circle((SX, SY), BTN_CAP_D / 2, fc="none", ec="#555", lw=1.0, ls=":"))
            ax.set_ylim(-6, D + 6)
        for i, (k, label, bb) in enumerate(env):
            b0, b1 = (bb.zmin, bb.zmax) if va == "z" else (bb.ymin, bb.ymax)
            ax.add_patch(Rectangle((bb.xmin, b0), bb.xmax - bb.xmin, b1 - b0, fc=colors[i % 20], ec="#333", alpha=0.45, lw=0.7))
            ax.text((bb.xmin + bb.xmax) / 2, (b0 + b1) / 2, str(i + 1), ha="center", va="center", fontsize=7, weight="bold")
        ax.set_xlim(-5, W + 5)
        ax.set_aspect("equal")
        ax.tick_params(labelsize=7)
        ax.grid(alpha=0.15)
    lines = [f"{i + 1:>2}. {label}" for i, (k, label, _) in enumerate(env)]
    half = (len(lines) + 1) // 2
    fig.text(0.03, 0.38, "\n".join(lines[:half]), fontsize=9, va="top")
    fig.text(0.52, 0.38, "\n".join(lines[half:]), fontsize=9, va="top")
    fig.suptitle("PictureTime v1 (115 x 66 x 35 mm) : implantation de la coque d'essai. Pointillés : volume intérieur ; "
                 "cercles pointillés : molettes et poussoir.", fontsize=12)
    fig.savefig(out / "coque-v1-plan.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "build/coque-v1")
    out.mkdir(parents=True, exist_ok=True)
    body, back = build()
    parts = printed_parts()
    problems, tight = check(body, back, parts)
    print("PROBLÈMES :" if problems else "Aucun chevauchement, aucune pièce ne touche la coque.")
    for p in problems:
        print("  -", p)
    print("Marges de moins de 1 mm :")
    for dmin, a, b in tight:
        print(f"  {dmin:4.2f} mm  {a} / {b}")
    for name, shape in [("coque-v1-corps", body), ("coque-v1-dos", back)] + list(parts.items()):
        if not name.startswith("coque"):
            name = f"coque-v1-{name}"
        cq.exporters.export(shape, str(out / f"{name}.stl"), tolerance=0.03, angularTolerance=0.1)
    cq.exporters.export(body.union(back), str(out / "coque-v1.step"))
    render_views(body, back, parts, out)
    draw_plan(out)
    print("ok")


if __name__ == "__main__":
    main()
