"""Shared geometry for the DN150 PN10 pipe modules (straight 2 m, long radius 90 deg elbow).
Axis: pipe centre line; module starts at the origin heading +X; elbow turns left (+Y).
Flange faces sit exactly on the module end planes so modules tile; bolt heads are on the end flange, nuts on the start flange.
"""
import math
import numpy as np
from mechkit import *    # noqa

R = 0.0841          # pipe outer radius (OD 168.3)
RIN = 0.0770        # bore
RO = 0.1425         # flange outer radius (OD 285)
RBC = 0.120         # bolt circle radius (PCD 240)
TF = 0.022          # flange thickness
NB = 8
HUB = TF + 0.034    # axial length of flange + hub
BAND_V0 = 0.14      # colour band distance from the flange face
BAND_W = 0.05
RB = 0.25           # elbow centre-line radius
NECK = 0.20         # elbow straight lead in/out measured from the flange face

WATER = Ink((46, 118, 66), 0.5, 0.0, 0.54)
BAND_WHITE = Ink((206, 204, 188), 0.5, 0.0, 0.52)


def holes_art(P):
    cx, cy = P.w / 2, P.h / 2
    for k in range(NB):
        a = 2 * math.pi * (k + 0.5) / NB
        P.circle(cx + RBC * math.cos(a), cy + RBC * math.sin(a), 0.0115, INK["recess"])
    P.ring(cx, cy, RIN + 0.0005, 0.002, Ink((40, 44, 44), 0.4, 0.8, 0.45))


def flange(kit, name, xf, mat="black_steel"):
    prof = [(RIN, 0.0), (RO, 0.0), (RO, TF), (R + 0.026, TF), (R + 0.014, TF + 0.028), (R, HUB)]
    kit.lathe("flanges", name, prof, 40, mat, xf=xf, mult=0.9, paint={0: [holes_art]}, wear=0.5, rust=0.7, dust=0.9)
    kit.lathe("flanges", name + "_bore", [(0.0, 0.10), (RIN, 0.10), (RIN, 0.0)], 32, "black_steel", xf=xf, mult=0.3,
              params={"wear": 0.0, "rust": 0.0, "flood": None})


def weld(kit, name, x_axis_xf, d):
    """Weld bead ring at distance d along the local axis."""
    ring = circle_path(0, 0, d, R + 0.003, 28, "xy")
    kit.sweep("flanges", name, ring, 0.0045, 6, "pipe_grey", xf=x_axis_xf, closed=True, mult=0.3, wear=0.5, rust=0.8)


def bolts_start(kit, xf_start):
    """Nuts + stud ends on the back of the start flange (xf_start: frame at the flange face, +Z along the pipe)."""
    for k in range(NB):
        a = math.radians(360.0 * (k + 0.5) / NB)
        f = mul(xf_start, T(RBC * math.cos(a), RBC * math.sin(a), TF))
        kit.hexbolt("bolts", f"nut{k}", f, 0.030, 0.018, "zinc", mult=0.35, rust=0.8)
        kit.cyl("bolts", f"stud{k}", 0.0085, 0.018, 0.034, 8, "zinc", xf=f, mult=0.25, caps=(False, True), rust=0.9)


def bolts_end(kit, xf_end):
    """Bolt heads on the back of the end flange (xf_end: frame at the flange face, +Z pointing back into the pipe)."""
    for k in range(NB):
        a = math.radians(360.0 * (k + 0.5) / NB)
        f = mul(xf_end, T(RBC * math.cos(a), RBC * math.sin(a), TF))
        kit.hexbolt("bolts", f"head{k}", f, 0.030, 0.014, "zinc", mult=0.35, rust=0.8)


def pipe_art(bands, texts, arrows):
    """bands: list of (v0, v1);  texts: [(string, v, u_frac, height)];  arrows: [(v, u_frac)] drawn along +v."""
    def art(P):
        for v0, v1 in bands:
            P.rect(0, v0, P.w, v1, WATER)
            P.rect(0, v0 - 0.006, P.w, v0, BAND_WHITE)
            P.rect(0, v1, P.w, v1 + 0.006, BAND_WHITE)
        for s, v, uf, h in texts:
            P.text(s, uf * P.w, v, h, INK["stencil"], rot=90, kind="cond")
        for v, uf in arrows:
            u = uf * P.w
            P.rect(u - 0.006, v - 0.06, u + 0.006, v + 0.035, INK["stencil"])
            P.poly([(u - 0.020, v + 0.030), (u + 0.020, v + 0.030), (u, v + 0.080)], INK["stencil"])
    return art
