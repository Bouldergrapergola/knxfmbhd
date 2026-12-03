"""pipe_dn150_straight_2m - DN150 PN10 painted steel pipe spool with flanges, 2.0 m face to face (cooling water, green band).
Linear module: origin on the pipe axis at the start flange face, runs along +X, exactly 2.0 m.
Run: build_pipe_dn150_straight_2m.py <props_root>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mechkit import *            # noqa
import mechkit_pipe as mp
from mechkit_pipe import R, TF, HUB

PID = "pipe_dn150_straight_2m"
ROOT = sys.argv[1] if len(sys.argv) > 1 else ROOT_DEFAULT
L = 2.0
kit = MKit(PID, seed=503, flood_h=None, zoff=1.3)

# body: sweep from hub to hub (v = distance from x=HUB)
H = L - 2 * (HUB - 0.004)
v = lambda x: x - (HUB - 0.004)
bands = [(v(mp.BAND_V0), v(mp.BAND_V0 + mp.BAND_W)), (v(L - mp.BAND_V0 - mp.BAND_W), v(L - mp.BAND_V0))]
vm = v(1.0)
art = mp.pipe_art(bands, [("DN150 PN10", v(0.72), 0.5, 0.030), ("COOLING WATER  CW-17", v(1.28), 0.5, 0.030),
                          ("DN150", v(0.80), 0.25, 0.022)],
                  [(v(1.00), 0.5), (v(1.0), 0.25)])
kit.sweep("pipe", "body", [(HUB - 0.004, 0, 0), (L / 2, 0, 0), (L - HUB + 0.004, 0, 0)], R, 40, "pipe_grey", mult=1.5,
          caps=False, paint={"body": [art]}, params={"wear": 0.5, "rust": 0.55, "dust": 0.9, "grime": 0.6})

mp.flange(kit, "fl0", out_x(0, 0, 0, +1))
mp.flange(kit, "fl1", out_x(L, 0, 0, -1))
mp.weld(kit, "weld0", out_x(HUB - 0.002, 0, 0, +1), 0.0)
mp.weld(kit, "weld1", out_x(L - HUB + 0.002, 0, 0, -1), 0.0)
mp.bolts_start(kit, out_x(0, 0, 0, +1))
mp.bolts_end(kit, out_x(L, 0, 0, -1))

# half-coupling + plug (drain / sample point) on top at mid length
kit.cyl("drain", "boss", 0.024, 0.0, 0.040, 16, "pipe_grey", xf=T(1.35, 0, R - 0.006), mult=0.5, caps=(False, True), wear=0.5, rust=0.8)
kit.hexbolt("drain", "plug", T(1.35, 0, R + 0.034), 0.030, 0.016, "zinc", mult=0.5, rust=0.9)
kit.bake(os.path.join(ROOT, PID))
