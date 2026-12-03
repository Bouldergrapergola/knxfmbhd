"""desk_office_a - 1970s veneered office desk, right-hand drawer pedestal, middle drawer pulled out.
Front (sitter's side) faces -Y; modesty panel faces +Y."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furnkit import *   # noqa

PID = "desk_office_a"
kit = Kit(PID, seed=107, flood_h=0.28)
VN = dict(light=(124, 80, 46), dark=(62, 36, 22), ring=0.014, contrast=1.1)
V = "walnut_veneer"
BLACK = Ink((18, 15, 12), 0.9, 0.0, 0.3)
Wd = Ink((220, 216, 200), 0.6, 0.0, 0.5)
ZT = 0.72

# ------------------------------------------------------------------ top (rounded corners, edge banding peeling)
def top_art(P):
    # ink blotter, mug ring, scorch and scratches in use zones
    P.rect(0.40, 0.14, 0.95, 0.52, Ink((46, 70, 56), 0.7, 0.0, 0.5), r=0.01)
    P.frame(0.40, 0.14, 0.95, 0.52, 0.003, Ink((30, 44, 36), 0.7, 0.0, 0.46))
    P.ring(1.15, 0.50, 0.04, 0.004, Ink((38, 24, 14), 0.4, 0.0, 0.42))
    P.ring(1.12, 0.46, 0.04, 0.003, Ink((44, 30, 20), 0.4, 0.0, 0.43))


kit.prism("top", "top", rrect_poly(1.40, 0.70, 0.025, 4, 0.0, 0.0), 0.03, V, xf=T(0, 0, ZT), smooth=True, crease=50, mult=1.0, wear=0.5, dust=0.3,
          paint={"top": [grain("u", **VN, salt=3, rough=0.4, knots=1), top_art, stain(0.9, 0.55, 0.14, 0.09, (30, 20, 12), 0.55, 4, rough=0.6),
                         rub(0.3, 0.0, 1.0, 0.2, 0.5, 8, (170, 130, 86), soft=0.08),
                         stain(0.2, 0.2, 0.05, 0.05, (16, 12, 10), 0.8, 9)],
                 "side": [grain("u", **{**VN, "ring": 0.006}, salt=4)]})

# ------------------------------------------------------------------ left panel, modesty panel, plinth, feet
def vfbox(name, lo, hi, salt=1, paint=None, **kw):
    pp = {f: [grain("u" if f in ("front", "back", "top", "bottom") else "v", **VN, salt=salt + i)] for i, f in enumerate(("front", "back", "left", "right"))}
    if paint:
        for f, fn in paint.items():
            pp[f] = pp.get(f, []) + fn
    return fbox(kit, "carcass", lo, hi, V, name=name, paint=pp, **kw)


vfbox("panel_l", (-0.68, -0.32, 0.04), (-0.66, 0.33, ZT), 10, wear=0.5)
vfbox("modesty", (-0.66, 0.29, 0.20), (0.28, 0.31, ZT), 20, wear=0.5,
      paint={"back": [lambda P: P.circle(0.20, 0.38, 0.03, INK["recess"])]})
fbox(kit, "carcass", (-0.69, -0.33, 0.0), (-0.65, 0.34, 0.04), "black_steel", name="foot_l", rust=0.7, wear=0.4)
fbox(kit, "carcass", (0.27, -0.31, 0.0), (0.69, 0.33, 0.04), "black_steel", name="plinth_r", rust=0.7, wear=0.4,
     paint={"front": [dirt_floor(0.5, 0.1)]})
# pedestal carcass
vfbox("ped_r", (0.67, -0.32, 0.04), (0.69, 0.33, ZT), 30, wear=0.5)
vfbox("ped_l", (0.27, -0.32, 0.04), (0.29, 0.33, ZT), 40, wear=0.5)
vfbox("ped_b", (0.29, 0.31, 0.04), (0.67, 0.33, ZT), 50, wear=0.5)
vfbox("ped_floor", (0.29, -0.31, 0.04), (0.67, 0.31, 0.06), 55, wear=0.5)
vfbox("ped_mid", (0.29, -0.31, 0.405), (0.67, 0.31, 0.42), 60, wear=0.5)
vfbox("ped_mid2", (0.29, -0.31, 0.22), (0.67, 0.31, 0.235), 65, wear=0.5)


# ------------------------------------------------------------------ drawers
def pull(zc, xc=0.48, yf=-0.325):
    kit.prism("pulls", "cupplate", rrect_poly(0.11, 0.032, 0.012, 3), 0.004, "brass", xf=mul(T(xc, yf, zc), Rx(90)), mult=0.5, wear=0.0)
    kit.lathe("pulls", "cup", [(0.0, 0.0), (0.040, 0.0), (0.040, 0.008), (0.036, 0.016), (0.0, 0.016)], 12, "brass", xf=mul(T(xc, yf - 0.004, zc), Rx(90)),
              mult=0.5, wear=0.0)


def drawer(name, z0, z1, off=0.0, salt=1):
    fbox(kit, "drawers", (0.292, -0.32 - off, z0), (0.668, -0.30 - off, z1), V, name=name, base=1.0,
         paint={"front": [grain("u", **{**VN, "ring": 0.012}, salt=70 + salt), rub(0.14, (z1 - z0) / 2 - 0.03, 0.24, (z1 - z0) / 2 + 0.03, 0.9, salt, (170, 130, 86), soft=0.05),
                          dirt_floor(0.4, 0.15)],
                "top": [grain("u", **VN, salt=80 + salt)]}, fm={"front": {"mult": 1.0}}, wear=0.55)
    pull((z0 + z1) / 2 + 0.01, 0.48, -0.32 - off)


drawer("dr_top", 0.56, 0.715, 0.0, 1)
drawer("dr_low", 0.24, 0.40, 0.0, 3)
# middle drawer open 0.26 m
OFF = 0.26
drawer("dr_mid", 0.425, 0.555, OFF, 2)
# lock above the top drawer
kit.cyl("pulls", "lock", 0.011, 0.0, 0.004, 12, "brass", xf=mul(T(0.62, -0.322, 0.70), Rx(90)), mult=0.3)
# open drawer body
Y0 = -0.30 - OFF; Y1 = 0.28
for nm, lo, hi in (("dw_l", (0.30, Y0, 0.43), (0.308, Y1, 0.54)), ("dw_r", (0.652, Y0, 0.43), (0.66, Y1, 0.54)), ("dw_b", (0.30, Y1 - 0.01, 0.43), (0.66, Y1, 0.54)),
                   ("dw_f", (0.30, Y0, 0.425), (0.66, Y1, 0.435))):
    vfbox(nm, lo, hi, 90, wear=0.3, base=0.7, dust=0.9)
# contents: stack of files, rubber stamp, ledger
fbox(kit, "contents", (0.33, -0.50, 0.435), (0.52, -0.30, 0.46), "paper", name="files", wear=0.0, dust=0.9, base=0.7,
     paint={"top": [paper_art(7, 0.012, 2, "INVOICE 74-0381")], "front": [lambda P: [P.line([(0, 0.002 + k * 0.004), (P.w, 0.002 + k * 0.004)], 0.0006, Ink((150, 144, 120), 0.9, 0, 0.45)) for k in range(6)]]})
fbox(kit, "contents", (0.53, -0.46, 0.435), (0.64, -0.30, 0.50), "paint_green_wood", name="ledger", wear=0.6, base=0.7, xf=about(Rz(8), (0.58, -0.38, 0)),
     paint={"top": [lambda P: P.text("LEDGER", P.w / 2, P.h / 2, 0.012, Wd, kind="cond")]})
kit.cyl("contents", "stamp", 0.02, 0.0, 0.05, 12, "oak_varnish", xf=T(0.42, -0.25, 0.435), mult=0.3)
kit.cyl("contents", "stampbase", 0.026, 0.0, 0.01, 12, "rubber", xf=T(0.42, -0.25, 0.435), mult=0.3)
# shadow slit under the top so the kneehole reads as an opening
fbox(kit, "carcass", (-0.66, -0.31, ZT - 0.04), (0.27, -0.29, ZT), V, name="apron", wear=0.5,
     paint={"front": [grain("u", **VN, salt=140)]})

kit.bake(os.path.join(root_arg(), PID))
