"""oil_drum_200l - 200 L steel drum of transformer oil, dented, with hazard band (SPILLWAY).
Run with /tmp/venv/bin/python build_oil_drum_200l.py <props_root>
"""
import os
import sys
import math
import random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from propkit import *   # noqa

PID = "oil_drum_200l"
ROOT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/hoplite/workspace/advantage/assets/props"
kit = Kit(PID, seed=71, flood_h=0.30)
MATS["drum_red"] = Mat("drum_red", (128, 56, 40), 0.42, primer=(70, 46, 38), wear=0.9, rust=0.55, dust=0.8, grime=0.8)

WHITE, BLACK = INK["white"], INK["black"]
R = 0.29
SEGS = 44
FRONT_DEG = 232.0                      # direction the preview camera looks from; label is centred here
C = 2 * math.pi * R
U_FRONT = math.radians(FRONT_DEG) * R   # chart u of the label (theta measured from +X, CCW)

# ----------------------------------------------------------------- profile
pts = [(0.0, 0.012)]
tags = {}
subs = {}


def seg(p, tag=None, sub=1):
    pts.append(p)
    i = len(pts) - 2
    if tag:
        tags[i] = tag
    subs[i] = sub


def hoop(z):
    for p in ((R, z - 0.028), (0.2985, z - 0.016), (0.3015, z - 0.006), (0.3015, z + 0.006), (0.2985, z + 0.016), (R, z + 0.028)):
        seg(p, "hoop")


seg((0.255, 0.012), "bottom")
seg((0.268, 0.0), "chime"); seg((0.286, 0.0), "chime"); seg((0.2965, 0.012), "chime"); seg((0.2965, 0.035), "chime"); seg((R, 0.045), "chime")
seg((R, 0.232), "lower", 6)
hoop(0.26)
seg((R, 0.592), "main", 12)
hoop(0.62)
seg((R, 0.835), "upper", 6)
seg((0.2965, 0.845), "chime"); seg((0.2965, 0.868), "chime"); seg((0.286, 0.880), "chime"); seg((0.268, 0.880), "chime")
seg((0.255, 0.868), "chime"); seg((0.252, 0.856), "head")
seg((0.0, 0.856), "top")
subdiv = [subs[i] for i in range(len(pts) - 1)]
SEG_Z0 = {i: pts[i][1] for i in range(len(pts) - 1)}

# ------------------------------------------------------------------ dents
DENTS = [(235.0, 0.44, 0.060, 0.024), (186.0, 0.73, 0.045, 0.016), (282.0, 0.13, 0.040, 0.012), (205.0, 0.52, 0.035, 0.010)]


def deform(V, N, i):
    if tags.get(i) not in ("lower", "main", "upper"):
        return V
    V = V.copy()
    th = np.arctan2(V[:, 1], V[:, 0]); r = np.hypot(V[:, 0], V[:, 1]); z = V[:, 2]
    dr = np.zeros(len(V))
    for (deg, zc, sg, depth) in DENTS:
        dth = (th - math.radians(deg) + math.pi) % (2 * math.pi) - math.pi
        d2 = (dth * R) ** 2 + (z - zc) ** 2
        dr += depth * np.exp(-d2 / (2 * sg * sg))
    r2 = r - dr
    V[:, 0] = r2 * np.cos(th); V[:, 1] = r2 * np.sin(th)
    return V


