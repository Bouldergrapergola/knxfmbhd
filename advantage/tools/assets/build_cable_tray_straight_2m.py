"""cable_tray_straight_2m - 2 m galvanised ladder tray carrying a bundle of 11 cables.
Linear module: origin on the module axis (tray centre line, mid rail height) at the start end, runs along +X, exactly 2.0 m.
Run: build_cable_tray_straight_2m.py <props_root>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mechkit import *            # noqa
import mechkit_tray as tr

PID = "cable_tray_straight_2m"
ROOT = sys.argv[1] if len(sys.argv) > 1 else ROOT_DEFAULT
kit = MKit(PID, seed=401, flood_h=None, zoff=3.2)

tr.add_rails_and_rungs(kit, True)
tr.add_cables(kit, True)
tr.add_splice(kit, True)
kit.bake(os.path.join(ROOT, PID))
