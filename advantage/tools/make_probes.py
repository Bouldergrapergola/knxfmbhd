#!/usr/bin/env python3
"""Generate server probes for a built world: samples of every palette entry,
all block entities and all gameplay anchor points.

  make_probes.py world.npz [gameplay.json] out.json [per_state=5]
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "toolkit"))
from zworld import World  # noqa: E402

w = World.load(sys.argv[1])
gp = json.loads(Path(sys.argv[2]).read_text()) if len(sys.argv) > 4 or sys.argv[2].endswith("gameplay.json") else None
out = sys.argv[3] if gp else sys.argv[2]
per = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 5
rng = np.random.default_rng(7)
probes = []
flat = w.b.reshape(-1)
order = np.argsort(flat, kind="stable")
bounds = np.searchsorted(flat[order], np.arange(len(w.palette) + 1))
for i, s in enumerate(w.palette):
    if i == 0 or bounds[i + 1] == bounds[i]:
        continue
    idx = order[bounds[i]:bounds[i + 1]]
    for k in rng.choice(idx, min(per, len(idx)), replace=False):
        x, z, y = np.unravel_index(int(k), w.b.shape)
        probes.append({"x": int(x), "y": int(y) + w.y0, "z": int(z), "state": s, "why": "palette"})
for (x, y, z), be in w.block_entities.items():
    probes.append({"x": x, "y": y, "z": z, "state": w.get(x, y, z), "why": "block_entity"})
if gp:
    for key in ("extraction_zones", "quest_locations", "interactive_objects"):
        for e in gp[key]:
            x, y, z = e["pos"]
            probes.append({"x": x, "y": y, "z": z, "state": w.get(x, y, z), "why": e["id"]})
Path(out).write_text(json.dumps({"probes": probes}, indent=0))
print(len(probes), "probes over", len({(p['x'] >> 4, p['z'] >> 4) for p in probes}), "chunks")