# -------------------------------------------------------------------- art
def scrape(P, u, v, seed):
    rnd = random.Random(seed)
    for k, (rad, col) in enumerate(((0.052, Ink((74, 40, 26), 0.9, 0.0, 0.46)), (0.036, Ink((112, 58, 30), 0.85, 0.0, 0.42)),
                                    (0.020, Ink((132, 132, 128), 0.45, 1.0, 0.42)))):
        poly = [(u + rad * (0.7 + 0.5 * rnd.random()) * math.cos(a), v + rad * (0.6 + 0.5 * rnd.random()) * math.sin(a) * 0.9)
                for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
        P.poly(poly, col)
    for _ in range(9):
        a = rnd.random() * 2 * math.pi; l = 0.04 + 0.07 * rnd.random()
        P.line([(u, v), (u + l * math.cos(a), v + l * math.sin(a) * 0.8)], 0.0016, Ink((140, 140, 134), 0.4, 1.0, 0.44))


def flame_diamond(P, cx, cy, s):
    P.poly([(cx, cy + s), (cx + s, cy), (cx, cy - s), (cx - s, cy)], Ink((190, 40, 30), 0.5, 0.0, 0.54))
    k = 0.82
    P.poly([(cx, cy + s * k), (cx + s * k, cy), (cx, cy - s * k), (cx - s * k, cy)], Ink((226, 222, 206), 0.5, 0.0, 0.58))
    f = [(0.0, 0.50), (0.22, 0.12), (0.12, 0.22), (0.30, -0.18), (0.0, -0.50), (-0.30, -0.18), (-0.14, 0.08), (-0.08, -0.02)]
    P.poly([(cx + a * s * 0.8, cy + b * s * 0.8) for a, b in f], BLACK)


def main_art(P):
    n = 38
    P.hazard(0, 0.232, P.w, 0.292, P.w / n)
    P.rect(0, 0.228, P.w, 0.232, BLACK); P.rect(0, 0.292, P.w, 0.296, BLACK)
    u = U_FRONT
    P.stencil("TRANSFORMER OIL", u + 0.04, 0.178, 0.047, kind="cond", track=0.04)
    P.stencil("TO-30  INHIBITED", u + 0.04, 0.120, 0.031, kind="cond", track=0.04)
    P.stencil("200 L  /  BN 64-07", u + 0.04, 0.072, 0.024, kind="cond", track=0.04)
    flame_diamond(P, u - 0.265, 0.125, 0.052)
    P.stencil("V-3", u + 0.62, 0.15, 0.06, kind="cond")
    P.scrape(math.radians(235.0) * R, 0.44 - 0.288, 0.05, 5)
    P.scrape(math.radians(205.0) * R, 0.52 - 0.288, 0.04, 9)


def upper_art(P):
    # oil weeping down from the top seam
    rnd = random.Random(3)
    for k in range(7):
        u = U_FRONT + (rnd.random() - 0.5) * 0.5
        h = 0.05 + rnd.random() * 0.1
        w_ = 0.003 + 0.003 * rnd.random(); P.poly([(u - w_, P.h), (u + w_, P.h), (u + 0.25 * w_, P.h - h)], Ink((44, 30, 22), 0.25, 0.0, 0.48))
    P.scrape(math.radians(186.0) * R, 0.73 - 0.648, 0.045, 4)


def lower_art(P):
    P.scrape(math.radians(282.0) * R, 0.13 - 0.045, 0.04, 2)


def head_art(P):
    cx, cy = P.w / 2, P.h / 2
    # stamped concentric ribs + oil film round the bungs
    for rr, h in ((0.225, 0.56), (0.20, 0.45), (0.17, 0.56)):
        P.ring(cx, cy, rr, 0.003, Ink(None, None, None, h))
    P.circle(cx + 0.13, cy + 0.03, 0.075, Ink((24, 18, 14), 0.18, 0.0, 0.47))
    P.circle(cx - 0.12, cy - 0.10, 0.05, Ink((24, 18, 14), 0.18, 0.0, 0.47))
    P.stencil("TO-30", cx - 0.02, cy + 0.14, 0.04, kind="cond")


paint = {}
for i, tg in tags.items():
    if tg == "main": paint[i] = [main_art]
    if tg == "upper": paint[i] = [upper_art]
    if tg == "lower": paint[i] = [lower_art]
    if tg == "top": paint[i] = [head_art]
seg_mult = {i: {"main": 1.8, "upper": 0.8, "lower": 0.8, "hoop": 0.45, "chime": 0.45, "bottom": 0.3, "head": 0.4, "top": 1.0}[t]
            for i, t in tags.items()}
seg_params = {i: {"wear": 1.0} for i, t in tags.items() if t == "hoop"}
for i, t in tags.items():
    if t in ("chime", "head"):
        seg_params[i] = {"wear": 1.0}
kit.lathe("body", "drum", pts, SEGS, "drum_red", subdiv=subdiv, crease=40, paint=paint, seg_mult=seg_mult,
          seg_params=seg_params, deform=deform, phase=0.0, params={"wear": 0.85})


# ------------------------------------------------------------------- bungs
def plug_art(P):
    cx, cy = P.w / 2, P.h / 2
    P.circle(cx, cy, P.w / 2, Ink((158, 162, 164), 0.5, 0.9, 0.5))
    P.rect(cx - P.w * 0.42, cy - 0.0016, cx + P.w * 0.42, cy + 0.0016, Ink((30, 30, 30), 0.7, 0.0, 0.3))
    P.rect(cx - 0.0016, cy - P.w * 0.42, cx + 0.0016, cy + P.w * 0.42, Ink((30, 30, 30), 0.7, 0.0, 0.3))


def bung(name, x, y, r_out, r_in, hgt):
    z = 0.856
    kit.lathe("bungs", name + ".flange", [(r_in, z), (r_out, z), (r_out, z + hgt * 0.7), (r_out * 0.9, z + hgt), (r_in, z + hgt)],
              24, "zinc", mult=1.0, xf=T(x, y, 0), rust=0.6, flood=None)
    kit.lathe("bungs", name + ".plug", [(r_in, z + hgt * 0.4), (r_in, z + hgt * 0.75), (0.0, z + hgt * 0.75)], 24, "zinc",
              mult=2.2, xf=T(x, y, 0), paint={1: [plug_art]}, rust=0.7, flood=None)
    kit.lathe("bungs", name + ".thread", [(r_in * 1.12, z), (r_in * 1.12, z + hgt * 0.40)], 24, "zinc", mult=0.3, xf=T(x, y, 0), flood=None)


bung("bung2in", 0.13, 0.03, 0.044, 0.030, 0.016)
bung("bung34", -0.12, -0.10, 0.026, 0.017, 0.012)

kit.bake(os.path.join(ROOT, PID))
