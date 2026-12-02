#!/usr/bin/env python3
"""M2 pipeline smoke test: build a tiny world exercising every block feature
the toolkit relies on, write Anvil + structure + schematic, read them back
with an independent decoder and emit probes for the live server test."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "toolkit"))
from zworld import World  # noqa: E402
from zworld import anvil, export, validate  # noqa: E402

out = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/zodiac_smoke")
(out / "world" / "region").mkdir(parents=True, exist_ok=True)
w = World(64, 64)
w.fill(0, 32, 0, 63, 32, 63, "bedrock")
w.fill(0, 33, 0, 63, 60, 63, "stone")
w.fill(0, 61, 0, 63, 63, 63, "dirt")
w.fill(0, 64, 0, 63, 64, 63, "grass_block")
# pond, fully contained
w.fill(40, 62, 40, 50, 64, 50, "water[level=0]")
# hut 9x7 with every awkward block class
x, y, z = 8, 65, 8
w.fill(x, y - 1, z, x + 8, y - 1, z + 6, "smooth_stone")
w.fill(x, y, z, x + 8, y + 3, z + 6, "bricks")
w.fill(x + 1, y, z + 1, x + 7, y + 3, z + 5, "air")
w.fill(x, y + 4, z, x + 8, y + 4, z + 6, "stone_brick_slab[type=bottom]")
w.fill(x + 3, y + 1, z, x + 5, y + 2, z, "glass_pane[east=true,west=true]")
w.set(x + 4, y, z + 6, "iron_door[facing=north,half=lower,hinge=left]")
w.set(x + 4, y + 1, z + 6, "iron_door[facing=north,half=upper,hinge=left]")
w.set(x + 1, y, z + 1, "oak_stairs[facing=east,half=bottom]")
w.set(x + 7, y + 3, z + 3, "lantern[hanging=true]")
w.set(x + 2, y, z + 5, "iron_bars")
w.set(x + 6, y, z + 1, "light_gray_concrete")
w.set(x + 6, y + 1, z + 1, "lever[face=floor,facing=north]")
w.set_be(x + 7, y, z + 5, "barrel[facing=up]", {"id": "minecraft:barrel"})
w.set_be(x + 1, y + 1, z + 3, "oak_wall_sign[facing=east]", {
    "id": "minecraft:sign", "is_waxed": __import__("zworld.nbt", fromlist=["Byte"]).Byte(1),
    "front_text": {"messages": __import__("zworld.nbt", fromlist=["TList"]).TList(8, ['"ZODIAC"', '"ADVANTAGE"', '"pipeline"', '"smoke test"']),
                   "color": "black", "has_glowing_text": __import__("zworld.nbt", fromlist=["Byte"]).Byte(0)}})
w.set(30, 65, 30, "spruce_log[axis=y]")
w.fill(29, 66, 29, 31, 67, 31, "spruce_leaves[persistent=true]")
w.fill(20, 65, 50, 30, 65, 50, "rail[shape=east_west]")
w.save(out / "world.npz")

rep = {"anvil_write": anvil.write_regions(w, str(out / "world" / "region"))}
rep["independent_readback"] = validate.compare_regions(w, str(out / "world" / "region"))
box = (x - 1, y - 1, z - 1, x + 9, y + 5, z + 7)
rep["structure_write"] = export.write_structure(w, box, str(out / "smoke_hut.nbt"))
rep["structure_check"] = validate.check_structure(str(out / "smoke_hut.nbt"))
rep["schem_write"] = export.write_schem(w, box, str(out / "smoke_hut.schem"))
rep["schem_check"] = validate.check_schem(str(out / "smoke_hut.schem"))
rep["unsupported_water_blocks"] = validate.water_containment(w)

# probes: every non-air palette entry in situ, plus the template placed at +30 x
probes = []
rng = np.random.default_rng(1)
for i, s in enumerate(w.palette):
    if i == 0:
        continue
    xs, zs, ys = np.nonzero(w.b == i)
    for k in rng.choice(len(xs), min(4, len(xs)), replace=False):
        probes.append({"x": int(xs[k]), "y": int(ys[k]) + w.y0, "z": int(zs[k]), "state": s})
px, py, pz = 40, 70, 8
sub = w.b[box[0]:box[3] + 1, box[2]:box[5] + 1, box[1] - w.y0:box[4] - w.y0 + 1]
for dx, dz, dy in [(1, 1, 1), (5, 1, 3), (2, 2, 1), (8, 6, 1), (5, 7, 1), (9, 7, 5), (2, 6, 1), (4, 4, 0)]:
    probes.append({"x": px + dx, "y": py + dy, "z": pz + dz, "state": w.palette[sub[dx, dz, dy]], "via": "template"})
spec = {"place": [{"template": "zodiac:smoke_hut", "x": px, "y": py, "z": pz}], "probes": probes,
        "forceload": [[0, 0, 63, 63]]}
(out / "probes.json").write_text(json.dumps(spec, indent=1))
(out / "offline_report.json").write_text(json.dumps(rep, indent=1))
print(json.dumps(rep, indent=1))
