"""gate_valve_dn300 - DN300 PN10 pipe spool with bolted rising-stem gate valve (SPILLWAY aux cooling water line).
Pipe axis along X, centre-line 0.30 m above the floor.  Run: build_gate_valve_dn300.py <props_root>
"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from propkit import *   # noqa

PID = "gate_valve_dn300"
ROOT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/hoplite/workspace/advantage/assets/props"
kit = Kit(PID, seed=53, flood_h=0.26)

H_INK = lambda h: Ink(None, None, None, h)
WHITE, BLACK = INK["white"], INK["black"]
ZC = 0.30
RP = 0.162           # pipe outer radius (DN300: OD 324)
RO = 0.2225          # flange outer radius (OD 445)
RBC = 0.20           # bolt circle radius (PCD 400)
RIN = 0.150          # bore
TF = 0.032           # flange thickness
NB = 12
SEGS = 32
XJ = 0.20            # joint plane x
XE = 0.60            # spool end x
XROT = lambda x: mul(T(x, 0, ZC), Ry(90))      # local +Z -> +X
XROTN = lambda x: mul(T(x, 0, ZC), Ry(-90))    # local +Z -> -X

# ----------------------------------------------------------------- pipe stubs
def pipe_art_factory(vc_frac):
    def art(P):
        # stencilled line label, flow arrow and a colour band; text runs along the pipe (chart v)
        ux = P.w * 0.75
        vc = P.h * vc_frac
        P.stencil("DN300 PN10", ux - 0.032, vc, 0.021, rot=90, kind="cond")
        P.stencil("AUX COOLING", ux + 0.004, vc, 0.015, rot=90, kind="cond")
        # flow arrow (points along +x), below the text line
        P.rect(ux + 0.045, vc - 0.04, ux + 0.057, vc + 0.03, INK["stencil"])
        P.poly([(ux + 0.032, vc + 0.03), (ux + 0.07, vc + 0.03), (ux + 0.051, vc + 0.065)], INK["stencil"])
        # colour band
        P.rect(0, P.h * 0.90, P.w, P.h * 0.96, Ink((214, 170, 34), 0.5, 0.0, 0.54))
        P.rect(0, P.h * 0.92, P.w, P.h * 0.94, Ink((26, 60, 36), 0.5, 0.0, 0.52))
    return art


def pipe_seg(name, x0, x1, vc_frac):
    prof = [(RP, 0.0), (RP, x1 - x0)]
    kit.lathe("pipe", name, prof, SEGS + 8, "reseda", xf=XROT(x0), mult=1.3, wear=0.4, rust=0.5,
              paint={0: [pipe_art_factory(vc_frac)]})


pipe_seg("pipeL", -XE + TF + 0.036, -XJ - TF - 0.036, 0.62)
pipe_seg("pipeR", XJ + TF + 0.036, XE - TF - 0.036, 0.36)

# weld beads
for k, x in enumerate((-0.455, 0.455)):
    ring = arc_path((0, 0, 0), RP + 0.002, 0, 360, 28, plane="yz")[:-1]
    kit.sweep("pipe", f"weld{k}", ring, 0.0048, 6, "reseda", xf=T(x, 0, ZC), closed=True, mult=0.3, wear=0.5, rust=0.8)


# --------------------------------------------------------------------- flanges
def holes_art(P):
    # bolt holes drawn on the blank end-flange face (disc chart centred at (w/2,h/2))
    cx, cy = P.w / 2, P.h / 2
    for k in range(NB):
        a = 2 * math.pi * k / NB
        P.circle(cx + RBC * math.cos(a), cy + RBC * math.sin(a), 0.011, INK["recess"])
    P.ring(cx, cy, RIN + 0.0005, 0.0015, Ink((40, 44, 44), 0.4, 0.8, 0.45))


def flange(name, xf, mat, hub=True, face_art=None, ro=RO):
    if hub:
        prof = [(RIN, 0.0), (ro, 0.0), (ro, TF), (0.20, TF), (0.176, TF + 0.030), (RP, TF + 0.036)]
    else:
        prof = [(RIN, 0.0), (ro, 0.0), (ro, TF), (0.175, TF)]
    kit.lathe("flanges", name, prof, SEGS, mat, xf=xf, mult=0.9, paint={0: [face_art]} if face_art else {},
              wear=0.5, rust=0.6)


# blank open ends (bore shown as dark recess)
flange("endL", XROT(-XE), "reseda", face_art=holes_art)
flange("endR", XROTN(XE), "reseda", face_art=holes_art)
for nm, xf in (("L", XROT(-XE)), ("R", XROTN(XE))):
    kit.lathe("flanges", f"bore{nm}", [(0.0, 0.12), (RIN, 0.12), (RIN, 0.0)], SEGS, "black_steel", xf=xf, mult=0.3,
              params={"wear": 0.0, "rust": 0.0, "flood": None})
# pipe-side joint flanges (face toward the valve)
flange("jointL", XROTN(-XJ), "reseda")
flange("jointR", XROT(XJ), "reseda")
# valve-side flanges (cast, red-oxide primer coat)
flange("valveL", XROT(-XJ), "primer_red", hub=False, ro=RO)
flange("valveR", XROTN(XJ), "primer_red", hub=False, ro=RO)

# --------------------------------------------------------------- valve body
def body_art(P):
    P.stencil("DN300", P.w * 0.5, P.h * 0.5, 0.045, rot=90, kind="cond")
    P.text("PN10", P.w * 0.5 + 0.06, P.h * 0.5, 0.034, INK["stencil"], rot=90, kind="cond")
kit.lathe("valve", "body", [(0.175, 0.0), (0.175, 2 * (XJ - TF))], 36, "primer_red", xf=XROT(-(XJ - TF)), mult=1.0,
          wear=0.6, rust=0.9, paint={0: [body_art]})
shoulder = [(0.172, ZC + 0.10), (0.166, ZC + 0.14), (0.150, ZC + 0.18), (0.128, ZC + 0.205), (0.122, ZC + 0.222)]
kit.lathe("valve", "shoulder", shoulder, 36, "primer_red", crease=60, mult=0.8, wear=0.6, rust=0.9)
# bonnet flange and bolts
ZB = ZC + 0.222
kit.lathe("valve", "bonnet_flange", [(0.122, ZB), (0.168, ZB), (0.168, ZB + 0.030), (0.122, ZB + 0.030)], 32, "primer_red",
          mult=0.7, wear=0.6, rust=0.8)
for k in range(8):
    a = math.radians(22.5 + 45 * k)
    kit.hexbolt("valve", f"bb{k}", T(0.14 * math.cos(a), 0.14 * math.sin(a), ZB + 0.030), 0.024, 0.014, "zinc", mult=0.3, rust=0.9)
ZK = ZB + 0.030
kit.lathe("valve", "bonnet", [(0.112, ZK), (0.108, ZK + 0.07), (0.092, ZK + 0.092), (0.058, ZK + 0.108), (0.054, ZK + 0.13),
                              (0.040, ZK + 0.135), (0.0, ZK + 0.135)], 28, "primer_red", crease=50, mult=0.8, wear=0.6, rust=0.8)

# yoke
ZY0 = ZK + 0.095
ZY1 = 0.93
for sgn in (-1, 1):
    kit.cyl("yoke", f"pillar{sgn}", 0.0185, ZY0, ZY1, 12, "primer_red", xf=T(sgn * 0.088, 0, 0), mult=0.5, caps=(False, True),
            wear=0.6, rust=0.8)
kit.box("yoke", (-0.125, -0.04, ZY1), (0.125, 0.04, ZY1 + 0.05), "primer_red", mult=0.6, wear=0.6, rust=0.8,
        faces={"back": {"mult": 0.2}, "left": {"mult": 0.2}, "right": {"mult": 0.2}, "bottom": {"mult": 0.3}})
kit.lathe("yoke", "nut_housing", [(0.040, ZY1 + 0.05), (0.036, ZY1 + 0.08), (0.030, ZY1 + 0.084), (0.0, ZY1 + 0.084)], 20, "black_steel",
          mult=0.5, crease=60)
kit.box("yoke", (-0.095, -0.043, ZY1 + 0.005), (0.095, -0.040, ZY1 + 0.045), "brass", name="valve_plate",
        faces={"front": {"paint": [lambda P: (
            P.rect(0, 0, P.w, P.h, Ink((172, 132, 64), 0.4, 1.0, 0.56)),
            P.text("GATE VALVE  DN300  PN10", P.w / 2, P.h * 0.68, P.h * 0.25, Ink((30, 22, 10), 0.6, 0.0, 0.42), kind="cond"),
            P.text("No 3-114   1964", P.w / 2, P.h * 0.28, P.h * 0.25, Ink((30, 22, 10), 0.6, 0.0, 0.42), kind="cond"),
            P.screw(0.008, P.h / 2, 0.003), P.screw(P.w - 0.008, P.h / 2, 0.003))], "mult": 4.0},
               "back": {"mult": 0.1}, "left": {"mult": 0.1}, "right": {"mult": 0.1}, "top": {"mult": 0.1}, "bottom": {"mult": 0.1}},
        wear=0.0, rust=0.0)

# stem, handwheel
ZW = 1.07


def stem_art(P):
    # thread lines (drawn once along the visible length) and a yellow position band
    P.rect(0, 0, P.w, P.h, Ink((112, 110, 102), 0.5, 1.0, 0.5))
    y = 0.01
    while y < P.h - 0.01:
        P.line([(0, y), (P.w, y + 0.003)], 0.0011, Ink((40, 42, 42), 0.6, 1.0, 0.36))
        y += 0.0052
    P.rect(0, P.h * 0.52, P.w, P.h * 0.57, Ink((214, 170, 34), 0.5, 0.0, 0.56))


kit.lathe("stem", "stem", [(0.0155, ZK + 0.12), (0.0155, 1.285), (0.0125, 1.295), (0.0, 1.295)], 14, "zinc",
          mult=1.4, paint={0: [stem_art]}, wear=0.0, rust=0.3)
kit.hexbolt("stem", "stemnut", T(0, 0, 1.275), 0.030, 0.022, "zinc", mult=0.4, rust=0.5)
kit.lathe("handwheel", "hub", [(0.036, ZW - 0.012), (0.036, ZW + 0.05), (0.026, ZW + 0.062), (0.0, ZW + 0.062)], 20, "cast_iron",
          mult=0.5, crease=60)
rim = arc_path((0, 0, ZW + 0.018), 0.19, 0, 360, 40, plane="xy")[:-1]
kit.sweep("handwheel", "rim", rim, 0.0125, 10, "cast_iron", closed=True, mult=1.0, wear=0.0, rust=0.6)
for k in range(6):
    kit.cyl("handwheel", f"spoke{k}", 0.0105, 0.04, 0.185, 8, "cast_iron",
            xf=mul(Rz(60 * k + 15), T(0, 0, ZW + 0.024), Ry(90)), mult=0.3, caps=(True, True), wear=0.0, rust=0.5)

# ---------------------------------------------------------------- bolts on the joints
def joint_bolts(sign):
    xf_ = sign * XJ
    for k in range(NB):
        a = 2 * math.pi * (k + 0.5) / NB
        yb, zb = RBC * math.cos(a), ZC + RBC * math.sin(a)
        # head on the pipe-flange back, nut on the valve-flange back
        x_head = xf_ + sign * (-1) * 0.0
        head_x = sign * (XJ + TF)           # outer side of the pipe flange
        nut_x = sign * (XJ - TF)            # outer side of the valve flange (towards the body)
        # axis: heads point away from the valve (outwards in |x|), nuts into the body side
        mh = Ry(90) if sign > 0 else Ry(-90)
        mn = Ry(-90) if sign > 0 else Ry(90)
        kit.hexbolt("bolts", f"j{sign}h{k}", mul(T(head_x, yb, zb), mh), 0.032, 0.0155, "zinc", mult=0.25, rust=0.7)
        kit.hexbolt("bolts", f"j{sign}n{k}", mul(T(nut_x, yb, zb), mn), 0.032, 0.0185, "zinc", mult=0.25, rust=0.7)


joint_bolts(-1)
joint_bolts(1)

# ------------------------------------------------------------------- supports
SUPP_X = (-0.50, 0.50)
rr = RP + 0.006
arc_pts = [(y, ZC - math.sqrt(rr ** 2 - y ** 2)) for y in np.linspace(0.15, -0.15, 12)]
gusset = np.array([(-0.15, 0.02), (0.15, 0.02)] + arc_pts)
gm = np.eye(4); gm[:3, :3] = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float)
for i, xs in enumerate(SUPP_X):
    kit.box("supports", (xs - 0.13, -0.22, 0.0), (xs + 0.13, 0.22, 0.02), "black_steel", name=f"base{i}",
            faces={"top": {"mult": 0.7}, "front": {"mult": 0.3}, "back": {"mult": 0.2}, "left": {"mult": 0.2}, "right": {"mult": 0.2},
                   "bottom": {"mult": 0.1}}, wear=0.6, rust=0.9)
    for dx in (-0.07, 0.055):
        m = gm.copy(); m[0, 3] = xs + dx
        kit.prism("supports", f"gusset{i}{dx}", gusset, 0.015, "black_steel", xf=m, mult=0.6, wear=0.6, rust=0.9)
    strap = np.concatenate([[(xs, rr + 0.003, 0.05), (xs, rr + 0.003, ZC)] , arc_path((xs, 0, ZC), rr + 0.003, 0, 180, 14, plane="yz")[1:-1],
                            [(xs, -(rr + 0.003), ZC), (xs, -(rr + 0.003), 0.05)]])
    kit.sweep("supports", f"strap{i}", strap, 0.006, 8, "galv", mult=0.4, rust=0.4)
    for sy in (-1, 1):
        kit.hexbolt("supports", f"anchor{i}{sy}", T(xs, sy * (rr + 0.003), 0.05), 0.019, 0.012, "zinc", mult=0.25, rust=0.7)
    for (ax, ay) in ((xs - 0.1, -0.18), (xs + 0.1, -0.18), (xs - 0.1, 0.18), (xs + 0.1, 0.18)):
        kit.hexbolt("supports", f"abolt{i}{ax:.2f}{ay}", T(ax, ay, 0.02), 0.019, 0.010, "zinc", mult=0.25, rust=0.8)

kit.bake(os.path.join(ROOT, PID))
