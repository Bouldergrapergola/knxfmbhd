"""shelving_steel_a - bolted angle-steel shelving unit, five shelves, empty (rust, dust, water marks)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furnkit_shelf import *   # noqa

PID = "shelving_steel_a"
kit = Kit(PID, seed=83, flood_h=0.30)
frame(kit, False)
# the only thing left: a single rolled-up work glove and a dropped bolt on the 3rd shelf
add(kit, pillow_chart("misc", "glove", 0.16, 0.07, 0.035, "foam", xf=mul(T(0.18, -0.05, LEVELS[2]), Rz(-20)), seed=3, mult=0.5))
kit.hexbolt("misc", "bolt", mul(T(-0.2, 0.05, LEVELS[1]), Ry(90), Rz(40)), 0.016, 0.01, "zinc", shaft=0.008, shaft_len=0.06, rust=0.8)
kit.bake(os.path.join(root_arg(), PID))
