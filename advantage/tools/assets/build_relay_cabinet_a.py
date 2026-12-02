"""relay_cabinet_a - 110 kV line protection / relay cabinet (SPILLWAY, Varda dam).
Run with /tmp/venv/bin/python build_relay_cabinet_a.py <props_root>
"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from propkit import *   # noqa

PID = "relay_cabinet_a"
ROOT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/hoplite/workspace/advantage/assets/props"
kit = Kit(PID, seed=11, flood_h=0.30)

H_INK = lambda h: Ink(None, None, None, h)
WHITE, BLACK, YEL, RED = INK["white"], INK["black"], INK["yellow"], INK["red"]

# --- main dimensions (m)
BX, BY0, BY1 = 0.40, -0.26, 0.30        # body half width, front/back y
Z0, Z1 = 0.08, 2.03                     # body bottom/top
DY0, DY1 = -0.285, -0.26                # door front/back plane
DZ0, DZ1 = 0.095, 2.02                  # door bottom/top
DXL, DXR = -0.39, 0.39
YF = DY0                                # door surface plane


def F(x, z, rot=0.0, dy=0.0):
    """Frame on the door front: local +Z points out (-Y), +X right, +Y up."""
    return mul(T(x, YF + dy, z), Rx(90), Rz(rot))


def D(x, z):
    return (x - DXL, z - DZ0)


# ------------------------------------------------------------------ door art
def door_art(P):
    # pressed stiffening frame
    P.frame(0.035, 0.035, P.w - 0.035, P.h - 0.035, 0.005, H_INK(0.62))
    P.frame(0.040, 0.040, P.w - 0.040, P.h - 0.040, 0.0015, H_INK(0.40))
    # ivory instrument sub-panel (screwed plate)
    x0, z0, x1, z1 = -0.30, 1.37, 0.30, 1.70
    a, b = D(x0, z0); c, d = D(x1, z1)
    P.rect(a - 0.004, b - 0.004, c + 0.004, d + 0.004, INK["black"].with_h(0.5), r=0.004)
    P.rect(a, b, c, d, Ink((194, 186, 158), 0.5, 0.0, 0.60), r=0.003)
    for (sx_, sz_) in ((a + 0.012, b + 0.012), (c - 0.012, b + 0.012), (a + 0.012, d - 0.012), (c - 0.012, d - 0.012)):
        P.screw(sx_, sz_, 0.0042)
    P.text("LINE CURRENT", *D(-0.15, 1.455), 0.016, BLACK, kind="cond")
    P.text("LINE VOLTAGE", *D(0.15, 1.455), 0.016, BLACK, kind="cond")
    P.text("RZ-14 / FEEDER 2", *D(0.0, 1.402), 0.016, BLACK, kind="sans")
    # lamp legends
    labels = ["TRIP", "BFP", "RDY", "ALM", "AR", "OPEN", "CLSD", "TEST"]
    for i, t in enumerate(labels):
        x = -0.245 + i * 0.07
        P.text(t, *D(x, 1.186), 0.0125, WHITE, kind="cond")
    P.line([D(-0.29, 1.215), D(0.29, 1.215)], 0.0012, Ink((200, 196, 180), 0.6, 0.0, 0.52))
    # rotary switch escutcheons
    for (sx_, txt, marks) in ((-0.15, ("LOCAL", "OFF", "REMOTE"), (150, 90, 30)),
                              (0.15, ("MAN", "AUTO", "BLOCK"), (150, 90, 30))):
        cx, cz = D(sx_, 1.02)
        P.circle(cx, cz, 0.058, Ink((194, 186, 158), 0.5, 0.0, 0.58))
        P.ring(cx, cz, 0.058, 0.0022, BLACK)
        for ang, t in zip(marks, txt):
            a_ = math.radians(ang)
            P.line([(cx + 0.034 * math.cos(a_), cz + 0.034 * math.sin(a_)),
                    (cx + 0.047 * math.cos(a_), cz + 0.047 * math.sin(a_))], 0.0024, BLACK)
        P.text(txt[0], cx - 0.064, cz + 0.040, 0.0125, BLACK, kind="cond", anchor="rm")
        P.text(txt[1], cx, cz + 0.074, 0.0125, BLACK, kind="cond")
        P.text(txt[2], cx + 0.064, cz + 0.040, 0.0125, BLACK, kind="cond", anchor="lm")
    P.text("CTRL SEL", *D(-0.15, 0.925), 0.0135, WHITE, kind="cond")
    P.text("PROT MODE", *D(0.15, 0.925), 0.0135, WHITE, kind="cond")
    # push button legends
    for x, t in ((-0.20, "RESET"), (-0.07, "TEST"), (0.06, "ACK")):
        P.text(t, *D(x, 0.832), 0.0135, WHITE, kind="cond")
    # mimic diagram on dark plate
    x0, z0, x1, z1 = -0.31, 0.59, 0.31, 0.79
    a, b = D(x0, z0); c, d = D(x1, z1)
    P.rect(a, b, c, d, Ink((46, 58, 50), 0.55, 0.0, 0.57), r=0.004)
    P.frame(a, b, c, d, 0.0018, Ink((200, 196, 176), 0.6, 0.0, 0.62))
    lw = 0.0032
    line = Ink((226, 222, 200), 0.5, 0.0, 0.64)
    gx, gz = D(-0.225, 0.69)
    P.ring(gx, gz, 0.028, lw, line); P.text("G3", gx, gz + 0.001, 0.016, line, kind="sans")
    bx, bz = D(-0.115, 0.69)
    P.line([(gx + 0.028, gz), (bx - 0.014, bz)], lw, line)
    P.rect(bx - 0.014, bz - 0.014, bx + 0.014, bz + 0.014, Ink((46, 58, 50), 0.5, 0.0, 0.6))
    P.frame(bx - 0.014, bz - 0.014, bx + 0.014, bz + 0.014, lw, line)
    P.line([(bx - 0.010, bz - 0.010), (bx + 0.010, bz + 0.010)], lw * 0.8, Ink((190, 52, 40), 0.5, 0.0, 0.64))
    P.line([(bx - 0.010, bz + 0.010), (bx + 0.010, bz - 0.010)], lw * 0.8, Ink((190, 52, 40), 0.5, 0.0, 0.64))
    tx, tz = D(0.075, 0.69)
    P.line([(bx + 0.014, bz), (tx - 0.034, tz)], lw, line)
    P.ring(tx - 0.014, tz, 0.022, lw, line); P.ring(tx + 0.014, tz, 0.022, lw, line)
    ux, uz = D(0.25, 0.69)
    P.line([(tx + 0.036, tz), (ux, uz)], lw, line)
    P.line([(ux, uz - 0.050), (ux, uz + 0.050)], lw * 2.4, line)
    P.text("52-1", bx, bz - 0.032, 0.010, line, kind="cond")
    P.text("T3", tx, tz - 0.040, 0.010, line, kind="cond")
    P.text("110 kV", ux - 0.012, uz + 0.063, 0.011, line, kind="cond")
    P.text("10.5 kV", gx + 0.03, gz + 0.047, 0.009, line, kind="cond")
    # warning triangle and caption
    wx, wz = D(-0.285, 1.80)
    P.warning_triangle(wx, wz, 0.075)
    P.text("110 kV", *D(-0.285, 1.735), 0.0105, WHITE, kind="cond")
    # hazard band above the plinth
    a, b = D(-0.37, 0.115); c, d = D(0.37, 0.157)
    P.hazard(a, b, c, d, 0.042)
    P.frame(a, b, c, d, 0.0015, BLACK)
    # louvre recess backgrounds
    for (x0, z0, x1, z1) in ((-0.21, 0.265, 0.21, 0.470), (-0.27, 1.895, 0.27, 1.965)):
        a, b = D(x0, z0); c, d = D(x1, z1)
        P.rect(a - 0.008, b - 0.008, c + 0.008, d + 0.008, Ink((70, 84, 70), 0.6, 0.0, 0.66), r=0.003)
        P.rect(a, b, c, d, INK["recess"])
    # hinge-side stencil, unit code
    P.stencil("RZ-14", *D(0.255, 0.55), 0.034, rot=90)
    # lock hole mark & label near handle
    P.text("MAINT", *D(0.327, 1.19), 0.0095, WHITE, kind="cond")
    # label tape (dymo style) with date
    a, b = D(0.15, 1.755); 
    P.rect(a - 0.07, b - 0.009, a + 0.07, b + 0.009, Ink((40, 40, 160), 0.5, 0.0, 0.54), r=0.002)
    P.text("SHIFT B / CHECKED 03", a, b, 0.0095, Ink((235, 235, 235), 0.5, 0.0, 0.58), kind="mono")


# --- door
door_faces = {"front": {"paint": [door_art], "mult": 2.2, "ao_edge": 0.02},
              "back": {"mult": 0.2}, "left": {"mult": 0.25}, "right": {"mult": 0.25},
              "top": {"mult": 0.25}, "bottom": {"mult": 0.25}}
kit.box("door", (DXL, DY0, DZ0), (DXR, DY1, DZ1), "reseda", faces=door_faces, wear=0.65, rust=0.35)

# --- body
side_art_r = lambda P: (P.stencil("RZ-14", P.w * 0.5, P.h * 0.80, 0.07), P.hazard(0.03, 0.03 + 0.02, P.w - 0.03, 0.095, 0.05), P.frame(0.03, 0.05, P.w - 0.03, 0.115, 0.0015, BLACK))
def side_slots(P):
    for r in range(11):
        for c in range(3):
            x = P.w * 0.5 + (c - 1) * 0.07; y = 1.0 + r * 0.045
            P.rect(x - 0.025, y - 0.007, x + 0.025, y + 0.007, INK["recess"], r=0.006)
            P.line([(x - 0.025, y - 0.0085), (x + 0.025, y - 0.0085)], 0.0016, Ink((150, 156, 150), 0.6, 0.0, 0.58))
def back_art(P):
    for (x, y) in ((0.04, 0.04), (P.w - 0.04, 0.04), (0.04, P.h - 0.04), (P.w - 0.04, P.h - 0.04),
                   (P.w / 2, 0.04), (P.w / 2, P.h - 0.04)):
        P.rivet(x, y, 0.006)
    P.seam(P.w / 2, 0.0, P.w / 2, P.h)
    P.rect(P.w / 2 - 0.1, 1.55, P.w / 2 + 0.1, 1.90, Ink((78, 92, 76), 0.55, 0.0, 0.58), r=0.004)
    for sx_ in (-0.085, 0.085):
        for sy_ in (1.565, 1.885):
            P.screw(P.w / 2 + sx_, sy_, 0.004)
    P.text("RZ-14 / REAR", P.w / 2, 1.72, 0.022, INK["stencil"], kind="cond")
kit.box("body", (-BX, BY0, Z0), (BX, BY1, Z1), "reseda", skip=("top", "bottom"),
        faces={"left": {"paint": [side_slots], "mult": 0.55},
               "right": {"paint": [side_art_r], "mult": 0.55},
               "back": {"paint": [back_art], "mult": 0.65}, "front": {"mult": 0.3}}, wear=0.6, rust=0.45)
# plinth (dark channel base) + concrete pad
def plinth_front(P):
    P.rect(0, 0, P.w, P.h, Ink((50, 54, 54), 0.6, 0.3, 0.5))
    for i in range(6):
        P.screw(0.08 + i * (P.w - 0.16) / 5, P.h / 2, 0.004)
kit.box("plinth", (-0.385, -0.275, 0.0), (0.385, 0.29, Z0), "black_steel", skip=("top", "bottom"),
        faces={"front": {"paint": [plinth_front], "mult": 0.9}}, wear=0.5, rust=0.3)
# lid
def lid_top(P):
    # cable gland plate and drip marks
    P.circle(0.30, 0.20, 0.052, Ink((120, 124, 122), 0.5, 0.8, 0.56))
    P.ring(0.30, 0.20, 0.052, 0.0025, INK["recess"])
    for k in range(6):
        a = math.radians(k * 60 + 15)
        P.screw(0.30 + 0.043 * math.cos(a), 0.20 + 0.043 * math.sin(a), 0.0032)
kit.box("lid", (-0.415, -0.295, Z1), (0.415, 0.315, Z1 + 0.02), "reseda", skip=("bottom",),
        faces={"top": {"paint": [lid_top], "mult": 0.9}, "front": {"mult": 0.5}, "back": {"mult": 0.3},
               "left": {"mult": 0.3}, "right": {"mult": 0.3}}, wear=0.6, rust=0.5, dust=1.0)

# ---------------------------------------------------------------- nameplate
def plate_art(P):
    P.rect(0, 0, P.w, P.h, Ink((194, 186, 158), 0.45, 0.0, 0.56), r=0.002)
    P.frame(0.003, 0.003, P.w - 0.003, P.h - 0.003, 0.0012, Ink((24, 22, 20), 0.5, 0.0, 0.40))
    P.text("RELAY CABINET  RZ-14", P.w / 2, P.h * 0.64, P.h * 0.22, Ink((24, 22, 20), 0.5, 0.0, 0.40), kind="sans")
    P.text("LINE PROTECTION  110 kV  BAY 3", P.w / 2, P.h * 0.27, P.h * 0.19, Ink((24, 22, 20), 0.5, 0.0, 0.40), kind="cond")
    for x in (0.008, P.w - 0.008):
        P.screw(x, P.h / 2, 0.0028)
kit.box("nameplate", (-0.145, YF - 0.004, 1.77), (0.145, YF, 1.83), "ivory",
        faces={"front": {"paint": [plate_art], "mult": 3.2}, "back": {"mult": 0.1}, "left": {"mult": 0.1},
               "right": {"mult": 0.1}, "top": {"mult": 0.1}, "bottom": {"mult": 0.1}}, wear=0.0, rust=0.0)

# ----------------------------------------------------------------- meters
for i, (x, spec) in enumerate(((-0.15, dict(lo=0, hi=600, major=100, minor_per=5, unit="A", red_from=0.84, red_to=1.0,
                                             needle=0.40, label="LINE 2")),
                               (0.15, dict(lo=0, hi=150, major=25, minor_per=5, unit="kV", red_from=0.88, red_to=1.0,
                                           needle=0.74, label="110 kV")))):
    kit.meter("meters", f"meter{i}", F(x, 1.54), 0.062, spec)

# ----------------------------------------------------------------- lamps
lamp_mats = ["lamp_red", "lamp_red", "lamp_amber", "lamp_amber", "lamp_green", "lamp_green", "lamp_white", "lamp_white"]
for i, mname in enumerate(lamp_mats):
    kit.lamp("lamps", f"lamp{i}", F(-0.245 + i * 0.07, 1.24), 0.0125, mname)

# --------------------------------------------------------- switches, buttons
for i, (x, rot) in enumerate(((-0.15, -20.0), (0.15, 25.0))):
    kit.knob("switches", f"rotary{i}", F(x, 1.02, rot), 0.027, 0.034)
for i, (x, mname) in enumerate(((-0.20, "lamp_red"), (-0.07, "black_steel"), (0.06, "lamp_green"))):
    kit.pushbutton("switches", f"pb{i}", F(x, 0.88), 0.016, mname)

# --------------------------------------------------------------- louvres
def louvres(cx, z0, n, step, half_w):
    for i in range(n):
        kit.box("louvres", (-half_w, -0.012, -0.0016), (half_w, 0.012, 0.0016), "reseda",
                xf=mul(T(cx, YF - 0.010, z0 + i * step), Rx(38)), mult=0.5, wear=0.5, rust=0.5, flood=None,
                faces={"left": {"mult": 0.1}, "right": {"mult": 0.1}})
louvres(0.0, 0.285, 8, 0.023, 0.205)
louvres(0.0, 1.905, 4, 0.019, 0.265)

# ---------------------------------------------------------------- hinges
for k, z in enumerate((0.35, 1.05, 1.75)):
    kit.cyl("hinges", f"barrel{k}", 0.0115, z - 0.05, z + 0.05, 14, "galv", xf=T(-0.392, YF + 0.004, 0), mult=0.5)
    kit.box("hinges", (-0.392, YF - 0.0035, z - 0.045), (-0.325, YF, z + 0.045), "galv", mult=0.5, name=f"leaf{k}",
            skip=("bottom", "back"))

# ----------------------------------------------------------------- handle
fh = F(0.327, 1.05)
kit.prism("handle", "escutcheon", rrect_poly(0.052, 0.24, 0.01, 4), 0.006, "galv", xf=mul(fh, T(0, 0, 0)), mult=0.7)
kit.cyl("handle", "lock", 0.014, 0.006, 0.016, 16, "brass", xf=mul(fh, T(0, 0.075, 0)), mult=0.5)
kit.cyl("handle", "pivot", 0.016, 0.006, 0.032, 16, "galv", xf=fh, mult=0.5)
kit.box("handle", (-0.011, -0.12, 0.028), (0.011, 0.018, 0.040), "galv", xf=fh, mult=0.8,
        faces={"back": {"mult": 0.2}, "left": {"mult": 0.3}, "right": {"mult": 0.3}})
kit.cyl("handle", "grip", 0.0145, 0.028, 0.056, 16, "bakelite", xf=mul(fh, T(0, -0.108, 0)), mult=0.5)

# ---------------------------------------------- "do not operate" tag on the handle
def tag_art(P):
    P.rect(0, 0, P.w, P.h, Ink((196, 188, 160), 0.85, 0.0, 0.52))
    P.rect(0, P.h * 0.74, P.w, P.h, Ink((168, 36, 28), 0.7, 0.0, 0.52))
    P.text("DO NOT", P.w / 2, P.h * 0.89, P.h * 0.11, Ink((236, 232, 220), 0.7, 0.0, 0.56), kind="sans")
    P.text("OPERATE", P.w / 2, P.h * 0.77, P.h * 0.09, Ink((236, 232, 220), 0.7, 0.0, 0.56), kind="sans")
    P.text("RZ-14 / G3 TRIP", P.w / 2, P.h * 0.60, P.h * 0.07, Ink((30, 30, 60), 0.7, 0.0, 0.46), kind="cond")
    P.text("under repair", P.w / 2, P.h * 0.47, P.h * 0.065, Ink((30, 30, 60), 0.7, 0.0, 0.46), kind="light")
    P.text("- M.K. 14.03", P.w / 2, P.h * 0.33, P.h * 0.065, Ink((30, 30, 60), 0.7, 0.0, 0.46), kind="light")
    P.circle(P.w / 2, P.h * 0.06, 0.004, Ink((20, 20, 20), 0.7, 0.0, 0.3))
kit.box("tag", (-0.034, -0.0012, -0.096), (0.034, 0.0012, 0.0), "paper",
        xf=mul(T(0.327, YF - 0.060, 0.912), Rz(0), Ry(-8)),
        faces={"front": {"paint": [tag_art], "mult": 3.4}, "back": {"mult": 0.4},
               "left": {"mult": 0.1}, "right": {"mult": 0.1}, "top": {"mult": 0.1}, "bottom": {"mult": 0.1}},
        wear=0.0, rust=0.0, dust=0.3, flood=None)
kit.sweep("tag", "string", [(0.327, YF - 0.060, 0.912), (0.327, YF - 0.056, 0.926), (0.327, YF - 0.046, 0.938)], 0.0012, 5,
          "paper", mult=0.2)

# ------------------------------------------------ roof eyebolts + conduit stub
for k, x in enumerate((-0.30, 0.30)):
    xf = T(x, -0.20, Z1 + 0.02)
    kit.cyl("roof", f"eyebase{k}", 0.022, 0.0, 0.008, 14, "galv", xf=xf, mult=0.4, caps=(False, True))
    ring = arc_path((0, 0, 0.026), 0.016, 0, 360, 20, plane="xz")[:-1]
    kit.sweep("roof", f"eye{k}", ring, 0.0042, 8, "galv", xf=xf, closed=True, mult=0.4)
cp = fillet_path([(-0.28, 0.22, Z1 + 0.02), (-0.28, 0.22, Z1 + 0.085), (-0.18, 0.22, Z1 + 0.085)], 0.035, 5)
kit.sweep("roof", "conduit", cp, 0.016, 12, "galv", mult=0.6)
kit.hexbolt("roof", "gland", T(-0.28, 0.22, Z1 + 0.02), 0.045, 0.014, "brass", mult=0.5)

# --- lid corner screws
for i, (x, y) in enumerate(((-0.395, -0.275), (0.395, -0.275), (-0.395, 0.295), (0.395, 0.295))):
    kit.hexbolt("roof", f"lidbolt{i}", T(x, y, Z1 + 0.02), 0.014, 0.007, "zinc", mult=0.3)

kit.bake(os.path.join(ROOT, PID))
