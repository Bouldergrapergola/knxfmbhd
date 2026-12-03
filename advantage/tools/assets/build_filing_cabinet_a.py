"""filing_cabinet_a - four-drawer steel filing cabinet, second drawer pulled open with folders. Front faces -Y."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furnkit import *   # noqa

PID = "filing_cabinet_a"
kit = Kit(PID, seed=143, flood_h=0.30)
CAB = "steel_cream"
W2, D = 0.235, 0.62
Z0, Z1 = 0.04, 1.30
TH = 0.012
LABELS = ["PERSONNEL A-K", "WORK ORDERS 1974-81", "SHIFT REPORTS G1-G4", "TENDERS / DRAWINGS"]
INKB = Ink((40, 40, 88), 0.8, 0.0, 0.46)
# manila folder tones
MATS["manila"] = Mat("manila", (196, 164, 104), 0.9, rustable=False, rust=0.0, bare_metal=False, primer=(220, 196, 146), wear=0.3, dust=0.9, grime=0.7)
MATS["manila_g"] = Mat("manila_g", (150, 164, 120), 0.9, rustable=False, rust=0.0, bare_metal=False, primer=(190, 196, 160), wear=0.3, dust=0.9, grime=0.7)

# carcass (open front, so the pulled drawer sits in a real opening)
fbox(kit, "carcass", (-W2, 0.0, Z0), (-W2 + TH, D, Z1), CAB, name="side_l", wear=0.55, rust=0.55,
     paint={"left": [lambda P: (P.stencil("REG. 3", P.w * 0.5, P.h * 0.78, 0.04, kind="cond"), P.stencil("ARCHIVE", P.w * 0.5, P.h * 0.70, 0.03, kind="cond"))]},
     fm={"left": {"mult": 0.9}})
fbox(kit, "carcass", (W2 - TH, 0.0, Z0), (W2, D, Z1), CAB, name="side_r", wear=0.55, rust=0.55)
fbox(kit, "carcass", (-W2 + TH, D - TH, Z0), (W2 - TH, D, Z1), CAB, name="back", wear=0.4)
fbox(kit, "carcass", (-W2, 0.0, Z1 - TH), (W2, D, Z1), CAB, name="top", wear=0.6, dust=1.0, paint={"top": [stain(0.2, 0.3, 0.12, 0.1, (40, 30, 22), 0.4, 2, rough=0.5)]})
fbox(kit, "carcass", (-W2 + TH, 0.0, Z0), (W2 - TH, D, Z0 + TH), CAB, name="floor", wear=0.5, rust=0.8)
fbox(kit, "plinth", (-W2 + 0.01, 0.02, 0.0), (W2 - 0.01, D - 0.02, Z0), "black_steel", name="plinth", rust=0.8, wear=0.3,
     paint={"front": [dirt_floor(0.5, 0.1)]})

H = (Z1 - TH - Z0 - TH) / 4.0
DR = []
for k in range(4):
    z0 = Z0 + TH + (3 - k) * H
    DR.append((z0, z0 + H))


def front_art(label, k):
    def art(P):
        w, h = P.w, P.h
        P.frame(0.012, 0.012, w - 0.012, h - 0.012, 0.003, Ink(None, None, None, 0.58))
        cx = w / 2
        # label holder with typed card
        P.rect(cx - 0.085, h - 0.065, cx + 0.085, h - 0.025, Ink((70, 74, 68), 0.45, 0.7, 0.62))
        P.rect(cx - 0.079, h - 0.059, cx + 0.079, h - 0.031, Ink((206, 198, 166), 0.9, 0.0, 0.48))
        P.text(label, cx, h - 0.045, 0.0075 if len(label) > 14 else 0.009, INKB, kind="light")
        # recessed pull
        P.rect(cx - 0.07, 0.04, cx + 0.07, 0.085, INK["recess"], r=0.006)
        P.rect(cx - 0.07, 0.085, cx + 0.07, 0.092, Ink((176, 178, 170), 0.35, 0.9, 0.56))
        P.rect(cx - 0.07, 0.04, cx + 0.07, 0.043, Ink((150, 150, 144), 0.4, 0.8, 0.40))
    return art


for k in range(4):
    z0, z1 = DR[k]
    off = 0.0
    if k == 1:
        off = 0.42
    fbox(kit, "drawers", (-W2 + TH + 0.003, -0.016 - off, z0 + 0.004), (W2 - TH - 0.003, 0.0 - off, z1 - 0.004), CAB, name=f"front{k}",
         paint={"front": [front_art(LABELS[k], k), rub(0.1, 0.02, 0.2, 0.1, 0.35, 3 + k, (170, 168, 150), soft=0.05), dirt_floor(0.5 if k == 3 else 0.0, 0.2)]},
         fm={"front": {"mult": 1.0}}, wear=0.55 + 0.1 * k, rust=0.5)
    if k != 1:
        # closed drawers: nothing else visible; add runners shadow only
        continue
# lock on the top drawer, key left in it
kit.cyl("lock", "lockbody", 0.014, 0.0, 0.006, 12, "brass", xf=mul(T(W2 - 0.045, -0.018, DR[0][1] - 0.05), Rx(90)), mult=0.3)
tube(kit, "lock", "key", (W2 - 0.045, -0.024, DR[0][1] - 0.05), (W2 - 0.045, -0.044, DR[0][1] - 0.042), 0.004, "steel_bright", segs=6, mult=0.2)
kit.lathe("lock", "keybow", [(0.0, 0.0), (0.011, 0.0), (0.011, 0.003), (0.0, 0.003)], 10, "steel_bright", xf=mul(T(W2 - 0.045, -0.044, DR[0][1] - 0.042), Rx(90)), mult=0.2)

# open drawer (index 1): box tray + folders
z0, z1 = DR[1]
OFF = 0.42
YF, YB = -0.016 - OFF, D - 0.05
for nm, lo, hi in (("dw_l", (-W2 + TH + 0.006, YF, z0 + 0.006), (-W2 + TH + 0.014, YB, z1 - 0.03)),
                   ("dw_r", (W2 - TH - 0.014, YF, z0 + 0.006), (W2 - TH - 0.006, YB, z1 - 0.03)),
                   ("dw_f", (-W2 + TH + 0.006, YB - 0.01, z0 + 0.006), (W2 - TH - 0.006, YB, z1 - 0.03)),
                   ("dw_b", (-W2 + TH + 0.006, YF, z0 + 0.006), (W2 - TH - 0.006, YB, z0 + 0.016))):
    fbox(kit, "tray", lo, hi, "steel_grey", name=nm, wear=0.4, rust=0.5, base=0.7, dust=1.0,
         paint={"top": [dirt_floor(0.0, 0.1)]} if nm == "dw_b" else None)
# folders: standing in rows with tabs; some leaning, papers sticking out
rng = np.random.default_rng(3)
y = YF + 0.02
n = 0
while y < YB - 0.05 and n < 15:
    th = 0.006 + 0.004 * rng.random()
    lean = (rng.random() - 0.5) * 14 if n > 9 else (rng.random() - 0.5) * 3
    hgt = 0.215 + 0.01 * rng.random()
    mat = "manila" if n % 4 else "manila_g"
    M = about(Rx(lean), (0, y, z0 + 0.016))
    wd = 0.31
    fbox(kit, "folders", (-wd / 2, y, z0 + 0.016), (wd / 2, y + th, z0 + 0.016 + hgt), mat, name=f"fold{n}", xf=M, base=0.9, wear=0.3,
         paint={"front": [lambda P, n=n: (P.rect(0.02, P.h - 0.026, 0.09 + 0.02 * (n % 4), P.h, Ink((206, 176, 118), 0.9, 0, 0.5)),
                                          P.text(f"{(n * 7) % 90 + 10}-{(n * 13) % 40 + 11}", 0.05 + 0.01 * (n % 4), P.h - 0.013, 0.0085, INKB, kind="cond"))]})
    y += th + 0.006 + 0.012 * rng.random()
    n += 1
# loose papers fanning out of the front of the drawer
fbox(kit, "folders", (-0.08, YF + 0.01, z0 + 0.016), (0.07, YF + 0.20, z0 + 0.026), "paper", name="loose", wear=0.0, dust=1.0, base=1.0,
     xf=about(Rz(10), (0.0, YF + 0.1, 0.0)), paint={"top": [paper_art(8, 0.015, 2, "STATUS G3")]})
kit.bake(os.path.join(root_arg(), PID))
