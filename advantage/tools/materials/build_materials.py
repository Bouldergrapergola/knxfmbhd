"""Build the SPILLWAY/ZODIAC industrial material library.

usage: /tmp/venv/bin/python tools/materials/build_materials.py [id ...]   (default: all)
Outputs assets/materials/<id>/<id>_{albedo,normal,orm,height}.png (+ extras) and materials.json.
Deterministic: every material derives its RNG from its id.
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from matkit import N
import mats_mineral, mats_metal, mats_misc

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "materials"))

# id -> (builder, nstr, ao_cav)
REG = {
    "concrete_cast_aged": (mats_mineral.concrete_cast_aged, 0.8, 1.0),
    "concrete_spalled": (mats_mineral.concrete_spalled, 0.6, 1.0),
    "paint_steel_reseda_worn": (mats_metal.paint_steel_reseda_worn, 0.8, 1.0),
    "paint_steel_ivory_worn": (mats_metal.paint_steel_ivory_worn, 0.8, 1.0),
    "steel_rust_heavy": (mats_metal.steel_rust_heavy, 0.8, 1.0),
    "steel_galvanised": (mats_metal.steel_galvanised, 0.8, 1.0),
    "steel_checker_plate": (mats_metal.steel_checker_plate, 0.5, 1.0),
    "wood_planks_weathered": (mats_misc.wood_planks_weathered, 0.8, 1.0),
    "rubber_black_worn": (mats_misc.rubber_black_worn, 0.5, 1.0),
    "glass_dirty": (mats_misc.glass_dirty, 0.8, 1.0),
    "brick_red_weathered": (mats_mineral.brick_red_weathered, 0.6, 1.0),
    "plaster_peeling": (mats_mineral.plaster_peeling, 0.7, 1.0),
    "asphalt_cracked": (mats_mineral.asphalt_cracked, 0.6, 1.0),
    "floor_industrial_painted": (mats_mineral.floor_industrial_painted, 0.8, 1.0),
    "tile_ceramic_white_glazed": (mats_misc.tile_ceramic_white_glazed, 0.6, 1.0),
    "terrazzo_floor": (mats_misc.terrazzo_floor, 0.6, 1.0),
}

if __name__ == "__main__":
    want = sys.argv[1:] or list(REG)
    stats = {}
    for mid in want:
        if mid == "trim_industrial":
            continue
        t = time.time()
        fn, nstr, aoc = REG[mid]
        M = fn()
        stats[mid] = M.finish(os.path.join(ROOT, mid), nstr=nstr, ao_cav=aoc)
        print(f"{mid}: {time.time() - t:.1f}s", stats[mid], flush=True)
    if not sys.argv[1:] or "trim_industrial" in sys.argv[1:]:
        import trim
        t = time.time(); trim.build(os.path.join(ROOT, "trim_industrial")); print(f"trim_industrial: {time.time() - t:.1f}s")
