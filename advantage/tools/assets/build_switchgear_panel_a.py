"""switchgear_panel_a - 6 kV metal-clad switchgear cubicle (auxiliary feeder, unit 3), Varda HPP.
Floor prop: origin at centre of the ground footprint, front faces -Y.  Run: build_switchgear_panel_a.py <props_root>
"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mechkit import *    # noqa

PID = "switchgear_panel_a"
ROOT = sys.argv[1] if len(sys.argv) > 1 else ROOT_DEFAULT
kit = MKit(PID, seed=211, flood_h=0.24)

BX = 0.40
YB0, YB1 = -0.43, 0.45            # body front / back
Z0, Z1 = 0.06, 2.00
DY0, DY1 = -0.447, -0.43          # door plane
DX0, DX1 = -0.388, 0.388
DW = DX1 - DX0
GREY = "switchgear_grey"
# door extents (z)
UP = (1.50, 1.97)
MID = (0.78, 1.44)
LOW = (0.12, 0.74)
MIM = (1.455, 1.495)


def D(x, z, z0):
    return (x - DX0, z - z0)


# ------------------------------------------------------------------ plinth + body
def plinth_front(P):
    P.rect(0, 0, P.w, P.h, Ink((44, 46, 46), 0.6, 0.3, 0.5))
    for i in range(7):
        P.screw(0.07 + i * (P.w - 0.14) / 6, P.h / 2, 0.0035)
kit.box("plinth", (-0.392, -0.438, 0.0), (0.392, 0.448, Z0), "black_steel", skip=("top", "bottom"), wear=0.55, rust=0.5,
        faces={"front": {"paint": [plinth_front], "mult": 0.8}, "left": {"mult": 0.3}, "right": {"mult": 0.3},
               "back": {"mult": 0.3}})


def side_left(P):
    # bolted cover strips and rating stencil; the panel stood in a lineup so the side is plain but dirty
    for yy in (0.06, P.w - 0.06):
        for k in range(14):
            P.rivet(yy, 0.08 + k * (P.h - 0.16) / 13, 0.0045)
    P.stencil("Q-07", P.w * 0.5, P.h * 0.62, 0.15, rot=90)
    P.hazard(0.04, 0.04, P.w - 0.04, 0.10, 0.05)
    P.frame(0.04, 0.04, P.w - 0.04, 0.10, 0.0015, BLACK)
    P.seam(P.w / 2, 0.12, P.w / 2, P.h - 0.05)


def side_right(P):
    for yy in (0.06, P.w - 0.06):
        for k in range(14):
            P.rivet(yy, 0.08 + k * (P.h - 0.16) / 13, 0.0045)
    # technical data plate (engraved brass look) at eye height
    px, pz, pw, ph = P.w * 0.5, P.h * 0.55, 0.30, 0.16
    P.rect(px - pw / 2, pz - ph / 2, px + pw / 2, pz + ph / 2, BRASS_INK, r=0.003)
    P.frame(px - pw / 2 + 0.004, pz - ph / 2 + 0.004, px + pw / 2 - 0.004, pz + ph / 2 - 0.004, 0.0012, DARK_INK)
    for i, t in enumerate(("SWITCHGEAR  TYPE MC-6", "Un 6 kV   In 630 A", "Isc 20 kA / 3 s   50 Hz", "No 07-1431    1965")):
        P.text(t, px, pz + 0.054 - i * 0.034, 0.016, DARK_INK, kind="cond")
    for sx in (-1, 1):
        for sz in (-1, 1):
            P.screw(px + sx * (pw / 2 - 0.01), pz + sz * (ph / 2 - 0.01), 0.0028)
    P.hazard(0.04, 0.04, P.w - 0.04, 0.10, 0.05, flip=True)
    P.frame(0.04, 0.04, P.w - 0.04, 0.10, 0.0015, BLACK)


def back_art(P):
    P.rect(P.w / 2 - 0.22, 0.30, P.w / 2 + 0.22, 1.10, Ink((84, 94, 84), 0.55, 0.0, 0.58), r=0.004)
    for sx in (-1, 1):
        for sz in (0.30, 1.10):
            P.screw(P.w / 2 + sx * 0.205, sz + (0.015 if sz < 1 else -0.015), 0.004)
    P.stencil("Q-07 / REAR", P.w / 2, 1.5, 0.045)
    for k in range(9):                                    # vent slots
        P.rect(P.w / 2 - 0.12, 1.62 + k * 0.03, P.w / 2 + 0.12, 1.634 + k * 0.03, INK["recess"], r=0.004)

kit.box("body", (-BX, YB0, Z0), (BX, YB1, Z1), GREY, skip=("top", "bottom"), wear=0.5, rust=0.3,
        faces={"left": {"paint": [side_left], "mult": 0.55}, "right": {"paint": [side_right], "mult": 0.6},
               "back": {"paint": [back_art], "mult": 0.55}, "front": {"mult": 0.35}})

# roof plate, pressure relief flaps, lifting lugs
kit.box("roof", (-0.412, -0.44, Z1), (0.412, 0.458, Z1 + 0.018), GREY, skip=("bottom",), wear=0.6, rust=0.4, dust=1.0,
        faces={"top": {"mult": 0.7}, "front": {"mult": 0.35}, "back": {"mult": 0.3}, "left": {"mult": 0.3}, "right": {"mult": 0.3}})


def flap_art(P):
    P.hazard(0.0, 0.0, P.w, 0.05, 0.035)
    P.frame(0.0, 0.0, P.w, 0.05, 0.0015, BLACK)
    P.text("PRESSURE RELIEF", P.w / 2, P.h * 0.6, 0.026, INK["white"], kind="cond")
kit.box("roof", (-0.30, -0.40, Z1 + 0.018), (0.30, -0.05, Z1 + 0.030), "grey_enamel", name="flap",
        faces={"top": {"paint": [flap_art], "mult": 1.1}, "front": {"mult": 0.2}, "back": {"mult": 0.2},
               "left": {"mult": 0.2}, "right": {"mult": 0.2}, "bottom": {"mult": 0.1}}, wear=0.7, rust=0.7)
for k in range(8):
    kit.hexbolt("roof", f"flapbolt{k}", T(-0.275 + (k % 4) * 0.183, -0.385 if k < 4 else -0.065, Z1 + 0.030), 0.014, 0.007, "zinc",
                mult=0.3)
for k, x in enumerate((-0.33, 0.33)):
    xf = T(x, -0.37, Z1 + 0.018)
    kit.cyl("roof", f"eyebase{k}", 0.024, 0.0, 0.008, 14, "galv", xf=xf, mult=0.4, caps=(False, True))
    kit.sweep("roof", f"eye{k}", circle_path(0, 0, 0.027, 0.017, 20, "xz"), 0.0045, 8, "galv", xf=xf, closed=True, mult=0.4)

# top busbar duct stub with flange
def duct_front(P):
    P.stencil("6 kV  BUSBAR", P.w / 2, P.h * 0.55, 0.030, kind="cond")
    P.hazard(0.0, 0.0, P.w, 0.026, 0.026)
kit.box("busduct", (-0.215, 0.08, Z1 + 0.018), (0.215, 0.42, Z1 + 0.175), GREY, skip=("bottom", "top"), wear=0.6, rust=0.5, dust=0.8,
        faces={"front": {"paint": [duct_front], "mult": 0.9}, "left": {"mult": 0.4}, "right": {"mult": 0.4},
               "back": {"mult": 0.4}})
kit.box("busduct", (-0.26, 0.04, Z1 + 0.175), (0.26, 0.46, Z1 + 0.20), "galv", name="duct_flange", wear=0.0, rust=0.3, dust=0.9,
        faces={"top": {"mult": 0.8}, "front": {"mult": 0.4}, "back": {"mult": 0.3}, "left": {"mult": 0.3}, "right": {"mult": 0.3},
               "bottom": {"mult": 0.3}})
for k in range(10):
    kit.hexbolt("busduct", f"fb{k}", T(-0.225 + (k % 5) * 0.1125, 0.065 if k < 5 else 0.435, Z1 + 0.20), 0.016, 0.009, "zinc", mult=0.3)
# bare duct opening (the bus bars were cut for the overhaul): dark rectangle with copper bar ends
kit.box("busduct", (-0.17, 0.12, Z1 + 0.2005), (0.17, 0.38, Z1 + 0.2012), "bakelite", name="duct_void", faces={"top": {"mult": 0.5}}, skip=("front", "back", "left", "right", "bottom"))
for k, x in enumerate((-0.11, 0.0, 0.11)):
    kit.box("busduct", (x - 0.025, 0.14, Z1 + 0.20), (x + 0.025, 0.36, Z1 + 0.215), "copper", name=f"bar{k}", mult=0.5,
            faces={"front": {"mult": 0.3}, "back": {"mult": 0.3}, "left": {"mult": 0.3}, "right": {"mult": 0.3}}, wear=0.0, rust=0.0)

# ------------------------------------------------------------------ doors
def relay_door(P):
    P.frame(0.03, 0.03, P.w - 0.03, P.h - 0.03, 0.005, H_INK(0.62))
    P.frame(0.036, 0.036, P.w - 0.036, P.h - 0.036, 0.0015, H_INK(0.40))
    z0 = UP[0]
    # meter recess rings
    for x in (-0.20, 0.20):
        cx, cz = D(x, 1.795, z0)
        P.circle(cx, cz, 0.074, Ink((40, 44, 42), 0.6, 0.2, 0.46))
        P.ring(cx, cz, 0.074, 0.003, Ink((190, 192, 186), 0.4, 0.8, 0.6))
    P.text("A", *D(-0.20, 1.925, z0), 0.020, WHITE, kind="sans")
    P.text("kV", *D(0.20, 1.925, z0), 0.020, WHITE, kind="sans")
    # protective relay face
    rx0, rz0, rx1, rz1 = D(-0.065, 1.735, z0) + D(0.145, 1.795, z0)
    P.rect(rx0 - 0.005, rz0 - 0.005, rx1 + 0.005, rz1 + 0.005, Ink((30, 32, 30), 0.5, 0.0, 0.5), r=0.003)
    P.rect(rx0, rz0, rx1, rz1, Ink((196, 188, 160), 0.5, 0.0, 0.6), r=0.003)
    P.text("OC / EF  RELAY", (rx0 + rx1) / 2, rz1 - 0.012, 0.0095, DARK_INK, kind="cond")
    P.rect(rx0 + 0.012, rz0 + 0.008, rx0 + 0.098, rz0 + 0.026, Ink((20, 22, 20), 0.3, 0.0, 0.4), r=0.002)
    for i in range(4):
        P.circle(rx1 - 0.020 - i * 0.017, rz0 + 0.017, 0.0055, [Ink((150, 40, 30), 0.3), Ink((40, 100, 56), 0.3), Ink((60, 60, 56), 0.3), Ink((60, 60, 56), 0.3)][i])
    # lamp legends
    for i, t in enumerate(("OPEN", "CLSD", "TRIP", "SPR")):
        P.text(t, *D(-0.27 + i * 0.062, 1.655, z0), 0.0105, WHITE, kind="cond")
    P.line([D(-0.30, 1.675, z0), D(-0.05, 1.675, z0)], 0.0012, Ink((200, 196, 180), 0.6, 0.0, 0.52))
    # selector escutcheon
    cx, cz = D(0.27, 1.70, z0)
    P.circle(cx, cz, 0.046, Ink((196, 188, 160), 0.5, 0.0, 0.58))
    P.ring(cx, cz, 0.046, 0.002, BLACK)
    for ang, t in ((150, "LOC"), (90, "0"), (30, "REM")):
        a = math.radians(ang)
        P.line([(cx + 0.028 * math.cos(a), cz + 0.028 * math.sin(a)), (cx + 0.039 * math.cos(a), cz + 0.039 * math.sin(a))], 0.002, BLACK)
    P.text("LOC", cx - 0.052, cz + 0.030, 0.010, DARK_INK, kind="cond", anchor="rm")
    P.text("REM", cx + 0.052, cz + 0.030, 0.010, DARK_INK, kind="cond", anchor="lm")
    P.text("CTRL", *D(0.27, 1.636, z0), 0.011, WHITE, kind="cond")
    # push buttons legends and label tape
    for x, t in ((-0.22, "CLOSE"), (-0.10, "TRIP"), (0.02, "RESET")):
        P.text(t, *D(x, 1.520, z0), 0.0105, WHITE, kind="cond")
    a, b = D(0.20, 1.55, z0)
    P.rect(a - 0.085, b - 0.010, a + 0.085, b + 0.010, Ink((44, 44, 150), 0.5, 0.0, 0.54), r=0.002)
    P.text("Q-07  AUX G3 / 6 kV", a, b, 0.0105, Ink((236, 236, 236), 0.5, 0.0, 0.58), kind="mono")


kit.box("door_up", (DX0, DY0, UP[0]), (DX1, DY1, UP[1]), GREY, wear=0.55, rust=0.3,
        faces={"front": {"paint": [relay_door], "mult": 2.1, "ao_edge": 0.02}, "back": {"mult": 0.2}, "left": {"mult": 0.2},
               "right": {"mult": 0.2}, "top": {"mult": 0.2}, "bottom": {"mult": 0.2}})


def mimic(P):
    P.rect(0, 0, P.w, P.h, Ink((28, 30, 28), 0.5, 0.0, 0.52))
    ln = Ink((222, 218, 196), 0.5, 0.0, 0.62)
    cy = P.h / 2
    P.line([(0.06, cy), (P.w - 0.06, cy)], 0.0036, ln)                     # feeder busbar
    bx = P.w * 0.5
    P.rect(bx - 0.016, cy - 0.012, bx + 0.016, cy + 0.012, Ink((28, 30, 28), 0.5, 0.0, 0.5))
    P.frame(bx - 0.016, cy - 0.012, bx + 0.016, cy + 0.012, 0.0028, ln)
    P.line([(bx - 0.011, cy - 0.008), (bx + 0.011, cy + 0.008)], 0.0024, Ink((190, 52, 40), 0.5, 0.0, 0.64))
    P.line([(bx - 0.011, cy + 0.008), (bx + 0.011, cy - 0.008)], 0.0024, Ink((190, 52, 40), 0.5, 0.0, 0.64))
    for x in (0.10, P.w - 0.10):
        P.circle(x, cy, 0.0055, ln)
    for k in range(3):
        P.line([(P.w * 0.2 + k * 0.012, cy - 0.014), (P.w * 0.2 + k * 0.012 + 0.0, cy + 0.014)], 0.0016, ln)
    P.text("52-3", bx + 0.06, cy + 0.010, 0.0085, ln, kind="cond")
    P.text("BUS 6 kV", 0.14, cy + 0.0115, 0.0085, ln, kind="cond")
    P.text("G3 AUX", P.w - 0.16, cy + 0.0115, 0.0085, ln, kind="cond")
kit.box("mimic", (DX0, DY0 + 0.003, MIM[0]), (DX1, DY1 - 0.004, MIM[1]), "bakelite", wear=0.1, rust=0.0,
        faces={"front": {"paint": [mimic], "mult": 2.6}, "back": {"mult": 0.1}, "left": {"mult": 0.1}, "right": {"mult": 0.1},
               "top": {"mult": 0.1}, "bottom": {"mult": 0.1}})

WX0, WX1, WZ0, WZ1 = -0.15, 0.15, 1.08, 1.36


def mid_door(P):
    z0 = MID[0]
    P.frame(0.03, 0.03, P.w - 0.03, P.h - 0.03, 0.005, H_INK(0.62))
    P.frame(0.036, 0.036, P.w - 0.036, P.h - 0.036, 0.0015, H_INK(0.40))
    # window recess (dark) -- the glass is a separate cracked pane in front
    a, b = D(WX0 - 0.012, WZ0 - 0.012, z0); c, d = D(WX1 + 0.012, WZ1 + 0.012, z0)
    P.rect(a, b, c, d, Ink((14, 14, 14), 0.9, 0.0, 0.2))
    # warning triangle + caption
    wx, wz = D(-0.31, 1.31, z0)
    P.warning_triangle(wx, wz, 0.075)
    P.text("6 kV", wx, wz - 0.062, 0.020, WHITE, kind="sans")
    # breaker identity
    P.text("52-3", *D(0.0, 1.405, z0), 0.026, WHITE, kind="sans")
    P.text("FEEDER  G3 AUX", *D(0.0, 1.07 - 0.07, z0), 0.0145, WHITE, kind="cond")
    # position indicator plate
    ix, iz = D(0.31, 1.30, z0)
    P.rect(ix - 0.040, iz - 0.050, ix + 0.040, iz + 0.050, Ink((196, 188, 160), 0.5, 0.0, 0.58), r=0.003)
    P.frame(ix - 0.040, iz - 0.050, ix + 0.040, iz + 0.050, 0.0014, BLACK)
    for k, (t, col) in enumerate((("CLOSED", INK["red"]), ("OPEN", INK["green"]), ("TEST", INK["dgrey"]))):
        yy = iz + 0.030 - k * 0.030
        P.rect(ix - 0.034, yy - 0.011, ix + 0.034, yy + 0.011, col)
        P.text(t, ix, yy, 0.0125, WHITE, kind="cond")
    # racking slot
    sx, sz = D(0.0, 0.89, z0)
    P.rect(sx - 0.070, sz - 0.014, sx + 0.070, sz + 0.014, Ink((12, 12, 12), 0.9, 0.0, 0.16), r=0.004)
    P.frame(sx - 0.078, sz - 0.020, sx + 0.078, sz + 0.020, 0.0022, Ink((176, 178, 174), 0.4, 0.9, 0.6))
    P.text("RACK  IN / OUT", sx, sz - 0.044, 0.0125, WHITE, kind="cond")
    P.line([(sx + 0.090, sz + 0.002), (sx + 0.130, sz + 0.002)], 0.003, WHITE)
    P.poly([(sx + 0.130, sz + 0.012), (sx + 0.146, sz + 0.002), (sx + 0.130, sz - 0.008)], WHITE)
    # door hinge-side stencil
    P.stencil("Q-07", *D(-0.355, 0.99, z0), 0.040, rot=90)
    # hazard band at the bottom edge
    a, b = D(-0.37, 0.795, z0); c, d = D(0.37, 0.825, z0)
    P.hazard(a, b, c, d, 0.03)
    P.frame(a, b, c, d, 0.0014, BLACK)

kit.box("door_mid", (DX0, DY0, MID[0]), (DX1, DY1, MID[1]), GREY, wear=0.7, rust=0.35,
        faces={"front": {"paint": [mid_door], "mult": 2.1, "ao_edge": 0.02}, "back": {"mult": 0.2}, "left": {"mult": 0.2},
               "right": {"mult": 0.2}, "top": {"mult": 0.2}, "bottom": {"mult": 0.2}})

# viewing window: galvanised frame + cracked, filthy pane + a glimpse of the breaker shutter behind it
fr = 0.012
for nm, lo, hi in (("fb", (WX0 - fr, DY0 - 0.006, WZ0 - fr), (WX1 + fr, DY0, WZ0)), ("ft", (WX0 - fr, DY0 - 0.006, WZ1), (WX1 + fr, DY0, WZ1 + fr)),
                   ("fl", (WX0 - fr, DY0 - 0.006, WZ0), (WX0, DY0, WZ1)), ("fr", (WX1, DY0 - 0.006, WZ0), (WX1 + fr, DY0, WZ1))):
    kit.box("window", lo, hi, "galv", name=nm, mult=0.7, wear=0.0, rust=0.35, faces={"back": {"mult": 0.1}})


def pane(P):
    P.rect(0, 0, P.w, P.h, Ink((34, 46, 46), 0.15, 0.0, 0.5))
    # shutter shapes seen through the glass
    for k in range(5):
        y = P.h * (0.15 + 0.16 * k)
        P.rect(0.02, y, P.w - 0.02, y + 0.012, Ink((20, 24, 22), 0.5, 0.0, 0.5))
    crack(P, P.w * 0.72, P.h * 0.25, 0.11, seed=5)
    crack(P, P.w * 0.72, P.h * 0.25, 0.07, seed=9, n=4)
kit.box("window", (WX0, DY0 - 0.002, WZ0), (WX1, DY0 - 0.0005, WZ1), "glass", name="pane",
        faces={"front": {"paint": [pane], "mult": 3.0}, "back": {"mult": 0.1}, "left": {"mult": 0.1}, "right": {"mult": 0.1},
               "top": {"mult": 0.1}, "bottom": {"mult": 0.1}}, flood=None, dust=1.2)
for sx_ in (-1, 1):
    for sz_ in (WZ0 - 0.006, WZ1 + 0.006):
        kit.hexbolt("window", f"wb{sx_}{sz_:.2f}", front(sx_ * 0.164, sz_, DY0 - 0.006), 0.009, 0.004, "zinc", mult=0.3)


def low_door(P):
    z0 = LOW[0]
    P.frame(0.03, 0.03, P.w - 0.03, P.h - 0.03, 0.005, H_INK(0.62))
    P.stencil("CABLE COMPARTMENT", P.w * 0.5, P.h * 0.60, 0.045, kind="cond")
    P.text("HIGH VOLTAGE  /  ISOLATE BEFORE OPENING", P.w / 2, P.h * 0.46, 0.019, WHITE, kind="cond")
    a, b = D(-0.37, 0.13, z0); c, d = D(0.37, 0.16, z0)
    P.hazard(a, b, c, d, 0.03)
    P.frame(a, b, c, d, 0.0014, BLACK)
    # louvre slots
    for k in range(7):
        y = 0.20 + k * 0.012
        P.rect(0.12, y, P.w - 0.12, y + 0.005, INK["recess"], r=0.002)
    # earth bonding mark
    ex, ez = D(-0.34, 0.60, z0)
    P.circle(ex, ez, 0.013, Ink((60, 130, 60), 0.5, 0.0, 0.6)); P.circle(ex, ez, 0.0095, Ink((220, 190, 50), 0.5, 0.0, 0.6))
    P.line([(ex, ez + 0.006), (ex, ez - 0.004)], 0.0016, BLACK)
    P.line([(ex - 0.006, ez - 0.004), (ex + 0.006, ez - 0.004)], 0.0016, BLACK)
    P.line([(ex - 0.004, ez - 0.007), (ex + 0.004, ez - 0.007)], 0.0016, BLACK)
    # paint-marker dash: dated inspection scribble
    P.text("chk 11.2022", *D(0.28, 0.20, z0), 0.014, Ink((196, 190, 170), 0.5, 0.0, 0.5), kind="light", rot=6)

kit.box("door_low", (DX0, DY0, LOW[0]), (DX1, DY1, LOW[1]), GREY, wear=0.8, rust=0.55,
        faces={"front": {"paint": [low_door], "mult": 1.9, "ao_edge": 0.02}, "back": {"mult": 0.2}, "left": {"mult": 0.2},
               "right": {"mult": 0.2}, "top": {"mult": 0.2}, "bottom": {"mult": 0.2}})
for i in range(7):                                       # cover bolts
    for z in (LOW[0] + 0.035, LOW[1] - 0.035):
        kit.hexbolt("bolts", f"lb{i}_{z:.2f}", front(DX0 + 0.05 + i * (DW - 0.10) / 6, z, DY0), 0.016, 0.009, "zinc", mult=0.3, rust=0.9)
for z in (LOW[0] + 0.20, LOW[0] + 0.42):
    for x in (DX0 + 0.035, DX1 - 0.035):
        kit.hexbolt("bolts", f"sb{x:.2f}_{z:.2f}", front(x, z, DY0), 0.016, 0.009, "zinc", mult=0.3, rust=0.9)

# ------------------------------------------------------------------ instruments, lamps, controls
for i, (x, spec) in enumerate(((-0.20, dict(lo=0, hi=400, major=100, minor_per=5, unit="A", red_from=0.86, red_to=1.0, needle=0.0, label="FEEDER")),
                               (0.20, dict(lo=0, hi=8, major=1, minor_per=5, unit="kV", red_from=0.92, red_to=1.0, needle=0.0, label="BUS 6")))):
    kit.meter("meters", f"meter{i}", front(x, 1.795, DY0), 0.062, spec)
for i, m in enumerate(("lamp_green", "lamp_red", "lamp_amber", "lamp_white")):
    kit.lamp("lamps", f"lamp{i}", front(-0.27 + i * 0.062, 1.69, DY0), 0.0125, m)
kit.knob("switches", "sel", front(0.27, 1.70, DY0, -20.0), 0.025, 0.032)
for i, (x, m) in enumerate(((-0.22, "lamp_red"), (-0.10, "black_steel"), (0.02, "lamp_green"))):
    kit.pushbutton("switches", f"pb{i}", front(x, 1.545, DY0), 0.015, m)

# door handle (lever) on the breaker door, locks on the relay and cable doors
fh = front(0.322, 1.10, DY0)
kit.prism("handle", "esc", rrect_poly(0.052, 0.24, 0.01, 4), 0.006, "galv", xf=fh, mult=0.7)
kit.cyl("handle", "lock", 0.014, 0.006, 0.016, 16, "brass", xf=mul(fh, T(0, 0.075, 0)), mult=0.5)
kit.cyl("handle", "pivot", 0.016, 0.006, 0.032, 16, "galv", xf=fh, mult=0.5)
kit.box("handle", (-0.011, -0.12, 0.028), (0.011, 0.018, 0.040), "galv", xf=fh, mult=0.8,
        faces={"back": {"mult": 0.2}, "left": {"mult": 0.3}, "right": {"mult": 0.3}})
kit.cyl("handle", "grip", 0.0145, 0.028, 0.058, 16, "bakelite", xf=mul(fh, T(0, -0.108, 0)), mult=0.5)
for z in (1.72, 0.43):
    kit.cyl("handle", f"key{z}", 0.013, 0.0, 0.010, 14, "brass", xf=front(0.34, z, DY0), mult=0.4)
for k, z in enumerate((1.62, 1.14, 0.85, 0.30)):          # hinges
    kit.barrel_hinge("hinges", f"hb{k}", -0.393, DY0 + 0.004, z - 0.05, z + 0.05, 0.0115)
    kit.box("hinges", (-0.392, DY0 - 0.0035, z - 0.045), (-0.325, DY0, z + 0.045), "galv", mult=0.5, name=f"hl{k}",
            skip=("bottom", "back"))

# racking-handle slot: shutter plate + a dangling lock-out tag
kit.box("rack", (-0.095, DY0 - 0.004, 0.845), (-0.075, DY0, 0.935), "galv", name="slotguard", mult=0.5, wear=0.0, rust=0.3)
kit.cyl("rack", "pin", 0.004, 0.0, 0.03, 8, "steel_bright", xf=front(-0.085, 0.89, DY0 - 0.004), mult=0.2)
hang_tag(kit, "tag", "tag_breaker", (0.075, DY0 - 0.014, 0.905), ["BREAKER 52-3", "REMOVED", "G3 OVERHAUL", "do not close", "- M.K."],
         w=0.078, h=0.125, tilt=-8, red_head="DANGER")

kit.bake(os.path.join(ROOT, PID))
