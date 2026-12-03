"""pipe_dn150_elbow_90 - DN150 PN10 long radius 90 degree flanged elbow (centre-line radius 0.25 m), matches pipe_dn150_straight_2m.
Linear module: starts at the origin heading +X (flange face at x=0), ends with its flange face on the plane y=0.45 heading +Y.
Run: build_pipe_dn150_elbow_90.py <props_root>
"""
import os
import sys
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mechkit import *            # noqa
import mechkit_pipe as mp
from mechkit_pipe import R, TF, HUB, RB, NECK

PID = "pipe_dn150_elbow_90"
ROOT = sys.argv[1] if len(sys.argv) > 1 else ROOT_DEFAULT
kit = MKit(PID, seed=504, flood_h=None, zoff=1.3)

x0 = HUB - 0.004                       # hub end: body sweep starts / ends here (distance from the flange face)
y_end = NECK + RB                      # flange face of the second end
pts = [(x0, 0, 0), (NECK, 0, 0)]
for a in np.linspace(0, math.pi / 2, 15)[1:]:
    pts.append((NECK + RB * math.sin(a), RB * (1 - math.cos(a)), 0))
pts.append((NECK + RB, y_end - x0, 0))
pts = np.array(pts, float)
Ltot = float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum())
v1 = lambda d: d - x0                                  # v at distance d from the first flange face
v2 = lambda d: Ltot - (d - x0)                         # v at distance d from the second flange face
bands = [(v1(mp.BAND_V0), v1(mp.BAND_V0 + mp.BAND_W)), (v2(mp.BAND_V0 + mp.BAND_W), v2(mp.BAND_V0))]
art = mp.pipe_art(bands, [("DN150", v1(0.10), 0.5, 0.020), ("CW-17", Ltot * 0.5, 0.25, 0.026), ("DN150 PN10", Ltot * 0.5 + 0.02, 0.5, 0.026)],
                  [(Ltot * 0.5 + 0.14, 0.25), (v1(0.13), 0.5)])
kit.sweep("pipe", "body", pts, R, 40, "pipe_grey", mult=1.6, caps=False, paint={"body": [art]},
          params={"wear": 0.55, "rust": 0.6, "dust": 0.9, "grime": 0.6})

f0 = out_x(0, 0, 0, +1)
f1 = mul(T(NECK + RB, y_end, 0), Rx(90))          # local +Z -> -Y, face at y = y_end
mp.flange(kit, "fl0", f0)
mp.flange(kit, "fl1", f1)
mp.weld(kit, "weld0", f0, HUB - 0.002)
mp.weld(kit, "weld1", f1, HUB - 0.002)
mp.bolts_start(kit, f0)
mp.bolts_end(kit, f1)
# girth welds where the arc meets the straight necks
mp.weld(kit, "seam0", out_x(NECK, 0, 0, +1), 0.0)
mp.weld(kit, "seam1", mul(T(NECK + RB, RB, 0), Rx(-90)), 0.0)

kit.bake(os.path.join(ROOT, PID))
