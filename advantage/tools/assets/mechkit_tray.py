"""Shared geometry for the ladder cable tray modules (straight 2 m and 90 degree bend).
Axis = centre line of the tray at mid height (z=0 is mid rail height), module starts at the origin heading +X.
Bend turns left (towards +Y) with centre-line radius RB.
"""
import math
import numpy as np
from mechkit import *    # noqa

TW = 0.40            # tray width (outer rail to outer rail)
TH = 0.10            # rail height
TL = 2.0             # straight length
RB = 0.50            # bend centre-line radius
T_RAIL = 0.003
FL = 0.016           # flange width

# (lateral offset a (left +), lift b, radius, material, dash colour or None)
CABLES = [
    (-0.158, 0.000, 0.0175, "cable_black", None),
    (-0.121, 0.000, 0.0175, "cable_black", None),
    (-0.083, 0.000, 0.0150, "cable_grey", (230, 230, 220)),
    (-0.047, 0.000, 0.0110, "cable_brown", None),
    (-0.008, 0.000, 0.0215, "cable_black", (214, 170, 34)),
    (0.038, 0.000, 0.0140, "cable_grey", None),
    (0.076, 0.000, 0.0105, "cable_grey", (230, 230, 220)),
    (0.116, 0.000, 0.0175, "cable_black", None),
    (0.156, 0.000, 0.0155, "cable_black", (200, 60, 40)),
    (-0.140, 0.0, 0.0120, "cable_grey", None),         # b filled in below (second layer)
    (0.097, 0.0, 0.0100, "cable_brown", None),
]
FLOOR_TOP = -TH / 2 + 0.006       # top of the rungs
LAYER2 = {9: (0.0, -0.0025), 10: (0.0, -0.005)}


def rail_profile(side):
    """Closed C-channel rail profile (a, b) for the left (+1) or right (-1) rail, flanges pointing inwards."""
    pts = c_channel(TH, FL, T_RAIL)
    out = []
    for a, b in pts:
        out.append((side * (TW / 2) - side * a, b))
    return out


def cable_paint(dash):
    def art(P):
        if dash is None:
            return
        ink = Ink(dash, 0.5, 0.0, 0.55)
        n = int(P.h / 0.08)
        for k in range(n):
            P.rect(P.w * 0.22, k * 0.08, P.w * 0.28, k * 0.08 + 0.045, ink)
    return art


def add_rails_and_rungs(kit, straight):
    if straight:
        path = [(0, 0, 0), (TL / 2, 0, 0), (TL, 0, 0)]
    else:
        al = np.linspace(0, math.pi / 2, 17)
        path = [(RB * math.sin(a), RB * (1 - math.cos(a)), 0) for a in al]
    for side, nm in ((1, "railL"), (-1, "railR")):
        kit.profile_sweep("rails", nm, path, rail_profile(side), "galv", mult=1.0, wear=0.0, rust=0.55, dust=1.0, grime=0.8, streak=0.8)
    # rungs: flat bars welded to the rail bottoms
    if straight:
        for k in range(7):
            x = 0.15 + k * 0.30
            kit.box("rungs", (-0.0125, -TW / 2 + 0.01, -TH / 2 + 0.003), (0.0125, TW / 2 - 0.01, FLOOR_TOP), "galv", name=f"rung{k}",
                    xf=T(x, 0, 0), mult=0.5, wear=0.0, rust=0.5, dust=1.0,
                    faces={"left": {"mult": 0.15}, "right": {"mult": 0.15}, "front": {"mult": 0.15}, "back": {"mult": 0.15}, "bottom": {"mult": 0.15}})
    else:
        for k in range(5):
            a = math.radians(9 + k * 18)
            P = (RB * math.sin(a), RB * (1 - math.cos(a)), 0)
            kit.box("rungs", (-0.0125, -TW / 2 + 0.01, -TH / 2 + 0.003), (0.0125, TW / 2 - 0.01, FLOOR_TOP), "galv", name=f"rung{k}",
                    xf=mul(T(*P), Rz(math.degrees(a))), mult=0.5, wear=0.0, rust=0.5, dust=1.0,
                    faces={"left": {"mult": 0.15}, "right": {"mult": 0.15}, "front": {"mult": 0.15}, "back": {"mult": 0.15}, "bottom": {"mult": 0.15}})


def add_cables(kit, straight, seed=5):
    rng = np.random.default_rng(seed)
    for i, (a0, b0, r, mat, dash) in enumerate(CABLES):
        if i in LAYER2:
            b = LAYER2[i][1]
        else:
            b = FLOOR_TOP + r
        k = int(rng.integers(1, 3)); ph = rng.random() * 0.0
        amp = 0.0035 * (0.5 + rng.random())
        if straight:
            xs = np.linspace(0, TL, 21)
            pts = [(x, a0 + amp * math.sin(2 * math.pi * k * x / TL), b) for x in xs]
        else:
            al = np.linspace(0, math.pi / 2, 17)
            pts = []
            for t in al:
                rr = RB - a0 - amp * math.sin(2 * math.pi * k * t / (math.pi / 2))
                pts.append((rr * math.sin(t), RB - rr * math.cos(t), b))
        kit.sweep("cables", f"cable{i}", pts, r, 8, mat, mult=0.8, caps=True,
                  paint={"body": [cable_paint(dash)]} if dash else None, params={"dust": 1.0, "grime": 0.9, "flood": None})


def add_splice(kit, straight):
    """Fish-plate joint on the outside of both rails at the end of the straight; bend gets them at the start."""
    if straight:
        x0, x1 = TL - 0.20, TL - 0.002
        for side in (1, -1):
            y = side * (TW / 2)
            lo = (x0, y if side > 0 else y - 0.004, -0.04); hi = (x1, y + 0.004 if side > 0 else y, 0.04)
            kit.box("splice", lo, hi, "zinc", name=f"splice{side}", mult=0.5, wear=0.0, rust=0.6, dust=0.5,
                    faces={"back": {"mult": 0.2}, "left": {"mult": 0.2}, "right": {"mult": 0.2}, "top": {"mult": 0.2}, "bottom": {"mult": 0.2}, "front": {"mult": 0.6}})
            for k, (bx, bz) in enumerate(((x0 + 0.03, 0.022), (x0 + 0.03, -0.022), (x1 - 0.03, 0.022), (x1 - 0.03, -0.022))):
                if side > 0:
                    xf = mul(T(bx, y + 0.004, bz), Rx(-90))
                else:
                    xf = mul(T(bx, y - 0.004, bz), Rx(90))
                kit.hexbolt("splice", f"sb{side}_{k}", xf, 0.012, 0.007, "zinc", mult=0.3, rust=0.8)

