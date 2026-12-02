"""distribution_transformer_a - 630 kVA oil-filled auxiliary-services transformer on a skid (SPILLWAY).
Run with /tmp/venv/bin/python build_distribution_transformer_a.py <props_root>
"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from propkit import *   # noqa

PID = "distribution_transformer_a"
ROOT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/hoplite/workspace/advantage/assets/props"
kit = Kit(PID, seed=89, flood_h=0.45)

H_INK = lambda h: Ink(None, None, None, h)
WHITE, BLACK = INK["white"], INK["black"]

ZS = 0.12                 # skid top / tank bottom
ZT0, ZT1 = ZS + 0.015, 1.05
ZL = 1.07                 # lid top
OIL = Ink((24, 18, 14), 0.18, 0.0, 0.47)

# ------------------------------------------------------------------ skid
I_BEAM = np.array([(-0.05, 0), (0.05, 0), (0.05, 0.012), (0.006, 0.012), (0.006, 0.108), (0.05, 0.108), (0.05, 0.12),
                   (-0.05, 0.12), (-0.05, 0.108), (-0.006, 0.108), (-0.006, 0.012), (-0.05, 0.012)])
for i, x in enumerate((-0.50, 0.50)):
    kit.prism("skid", f"runner{i}", I_BEAM, 0.90, "black_steel", xf=mul(T(x, 0.45, 0), Rx(90)), mult=0.5, wear=0.6, rust=0.3,
              paint={"top": [], "bottom": []})
for i, y in enumerate((-0.30, 0.30)):
    kit.box("skid", (-0.45, y - 0.04, 0.03), (0.45, y + 0.04, ZS), "black_steel", name=f"cross{i}", mult=0.4,
            skip=("bottom", "top"), wear=0.6, rust=0.45)
for i, y in enumerate((-0.45, 0.45)):
    ring = arc_path((0, 0, 0), 0.032, 0, 360, 12, plane="xz")[:-1]
    kit.sweep("skid", f"toweye{i}", ring, 0.009, 6, "black_steel", closed=True, xf=T(-0.50, y + (-0.028 if y < 0 else 0.028), 0.07),
              mult=0.3, rust=0.9)

# ------------------------------------------------------------------ tank
TANK = rrect_poly(0.80, 0.56, 0.07, 4)
cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(TANK, -1, 0) - TANK, axis=1))])


def u_of(poly, x, y):
    """Chart-u (metres along the prism side strip) of the boundary point nearest to (x, y)."""
    best = None
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        d = b - a; l2 = float(d @ d)
        t = max(0.0, min(1.0, float(((np.array([x, y]) - a) @ d) / l2)))
        p = a + t * d
        dist = float(np.hypot(*(p - np.array([x, y]))))
        if best is None or dist < best[0]:
            best = (dist, cum[i] + t * math.sqrt(l2))
    return best[1]


def tank_art(P):
    # horizontal weld bead and stiffener seams, oil weeping from the drain valve
    P.line([(0, 0.46), (P.w, 0.46)], 0.004, H_INK(0.60))
    P.line([(0, 0.462 - 0.005), (P.w, 0.462 - 0.005)], 0.0015, Ink((20, 20, 20), 0.9, 0.0, 0.4))
    u = u_of(TANK, -0.30, -0.28)
    P.poly([(u - 0.016, 0.20), (u + 0.016, 0.20), (u + 0.004, 0.0)], OIL)
    P.circle(u, 0.16, 0.04, OIL)
    u2 = u_of(TANK, 0.25, -0.28)
    P.poly([(u2 - 0.01, P.h - 0.02), (u2 + 0.01, P.h - 0.02), (u2 + 0.002, P.h - 0.30)], Ink((60, 40, 24), 0.3, 0.0, 0.48))
    # hazard band at the foot of the front face
    uf0, uf1 = u_of(TANK, -0.33, -0.28), u_of(TANK, 0.33, -0.28)
    P.hazard(uf0, 0.012, uf1, 0.060, 0.05)
    P.frame(uf0, 0.012, uf1, 0.060, 0.0015, BLACK)
    P.stencil("TR-3", u_of(TANK, 0.0, -0.28), 0.84, 0.075, kind="cond", track=0.1)
    P.stencil("TR-3", u_of(TANK, 0.0, 0.28), 0.84, 0.075, kind="cond", track=0.1)


kit.prism("tank", "tank", TANK, ZT1 - ZT0, "reseda", xf=T(0, 0, ZT0), smooth=True, crease=50, mult=1.0,
          paint={"side": [tank_art], "top": [], "bottom": []}, wear=0.6, rust=0.55)

LID = rrect_poly(0.84, 0.60, 0.08, 4)


def lid_art(P):
    cx, cy = P.w / 2, P.h / 2
    P.line([(0.03, cy), (P.w - 0.03, cy)], 0.004, H_INK(0.60))
    P.line([(cx, 0.03), (cx, P.h - 0.03)], 0.004, H_INK(0.60))
    for (x, y) in ((-0.24, -0.04), (0.0, -0.04), (0.24, -0.04)):
        P.circle(cx + x, cy + y, 0.085, OIL)
    P.text("FILL", cx + 0.30, cy + 0.2, 0.026, INK["stencil"], kind="cond")


kit.prism("tank", "lid", LID, ZL - ZT1, "reseda", xf=T(0, 0, ZT1), smooth=True, crease=50, mult=0.9,
          paint={"top": [lid_art], "bottom": []}, wear=0.6, rust=0.5, dust=1.0)
kit.prism("tank", "baseplate", rrect_poly(0.84, 0.60, 0.08, 3), 0.015, "black_steel", xf=T(0, 0, ZS), mult=0.3, wear=0.6, rust=0.9,
          caps=(False, False))

# lid bolts
bolt_pts = []
hx, hy = 0.395, 0.275
n_x, n_y = 6, 4
for k in range(n_x):
    x = -hx + 2 * hx * k / (n_x - 1)
    bolt_pts += [(x, -hy), (x, hy)]
for k in range(1, n_y):
    y = -hy + 2 * hy * k / n_y
    bolt_pts += [(-hx, y), (hx, y)]
for i, (x, y) in enumerate(bolt_pts):
    kit.hexbolt("bolts", f"lb{i}", T(x, y, ZL), 0.016, 0.008, "zinc", mult=0.2, rust=0.8)

# stiffener bars on the front/back faces and lifting lugs
for i, (x, y, sgn) in enumerate(((-0.30, -0.28, -1), (0.30, -0.28, -1), (-0.30, 0.28, 1), (0.30, 0.28, 1))):
    lo = (x - 0.015, y if sgn > 0 else y - 0.010, ZT0 + 0.08)
    hi = (x + 0.015, y + 0.010 if sgn > 0 else y, ZT1 - 0.06)
    kit.box("tank", lo, hi, "reseda", name=f"stiff{i}", mult=0.35, skip=("bottom", "top", "back" if sgn < 0 else "front"),
            faces={"left": {"mult": 0.1}, "right": {"mult": 0.1}}, wear=0.6, rust=0.6)
EAR = rrect_poly(0.05, 0.075, 0.022, 4, cx=0.0, cy=0.0375)
for i, (x, y) in enumerate(((-0.40, -0.28), (0.40, -0.28), (-0.40, 0.28), (0.40, 0.28))):
    def ear_art(P):
        P.circle(P.w / 2, P.h * 0.62, 0.011, INK["recess"])
    kit.prism("tank", f"ear{i}", EAR, 0.012, "black_steel", xf=mul(T(x * 0.98, y * 0.98, ZL), Rx(90), T(0, 0, -0.006)),
              mult=0.5, paint={"top": [ear_art], "bottom": [ear_art]}, wear=0.5, rust=0.9, smooth=True)

# ------------------------------------------------------- radiator fin banks
def fin_art(P):
    y = 0.03
    while y < P.h - 0.025:
        P.line([(0.012, y), (P.w - 0.012, y)], 0.006, H_INK(0.58))
        P.line([(0.012, y - 0.004), (P.w - 0.012, y - 0.004)], 0.0016, Ink((20, 24, 20), 0.9, 0.0, 0.44))
        y += 0.026


for b, sgn in enumerate((-1, 1)):
    poly = rrect_poly(0.27, 0.62, 0.035, 1, cx=sgn * 0.545, cy=0.58)
    for i in range(11):
        yc = -0.22 + i * 0.044
        kit.prism("fins", f"fin{b}_{i}", poly, 0.011, "reseda", xf=mul(T(0, yc + 0.0055, 0), Rx(90)), mult=0.28, smooth=True, crease=50,
                  paint={"top": [fin_art], "bottom": [fin_art]}, wear=0.6, rust=0.6)
    for zh, nm in ((0.93, "top"), (0.27, "bot")):
        kit.cyl("fins", f"header{b}{nm}", 0.028, -0.275, 0.275, 14, "reseda", xf=mul(T(sgn * 0.45, 0, zh), Rx(-90)), mult=0.4,
                wear=0.6, rust=0.7)
        for e, yy in enumerate((-0.275, 0.275)):
            kit.cyl("fins", f"hplug{b}{nm}{e}", 0.036, 0.0, 0.018, 12, "black_steel", xf=mul(T(sgn * 0.45, yy, zh), Rx(90 if yy > 0 else -90)),
                    mult=0.3, caps=(True, True), rust=0.8)

# -------------------------------------------------------------- bushings
def porcelain(name, x, y, z0, r_stem, sheds, pitch, r_shed, segs, term):
    xf = T(x, y, 0)
    kit.lathe("bushings", name + ".flange", [(r_stem + 0.012, z0), (r_stem + 0.030, z0), (r_stem + 0.030, z0 + 0.012),
                                             (r_stem + 0.012, z0 + 0.012)], segs, "galv", xf=xf, mult=0.5, rust=0.5)
    prof = [(r_stem, z0 + 0.012)]
    z = z0 + 0.012 + 0.002
    for s in range(sheds):
        prof += [(r_stem, z), (r_shed, z + 0.012), (r_shed * 0.86, z + 0.034), (r_stem, z + 0.050)]
        z += pitch
    prof += []
    kit.lathe("bushings", name + ".porcelain", prof, segs, "porcelain", xf=xf, mult=0.7, crease=70)
    kit.lathe("bushings", name + ".cap", [(r_stem, z), (r_stem + 0.008, z), (r_stem + 0.008, z + 0.016), (r_stem * 0.6, z + 0.020),
                                          (r_stem * 0.6, z + 0.03)], segs, "galv", xf=xf, mult=0.5, rust=0.4)
    kit.lathe("bushings", name + ".terminal", [(r_stem * 0.45, z + 0.03), (r_stem * 0.45, z + 0.03 + term), (0, z + 0.03 + term)], 10, "brass",
              xf=xf, mult=0.5)
    return z + 0.03 + term


for i, x in enumerate((-0.24, 0.0, 0.24)):
    top = porcelain(f"hv{i}", x, -0.04, ZL, 0.030, 7, 0.050, 0.054, 12, 0.065)
    kit.box("bushings", (x - 0.012, -0.04 - 0.02, top - 0.04), (x + 0.012, -0.04 + 0.02, top - 0.012), "brass", name=f"hv{i}.clamp",
            mult=0.3, faces={"left": {"mult": 0.15}, "right": {"mult": 0.15}, "front": {"mult": 0.15}, "back": {"mult": 0.15}})
for i, x in enumerate((-0.21, -0.07, 0.07, 0.21)):
    porcelain(f"lv{i}", x, -0.21, ZL, 0.014, 2, 0.032, 0.030, 8, 0.032)

# ------------------------------------------------ conservator, relay, breather
CZ, CY = 1.32, 0.16
cons = [(0.0, -0.362), (0.06, -0.358), (0.10, -0.348), (0.12, -0.333), (0.12, 0.333), (0.10, 0.348), (0.06, 0.358), (0.0, 0.362)]
cons = [(r, z) for r, z in cons]



kit.lathe("conservator", "tank", cons, 24, "reseda", xf=mul(T(0, CY, CZ), Ry(90)), mult=0.8, crease=70, wear=0.6, rust=0.6)
for i, x in enumerate((-0.12, 0.12)):
    kit.box("conservator", (x - 0.016, CY - 0.045, ZL), (x + 0.016, CY + 0.045, CZ - 0.085), "reseda", name=f"bracket{i}", mult=0.3,
            skip=("bottom", "top"), faces={"left": {"mult": 0.15}, "right": {"mult": 0.15}}, wear=0.6, rust=0.6)
    kit.box("conservator", (x - 0.04, CY - 0.055, CZ - 0.12), (x + 0.04, CY + 0.055, CZ - 0.085), "reseda", name=f"saddle{i}", mult=0.3,
            skip=("top",), faces={"left": {"mult": 0.15}, "right": {"mult": 0.15}, "front": {"mult": 0.2}, "back": {"mult": 0.15}},
            wear=0.6, rust=0.6)
# oil pipe with Buchholz relay
kit.cyl("conservator", "pipe", 0.02, ZL, CZ - 0.115, 12, "galv", xf=T(0.30, CY, 0), mult=0.4, caps=(False, False))
kit.cyl("conservator", "relay", 0.042, ZL + 0.025, ZL + 0.095, 16, "black_steel", xf=mul(T(0.30, CY, 0)), mult=0.6, rust=0.5)
kit.lathe("conservator", "relay.glass", [(0.030, 0.0), (0.030, 0.002), (0.0, 0.002)], 16, "enamel_cream", mult=0.6,
          xf=mul(T(0.30, CY - 0.043, ZL + 0.06), Rx(90)), params={"wear": 0.0, "flood": None},
          paint={1: [lambda P: (P.rect(0, 0, P.w, P.h, Ink((150, 130, 70), 0.2, 0.0, 0.5)), P.rect(0, 0, P.w, P.h * 0.5, Ink((60, 44, 20), 0.2, 0.0, 0.5)))]})
# silica-gel breather
BX_, BY_ = -0.30, CY
kit.lathe("conservator", "breather.base", [(0.030, ZL), (0.050, ZL), (0.050, ZL + 0.016), (0.030, ZL + 0.016)], 16, "black_steel",
          xf=T(BX_, BY_, 0), mult=0.4, rust=0.7)


def gel_art(P):
    P.rect(0, 0, P.w, P.h, Ink((214, 110, 28), 0.3, 0.0, 0.5))
    P.rect(0, P.h * 0.75, P.w, P.h, Ink((150, 120, 150), 0.3, 0.0, 0.5))   # spent (violet-grey) gel at the top


kit.lathe("conservator", "breather.gel", [(0.040, ZL + 0.016), (0.040, ZL + 0.114)], 16, "silica_orange", xf=T(BX_, BY_, 0),
          mult=1.0, paint={0: [gel_art]}, params={"flood": None})
kit.lathe("conservator", "breather.top", [(0.044, ZL + 0.114), (0.044, ZL + 0.130), (0.020, ZL + 0.134), (0.0, ZL + 0.134)], 16, "black_steel",
          xf=T(BX_, BY_, 0), mult=0.4, rust=0.7)
kit.cyl("conservator", "breather.pipe", 0.012, ZL + 0.134, CZ - 0.105, 10, "galv", xf=T(BX_, BY_, 0), mult=0.3, caps=(False, False))

# oil temperature gauge on the conservator end (-X) with a collar
kit.lathe("conservator", "gauge.collar", [(0.058, 0.0), (0.058, 0.02), (0.050, 0.022)], 20, "black_steel",
          xf=mul(T(-0.358, CY, CZ), Ry(-90)), mult=0.3, rust=0.6)
kit.meter("conservator", "gauge", mul(T(-0.378, CY, CZ), Ry(-90), Rz(-90)), 0.045,
          dict(lo=0, hi=120, major=20, minor_per=4, unit="°C", red_from=0.75, red_to=1.0, needle=0.28, label="OIL"))

# -------------------------------------------------- plates and valve at the front
def rating_art(P):
    P.rect(0, 0, P.w, P.h, Ink((178, 180, 178), 0.4, 0.9, 0.56), r=0.003)
    P.frame(0.004, 0.004, P.w - 0.004, P.h - 0.004, 0.0015, Ink((50, 50, 50), 0.5, 0.5, 0.45))
    ink = Ink((24, 24, 24), 0.6, 0.0, 0.40)
    lines = [("TRANSFORMER  TR-3", 0.94, 0.095), ("3~  50 Hz  ONAN", 0.78, 0.075), ("630 kVA", 0.63, 0.10),
             ("10.5 / 0.4 kV   Dyn11", 0.47, 0.075), ("OIL 380 L   MASS 2150 kg", 0.33, 0.065), ("No 66-0412    1966", 0.19, 0.065)]
    for t, yy, hh in lines:
        P.text(t, P.w / 2, P.h * (yy - 0.10), P.h * hh * 0.9, ink, kind="cond")
    for x in (0.01, P.w - 0.01):
        for y in (0.01, P.h - 0.01):
            P.screw(x, y, 0.0028)


kit.box("plates", (-0.115, -0.28 - 0.004, 0.62), (0.115, -0.28, 0.80), "zinc", name="rating",
        faces={"front": {"paint": [rating_art], "mult": 3.6}, "back": {"mult": 0.1}, "left": {"mult": 0.1}, "right": {"mult": 0.1},
               "top": {"mult": 0.1}, "bottom": {"mult": 0.1}}, wear=0.0, rust=0.0)


def danger_art(P):
    P.rect(0, 0, P.w, P.h, Ink((222, 218, 200), 0.5, 0.0, 0.54), r=0.003)
    P.rect(0, P.h * 0.78, P.w, P.h, Ink((180, 36, 28), 0.5, 0.0, 0.55))
    P.text("DANGER", P.w / 2, P.h * 0.89, P.h * 0.105, Ink((240, 236, 224), 0.5, 0.0, 0.58), kind="sans")
    P.warning_triangle(P.w / 2, P.h * 0.50, P.h * 0.42)
    P.text("10.5 kV", P.w / 2, P.h * 0.12, P.h * 0.11, BLACK, kind="sans")


kit.box("plates", (0.18, -0.28 - 0.003, 0.33), (0.32, -0.28, 0.51), "paper", name="danger",
        faces={"front": {"paint": [danger_art], "mult": 3.2}, "back": {"mult": 0.1}, "left": {"mult": 0.1}, "right": {"mult": 0.1},
               "top": {"mult": 0.1}, "bottom": {"mult": 0.1}}, wear=0.5, rust=0.0, dust=0.5)
# drain valve, earth lug
kit.cyl("valve", "drain.nipple", 0.017, 0.0, 0.05, 12, "galv", xf=mul(T(-0.30, -0.28, 0.26), Rx(90)), mult=0.4, caps=(False, True), rust=0.6)
kit.hexbolt("valve", "drain.plug", mul(T(-0.30, -0.33, 0.26), Rx(90)), 0.034, 0.016, "zinc", mult=0.3, rust=0.6)
kit.box("valve", (0.34, -0.28 - 0.006, 0.20), (0.38, -0.28, 0.25), "brass", name="earth", mult=0.4,
        faces={"left": {"mult": 0.1}, "right": {"mult": 0.1}, "top": {"mult": 0.1}, "bottom": {"mult": 0.1}, "back": {"mult": 0.1}})
kit.hexbolt("valve", "earthbolt", mul(T(0.36, -0.286, 0.225), Rx(90)), 0.016, 0.009, "brass", mult=0.3)

kit.bake(os.path.join(ROOT, PID))
