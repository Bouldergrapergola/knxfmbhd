"""shelving_steel_a_loaded - same shelving unit, stocked with spare parts, binders, cartons; one carton has fallen."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furnkit_shelf import *   # noqa

PID = "shelving_steel_a_loaded"
kit = Kit(PID, seed=84, flood_h=0.30)
frame(kit, True)
contents(kit)
kit.bake(os.path.join(root_arg(), PID))
