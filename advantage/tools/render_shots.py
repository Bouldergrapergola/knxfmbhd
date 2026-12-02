#!/usr/bin/env python3
"""Render preview shots of a built world with Blender Cycles.

  render_shots.py --world out/world.npz --shots data/shots.json --out previews [--only name,name]

shots.json groups: [{"mesh": {"box": [x0,y0,z0,x1,y1,z1] | null, "clip_y": int | null, "plants": bool},
                     "shots": [ ...see blender_render.py... ]}]
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "toolkit"))
from zworld import World  # noqa: E402
from zworld.mesh import build_mesh  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--world", required=True)
ap.add_argument("--shots", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--only", default="")
ap.add_argument("--tmp", default="/tmp/zodiac_render")
a = ap.parse_args()
only = set(filter(None, a.only.split(",")))
Path(a.out).mkdir(parents=True, exist_ok=True)
Path(a.tmp).mkdir(parents=True, exist_ok=True)
w = World.load(a.world)
log = []
for gi, grp in enumerate(json.loads(Path(a.shots).read_text())):
    shots = [s for s in grp["shots"] if not only or s["name"] in only]
    if not shots:
        continue
    t0 = time.time()
    m = grp.get("mesh", {})
    res, stats = build_mesh(w, m.get("box"), m.get("clip_y"), m.get("plants", True))
    npz = f"{a.tmp}/mesh_{gi}.npz"
    np.savez(npz, **res)
    sj = f"{a.tmp}/shots_{gi}.json"
    Path(sj).write_text(json.dumps(shots))
    print(f"group {gi}: mesh {stats} in {time.time() - t0:.1f}s", flush=True)
    t1 = time.time()
    p = subprocess.run(["blender", "-b", "-P", str(ROOT / "tools" / "blender_render.py"), "--", npz, sj, a.out],
                       capture_output=True, text=True)
    keep = [l for l in p.stdout.splitlines() if l.startswith(("RENDERED", "mesh", "denoise", "meshes"))]
    print("\n".join(keep), flush=True)
    if p.returncode != 0 or len([l for l in keep if l.startswith("RENDERED")]) != len(shots):
        print(p.stdout[-2500:], p.stderr[-2500:])
    log.append(dict(group=gi, mesh_quads=stats, shots=[s["name"] for s in shots],
                    mesh_seconds=round(t1 - t0, 1), blender_seconds=round(time.time() - t1, 1)))
Path(a.out, "render_log.json").write_text(json.dumps(log, indent=1))
