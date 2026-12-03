"""cable_tray_bend_90 - flat 90 degree left bend (centre-line radius 0.5 m) matching cable_tray_straight_2m.
Linear module: starts at the origin heading +X, ends at (0.5, 0.5, 0) heading +Y.
Run: build_cable_tray_bend_90.py <props_root>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mechkit import *            # noqa
import mechkit_tray as tr

PID = "cable_tray_bend_90"
ROOT = sys.argv[1] if len(sys.argv) > 1 else ROOT_DEFAULT
kit = MKit(PID, seed=402, flood_h=None, zoff=3.2)

tr.add_rails_and_rungs(kit, False)
tr.add_cables(kit, False)
kit.bake(os.path.join(ROOT, PID))
