"""steel_locker_double - double personnel locker, right door ajar, left door padlocked.
Run with /tmp/venv/bin/python build_steel_locker_double.py <props_root>
"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from propkit import *   # noqa

PID = "steel_locker_double"
ROOT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/hoplite/workspace/advantage/assets/props"
kit = Kit(PID, seed=37, flood_h=0.40)
MATS["locker_in"] = Mat("locker_in", (172, 178, 166), 0.6, wear=0.12, rust=0.1, dust=0.7, grime=0.4)
MATS["fabric_yellow"] = Mat("fabric_yellow", (190, 150, 40), 0.9, rustable=False, wear=0.0, rust=0.0, dust=0.8, grime=0.9)

H_INK = lambda h: Ink(None, None, None, h)
WHITE, BLACK = INK["white"], INK["black"]

BX, BY = 0.30, 0.25
Z0, Z1 = 0.10, 1.80
TW = 0.012
DT = 0.016                              # door thickness
DZ0, DZ1 = Z0 + 0.008, Z1 - 0.008
DH = DZ1 - DZ0
DOOR_ANGLE = 34.0
RD = about(Rz(DOOR_ANGLE), (BX, -BY - DT / 2, 0.0))   # right door swing
ID = np.eye(4)

IN_FACE = {"mat": "locker_in", "ao_edge": 0.05, "wear": 0.1, "rust": 0.1}

# ----------------------------------------------------------------- shell
def stencil_side(P):
    P.stencil("B-14", P.w * 0.5, P.h * 0.82, 0.07, kind="cond")
    P.stencil("SHIFT B", P.w * 0.5, P.h * 0.72, 0.035, kind="cond")
    P.hazard(0.04, 0.03, P.w - 0.04, 0.09, 0.05)
    P.frame(0.04, 0.03, P.w - 0.04, 0.09, 0.0015, BLACK)


def mirror_and_roster(P):
    # inside back of the open compartment: a cheap mirror and a pinned roster
    mx0, my0, mx1, my1 = 0.07, 1.0, 0.22, 1.28
    P.rect(mx0 - 0.004, my0 - 0.004, mx1 + 0.004, my1 + 0.004, Ink((120, 124, 118), 0.4, 0.8, 0.6))
    P.rect(mx0, my0, mx1, my1, Ink((150, 158, 160), 0.12, 0.9, 0.5))
    P.poly([(mx0, my1), (mx0 + 0.07, my1), (mx0, my1 - 0.14)], Ink((196, 204, 206), 0.1, 0.9, 0.5))
    P.poly([(mx1, my0), (mx1 - 0.09, my0), (mx1, my0 + 0.12)], Ink((120, 128, 130), 0.15, 0.9, 0.5))
    P.rect(0.08, 0.55, 0.20, 0.80, Ink((200, 192, 160), 0.9, 0.0, 0.54))
    for k in range(8):
        P.line([(0.09, 0.78 - k * 0.028), (0.19, 0.78 - k * 0.028)], 0.0012, Ink((120, 116, 100), 0.9, 0.0, 0.5))
    P.circle(0.14, 0.795, 0.004, Ink((150, 30, 24), 0.4, 0.0, 0.6))


kit.box("shell_back", (-BX, BY - TW, Z0), (BX, BY, Z1), "locker_in", skip=("top", "bottom", "left", "right"),
        faces={"front": {"paint": [], "mult": 0.5, "mat": "locker_in", "ao_edge": 0.05},
               "back": {"mult": 0.3, "mat": "locker_green"}}, wear=0.4, rust=0.3)
# the open compartment's back face carries the mirror/roster: give it a dedicated panel in front of the back wall
kit.box("shell_back", (0.02, BY - TW - 0.001, Z0 + 0.02), (BX - TW - 0.002, BY - TW, Z1 - 0.02), "locker_in",
        skip=("top", "bottom", "left", "right", "back"), name="open_back",
        faces={"front": {"paint": [lambda P: mirror_and_roster_scaled(P)], "mult": 1.0, "ao_edge": 0.05}}, wear=0.1, rust=0.1)


def mirror_and_roster_scaled(P):
    # chart is (BX-TW-0.022) wide ~0.266; re-use art, coordinates are in metres from the chart origin
    mirror_and_roster(P)


kit.box("shell_sides", (-BX, -BY, Z0), (-BX + TW, BY - TW, Z1), "locker_green", skip=("top", "bottom"),
        faces={"left": {"paint": [stencil_side], "mult": 0.7}, "right": {**IN_FACE, "mult": 0.5},
               "front": {"mult": 0.15}, "back": {"mult": 0.1}}, wear=0.6, rust=0.5, name="side_l")
kit.box("shell_sides", (BX - TW, -BY, Z0), (BX, BY - TW, Z1), "locker_green", skip=("top", "bottom"),
        faces={"left": {**IN_FACE, "mult": 0.5}, "right": {"paint": [], "mult": 0.5},
               "front": {"mult": 0.15}, "back": {"mult": 0.1}}, wear=0.6, rust=0.5, name="side_r")
kit.box("shell_sides", (-TW / 2, -BY, Z0 + TW), (TW / 2, BY - TW, Z1 - TW), "locker_green", skip=("top", "bottom", "back"),
        faces={"left": {**IN_FACE, "mult": 0.4}, "right": {**IN_FACE, "mult": 0.5}, "front": {"mult": 0.15}}, name="divider")
kit.box("shell_top", (-BX, -BY, Z1 - TW), (BX, BY, Z1), "locker_green", skip=("bottom",),
        faces={"top": {"mult": 0.6}, "front": {"mult": 0.15}, "back": {"mult": 0.15}, "left": {"mult": 0.15}, "right": {"mult": 0.15}},
        wear=0.6, rust=0.4, dust=1.0)
kit.box("shell_bottom", (-BX, -BY, Z0), (BX, BY, Z0 + TW), "locker_in", skip=("bottom",),
        faces={"top": {**IN_FACE, "mult": 0.6}, "front": {"mat": "locker_green", "mult": 0.3}, "back": {"mult": 0.1},
               "left": {"mult": 0.1}, "right": {"mult": 0.1}}, rust=0.8, wear=0.5)
# hat shelf in the open compartment
kit.box("shell_shelf", (0.006, -BY + 0.01, 1.52), (BX - TW, BY - TW, 1.526), "locker_in",
        faces={"top": {"mult": 0.4, **{"mat": "locker_in"}}, "bottom": {"mult": 0.3}, "front": {"mult": 0.2},
               "back": {"mult": 0.05}, "left": {"mult": 0.05}, "right": {"mult": 0.05}}, dust=1.0, wear=0.3)
# legs
for i, (x, y) in enumerate(((-BX + 0.025, -BY + 0.03), (BX - 0.025, -BY + 0.03), (-BX + 0.025, BY - 0.03), (BX - 0.025, BY - 0.03))):
    kit.box("legs", (x - 0.02, y - 0.02, 0.0), (x + 0.02, y + 0.02, Z0), "black_steel", skip=("top", "bottom"), name=f"leg{i}",
            faces={"front": {"mult": 0.6}, "back": {"mult": 0.3}, "left": {"mult": 0.4}, "right": {"mult": 0.4}}, wear=0.6, rust=0.5)


# ------------------------------------------------------------------ doors
def door_art_factory(label, sticker):
    def art(P):
        w, h = P.w, P.h
        P.frame(0.016, 0.016, w - 0.016, h - 0.016, 0.004, H_INK(0.58))
        P.frame(0.020, 0.020, w - 0.020, h - 0.020, 0.0012, H_INK(0.40))
        # vent slots
        for base in (h - 0.075, 0.07):
            for k in range(3):
                y = base + (-k * 0.024 if base > 1 else k * 0.024)
                P.rect(w / 2 - 0.085, y - 0.0042, w / 2 + 0.085, y + 0.0042, INK["recess"], r=0.004)
                P.line([(w / 2 - 0.085, y - 0.0056), (w / 2 + 0.085, y - 0.0056)], 0.0014, Ink((150, 156, 150), 0.6, 0.0, 0.58))
        # card holder
        cx, cy = w / 2, h - 0.265
        P.rect(cx - 0.040, cy - 0.025, cx + 0.040, cy + 0.025, Ink((60, 64, 60), 0.5, 0.6, 0.6))
        P.rect(cx - 0.034, cy - 0.020, cx + 0.034, cy + 0.020, Ink((200, 192, 160), 0.9, 0.0, 0.48))
        P.text(label, cx, cy + 0.005, 0.0105, Ink((40, 40, 90), 0.8, 0.0, 0.46), kind="light")
        P.text("SHIFT B", cx, cy - 0.011, 0.0075, Ink((40, 40, 90), 0.8, 0.0, 0.46), kind="light")
        sticker(P)
    return art


def sticker_left(P):
    x, y = P.w / 2 + 0.0, 1.22
    P.rect(x - 0.052, y - 0.022, x + 0.052, y + 0.022, Ink((214, 170, 34), 0.6, 0.0, 0.55), r=0.002)
    P.text("MAX 25 kg", x, y, 0.0165, BLACK, kind="cond")


def sticker_right(P):
    P.warning_triangle(P.w / 2, 1.21, 0.07)
    P.text("11 kV", P.w / 2, 1.145, 0.014, WHITE, kind="cond")


def door_back_art(P):
    # inside of the ajar door: rubbed pale paint, calendar and a taped photo
    P.frame(0.02, 0.02, P.w - 0.02, P.h - 0.02, 0.004, H_INK(0.56))
    cx, cy = P.w / 2, 1.1
    P.rect(cx - 0.055, cy - 0.075, cx + 0.055, cy + 0.075, Ink((218, 212, 190), 0.9, 0.0, 0.53))
    P.rect(cx - 0.055, cy + 0.045, cx + 0.055, cy + 0.075, Ink((150, 32, 28), 0.8, 0.0, 0.55))
    P.text("MARCH", cx, cy + 0.060, 0.017, Ink((236, 232, 220), 0.8, 0.0, 0.58), kind="sans")
    for r in range(5):
        for c in range(7):
            n = r * 7 + c - 2
            if 1 <= n <= 31:
                col = Ink((150, 32, 28), 0.8, 0.0, 0.5) if c >= 5 else Ink((40, 40, 40), 0.8, 0.0, 0.5)
                P.text(str(n), cx - 0.045 + c * 0.015, cy + 0.030 - r * 0.020, 0.0085, col, kind="cond")
    # crossed-out days up to the 14th
    for n in range(1, 15):
        r, c = divmod(n + 2, 7)
        P.line([(cx - 0.050 + c * 0.015, cy + 0.0345 - r * 0.020), (cx - 0.040 + c * 0.015, cy + 0.0255 - r * 0.020)],
               0.0012, Ink((30, 30, 120), 0.5, 0.0, 0.5))
    # taped photo
    P.rect(0.045, 0.7, 0.115, 0.79, Ink((70, 78, 82), 0.5, 0.0, 0.55))
    P.rect(0.052, 0.708, 0.108, 0.782, Ink((120, 130, 120), 0.6, 0.0, 0.5))
    P.poly([(0.052, 0.708), (0.08, 0.745), (0.108, 0.708)], Ink((60, 78, 64), 0.6, 0.0, 0.5))
    P.rect(0.04, 0.775, 0.065, 0.8, Ink((190, 184, 150), 0.7, 0.0, 0.55))


def door_faces(art, back=None, mult_back=0.2):
    f = {"front": {"paint": [art], "mult": 1.7, "ao_edge": 0.02},
         "back": {"mult": mult_back, "mat": "locker_in", "ao_edge": 0.03},
         "left": {"mult": 0.15}, "right": {"mult": 0.15}, "top": {"mult": 0.15}, "bottom": {"mult": 0.15}}
    if back:
        f["back"] = {"paint": [back], "mult": 1.0, "mat": "locker_in", "ao_edge": 0.03}
    return f


kit.box("door_left", (-BX + 0.003, -BY - DT, DZ0), (-0.0035, -BY, DZ1), "locker_green", name="doorL",
        faces=door_faces(door_art_factory("A. KOVAC", sticker_left)), wear=0.8, rust=0.6)
kit.box("door_right", (0.0035, -BY - DT, DZ0), (BX - 0.003, -BY, DZ1), "reseda", name="doorR", xf=RD,
        faces=door_faces(door_art_factory("M. KESSLER", sticker_right), back=door_back_art), wear=0.8, rust=0.6)


# number plates
def num_plate(txt):
    def art(P):
        P.rect(0, 0, P.w, P.h, Ink((176, 178, 176), 0.4, 0.9, 0.56), r=0.002)
        P.frame(0.0015, 0.0015, P.w - 0.0015, P.h - 0.0015, 0.0010, Ink((60, 60, 60), 0.5, 0.5, 0.45))
        P.text(txt, P.w / 2, P.h / 2, P.h * 0.62, Ink((24, 24, 24), 0.6, 0.0, 0.40), kind="sans")
    return art


for name, x0, x1, txt, xf in (("plateL", -BX / 2 - 0.0, 0, "17", ID), ("plateR", BX / 2 + 0.0, 0, "18", RD)):
    cxp = -0.1485 if name == "plateL" else 0.1485
    kit.box("plates", (cxp - 0.027, -BY - DT - 0.0025, DZ1 - 0.19), (cxp + 0.027, -BY - DT, DZ1 - 0.162), "zinc", xf=xf, name=name,
            faces={"front": {"paint": [num_plate(txt)], "mult": 5.0}, "back": {"mult": 0.1}, "left": {"mult": 0.1}, "right": {"mult": 0.1},
                   "top": {"mult": 0.1}, "bottom": {"mult": 0.1}}, wear=0.0, rust=0.2)

# handles
def handle(xc, xf, name):
    zc = 0.95
    yo = -BY - DT
    kit.prism("handles", name + ".plate", rrect_poly(0.040, 0.16, 0.008, 3), 0.004, "zinc",
              xf=mul(xf, T(xc, yo, zc), Rx(90), Rz(0)), mult=0.6)
    kit.box("handles", (-0.011, -0.055, 0.004), (0.011, 0.055, 0.012), "zinc", xf=mul(xf, T(xc, yo, zc), Rx(90)), name=name + ".grip",
            faces={"top": {"mult": 0.6}, "left": {"mult": 0.2}, "right": {"mult": 0.2}, "front": {"mult": 0.2}, "back": {"mult": 0.2},
                   "bottom": {"mult": 0.1}}, wear=0.0, rust=0.5)
    for dz in (-0.045, 0.045):
        kit.cyl("handles", f"{name}.post", 0.0045, 0.002, 0.008, 8, "zinc", xf=mul(xf, T(xc, yo, zc + dz), Rx(90)), mult=0.2, caps=(False, False))


handle(-0.042, ID, "hL")
handle(0.042, RD, "hR")

# hinges
for side, xf, hx, name in (("L", ID, -BX, "hingeL"), ("R", RD, BX, "hingeR")):
    for k, z in enumerate((0.34, 0.95, 1.56)):
        kit.cyl("hinges", f"{name}{k}.barrel", 0.0085, z - 0.04, z + 0.04, 10, "galv",
                xf=mul(xf, T(hx - (0.0 if side == "R" else -0.0), -BY - DT / 2, 0)), mult=0.4)

# hinge leaves (explicit boxes)
for k, z in enumerate((0.34, 0.95, 1.56)):
    kit.box("hinges", (-BX, -BY - DT - 0.0025, z - 0.035), (-BX + 0.045, -BY - DT, z + 0.035), "galv", name=f"leafL{k}",
            faces={"back": {"mult": 0.1}, "bottom": {"mult": 0.1}, "top": {"mult": 0.1}, "left": {"mult": 0.15}, "right": {"mult": 0.15}},
            wear=0.0, rust=0.5)
    kit.box("hinges", (BX - 0.045, -BY - DT - 0.0025, z - 0.035), (BX, -BY - DT, z + 0.035), "galv", name=f"leafR{k}", xf=RD,
            faces={"back": {"mult": 0.1}, "bottom": {"mult": 0.1}, "top": {"mult": 0.1}, "left": {"mult": 0.15}, "right": {"mult": 0.15}},
            wear=0.0, rust=0.5)

# padlock on the left door handle
x0 = -0.042; ze = 0.905; ye = -BY - DT - 0.011
eye = arc_path((x0, ye, ze), 0.0085, 0, 360, 14, plane="yz")[:-1]
kit.sweep("padlock", "eye", eye, 0.0026, 6, "zinc", closed=True, mult=0.3, rust=0.6)
kit.box("padlock", (x0 - 0.0035, ye, ze - 0.004), (x0 + 0.0035, -BY - DT, ze + 0.004), "zinc", mult=0.2, name="eyebase")
zs = ze - 0.0146 - 0.006
shackle = np.concatenate([[(x0 + 0.014, ye, zs - 0.012), (x0 + 0.014, ye, zs)],
                          arc_path((x0, ye, zs), 0.014, 0, 180, 10, plane="xz")[1:],
                          [(x0 - 0.014, ye, zs - 0.012)]])
kit.sweep("padlock", "shackle", shackle, 0.0032, 8, "steel_bright", mult=0.4, rust=0.5)


def padlock_face(P):
    P.rect(0, 0, P.w, P.h, Ink((150, 118, 56), 0.4, 1.0, 0.5))
    P.circle(P.w / 2, P.h * 0.35, 0.0045, Ink((20, 20, 20), 0.6, 0.0, 0.3))
    P.text("40", P.w / 2, P.h * 0.74, 0.008, Ink((90, 70, 30), 0.5, 1.0, 0.4), kind="sans")


kit.box("padlock", (x0 - 0.0225, ye - 0.009, zs - 0.052), (x0 + 0.0225, ye + 0.009, zs - 0.004), "brass", name="body",
        faces={"front": {"paint": [padlock_face], "mult": 3.0}, "top": {"mult": 0.4}, "back": {"mult": 0.2}, "left": {"mult": 0.4},
               "right": {"mult": 0.4}, "bottom": {"mult": 0.3}}, wear=0.0, rust=0.0)

# hooks and a hung hi-vis vest in the open compartment
for i, x in enumerate((0.06, 0.147, 0.234)):
    hp = fillet_path([(x, BY - TW, 1.46), (x, BY - TW - 0.045, 1.46), (x, BY - TW - 0.045, 1.50)], 0.012, 4)
    kit.sweep("hooks", f"hook{i}", hp, 0.0035, 8, "zinc", mult=0.3, rust=0.5)
    kit.cyl("hooks", f"hookbase{i}", 0.009, 0.0, 0.003, 10, "zinc", xf=mul(T(x, BY - TW, 1.46), Rx(-90)), mult=0.2, caps=(False, True))


def vest_front(P):
    w, h = P.w, P.h
    P.rect(0, 0, w, h, Ink((196, 150, 38), 0.9, 0.0, 0.5))
    for yy in (0.10, 0.19):
        P.rect(0, yy, w, yy + 0.026, Ink((150, 154, 150), 0.5, 0.2, 0.56))
    P.line([(w / 2, 0), (w / 2, h - 0.04)], 0.002, Ink((70, 56, 20), 0.9, 0.0, 0.42))
    P.rect(0.02, 0.04, 0.062, 0.085, Ink((170, 128, 30), 0.9, 0.0, 0.55))
    P.rect(w - 0.062, 0.04, w - 0.02, 0.085, Ink((170, 128, 30), 0.9, 0.0, 0.55))
    P.rect(0.03, h - 0.06, w - 0.03, h - 0.045, Ink((70, 56, 20), 0.9, 0.0, 0.5))


vest = np.array([(-0.03, 0.0), (0.03, 0.0), (0.075, -0.045), (0.082, -0.11), (0.078, -0.30), (-0.078, -0.30), (-0.082, -0.11), (-0.075, -0.045)])
vest[:, 1] += 0.30
kit.prism("vest", "vest", vest, 0.028, "fabric_yellow", xf=mul(T(0.147, 0.17, 1.17), Rx(90), T(0, 0, -0.028)),
          paint={"bottom": [vest_front], "top": [vest_front]}, mult=0.9, smooth=False, flood=None, wear=0.0, rust=0.0)


# modelled louvre slats over the painted vent recesses
def slats(cx, xf, name):
    for base, sgn in ((DH - 0.075, -1), (0.07, 1)):
        for k in range(3):
            z = DZ0 + base + sgn * k * 0.024
            kit.box("louvres", (cx - 0.085, -0.006, -0.0015), (cx + 0.085, 0.006, 0.0015), "locker_green",
                    xf=mul(xf, T(0, -BY - DT - 0.003, z), Rx(40)), mult=0.35, name=f"{name}{base:.0f}{k}",
                    faces={"left": {"mult": 0.1}, "right": {"mult": 0.1}}, wear=0.5, rust=0.5, flood=None)


slats(-0.1485, ID, "slatL")
slats(0.1485, RD, "slatR")

# a pair of rubber boots left on the floor of the open compartment
MATS["boot"] = Mat("boot", (70, 88, 62), 0.55, rustable=False, wear=0.0, rust=0.0, dust=0.9, grime=0.9)
boot_poly = np.array([(-0.06, 0), (0.20, 0), (0.235, 0.025), (0.225, 0.075), (0.13, 0.105), (0.075, 0.16),
                      (0.07, 0.34), (-0.04, 0.34), (-0.06, 0.18)])
Mb = np.eye(4); Mb[:3, :3] = np.array([[0, 0, -1], [-1, 0, 0], [0, 1, 0]], float)
kit.prism("boots", "bootA", boot_poly, 0.095, "boot", xf=mul(T(0.13, 0.10, Z0 + TW), Mb), smooth=True, crease=50, mult=0.5, flood=None)
kit.prism("boots", "bootB", boot_poly, 0.095, "boot", xf=mul(T(0.255, 0.04, Z0 + TW), Rz(14), Mb), smooth=True, crease=50, mult=0.5, flood=None)

kit.bake(os.path.join(ROOT, PID))
