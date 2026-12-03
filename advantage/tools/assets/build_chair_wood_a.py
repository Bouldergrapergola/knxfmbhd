"""chair_wood_a - institutional wooden chair: painted frame (chipped to bare wood), varnished plank seat. Front faces -Y."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furnkit import *   # noqa

PID = "chair_wood_a"
kit = Kit(PID, seed=131, flood_h=0.28)
MATS["paint_cream_wood"] = Mat("paint_cream_wood", (176, 168, 138), 0.45, rustable=False, rust=0.0, bare_metal=False,
                               primer=(150, 112, 74), wear=0.85, dust=0.6, grime=0.8)
FRAME = "paint_green_wood"
SEATW = dict(light=(172, 128, 78), dark=(96, 62, 36), ring=0.012)
PG = dict(light=(98, 124, 100), dark=(70, 92, 74), ring=0.01, contrast=0.5, tint=0.5)


def pgrain(axis, salt, **o):
    return grain(axis, **{**PG, **o}, salt=salt)


# legs (square section, slight splay at the back), stretchers
HX, HY = 0.185, 0.19
ZS = 0.45
legs = [((-HX, -HY, 0.0), (-HX, -HY - 0.01, ZS)), ((HX, -HY, 0.0), (HX, -HY - 0.01, ZS)),
        ((-HX, HY, 0.0), (-HX, HY + 0.035, 0.84)), ((HX, HY, 0.0), (HX, HY + 0.035, 0.84))]
for i, (a, b) in enumerate(legs):
    bar(kit, "legs", f"leg{i}", a, b, 0.036, 0.036, FRAME, up=(0, 1, 0) if i < 2 else (0, 1, 0), mult=0.9, wear=0.9)
# side + back stretchers (lower rungs worn pale where feet rest)
for sx in (-1, 1):
    bar(kit, "rungs", f"rs{sx}", (sx * HX, -HY + 0.005, 0.20), (sx * HX, HY + 0.005, 0.20), 0.022, 0.022, FRAME, mult=0.6, wear=0.9)
bar(kit, "rungs", "rf", (-HX, -HY, 0.17), (HX, -HY, 0.17), 0.022, 0.022, FRAME, mult=0.6, wear=0.9)
bar(kit, "rungs", "rb", (-HX, HY + 0.008, 0.19), (HX, HY + 0.008, 0.19), 0.022, 0.022, FRAME, mult=0.6, wear=0.9)

# seat: rounded plank slab, dished slightly by two layers; front edge rubbed
kit.prism("seat", "seat", rrect_poly(0.44, 0.43, 0.03, 4), 0.032, "ash_bench", xf=T(0.0, 0.0, ZS), smooth=True, crease=50, mult=1.0,
          paint={"top": [grain("u", **SEATW, plank=3, salt=4, rough=0.45), rub(0.04, 0.0, 0.40, 0.09, 0.8, 3, (196, 160, 112), soft=0.04),
                         stain(0.2, 0.22, 0.06, 0.05, (30, 20, 12), 0.5, 6, rough=0.5)],
                 "side": [grain("u", **{**SEATW, "ring": 0.007}, salt=5)]}, wear=0.45)
# back slats (two, tilted back) with a stencilled inventory number on the lower one
def slat_art(P):
    P.stencil("ST-214", P.w * 0.5, P.h * 0.5, P.h * 0.4, kind="cond", track=0.06)


BK = mul(T(0.0, HY + 0.028, 0.70), Rx(-8.0))
fbox(kit, "back", (-HX - 0.004, -0.008, -0.055), (HX + 0.004, 0.008, 0.055), FRAME, name="slat_lo", xf=BK, base=1.0, wear=0.9,
     paint={"front": [pgrain("u", 11), slat_art]})
BK2 = mul(T(0.0, HY + 0.035, 0.80), Rx(-8.0))
fbox(kit, "back", (-HX - 0.004, -0.008, -0.045), (HX + 0.004, 0.008, 0.045), FRAME, name="slat_hi", xf=BK2, base=1.0, wear=0.9,
     paint={"front": [pgrain("u", 12), rub(0.12, 0.0, 0.26, 0.09, 0.8, 3, (176, 130, 84), soft=0.03)]})
# top rail cap (rounded)
kit.cyl("back", "capL", 0.019, 0.82, 0.84, 8, FRAME, xf=T(-HX, HY + 0.035, 0.0), mult=0.3, wear=0.9)
kit.cyl("back", "capR", 0.019, 0.82, 0.84, 8, FRAME, xf=T(HX, HY + 0.035, 0.0), mult=0.3, wear=0.9)
# seat cleats under the seat
for sx in (-1, 1):
    bar(kit, "rungs", f"cl{sx}", (sx * 0.17, -0.17, ZS - 0.02), (sx * 0.17, 0.17, ZS - 0.02), 0.03, 0.03, FRAME, mult=0.5, wear=0.8)
# metal feet caps (one missing)
for i, (a, _) in enumerate(legs):
    if i == 1:
        continue
    kit.cyl("feet", f"cap{i}", 0.021, 0.0, 0.012, 8, "black_steel", xf=T(a[0], a[1], 0.0), mult=0.3, rust=0.7)
kit.bake(os.path.join(root_arg(), PID))
