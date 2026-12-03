"""junction_box_wall_a - wall mounted terminal box JB-07 (AUX 0.4 kV, unit 3), lid left ajar after the last service.
Wall prop: back face on y=0, front towards -Y, origin at bottom-centre of the back face.
Run: build_junction_box_wall_a.py <props_root>
"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mechkit import *    # noqa

PID = "junction_box_wall_a"
ROOT = sys.argv[1] if len(sys.argv) > 1 else ROOT_DEFAULT
kit = MKit(PID, seed=307, flood_h=None, zoff=1.35)

BW, BD, BH = 0.20, 0.16, 0.50          # half width, depth, height of the can
OPEN = 9.0                             # lid opening angle (deg)
GREY = "grey_enamel"

# ------------------------------------------------------------------ can
def can_side(P):
    for k in range(3):
        P.rivet(P.w * 0.5, 0.08 + k * 0.17, 0.004)
kit.box("can", (-BW, -BD, 0.0), (BW, 0.0, BH), GREY, skip=("back", "front"), wear=0.6, rust=0.5, dust=0.9, streak=0.9,
        faces={"left": {"mult": 0.5, "paint": [can_side]}, "right": {"mult": 0.5, "paint": [can_side]},
               "top": {"mult": 0.6}, "bottom": {"mult": 0.4}})
# front rim (lip the lid closes against) and a gasket
for nm, lo, hi in (("rimL", (-BW - 0.006, -BD - 0.012, 0.0), (-BW + 0.012, -BD, BH)), ("rimR", (BW - 0.012, -BD - 0.012, 0.0), (BW + 0.006, -BD, BH)),
                   ("rimT", (-BW + 0.012, -BD - 0.012, BH - 0.012), (BW - 0.012, -BD, BH)), ("rimB", (-BW + 0.012, -BD - 0.012, 0.0), (BW - 0.012, -BD, 0.012))):
    kit.box("can", lo, hi, GREY, name=nm, wear=0.6, rust=0.5, mult=0.5, faces={"back": {"mult": 0.1}})
# interior back (visible through the open lid): bare galvanised mounting plate
kit.box("inside", (-BW + 0.012, -0.006, 0.012), (BW - 0.012, -0.002, BH - 0.012), "galv", name="backplate", skip=("back", "left", "right", "top", "bottom"),
        faces={"front": {"mult": 0.9}}, wear=0.0, rust=0.4)

# mounting ears with anchor bolts
for k, (x, z) in enumerate(((-1, 0.06), (1, 0.06), (-1, 0.44), (1, 0.44))):
    def ear_art(P):
        P.circle(P.w / 2, P.h / 2, 0.0095, INK["recess"])
    kit.box("ears", (x * (BW + 0.006) - 0.022 if x < 0 else x * (BW + 0.006), -0.005, z - 0.025),
            (x * (BW + 0.006) if x < 0 else x * (BW + 0.006) + 0.022, 0.0, z + 0.025), GREY, name=f"ear{k}",
            faces={"front": {"mult": 1.4}, "back": {"mult": 0.1}, "left": {"mult": 0.2}, "right": {"mult": 0.2}, "top": {"mult": 0.2}, "bottom": {"mult": 0.2}},
            wear=0.6, rust=0.6)
    kit.hexbolt("ears", f"anchor{k}", front(x * (BW + 0.017), z, -0.005), 0.015, 0.008, "zinc", mult=0.3, rust=0.9)

# ------------------------------------------------------------------ terminals, wiring
kit.box("rail", (-0.155, -0.0135, 0.255), (0.155, -0.0035, 0.285), "galv", name="din", mult=0.5, faces={"back": {"mult": 0.1}}, rust=0.3)
tcols = ["enamel_cream"] * 4 + ["blue_enamel"] + ["safety_yellow"] + ["enamel_cream"] * 3 + ["bakelite"] * 2
for i in range(11):
    x = -0.145 + i * 0.0275
    m = tcols[i]

    def tb(P, i=i, m=m):
        P.rect(P.w * 0.3, P.h * 0.62, P.w * 0.7, P.h * 0.78, Ink((24, 24, 24), 0.5, 0.0, 0.3))
        P.text(str(i + 1), P.w / 2, P.h * 0.38, P.h * 0.15, Ink((30, 30, 30), 0.5, 0.0, 0.5) if m != "bakelite" else WHITE, kind="cond")
    kit.box("terminals", (x - 0.0105, -0.052, 0.225), (x + 0.0105, -0.012, 0.315), m, name=f"tb{i}",
            skip=("back", "bottom", "top"), wear=0.0, rust=0.0, dust=0.8,
            faces={"front": {"mult": 3.0, "paint": [tb]}, "left": {"mult": 0.3}, "right": {"mult": 0.3}})
# earth stripe on the yellow block
kit.box("terminals", (-0.145 + 5 * 0.0275 - 0.0108, -0.0525, 0.262), (-0.145 + 5 * 0.0275 + 0.0108, -0.0521, 0.278), "lamp_green", name="earthstripe",
        skip=("back", "bottom", "top", "left", "right"), faces={"front": {"mult": 0.3}}, wear=0, rust=0)
GX = (-0.10, 0.0, 0.10)
wire_cols = ["cable_black", "cable_brown", "cable_grey", "blue_enamel", "cable_black", "cable_brown", "cable_grey"]
for k in range(7):
    xt = -0.145 + (k + 1) * 0.0275 * 1.3 - 0.02
    xg = GX[k % 2]
    pts = [(xt, -0.03, 0.225), (xt, -0.034, 0.17), (xg + (k - 3) * 0.004, -0.08, 0.07), (xg + (k - 3) * 0.004, -0.08, 0.002)]
    kit.tube("wires", f"wire{k}", pts, 0.0032, wire_cols[k], segs=5, fillet=0.03, mult=0.4, caps=False)

# ------------------------------------------------------------------ gland plate + cables
kit.box("glandplate", (-0.18, -0.14, -0.006), (0.18, -0.02, 0.0), "galv", name="plate", wear=0.0, rust=0.4, dust=0.6,
        faces={"bottom": {"mult": 0.8}, "front": {"mult": 0.3}, "left": {"mult": 0.2}, "right": {"mult": 0.2}, "back": {"mult": 0.2}, "top": {"mult": 0.1}})
for k, x in enumerate(GX):
    xf = mul(T(x, -0.08, -0.006), Rx(180))
    kit.gland("glands", f"gland{k}", xf, r=0.0125)
# armoured cable 1 (black, bends toward the wall side), cable 2 (grey control cable); third gland has a blanking plug
cb1 = fillet_path([(-0.10, -0.08, -0.03), (-0.10, -0.08, -0.17), (-0.10, -0.03, -0.17), (-0.10, -0.03, -0.30)], 0.06, 6)
kit.sweep("cables", "cab1", cb1, 0.012, 10, "cable_black", mult=0.7, caps=True)
cb2 = fillet_path([(0.0, -0.08, -0.03), (0.0, -0.08, -0.12), (0.07, -0.08, -0.12), (0.22, -0.08, -0.12)], 0.05, 6)
kit.sweep("cables", "cab2", cb2, 0.0085, 9, "cable_grey", mult=0.7, caps=True)
kit.cyl("glands", "plug", 0.0115, -0.026, -0.006, 12, "black_steel", xf=T(0.10, -0.08, 0), mult=0.4, caps=(True, False))

# ------------------------------------------------------------------ conduit into the wall from the top
cp = fillet_path([(0.12, -0.09, BH), (0.12, -0.09, BH + 0.13), (0.12, -0.0, BH + 0.13)], 0.045, 6)
kit.sweep("conduit", "conduit", cp, 0.0105, 12, "galv", mult=0.6, caps=False, rust=0.5)
kit.hexbolt("conduit", "locknut", T(0.12, -0.09, BH), 0.036, 0.010, "zinc", mult=0.5)
kit.cyl("conduit", "wallcollar", 0.021, -0.02, 0.0, 14, "galv", xf=mul(T(0.12, 0.0, BH + 0.13), Rx(90)), mult=0.4, caps=(False, True))

# ------------------------------------------------------------------ lid (hinged left, ajar)
LW = 2 * BW
LZ0, LZ1 = 0.0, BH
LT = 0.022


def lid_art(P):
    P.frame(0.02, 0.02, P.w - 0.02, P.h - 0.02, 0.0035, H_INK(0.62))
    P.stencil("JB-07", P.w * 0.5, P.h * 0.82, 0.075, kind="sans")
    # warning triangle + earth mark
    P.warning_triangle(0.075, 0.115, 0.055)
    P.text("0.4 kV", 0.075, 0.062, 0.016, WHITE, kind="cond")
    P.text("IP54", P.w - 0.07, 0.085, 0.020, INK["stencil"], kind="cond")
    # moisture streak under the top seal, hand scribble
    P.text("chk 03.22", P.w * 0.72, 0.43, 0.018, Ink((200, 196, 176), 0.5, 0.0, 0.5), kind="light", rot=-4)

lid_xf = mul(T(-BW, -BD - 0.012, 0), Rz(-OPEN))
kit.box("lid", (0.0, -LT, LZ0), (LW, 0.0, LZ1), GREY, xf=lid_xf, wear=0.65, rust=0.45, dust=1.0, streak=1.0,
        faces={"front": {"paint": [lid_art], "mult": 1.7, "ao_edge": 0.015}, "back": {"mult": 0.4}, "left": {"mult": 0.2},
               "right": {"mult": 0.2}, "top": {"mult": 0.3}, "bottom": {"mult": 0.2}})
# label plate
kit.plate("lid", "plate_jb", 0.0, 0.0, 0.14, 0.05, 0.0, [("JB-07", 0.70, 0.40, "sans"), ("AUX 0.4 kV  UNIT 3", 0.26, 0.24, "cond")],
          mat="ivory", xf=mul(lid_xf, T(0.20, -LT, 0.35)), mult=3.2)
for k, (x, z) in enumerate(((0.025, 0.025), (LW - 0.025, 0.025), (0.025, BH - 0.025), (LW - 0.025, BH - 0.025))):
    kit.hexbolt("lid", f"screw{k}", mul(lid_xf, T(x, -LT, z), Rx(90)), 0.014, 0.008, "zinc", mult=0.3, rust=0.9)
# hinge barrels
for k, z in enumerate((0.06, 0.44)):
    kit.cyl("lid", f"hinge{k}", 0.009, z - 0.045, z + 0.045, 12, "galv", xf=mul(lid_xf, T(0.0, -0.009, 0)), mult=0.4)
# hasp / wing latch on the free edge, padlock eye
kit.box("lid", (-0.012, -0.004, -0.02), (0.012, 0.0, 0.02), "galv", name="hasp", xf=mul(lid_xf, T(LW - 0.012, -LT, 0.25)), mult=0.4)
kit.cyl("lid", "hasp_eye", 0.009, 0.0, 0.012, 10, "zinc", xf=mul(lid_xf, T(LW - 0.012, -LT, 0.25), Rx(90)), mult=0.3, caps=(False, True))

kit.bake(os.path.join(ROOT, PID))
