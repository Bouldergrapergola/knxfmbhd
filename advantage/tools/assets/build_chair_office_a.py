"""chair_office_a - swivel office chair, torn vinyl seat, one dead caster. Front faces -Y."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furnkit import *   # noqa

PID = "chair_office_a"
kit = Kit(PID, seed=119, flood_h=0.28)
MATS["vinyl_seat"] = Mat("vinyl_seat", (64, 40, 32), 0.38, rustable=False, rust=0.0, bare_metal=False, primer=(46, 30, 24),
                         wear=0.3, dust=0.6, grime=0.8)
FOAM = Ink((156, 130, 74), 0.95, 0.0, 0.36)
CRACK = Ink((20, 12, 10), 0.8, 0.0, 0.3)
ZS = 0.46


def tear(cx, cy, rx, ry, seed, n=16):
    """Elongated irregular split with a raised lip, foam showing, a few short cracks along the stress direction."""
    rng = np.random.default_rng(seed)
    ang = rng.random() * math.pi

    def rot(x, y):
        return (cx + x * math.cos(ang) - y * math.sin(ang), cy + x * math.sin(ang) + y * math.cos(ang))

    def art(P):
        outer = []; inner = []
        for k in range(n):
            a = 2 * math.pi * k / n
            r = 0.75 + 0.5 * rng.random()
            outer.append(rot(rx * 2.2 * r * math.cos(a), ry * 0.8 * r * math.sin(a)))
            inner.append(rot(rx * 1.9 * r * math.cos(a), ry * 0.45 * r * math.sin(a)))
        P.poly(outer, Ink((52, 30, 22), 0.5, 0.0, 0.62))
        P.poly(inner, FOAM)
        for k in range(3):
            x0 = (rng.random() - 0.5) * rx * 4
            P.line([rot(x0, 0), rot(x0 + (rng.random() - 0.5) * rx, (rng.random() - 0.5) * ry * 1.6)], 0.0010, CRACK)
    return art


def seam(P):
    P.line([(P.w * 0.5, 0.02), (P.w * 0.5, P.h - 0.02)], 0.0014, Ink((20, 12, 10), 0.7, 0.0, 0.38))
    P.line([(P.w * 0.5 + 0.004, 0.02), (P.w * 0.5 + 0.004, P.h - 0.02)], 0.0008, Ink((110, 80, 60), 0.5, 0.0, 0.6))


# ------------------------------------------------------------------ seat: two stacked rounded slabs (soft bevel)
kit.prism("seat", "seat_lo", rrect_poly(0.47, 0.46, 0.10, 5), 0.05, "vinyl_seat", xf=T(0.0, 0.0, ZS - 0.01), mult=0.8, smooth=True, crease=50,
          paint={"side": [rub(0.0, 0.0, 0.7, 0.05, 0.3, 4, (130, 100, 70))]}, wear=0.22)
kit.prism("seat", "seat_up", rrect_poly(0.43, 0.42, 0.10, 5), 0.032, "vinyl_seat", xf=T(0.0, 0.0, ZS + 0.04), mult=1.2, smooth=True, crease=50,
          paint={"top": [seam, tear(0.12, 0.10, 0.045, 0.035, 7), tear(0.30, 0.20, 0.02, 0.025, 3), rub(0.02, 0.0, 0.40, 0.12, 0.6, 5, (130, 96, 72), soft=0.08),
                         stain(0.22, 0.28, 0.1, 0.07, (24, 16, 12), 0.35, 4, rough=0.7)]}, wear=0.22)
# under-seat plate
kit.prism("seat", "plate", rrect_poly(0.24, 0.22, 0.03, 3), 0.014, "black_steel", xf=T(0.0, 0.0, ZS - 0.025), mult=0.4, rust=0.7)

# ------------------------------------------------------------------ back rest
BK = mul(T(0.0, 0.215, 0.74), Rx(-10.0))
kit.prism("back", "back_pad", rrect_poly(0.42, 0.25, 0.06, 4), 0.045, "vinyl_seat", xf=mul(BK, Rx(90), T(0, 0.0, -0.045)), mult=1.1, smooth=True, crease=50,
          paint={"top": [], "bottom": [], "side": []}, wear=0.22)
# the back pad front (faces -Y after Rx(90)) is the prism's "bottom" cap -> paint scuffs there via side param only; add a stitched panel
kit.prism("back", "back_trim", rrect_poly(0.36, 0.20, 0.05, 4), 0.01, "vinyl_seat", xf=mul(BK, Rx(90)), mult=1.0, smooth=True, crease=50,
          paint={"top": [seam, tear(0.30, 0.12, 0.03, 0.03, 11), rub(0.0, 0.0, 0.36, 0.05, 0.4, 3, (130, 96, 72), soft=0.05)]}, wear=0.22)
# steel back spar: bent flat bar from the seat plate to the back
sp = fillet_path([(0.0, 0.10, ZS - 0.02), (0.0, 0.20, ZS - 0.02), (0.0, 0.225, 0.70)], 0.03, 5)
kit.sweep("back", "spar", sp, 0.011, 8, "black_steel", mult=0.4, rust=0.6, wear=0.3)

# ------------------------------------------------------------------ column, boot, star base, casters
kit.cyl("base", "column", 0.028, 0.14, ZS - 0.025, 12, "steel_bright", xf=ID4, mult=0.3, rust=0.3, wear=0.0)
kit.lathe("base", "boot", [(0.028, ZS - 0.17), (0.033, ZS - 0.12), (0.04, ZS - 0.06), (0.04, ZS - 0.025)], 14,
          "rubber", mult=0.4, crease=60)
kit.lathe("base", "hub", [(0.0, 0.13), (0.055, 0.13), (0.06, 0.15), (0.045, 0.19), (0.0, 0.19)], 14, "black_steel", mult=0.4, rust=0.5)
for i in range(5):
    a = i * 72 + 18
    M = Rz(a)
    p0 = (0.04, 0.0, 0.14); p1 = (0.25, 0.0, 0.085)
    p0w = xf_pts(M, [p0])[0]; p1w = xf_pts(M, [p1])[0]
    bar(kit, "base", f"arm{i}", p0w, p1w, 0.034, 0.026, "black_steel", up=(0, 0, 1), mult=0.5, rust=0.6, wear=0.4)
    cw = xf_pts(M, [(0.25, 0.0, 0.0)])[0]
    kit.cyl("casters", f"stem{i}", 0.007, 0.05, 0.085, 8, "steel_bright", xf=T(*cw), mult=0.2, rust=0.4)
    kit.lathe("casters", f"fork{i}", [(0.0, 0.05), (0.022, 0.05), (0.022, 0.056), (0.0, 0.056)], 10, "black_steel", xf=T(*cw), mult=0.2)
    # wheel: axis along tangent direction; one wheel lies skewed (dead caster)
    skew = 70 if i == 2 else 0
    kit.lathe("casters", f"wheel{i}", [(0.0, -0.011), (0.024, -0.011), (0.024, 0.011), (0.0, 0.011)], 12, "rubber",
              xf=mul(T(*cw), T(0, 0, 0.025), Rz(a + skew), Rx(90)), mult=0.3, flood=None)
    for s in (-1, 1):
        fbox(kit, "casters", (-0.003, -0.016, -0.0), (0.003, 0.016, 0.03), "black_steel", name=f"cf{i}{s}",
             xf=mul(T(*cw), T(0, 0, 0.025), Rz(a), T(0, s * 0.016, 0)), base=0.2)
# height lever
tube(kit, "base", "lever", (0.0, -0.05, ZS - 0.03), (-0.01, -0.12, ZS - 0.02), 0.005, "black_steel", segs=6, mult=0.2)
kit.cyl("base", "levball", 0.011, 0.0, 0.02, 8, "bakelite", xf=mul(T(-0.01, -0.12, ZS - 0.02), Rx(90)), mult=0.2)

kit.bake(os.path.join(root_arg(), PID))
