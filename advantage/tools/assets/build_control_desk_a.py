"""control_desk_a - sloped operator console for Unit 3 (SPILLWAY, Varda dam).
Run with /tmp/venv/bin/python build_control_desk_a.py <props_root>
"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from propkit import *   # noqa

PID = "control_desk_a"
ROOT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/hoplite/workspace/advantage/assets/props"
kit = Kit(PID, seed=23, flood_h=0.33)

H_INK = lambda h: Ink(None, None, None, h)
WHITE, BLACK, YEL, RED = INK["white"], INK["black"], INK["yellow"], INK["red"]
DOWN = lambda h=0.40: Ink((22, 21, 20), 0.5, 0.0, h)

XW = 0.775
# side profile (y, z), CCW
PROFILE = [(-0.36, 0.0), (0.45, 0.0), (0.45, 1.10), (0.12, 1.10), (-0.30, 0.76), (-0.45, 0.76), (-0.45, 0.14), (-0.36, 0.14)]
E = (-0.30, 0.76); Dp = (0.12, 1.10)
ALPHA = math.degrees(math.atan2(Dp[1] - E[1], Dp[0] - E[0]))
L = math.hypot(Dp[0] - E[0], Dp[1] - E[1])


def side_matrix(x0):
    m = np.eye(4)
    m[:3, :3] = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float)
    m[:3, 3] = (x0, 0, 0)
    return m


def SF(x, v, rot=0.0):
    """Frame on the sloped panel: local +Z out of the panel, +X right, +Y uphill."""
    return mul(T(0, E[0], E[1]), Rx(ALPHA), T(x, v, 0), Rz(rot))


def S(x, v):
    return (x + XW, v)


# ----------------------------------------------------------- sloped panel art
def panel_art(P):
    P.frame(0.012, 0.012, P.w - 0.012, P.h - 0.012, 0.003, H_INK(0.58))
    # lower legend strips
    for (xa, xb, txt) in ((-0.73, -0.12, "UNIT 3  GENERATOR CONTROL"), (0.12, 0.73, "EXCITATION / GOVERNOR / BRK")):
        a, b = S(xa, 0.022); c, d = S(xb, 0.074)
        P.rect(a, b, c, d, Ink((206, 198, 170), 0.5, 0.0, 0.58), r=0.003)
        P.frame(a, b, c, d, 0.0016, Ink((26, 24, 22), 0.5, 0.0, 0.44))
        P.text(txt, (a + c) / 2, (b + d) / 2, 0.0235, Ink((26, 24, 22), 0.5, 0.0, 0.40), kind="cond")
    # e-stop base
    cx, cz = S(0.0, 0.058)
    P.circle(cx, cz, 0.040, Ink((214, 170, 34), 0.5, 0.0, 0.58))
    P.ring(cx, cz, 0.036, 0.003, BLACK)
    P.text("EMERGENCY STOP", cx, cz + 0.052, 0.012, WHITE, kind="cond")
    # toggle switch legends
    left = [-0.72 + i * 0.075 for i in range(6)]
    right = [0.345 + i * 0.075 for i in range(6)]
    tl = ["AVR", "FLD", "SYN", "AUX", "COOL", "LUBE"]
    tr = ["52G", "89G", "GOV", "PUMP", "HEAT", "LAMP"]
    for xs, names in ((left, tl), (right, tr)):
        for x, t in zip(xs, names):
            P.text(t, *S(x, 0.178), 0.0125, WHITE, kind="cond")
            P.text("ON", *S(x, 0.104), 0.0085, WHITE, kind="cond")
    # push button groups
    nl = [["START", "STOP", "CLOSE", "OPEN", "RESET"], ["RAISE", "LOWER", "LOAD", "UNLD", "ACK"]]
    bx = [-0.72 + i * 0.095 for i in range(5)]
    for (rowv, names) in ((0.268, nl[0]), (0.368, nl[1])):
        for x, t in zip(bx, names):
            P.text(t, *S(x, rowv - 0.034), 0.0118, WHITE, kind="cond")
    br = [0.34 + i * 0.095 for i in range(5)]
    rnames = [["KV+", "KV-", "MW+", "MW-", "SYNC"], ["TRIP", "LOCK", "TEST", "BYP", "ACK"]]
    for (rowv, names) in ((0.268, rnames[0]), (0.368, rnames[1])):
        for x, t in zip(br, names):
            P.text(t, *S(x, rowv - 0.034), 0.0118, WHITE, kind="cond")
    # group headings
    P.text("GOVERNOR", *S(-0.53, 0.311), 0.011, Ink((214, 170, 34), 0.5, 0.0, 0.55), kind="sans", track=0.1)
    P.text("EXCITER", *S(0.53, 0.311), 0.011, Ink((214, 170, 34), 0.5, 0.0, 0.55), kind="sans", track=0.1)
    P.line([S(-0.74, 0.322), S(-0.33, 0.322)], 0.0012, Ink((214, 170, 34), 0.5, 0.0, 0.55))
    P.line([S(0.33, 0.322), S(0.74, 0.322)], 0.0012, Ink((214, 170, 34), 0.5, 0.0, 0.55))
    # meter legends under the dials
    for x, t in ((-0.66, "G3 KV"), (-0.535, "G3 KA"), (-0.41, "G3 MW"), (0.41, "HZ"), (0.535, "TURB RPM"), (0.66, "BRG °C")):
        P.text(t, *S(x, 0.4), 0.0105, WHITE, kind="cond")
    # mimic panel
    xa, va, xb, vb = -0.255, 0.118, 0.255, 0.515
    a, b = S(xa, va); c, d = S(xb, vb)
    P.rect(a, b, c, d, Ink((38, 52, 44), 0.55, 0.0, 0.56), r=0.004)
    P.frame(a, b, c, d, 0.0022, Ink((196, 192, 172), 0.55, 0.0, 0.62))
    ln = Ink((228, 224, 200), 0.5, 0.0, 0.66); lw = 0.0034
    red = Ink((196, 56, 44), 0.5, 0.0, 0.66)
    P.text("UNIT 3 SINGLE LINE", (a + c) / 2, d - 0.014, 0.0125, ln, kind="cond", track=0.05)
    # turbine / generator / breaker / transformer row
    r1 = 0.44
    tx, tz = S(-0.195, r1)
    P.rect(tx - 0.022, tz - 0.022, tx + 0.022, tz + 0.022, Ink((38, 52, 44), 0.5, 0.0, 0.6))
    P.frame(tx - 0.022, tz - 0.022, tx + 0.022, tz + 0.022, lw, ln)
    P.text("T3", tx, tz, 0.016, ln, kind="sans")
    gx, gz = S(-0.085, r1)
    P.line([(tx + 0.022, tz), (gx - 0.028, gz)], lw, ln)
    P.ring(gx, gz, 0.028, lw, ln); P.text("G3", gx, gz, 0.017, ln, kind="sans")
    bx_, bz_ = S(0.03, r1)
    P.line([(gx + 0.028, gz), (bx_ - 0.016, bz_)], lw, ln)
    P.rect(bx_ - 0.016, bz_ - 0.016, bx_ + 0.016, bz_ + 0.016, Ink((38, 52, 44), 0.5, 0.0, 0.6))
    P.frame(bx_ - 0.016, bz_ - 0.016, bx_ + 0.016, bz_ + 0.016, lw, ln)
    P.line([(bx_ - 0.011, bz_ - 0.011), (bx_ + 0.011, bz_ + 0.011)], lw * 0.8, red)
    P.line([(bx_ - 0.011, bz_ + 0.011), (bx_ + 0.011, bz_ - 0.011)], lw * 0.8, red)
    P.text("52G", bx_, bz_ + 0.03, 0.011, ln, kind="cond")
    t2x, t2z = S(0.15, r1)
    P.line([(bx_ + 0.016, bz_), (t2x - 0.032, t2z)], lw, ln)
    P.ring(t2x - 0.015, t2z, 0.022, lw, ln); P.ring(t2x + 0.015, t2z, 0.022, lw, ln)
    P.text("TR3", t2x, t2z - 0.037, 0.011, ln, kind="cond")
    P.text("10.5/110", t2x, t2z + 0.036, 0.0105, ln, kind="cond")
    # down to the 110 kV bus
    busv = 0.285
    bxs, bzs = S(0.15, busv)
    P.line([(t2x, t2z - 0.022), (bxs, bzs)], lw, ln)
    lx0, _ = S(-0.215, busv); lx1, _ = S(0.215, busv)
    P.line([(lx0, bzs), (lx1, bzs)], lw * 2.4, ln)
    P.text("110 kV BUS", *S(-0.07, busv + 0.018), 0.0125, ln, kind="cond")
    for k, fx in enumerate((-0.12, 0.05)):
        fxx, fzz = S(fx, 0.2)
        P.line([(fxx, bzs), (fxx, fzz + 0.016)], lw, ln)
        P.rect(fxx - 0.016, fzz - 0.016, fxx + 0.016, fzz + 0.016, Ink((38, 52, 44), 0.5, 0.0, 0.6))
        P.frame(fxx - 0.016, fzz - 0.016, fxx + 0.016, fzz + 0.016, lw, ln)
        P.line([(fxx - 0.011, fzz - 0.011), (fxx + 0.011, fzz + 0.011)], lw * 0.8, red)
        P.line([(fxx - 0.011, fzz + 0.011), (fxx + 0.011, fzz - 0.011)], lw * 0.8, red)
        P.line([(fxx, fzz - 0.016), (fxx, S(0, 0.148)[1])], lw, ln)
        P.text(f"52-{k + 1}", fxx - 0.038, fzz, 0.0105, ln, kind="cond")
        P.text(f"LINE {k + 1}", fxx, S(0, 0.135)[1], 0.011, ln, kind="cond")
    P.warning_triangle(*S(0.215, 0.205), 0.045)
    # panel screws at the corners
    for xx, vv in ((-0.762, 0.026), (0.762, 0.026), (-0.762, 0.528), (0.762, 0.528)):
        P.screw(*S(xx, vv), 0.0055)


kit.box("panel", (-XW, 0.0, -0.02), (XW, L, 0.0), "grey_enamel", xf=mul(T(0, E[0], E[1]), Rx(ALPHA)),
        faces={"top": {"paint": [panel_art], "mult": 3.2, "ao_edge": 0.01}, "bottom": {"mult": 0.1},
               "front": {"mult": 0.15}, "back": {"mult": 0.15}, "left": {"mult": 0.15}, "right": {"mult": 0.15}},
        wear=0.55, rust=0.15, flood=None, streak=0.2, dust=0.9)

# ------------------------------------------------------------------ meters
specs = [
    (-0.66, dict(lo=0, hi=15, major=5, minor_per=5, unit="kV", red_from=0.9, red_to=1.0, needle=0.70, label="G3 STATOR")),
    (-0.535, dict(lo=0, hi=8, major=2, minor_per=4, unit="kA", red_from=0.85, red_to=1.0, needle=0.12, label="G3 STATOR")),
    (-0.41, dict(lo=0, hi=60, major=10, minor_per=5, unit="MW", red_from=0.9, red_to=1.0, needle=0.0, label="ACTIVE")),
    (0.41, dict(lo=45, hi=55, major=5, minor_per=5, unit="Hz", red_from=0.0, red_to=0.1, needle=0.5, label="BUS 110")),
    (0.535, dict(lo=0, hi=600, major=100, minor_per=5, unit="rpm", red_from=0.88, red_to=1.0, needle=0.0, label="TURBINE")),
    (0.66, dict(lo=0, hi=120, major=20, minor_per=4, unit="°C", red_from=0.75, red_to=1.0, needle=0.31, label="BEARING")),
]
for i, (x, sp) in enumerate(specs):
    kit.meter("meters", f"meter{i}", SF(x, 0.455), 0.0505, sp)

# ---------------------------------------------------------- buttons, toggles
cols = ["lamp_green", "lamp_red", "black_steel", "black_steel", "lamp_amber"]
cols2 = ["black_steel", "black_steel", "lamp_white", "lamp_white", "lamp_green"]
for r_i, (rowv, cs) in enumerate(((0.268, cols), (0.368, cols2))):
    for i in range(5):
        kit.pushbutton("buttons", f"pbL{r_i}{i}", SF(-0.72 + i * 0.095, rowv), 0.0125, cs[i], segs=10)
        kit.pushbutton("buttons", f"pbR{r_i}{i}", SF(0.34 + i * 0.095, rowv), 0.0125,
                       ["lamp_amber", "lamp_red", "black_steel", "lamp_green", "lamp_white"][(i + r_i * 2) % 5], segs=10)

for j, xs in enumerate(([-0.72 + i * 0.075 for i in range(6)], [0.345 + i * 0.075 for i in range(6)])):
    for i, x in enumerate(xs):
        tilt = 16 if (i + j) % 3 else -16
        f = SF(x, 0.14)
        kit.lathe("toggles", f"tg{j}{i}.nut", [(0.0105, 0.0), (0.0105, 0.004), (0.0075, 0.006), (0.0, 0.006)], 6, "galv",
                  xf=f, mult=0.3, facet=True, crease=0)
        kit.lathe("toggles", f"tg{j}{i}.lever", [(0.0055, 0.0), (0.0042, 0.02), (0.0065, 0.0245), (0.0042, 0.029), (0, 0.0305)],
                  8, "steel_bright", xf=mul(f, T(0, 0, 0.005), Rx(tilt)), mult=0.3)

# emergency stop mushroom
f = SF(0.0, 0.058)
kit.cyl("buttons", "estop.collar", 0.0285, 0.0, 0.010, 16, "black_steel", xf=f, mult=0.5, caps=(False, True))
kit.lathe("buttons", "estop.head", [(0.026, 0.010), (0.026, 0.018), (0.022, 0.028), (0.012, 0.0335), (0.0, 0.035)], 18, "lamp_red",
          xf=f, mult=0.5, crease=60, params={"wear": 0.1})

# breaker lamps on the mimic (green=closed / red=open)
for (x, v, mname) in ((-0.12 + 0.036, 0.2, "lamp_red"), (0.05 + 0.036, 0.2, "lamp_green"), (0.03 + 0.0, 0.40, "lamp_green")):
    kit.lamp("lamps", f"mimic{int(x*1000)}", SF(x, v), 0.0085, mname, segs=10)

# --------------------------------------------------------------- side panels
def side_outer(P):
    P.stencil("CD-3", 0.32, 0.93, 0.085)
    P.stencil("UNIT 3", 0.32, 0.82, 0.040, kind="cond")
    P.hazard(0.04, 0.02, P.w - 0.04, 0.10, 0.06)
    P.frame(0.04, 0.02, P.w - 0.04, 0.10, 0.0016, BLACK)
    for (x, y) in ((0.05, 0.2), (P.w - 0.05, 0.2), (0.05, 0.75), (P.w - 0.05, 0.75), (0.05, 0.5), (P.w - 0.05, 0.5)):
        P.rivet(x, y, 0.006)
    P.seam(0.05, 0.14, 0.05, 0.9)
poly = np.array(PROFILE)
for part, x0, key, outer in (("side_l", -XW - 0.025, "bottom", "bottom"), ("side_r", XW, "top", "top")):
    kit.prism(part, part, poly, 0.025, "grey_enamel", xf=side_matrix(x0),
              paint={outer: [side_outer]}, mult=1.1, wear=0.75, rust=0.3)

# ---------------------------------------------------------------- desk ledge
def ledge_top(P):
    # worn writing surface: pale rubbed patches and a ring mark
    P.circle(0.58, 0.07, 0.036, Ink((60, 66, 62), 0.4, 0.0, 0.49))
    P.circle(0.58, 0.07, 0.031, Ink((30, 34, 32), 0.45, 0.0, 0.5))
    for i in range(7):
        P.line([(0.2 + i * 0.01, 0.05), (0.25 + i * 0.012, 0.11)], 0.0012, Ink((58, 62, 60), 0.35, 0.0, 0.5))
kit.box("ledge", (-XW, -0.45, 0.735), (XW, -0.30, 0.76), "vinyl",
        faces={"top": {"paint": [ledge_top], "mult": 1.0}, "front": {"mat": "galv", "mult": 0.7}, "bottom": {"mult": 0.1},
               "left": {"mult": 0.1}, "right": {"mult": 0.1}, "back": {"mult": 0.1}}, wear=0.9, dust=1.0)

# front fascia with three door fronts
def fascia_art(P):
    n = 3; gap = 0.006; w = (P.w - 0.06 - gap * (n - 1)) / n
    for i in range(n):
        x0 = 0.03 + i * (w + gap)
        P.frame(x0, 0.03, x0 + w, P.h - 0.03, 0.003, DOWN(0.20))
        P.frame(x0 + 0.02, 0.05, x0 + w - 0.02, P.h - 0.05, 0.004, H_INK(0.58))
        P.rect(x0 + w / 2 - 0.12, 0.08, x0 + w / 2 + 0.12, 0.12, Ink((0, 0, 0), None, None, 0.30))
        for k in range(5):
            xx = x0 + w / 2 - 0.10 + k * 0.05
            P.rect(xx - 0.012, 0.085, xx + 0.012, 0.115, INK["recess"], r=0.004)
    P.stencil("CD-3", P.w * 0.5, 0.40, 0.035, kind="cond", track=0.15)
    P.text("KEEP CLOSED", P.w * 0.5 - 0.5, 0.40, 0.0145, WHITE, kind="cond")
    P.warning_triangle(P.w - 0.15, 0.37, 0.07)
kit.box("fascia", (-XW, -0.45, 0.14), (XW, -0.43, 0.735), "grey_enamel", skip=("bottom", "top"),
        faces={"front": {"paint": [fascia_art], "mult": 1.2}, "back": {"mult": 0.1}, "left": {"mult": 0.1}, "right": {"mult": 0.1}},
        wear=0.8, rust=0.5)
for i, xc in enumerate((-0.52, 0.0, 0.52)):
    kit.cyl("handles", f"h{i}.l", 0.008, 0.0, 0.018, 10, "galv", xf=mul(T(xc - 0.07, -0.45, 0.66), Rx(90)), mult=0.3, caps=(False, True))
    kit.cyl("handles", f"h{i}.r", 0.008, 0.0, 0.018, 10, "galv", xf=mul(T(xc + 0.07, -0.45, 0.66), Rx(90)), mult=0.3, caps=(False, True))
    kit.cyl("handles", f"h{i}.bar", 0.0075, -0.07, 0.07, 10, "galv", xf=mul(T(xc, -0.468, 0.66), Ry(90)), mult=0.4)
kit.cyl("handles", "lock", 0.011, 0.0, 0.007, 14, "brass", xf=mul(T(0.0, -0.45, 0.55), Rx(90)), mult=0.4, caps=(False, True))

# kick plate, back, and top ridge
kit.box("kick", (-XW, -0.37, 0.0), (XW, -0.35, 0.14), "black_steel", skip=("bottom", "top", "left", "right", "back"),
        faces={"front": {"mult": 0.7}}, wear=0.8, rust=0.3)
kit.box("back", (-XW, 0.43, 0.0), (XW, 0.45, 1.10), "grey_enamel", skip=("bottom", "top", "left", "right", "front"),
        faces={"back": {"mult": 0.3, "paint": [lambda P: [P.rivet(x, y, 0.006) for x in (0.05, P.w - 0.05) for y in (0.05, 0.55, 1.05)]]}},
        wear=0.7, rust=0.6)
def ridge_top(P):
    P.rect(0.15, 0.06, 0.45, 0.14, Ink((30, 34, 32), 0.45, 0.0, 0.54), r=0.004)
    P.text("NO ENTRY", 0.30, 0.10, 0.034, Ink((200, 196, 176), 0.5, 0.0, 0.58), kind="cond")
kit.box("ridge", (-XW, 0.12, 1.085), (XW, 0.45, 1.10), "grey_enamel", skip=("bottom", "front", "back"),
        faces={"top": {"paint": [ridge_top], "mult": 1.0}, "left": {"mult": 0.1}, "right": {"mult": 0.1}},
        wear=0.7, dust=1.0)

# ------------------------------------------------------ set dressing on the desk
def log_cover(P):
    P.rect(0, 0, P.w, P.h, Ink((92, 34, 30), 0.85, 0.0, 0.5))
    P.rect(0.0, 0.0, 0.018, P.h, Ink((40, 20, 18), 0.8, 0.0, 0.46))
    P.rect(0.04, 0.045, 0.17, 0.115, Ink((200, 192, 160), 0.85, 0.0, 0.54))
    P.text("SHIFT LOG", 0.105, 0.097, 0.0175, Ink((30, 28, 24), 0.8, 0.0, 0.45), kind="cond")
    P.text("UNIT 3 / 1986-", 0.105, 0.063, 0.0125, Ink((30, 28, 24), 0.8, 0.0, 0.45), kind="light")
def pages_art(P):
    P.rect(0, 0, P.w, P.h, Ink((196, 188, 156), 0.9, 0.0, 0.5))
    for k in range(1, int(P.h / 0.0016)):
        P.line([(0, k * 0.0016), (P.w, k * 0.0016)], 0.0004, Ink((140, 134, 112), 0.9, 0.0, 0.48))
kit.box("logbook", (-0.10, -0.07, 0.0), (0.10, 0.07, 0.024), "paper",
        xf=mul(T(0.30, -0.378, 0.76), Rz(-9)),
        faces={"top": {"paint": [log_cover], "mult": 2.2, "mat": "paper"},
               "front": {"paint": [pages_art], "mult": 1.0}, "back": {"paint": [pages_art], "mult": 0.4},
               "right": {"paint": [pages_art], "mult": 0.5}, "left": {"mult": 0.3}, "bottom": {"mult": 0.1}},
        wear=0.1, rust=0.0, dust=0.9, flood=None)
# pencil
kit.lathe("props", "pencil", [(0.0035, 0.0), (0.0035, 0.17), (0.001, 0.178)], 6, "safety_yellow",
          xf=mul(T(0.06, -0.33, 0.7635), Ry(90), Rz(35)), mult=0.4, facet=True, crease=0, params={"wear": 0.1})
# enamel mug
mug = [(0, 0), (0.034, 0), (0.037, 0.004), (0.037, 0.085), (0.0345, 0.0865), (0.0325, 0.085), (0.0325, 0.006), (0, 0.006)]
def mug_in(P):
    P.rect(0, 0, P.w, P.h, Ink((46, 30, 20), 0.7, 0.0, 0.5))
    P.ring(P.w / 2, P.h / 2, P.w / 2 * 0.8, 0.003, Ink((88, 58, 34), 0.5, 0.0, 0.52))
def mug_wall(P):
    P.rect(0, 0, P.w, 0.012, Ink((24, 40, 74), 0.35, 0.0, 0.5))
    P.rect(0, P.h - 0.012, P.w, P.h, Ink((24, 40, 74), 0.35, 0.0, 0.5))
    P.text("3", P.w * 0.25, P.h * 0.52, 0.03, Ink((24, 40, 74), 0.35, 0.0, 0.5), kind="sans")
kit.lathe("props", "mug", mug, 20, "enamel_cream", xf=T(-0.55, -0.375, 0.76), mult=1.2,
          paint={1: [mug_wall], 2: [mug_wall], 5: [mug_in], 6: [mug_in]}, crease=40,
          params={"wear": 0.9, "dust": 0.6, "flood": None})
hp = arc_path((0, 0, 0), 0.026, -70, 70, 8, plane="xz") + np.array([0.0345 - 0.0, 0, 0.0455])
kit.sweep("props", "mug.handle", hp, 0.0052, 8, "enamel_cream", xf=T(-0.55, -0.375, 0.76), mult=0.6, params={"flood": None})

kit.bake(os.path.join(ROOT, PID))
