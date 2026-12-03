"""workbench_steel_a - heavy steel workshop bench, worn plank top, bench vise, drawer unit (top drawer open), parts shelf.
Run: /tmp/venv/bin/python build_workbench_steel_a.py [props_root]
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furnkit import *   # noqa

PID = "workbench_steel_a"
kit = Kit(PID, seed=71, flood_h=0.30)
grime_mat("vise_blue", (62, 84, 96), primer=(80, 60, 54), wear=0.7, rust=0.5, tex="cast")
G = grain
TOPG = dict(light=(160, 118, 70), dark=(84, 56, 32), contrast=1.3)
BLACK = Ink((18, 15, 12), 0.9, 0.0, 0.3)

# ------------------------------------------------------------------ frame
for i, (x, y) in enumerate(((-0.95, -0.35), (0.95, -0.35), (-0.95, 0.35), (0.95, 0.35))):
    fbox(kit, "frame", (x - 0.025, y - 0.025, 0.02), (x + 0.025, y + 0.025, 0.85), "steel_olive", name=f"leg{i}",
         skip=("top", "bottom"), rust=0.5 + 0.1 * (i % 2), wear=0.6)
    kit.cyl("frame", f"pad{i}", 0.04, 0.0, 0.02, 10, "rubber", xf=T(x, y, 0), mult=0.2, params={"wear": 0.0})
# aprons + lower rails
fbox(kit, "frame", (-0.925, -0.375, 0.76), (0.925, -0.33, 0.85), "steel_olive", name="apron_f", wear=0.6)
fbox(kit, "frame", (-0.925, 0.33, 0.76), (0.925, 0.375, 0.85), "steel_olive", name="apron_b", wear=0.6)
for sx in (-1, 1):
    fbox(kit, "frame", (sx * 0.95 - 0.02, -0.33, 0.76), (sx * 0.95 + 0.02, 0.33, 0.85), "steel_olive", name=f"apron_s{sx}")
    fbox(kit, "frame", (sx * 0.95 - 0.015, -0.33, 0.17), (sx * 0.95 + 0.015, 0.33, 0.20), "steel_olive", name=f"rail_s{sx}")
fbox(kit, "frame", (-0.925, -0.36, 0.17), (0.43, -0.33, 0.20), "steel_olive", name="rail_f", rust=0.7)
fbox(kit, "frame", (-0.925, 0.33, 0.17), (0.43, 0.36, 0.20), "steel_olive", name="rail_b", rust=0.7)
# gussets at the leg tops (bolted, one with a weld-repair bead)
for i, (x, poly) in enumerate(((-0.925, [(0, 0), (0.09, 0), (0, 0.09)]), (0.925, [(0, 0), (0, 0.09), (-0.09, 0)]))):
    kit.prism("frame", f"gus{i}", np.array(poly, float), 0.006, "steel_olive", xf=mul(T(x, -0.375, 0.67), Rx(90)), mult=0.4, wear=0.7)
    s = 1 if i == 0 else -1
    for j, (dx, dz) in enumerate(((0.015, 0.015), (0.015, 0.06), (0.06, 0.015))):
        kit.hexbolt("frame", f"gb{i}{j}", mul(T(x + s * dx, -0.381, 0.67 + dz), Rx(90)), 0.012, 0.007, "zinc", rust=0.4)

# ------------------------------------------------------------------ top (planks, oil, saw kerfs)
def kerfs(P):
    for k, x in enumerate((1.18, 1.27, 1.33)):
        P.line([(x, 0.42), (x + 0.004 * k, 0.77)], 0.0016, BLACK)


top_paint = {
    "top": [G("u", **TOPG, plank=6, salt=2, rough=0.62, knots=3),
            stain(0.55, 0.4, 0.22, 0.11, (28, 22, 16), 0.85, 5, rough=0.22),
            stain(1.52, 0.55, 0.12, 0.06, (36, 28, 20), 0.7, 6, rough=0.25),
            stain(0.2, 0.2, 0.06, 0.05, (22, 18, 14), 0.8, 7, rough=0.3),
            stain(1.7, 0.2, 0.04, 0.03, (14, 12, 10), 0.9, 8),
            rub(0.1, 0.0, 0.35, 0.8, 0.35, 9, (190, 150, 104)),
            rub(0.9, 0.0, 1.9, 0.14, 0.3, 4, (190, 150, 104)), kerfs],
    "front": [G("u", **{**TOPG, "contrast": 0.8}, salt=3)], "back": [G("u", **TOPG, salt=4)],
    "left": [G("v", **TOPG, salt=5, ring=0.008)], "right": [G("v", **TOPG, salt=6, ring=0.008)],
}
fbox(kit, "top", (-1.0, -0.40, 0.85), (1.0, 0.40, 0.90), "ash_bench", name="top", paint=top_paint,
     fm={"top": {"mult": 1.0}}, wear=0.38, dust=0.2)
# a steel edge strip along the front
fbox(kit, "top", (-0.98, -0.405, 0.862), (0.98, -0.40, 0.89), "steel_grey", name="edgestrip", wear=0.5, base=0.6)

# ------------------------------------------------------------------ drawer unit
X0, X1 = 0.435, 0.92
YF, YB = -0.34, 0.34
for nm, lo, hi in (("side_l", (X0 - 0.01, YF, 0.12), (X0 + 0.005, YB, 0.76)), ("side_r", (X1 - 0.005, YF, 0.12), (X1 + 0.01, YB, 0.76)),
                   ("back", (X0, YB - 0.015, 0.12), (X1, YB, 0.76)), ("floor", (X0, YF, 0.12), (X1, YB, 0.135)),
                   ("mid", (X0, YF, 0.565), (X1, YB, 0.58))):
    pn = {"left": [lambda P: (P.stencil("WS-07", P.w * 0.5, P.h * 0.62, 0.05, kind="cond"),
                              P.stencil("SHOP 2", P.w * 0.5, P.h * 0.48, 0.028, kind="cond"),
                              P.hazard(0.05, 0.05, P.w - 0.05, 0.10, 0.04),
                              stain(0.2, 0.3, 0.1, 0.12, (30, 24, 18), 0.4, 5, rough=0.4)(P))]} if nm == "side_l" else None
    fbox(kit, "carcass", lo, hi, "steel_olive", name=nm, wear=0.6, rust=0.6, paint=pn, fm={"left": {"mult": 0.9}} if nm == "side_l" else None)


def drawer_front(label, salt):
    def art(P):
        w, h = P.w, P.h
        P.frame(0.012, 0.012, w - 0.012, h - 0.012, 0.003, Ink(None, None, None, 0.58))
        cx = w / 2
        P.rect(cx - 0.05, h - 0.045, cx + 0.05, h - 0.02, Ink((60, 64, 60), 0.5, 0.6, 0.6))
        P.rect(cx - 0.045, h - 0.041, cx + 0.045, h - 0.024, Ink((204, 196, 164), 0.9, 0.0, 0.48))
        P.text(label, cx, h - 0.0325, 0.0085, Ink((40, 40, 90), 0.8, 0.0, 0.46), kind="light")
    return art


def handle_bar(z, nm):
    for sx in (-0.17, 0.17):
        kit.cyl("handles", f"{nm}.post", 0.006, 0.0, 0.03, 8, "zinc", xf=mul(T((X0 + X1) / 2 + sx, YF - 0.012, z), Rx(90)), mult=0.2, caps=(False, True))
    tube(kit, "handles", f"{nm}.bar", ((X0 + X1) / 2 - 0.17, YF - 0.04, z), ((X0 + X1) / 2 + 0.17, YF - 0.04, z), 0.0085, "zinc", segs=8, mult=0.4, rust=0.5)


fbox(kit, "drawers", (X0, YF - 0.018, 0.14), (X1, YF + 0.002, 0.355), "steel_olive", name="dr3", base=1.0, wear=0.8,
     paint={"front": [drawer_front("LATHE TOOLS", 1), dirt_floor(0.5, 0.2, (54, 46, 36), 3), rub(0.17, 0.14, 0.32, 0.2, 0.5, 4, (150, 150, 140))]})
fbox(kit, "drawers", (X0, YF - 0.018, 0.36), (X1, YF + 0.002, 0.56), "steel_olive", name="dr2", base=1.0, wear=0.8,
     paint={"front": [drawer_front("FASTENERS", 2), rub(0.17, 0.12, 0.32, 0.17, 0.5, 5, (150, 150, 140))]})
handle_bar(0.30, "h3"); handle_bar(0.50, "h2")
# top drawer pulled out 0.24 m
DY = 0.24
fbox(kit, "drawers", (X0, YF - 0.018 - DY, 0.585), (X1, YF + 0.002 - DY, 0.755), "steel_olive", name="dr1", wear=0.8,
     paint={"front": [drawer_front("MEASURING", 3), rub(0.17, 0.1, 0.32, 0.15, 0.5, 6, (150, 150, 140))]})
handle_bar(0.67, "h1")
for sx, nm in ((X0 + 0.012, "tl"), (X1 - 0.022, "tr")):
    pass
fbox(kit, "drawers", (X0 + 0.012, YF - DY, 0.585), (X0 + 0.02, YB - 0.02, 0.665), "galv", name="tray_l", wear=0.0, rust=0.3)
fbox(kit, "drawers", (X1 - 0.02, YF - DY, 0.585), (X1 - 0.012, YB - 0.02, 0.665), "galv", name="tray_r", wear=0.0, rust=0.3)
fbox(kit, "drawers", (X0 + 0.02, YF - DY, 0.585), (X1 - 0.02, YF + 0.0 - DY + 0.45, 0.592), "galv", name="tray_fl", wear=0.0, rust=0.3,
     paint={"top": [stain(0.2, 0.2, 0.1, 0.08, (30, 24, 18), 0.8, 3, rough=0.2)]})
fbox(kit, "drawers", (X0 + 0.02, YF - DY + 0.45 - 0.012, 0.585), (X1 - 0.02, YF - DY + 0.45, 0.665), "galv", name="tray_bk", wear=0.0)
# contents of the open drawer: two spanners, a feeler-gauge fan, a tin of grease
for i, (x, y, ang, L) in enumerate(((0.55, -0.50, 15, 0.17), (0.64, -0.52, -8, 0.20))):
    M = mul(T(x, y, 0.5925), Rz(ang))
    fbox(kit, "tools", (0, -0.009, 0), (L, 0.009, 0.005), "steel_bright", name=f"sp{i}", xf=M, base=0.5, wear=0.0, rust=0.1)
    kit.hexbolt("tools", f"sp{i}h0", mul(M, T(0.0, 0, 0.005)), 0.026, 0.004, "steel_bright", rust=0.1)
    kit.hexbolt("tools", f"sp{i}h1", mul(M, T(L, 0, 0.005)), 0.020, 0.004, "steel_bright", rust=0.1)
kit.cyl("tools", "tin", 0.035, 0.0, 0.03, 16, "enamel_cream", xf=T(0.82, -0.50, 0.5925), mult=0.5, wear=0.5)
kit.cyl("tools", "tinlid", 0.033, 0.03, 0.034, 16, "galv", xf=T(0.82, -0.50, 0.5925), mult=0.3, caps=(True, True))
fbox(kit, "tools", (0.75, -0.40, 0.5925), (0.80, -0.34, 0.6025), "card", name="matchbox", base=0.5)

# ------------------------------------------------------------------ vise (cast, blue-grey, fixed jaw at the bench edge)
VM = "vise_blue"
fbox(kit, "vise", (-0.88, -0.435, 0.90), (-0.72, -0.20, 0.945), VM, name="vbase", wear=0.8, rust=0.5)
fbox(kit, "vise", (-0.88, -0.435, 0.945), (-0.72, -0.395, 1.005), VM, name="fjaw", wear=0.8, rust=0.5,
     paint={"front": [lambda P: [P.line([(0.012, 0.005 + k * 0.004), (P.w - 0.012, 0.005 + k * 0.004)], 0.0009, Ink((20, 20, 20), 0.7, 0.5, 0.35))
                                 for k in range(int((P.h - 0.01) / 0.004))]]})
fbox(kit, "vise", (-0.872, -0.5, 0.93), (-0.728, -0.46, 1.0), VM, name="mjaw", wear=0.8, rust=0.5,
     paint={"back": [lambda P: [P.line([(0.012, 0.005 + k * 0.004), (P.w - 0.012, 0.005 + k * 0.004)], 0.0009, Ink((20, 20, 20), 0.7, 0.5, 0.35))
                                for k in range(int((P.h - 0.01) / 0.004))]]})
for i, x in enumerate((-0.855, -0.745)):
    kit.hexbolt("vise", f"vb{i}", T(x, -0.26, 0.945), 0.018, 0.012, "zinc", rust=0.5)
tube(kit, "vise", "slide", (-0.80, -0.40, 0.955), (-0.80, -0.62, 0.955), 0.013, "steel_bright", segs=10, mult=0.4, rust=0.3)
tube(kit, "vise", "screw", (-0.80, -0.62, 0.955), (-0.80, -0.5, 0.955), 0.016, "steel_bright", segs=10, mult=0.3, rust=0.3)
tube(kit, "vise", "hbar", (-0.90, -0.60, 0.955), (-0.70, -0.60, 0.955), 0.0055, "steel_bright", segs=8, mult=0.3, rust=0.2)
kit.lathe("vise", "ball0", [(0.0, -0.011), (0.011, 0.0), (0.0, 0.011)], 10, "steel_bright", xf=T(-0.905, -0.60, 0.955), mult=0.15, params={"wear": 0})
kit.lathe("vise", "ball1", [(0.0, -0.011), (0.011, 0.0), (0.0, 0.011)], 10, "steel_bright", xf=T(-0.695, -0.60, 0.955), mult=0.15, params={"wear": 0})
tube(kit, "vise", "hub", (-0.80, -0.628, 0.955), (-0.80, -0.595, 0.955), 0.02, VM, segs=12, mult=0.3)

# ------------------------------------------------------------------ lower shelf + parts
fbox(kit, "shelf", (-0.925, -0.345, 0.20), (0.43, 0.345, 0.222), "pine_grey", name="shelf", wear=0.8, dust=1.0,
     paint={"top": [G("u", light=(160, 142, 114), dark=(100, 90, 74), plank=3, salt=11, rough=0.8), dirt_floor(0.0, 0.1),
                    stain(0.45, 0.35, 0.18, 0.1, (34, 28, 22), 0.55, 12, rough=0.3)],
            "front": [G("u", light=(160, 142, 114), dark=(100, 90, 74), salt=12)]}, fm={"top": {"mult": 0.9}})
# gear (prism from a gear outline), bearing ring, bolt carton, oil can, rag
def gear_poly(ro, ri, n, hole=None):
    pts = []
    for k in range(n):
        a0 = 2 * math.pi * k / n; da = 2 * math.pi / n
        for f, r in ((0.0, ri), (0.18, ro), (0.5, ro), (0.68, ri)):
            a = a0 + da * f
            pts.append((r * math.cos(a), r * math.sin(a)))
    return np.array(pts)


kit.prism("parts", "gear", gear_poly(0.075, 0.062, 14), 0.032, "black_steel", xf=mul(T(-0.55, 0.0, 0.222), Rz(7)), mult=0.6,
          crease=60, rust=0.7, wear=0.5, paint={"top": [lambda P: P.circle(P.w / 2, P.h / 2, 0.018, INK["recess"])]})
kit.lathe("parts", "bearing", [(0.028, 0.0), (0.052, 0.0), (0.052, 0.022), (0.028, 0.022), (0.028, 0.0)], 20, "steel_bright",
          xf=T(-0.22, -0.12, 0.222), mult=0.5, rust=0.45, wear=0.0)
fbox(kit, "parts", (-0.40, 0.08, 0.222), (-0.18, 0.24, 0.30), "card", name="boltbox", base=1.2, xf=about(Rz(12), (-0.29, 0.16, 0.222)),
     paint={"front": [lambda P: (P.rect(0.02, 0.025, P.w - 0.02, P.h - 0.01, Ink((206, 198, 164), 0.9, 0, 0.5)),
                                 P.text("M16 x 60", P.w / 2, P.h / 2 + 0.008, 0.016, Ink((60, 40, 30), 0.8, 0, 0.45), kind="cond"),
                                 P.text("8.8  ZN", P.w / 2, P.h / 2 - 0.014, 0.009, Ink((60, 40, 30), 0.8, 0, 0.45), kind="cond"))],
            "top": [lambda P: P.line([(0.0, P.h / 2), (P.w, P.h / 2)], 0.012, Ink((196, 170, 120), 0.9, 0, 0.5))]})
kit.lathe("parts", "oilcan", [(0.0, 0.0), (0.045, 0.0), (0.05, 0.01), (0.05, 0.11), (0.04, 0.125), (0.02, 0.13), (0.0, 0.13)], 14,
          "steel_cream", xf=T(0.15, 0.1, 0.222), mult=0.7, crease=40, wear=0.7)
tube(kit, "parts", "spout", (0.15, 0.1, 0.34), (0.20, 0.1, 0.40), 0.007, "steel_bright", segs=8, mult=0.2, caps=(False, True))
add(kit, pillow_chart("parts", "rag", 0.2, 0.12, 0.03, "straw", xf=mul(T(0.30, -0.05, 0.222), Rz(30)), seed=4, mult=0.5))

# ------------------------------------------------------------------ on the bench top: hammer, parts tray, work lamp base
hm = mul(T(0.30, -0.08, 0.90), Rz(25))
fbox(kit, "hammer", (0, -0.0105, 0.0), (0.30, 0.0105, 0.026), "oak_varnish", name="shaft", xf=T(0.0, 0, 0) @ hm @ T(0.02, 0, 0),
     paint={"top": [G("u", light=(150, 106, 62), dark=(96, 62, 34), salt=21, ring=0.005, rough=0.45), rub(0.1, 0.0, 0.22, 0.021, 0.8, 3, (180, 150, 100))],
            "front": [G("u", light=(150, 106, 62), dark=(96, 62, 34), salt=22, ring=0.005)]}, wear=0.3)
fbox(kit, "hammer", (-0.05, -0.02, 0.0), (0.05, 0.02, 0.036), "black_steel", name="head", xf=hm @ T(0.0, 0, 0.0), rust=0.5, wear=0.5)
fbox(kit, "hammer", (0.05, -0.012, 0.0), (0.075, 0.012, 0.036), "steel_bright", name="face", xf=hm, wear=0.0)
fbox(kit, "tray", (-0.50, 0.12, 0.90), (-0.20, 0.34, 0.906), "galv", name="tray_f", wear=0.0, rust=0.4,
     paint={"top": [stain(0.15, 0.1, 0.07, 0.05, (60, 40, 20), 0.5, 3, rough=0.3)]})
for nm, lo, hi in (("tw_f", (-0.50, 0.12, 0.906), (-0.20, 0.126, 0.93)), ("tw_b", (-0.50, 0.334, 0.906), (-0.20, 0.34, 0.93)),
                   ("tw_l", (-0.50, 0.126, 0.906), (-0.494, 0.334, 0.93)), ("tw_r", (-0.206, 0.126, 0.906), (-0.20, 0.334, 0.93))):
    fbox(kit, "tray", lo, hi, "galv", name=nm, wear=0.0, rust=0.4, base=0.5)
for i, (x, y) in enumerate(((-0.42, 0.20), (-0.36, 0.25), (-0.30, 0.19), (-0.27, 0.27), (-0.44, 0.29), (-0.33, 0.22))):
    kit.hexbolt("tray", f"nut{i}", mul(T(x, y, 0.906), Rz(i * 17)), 0.016 + 0.002 * (i % 3), 0.008 + 0.002 * (i % 2), "zinc", shaft=0.005 if i % 2 else None,
                shaft_len=0.03, rust=0.6)

kit.bake(os.path.join(root_arg(), PID))
