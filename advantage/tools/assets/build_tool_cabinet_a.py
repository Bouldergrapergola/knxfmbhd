"""tool_cabinet_a - two-door workshop tool cabinet; left door open, shadow-board pegboard with silhouettes, some tools missing."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furnkit import *   # noqa

PID = "tool_cabinet_a"
kit = Kit(PID, seed=95, flood_h=0.30)
MATS["cab_grey"] = Mat("cab_grey", (118, 128, 122), 0.5, primer=(110, 52, 38), wear=0.65, rust=0.55)
MATS["pegboard"] = Mat("pegboard", (176, 168, 138), 0.85, rustable=False, rust=0.0, bare_metal=False, primer=(140, 108, 74),
                       wear=0.35, dust=0.6, grime=0.6)
CAB = "cab_grey"
W2 = 0.45           # half width
D = 0.50
Z0, Z1 = 0.08, 1.80
T_ = 0.014
DT = 0.028
PEG_Y = D - 0.020
PZ0, PZ1 = 0.60, 1.74
SHADOW = Ink((58, 56, 50), 0.9, 0.0, 0.46)
HOLE = Ink((26, 22, 18), 0.9, 0.0, 0.22)

# ------------------------------------------------------------------ shadow-board art
TOOLS = [  # kind, u (from left edge of board), v (hang point from board bottom), present
    ("hammer", 0.10, 1.04, True), ("mallet", 0.25, 1.02, True), ("spanner", 0.37, 1.06, True), ("spanner2", 0.46, 1.06, False),
    ("hacksaw", 0.22, 0.60, False), ("pliers", 0.09, 0.62, True), ("driver", 0.35, 0.66, True), ("driver", 0.40, 0.66, False),
    ("driver", 0.45, 0.66, True), ("drill", 0.62, 1.02, False), ("tape", 0.64, 0.58, True),
]


def shapes(kind):
    """polygons / lines in tool space: x right, y down from the hang point"""
    if kind == "hammer":
        return [("rect", -0.05, 0.0, 0.05, 0.036), ("rect", -0.011, 0.036, 0.011, 0.31)]
    if kind == "mallet":
        return [("rect", -0.05, 0.0, 0.05, 0.075), ("rect", -0.012, 0.075, 0.012, 0.30)]
    if kind in ("spanner", "spanner2"):
        L = 0.30 if kind == "spanner" else 0.24
        return [("circ", 0, 0.022, 0.026), ("rect", -0.009, 0.03, 0.009, L), ("circ", 0, L, 0.020)]
    if kind == "hacksaw":
        return [("rect", -0.17, 0.0, 0.17, 0.014), ("rect", -0.17, 0.0, -0.15, 0.12), ("rect", 0.15, 0.0, 0.17, 0.12),
                ("rect", -0.17, 0.12, -0.04, 0.136), ("rect", -0.04, 0.10, 0.0, 0.16), ("rect", -0.012, 0.09, 0.0, 0.17)]
    if kind == "pliers":
        return [("rect", -0.022, 0.0, 0.022, 0.08), ("rect", -0.03, 0.08, -0.008, 0.25), ("rect", 0.008, 0.08, 0.03, 0.25)]
    if kind == "driver":
        return [("rect", -0.014, 0.0, 0.014, 0.105), ("rect", -0.004, 0.105, 0.004, 0.25)]
    if kind == "drill":
        return [("rect", -0.04, 0.0, 0.04, 0.18), ("rect", -0.05, 0.18, 0.0, 0.26), ("rect", -0.012, 0.18, 0.012, 0.25)]
    if kind == "tape":
        return [("circ", 0, 0.04, 0.042)]
    return []


def shadow_board(P):
    P.rect(0, 0, P.w, P.h, Ink((178, 170, 140), 0.85, 0.0, 0.5))
    for k in range(int(P.w / 0.025)):
        for j in range(int(P.h / 0.025)):
            P.circle(0.0125 + k * 0.025, 0.0125 + j * 0.025, 0.0032, HOLE)
    for kind, u, v, present in TOOLS:
        for s in shapes(kind):
            if s[0] == "rect":
                P.rect(u + s[1], v - s[4], u + s[3], v - s[2], SHADOW, r=0.002)
            else:
                P.circle(u + s[1], v - s[2], s[3], SHADOW)
    # painted tag numbers beside the outlines
    for kind, u, v, present in TOOLS:
        if kind in ("hammer", "hacksaw", "drill", "spanner2"):
            P.text({"hammer": "1", "hacksaw": "6", "drill": "9", "spanner2": "4"}[kind], u + 0.07, v - 0.03, 0.02, Ink((120, 30, 24), 0.7, 0.0, 0.5), kind="cond")
    # stencilled header
    P.text("TOOL ISSUE", P.w * 0.5, P.h - 0.045, 0.026, Ink((60, 40, 30), 0.7, 0.0, 0.5), kind="cond")
    P.stain = None


def door_board(P):
    P.rect(0, 0, P.w, P.h, Ink((176, 170, 138), 0.85, 0.0, 0.5))
    for k in range(int(P.w / 0.025)):
        for j in range(int(P.h / 0.025)):
            P.circle(0.0125 + k * 0.025, 0.0125 + j * 0.025, 0.0032, HOLE)
    # check-out list card pinned to the board
    cx, cy = P.w * 0.5, P.h * 0.62
    P.rect(cx - 0.11, cy - 0.15, cx + 0.11, cy + 0.15, Ink((208, 200, 170), 0.9, 0.0, 0.52))
    P.text("TOOL CHECK", cx, cy + 0.125, 0.022, Ink((40, 40, 80), 0.8, 0.0, 0.46), kind="cond")
    rng = np.random.default_rng(5)
    for k in range(9):
        y = cy + 0.085 - k * 0.022
        P.line([(cx - 0.095, y), (cx + 0.095, y)], 0.0007, Ink((120, 124, 130), 0.9, 0.0, 0.5))
        if k < 6:
            P.line([(cx - 0.09 + 0.03 * rng.random(), y + 0.003), (cx - 0.02 + 0.05 * rng.random(), y + 0.004)], 0.0010, Ink((40, 44, 100), 0.8, 0.0, 0.5))
            P.line([(cx + 0.03, y + 0.003), (cx + 0.08 * (0.6 + 0.4 * rng.random()), y + 0.003)], 0.0010, Ink((40, 44, 100), 0.8, 0.0, 0.5))
    P.circle(cx, cy + 0.14, 0.006, Ink((150, 30, 24), 0.4, 0.0, 0.6))
    # key rack silhouettes
    for k in range(4):
        P.circle(0.05 + k * 0.04, 0.1, 0.012, SHADOW)
        P.rect(0.05 + k * 0.04 - 0.003, 0.03, 0.05 + k * 0.04 + 0.003, 0.1, SHADOW)


# ------------------------------------------------------------------ carcass
def sheet(name, lo, hi, paint=None, fm=None, **kw):
    fbox(kit, "carcass", lo, hi, CAB, name=name, paint=paint, fm=fm, **kw)


outer_side = {"left": [lambda P: (P.stencil("WORKSHOP 2", P.w * 0.5, P.h * 0.66, 0.045, kind="cond"),
                                  P.stencil("TOOLS", P.w * 0.5, P.h * 0.56, 0.05, kind="cond"),
                                  P.hazard(0.05, 0.12, P.w - 0.05, 0.17, 0.045))]}
sheet("side_l", (-W2, 0.0, Z0), (-W2 + T_, D, Z1), paint=outer_side, fm={"left": {"mult": 0.8}}, rust=0.6)
sheet("side_r", (W2 - T_, 0.0, Z0), (W2, D, Z1), rust=0.6)
sheet("top", (-W2, 0.0, Z1 - T_), (W2, D, Z1), dust=1.0)
sheet("bottom", (-W2 + T_, 0.0, Z0), (W2 - T_, D, Z0 + T_), rust=0.8)
sheet("shelf", (-W2 + T_, 0.01, 0.56), (W2 - T_, D - 0.02, 0.56 + 0.012), dust=1.0,
      paint={"top": [dirt_floor(0.0, 0.1), stain(0.4, 0.2, 0.15, 0.1, (50, 36, 26), 0.6, 4, rough=0.3)]})
sheet("back", (-W2 + T_, D - 0.008, Z0 + T_), (W2 - T_, D, Z1 - T_))
# peg board (shadow board) on the back wall, with real silhouettes
fbox(kit, "board", (-W2 + T_ + 0.008, PEG_Y, PZ0), (W2 - T_ - 0.008, PEG_Y + 0.010, PZ1), "pegboard", name="peg",
     paint={"front": [shadow_board]}, fm={"front": {"mult": 2.2}}, wear=0.3)
fbox(kit, "board", (-W2 + T_ + 0.008, PEG_Y, 0.09), (W2 - T_ - 0.008, PEG_Y + 0.010, 0.55), "pegboard", name="peglow",
     base=1.0, paint={"front": [lambda P: [P.circle(0.0125 + k * 0.025, 0.0125 + j * 0.025, 0.0032, HOLE)
                                           for k in range(int(P.w / 0.025)) for j in range(int(P.h / 0.025))]]})
# front opening flange
for nm, lo, hi in (("fl_l", (-W2 + T_, -0.004, Z0 + T_), (-W2 + T_ + 0.03, 0.01, Z1 - T_)), ("fl_r", (W2 - T_ - 0.03, -0.004, Z0 + T_), (W2 - T_, 0.01, Z1 - T_)),
                   ("fl_t", (-W2 + T_, -0.004, Z1 - T_ - 0.03), (W2 - T_, 0.01, Z1 - T_)), ("fl_b", (-W2 + T_, -0.004, Z0 + T_), (W2 - T_, 0.01, Z0 + T_ + 0.03))):
    sheet(nm, lo, hi, base=0.8)
# plinth + feet
fbox(kit, "plinth", (-W2 + 0.02, 0.03, 0.0), (W2 - 0.02, D - 0.03, Z0), "black_steel", name="plinth", rust=0.8, dust=0.9, wear=0.4,
     paint={"front": [dirt_floor(0.6, 0.12)]})

# ------------------------------------------------------------------ doors (left open ~108 deg, right closed)
HX = -W2 + T_ / 2      # left hinge axis x
HINGE = about(Rz(-108.0), (-W2, -0.004, 0.0))
DZ0, DZ1 = Z0 + 0.004, Z1 - 0.004


def door_front(label_fn):
    return {"front": [label_fn], "back": [door_board]}


def door_outer(P):
    P.frame(0.02, 0.02, P.w - 0.02, P.h - 0.02, 0.004, Ink(None, None, None, 0.58))
    P.text("TOOLS", P.w / 2, P.h * 0.62, 0.075, Ink((222, 216, 190), 0.7, 0.0, 0.52), kind="cond", track=0.05)
    P.text("WORKSHOP 2", P.w / 2, P.h * 0.62 - 0.07, 0.03, Ink((222, 216, 190), 0.7, 0.0, 0.52), kind="cond")
    P.rect(P.w / 2 - 0.05, P.h * 0.35, P.w / 2 + 0.05, P.h * 0.35 + 0.055, Ink((206, 198, 166), 0.9, 0.0, 0.5))
    P.text("KEY: FOREMAN", P.w / 2, P.h * 0.35 + 0.0275, 0.011, Ink((44, 44, 90), 0.8, 0.0, 0.46), kind="cond")


def door_outer2(P):
    door_outer(P)
    P.scrape(P.w * 0.8, P.h * 0.5, 0.05, 3)


dL = (-W2 + 0.002, -DT - 0.004, DZ0), (-0.002, -0.004, DZ1)
dR = (0.002, -DT - 0.004, DZ0), (W2 - 0.002, -0.004, DZ1)
fbox(kit, "door_l", *dL, CAB, name="doorL", xf=HINGE, paint={"front": [door_outer], "back": [door_board]},
     fm={"front": {"mult": 1.0}, "back": {"mult": 2.0}}, wear=0.8, rust=0.6)
fbox(kit, "door_r", *dR, CAB, name="doorR", paint={"front": [door_outer2], "back": [lambda P: P.rect(0, 0, P.w, P.h, Ink((150, 156, 148), 0.5, 0.0, 0.5))]},
     fm={"front": {"mult": 1.0}}, wear=0.8, rust=0.6)
# return flanges on the door backs
for tag, (lo, hi), xf in (("L", dL, HINGE), ("R", dR, ID4)):
    x0, x1 = lo[0], hi[0]
    for nm, a, b in (("t", (x0, hi[1], DZ1 - 0.012), (x1, hi[1] + 0.022, DZ1)), ("b", (x0, hi[1], DZ0), (x1, hi[1] + 0.022, DZ0 + 0.012)),
                     ("l", (x0, hi[1], DZ0), (x0 + 0.012, hi[1] + 0.022, DZ1)), ("r", (x1 - 0.012, hi[1], DZ0), (x1, hi[1] + 0.022, DZ1))):
        fbox(kit, f"door_{tag.lower()}", a, b, CAB, name=f"fl{tag}{nm}", xf=xf, base=0.6, wear=0.7)
# handles + lock plates (both doors), hinges
for tag, hx, xf in (("L", -0.05, HINGE), ("R", 0.05, ID4)):
    zc = 0.95
    yo = -DT - 0.004
    rrp = rrect_poly(0.044, 0.16, 0.01, 3)
    kit.prism("handles", f"plate{tag}", rrp, 0.004, "zinc", xf=mul(xf, T(hx, yo, zc), Rx(90)), mult=0.5, rust=0.5)
    for dz in (-0.055, 0.055):
        kit.cyl("handles", f"post{tag}", 0.006, 0.0, 0.026, 8, "zinc", xf=mul(xf, T(hx, yo - 0.004, zc + dz), Rx(90)), mult=0.2, caps=(False, True))
    tube(kit, "handles", f"grip{tag}", mul(xf, T(hx, yo - 0.028, zc - 0.055))[:3, 3], mul(xf, T(hx, yo - 0.028, zc + 0.055))[:3, 3], 0.0095, "zinc",
         segs=8, mult=0.4, rust=0.5)
    kit.cyl("handles", f"key{tag}", 0.012, 0.0, 0.005, 12, "brass", xf=mul(xf, T(hx, yo - 0.004, zc - 0.095), Rx(90)), mult=0.3)
for tag, xf, hx in (("L", HINGE, -W2), ("R", ID4, W2)):
    for z in (0.35, 0.95, 1.55):
        kit.cyl("hinges", f"hg{tag}{z}", 0.008, z - 0.05, z + 0.05, 10, "galv", xf=mul(xf if tag == "L" else ID4, T(hx, -0.004, 0)), mult=0.3, rust=0.5)

# ------------------------------------------------------------------ physical tools on the board (those not missing)
def P3(u, v, dz=0.0):
    return np.array([-W2 + T_ + 0.008 + u, PEG_Y - 0.004 - dz, PZ0 + v])


for kind, u, v, present in TOOLS:
    if not present:
        continue
    top = P3(u, v)
    if kind == "hammer":
        tube(kit, "tools", "hammer.h", top - (0, 0, 0.036), top - (0, 0, 0.31), 0.011, "oak_varnish", segs=8, mult=0.3, wear=0.3)
        fbox(kit, "tools", (-0.05, -0.017, -0.036), (0.05, 0.017, 0.0), "black_steel", name="hammer.head", xf=T(*(top + (0, -0.012, 0))), base=0.5, rust=0.4)
    elif kind == "mallet":
        tube(kit, "tools", "mallet.h", top - (0, 0, 0.075), top - (0, 0, 0.30), 0.012, "pine_raw", segs=8, mult=0.3)
        tube(kit, "tools", "mallet.head", top + (-0.05, -0.012, -0.0375), top + (0.05, -0.012, -0.0375), 0.034, "pine_grey", segs=12, mult=0.4)
    elif kind == "spanner":
        fbox(kit, "tools", (-0.009, -0.003, -0.30), (0.009, 0.003, -0.03), "steel_bright", name="sp.s", xf=T(*(top + (0, -0.008, 0))), base=0.5, rust=0.2, wear=0.0)
        kit.hexbolt("tools", "sp.h0", mul(T(*(top + (0, -0.011, -0.022))), Rx(90)), 0.040, 0.006, "steel_bright", rust=0.2)
        kit.hexbolt("tools", "sp.h1", mul(T(*(top + (0, -0.011, -0.30))), Rx(90)), 0.032, 0.006, "steel_bright", rust=0.2)
    elif kind == "pliers":
        for s in (-1, 1):
            tube(kit, "tools", "pl.h", top + (s * 0.019, -0.01, -0.25), top + (s * 0.006, -0.01, -0.095), 0.0075, "vinyl_green", segs=8, mult=0.3)
        fbox(kit, "tools", (-0.022, -0.004, -0.095), (0.022, 0.004, 0.0), "steel_bright", name="pl.head", xf=T(*(top + (0, -0.01, 0))), base=0.5, rust=0.3, wear=0.0)
    elif kind == "driver":
        tube(kit, "tools", "dr.h", top + (0, -0.012, -0.105), top + (0, -0.012, -0.0), 0.0135, "lamp_amber" if u < 0.4 else "lamp_red", segs=10, mult=0.3)
        tube(kit, "tools", "dr.s", top + (0, -0.012, -0.25), top + (0, -0.012, -0.105), 0.0035, "steel_bright", segs=6, mult=0.2, caps=(False, False))
    elif kind == "tape":
        kit.lathe("tools", "tape", [(0.0, 0.0), (0.042, 0.0), (0.042, 0.03), (0.0, 0.03)], 14, "steel_cream",
                  xf=mul(T(*(top + (0, -0.032, -0.04))), Rx(90)), mult=0.4, wear=0.7)

# toolbox on the bottom shelf, lid ajar, and a rag
fbox(kit, "toolbox", (-0.30, 0.18, Z0 + T_), (0.12, 0.40, Z0 + T_ + 0.14), "primer_red", name="tbbody", wear=0.7, rust=0.7)
fbox(kit, "toolbox", (-0.30, 0.18, Z0 + T_ + 0.14), (0.12, 0.40, Z0 + T_ + 0.152), "primer_red", name="tblid", wear=0.7, rust=0.7,
     xf=about(Rx(-28), (0, 0.40, Z0 + T_ + 0.14)))
tube(kit, "toolbox", "tbhandle", (-0.2, 0.29, Z0 + T_ + 0.24), (0.02, 0.29, Z0 + T_ + 0.24), 0.007, "zinc", segs=8, mult=0.3)
add(kit, pillow_chart("misc", "rag", 0.22, 0.14, 0.035, "foam", xf=mul(T(0.30, 0.3, Z0 + T_), Rz(35)), seed=9, mult=0.5))
kit.bake(os.path.join(root_arg(), PID))
