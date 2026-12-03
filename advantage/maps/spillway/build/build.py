#!/usr/bin/env python3
"""Deterministic full build of SPILLWAY (WORLD-001).

  build.py [--out DIR] [--no-anvil] [--stop-after terrain|dam|structures]

Outputs (under --out, default maps/spillway/out):
  world.npz            voxel cache (source for previews / verification)
  world/region/*.mca   Anvil regions (Java 1.21.1, DataVersion 3955)
  data/*.json          resolved spatial + gameplay metadata
  maps/*.png           top-down, elevation and annotated plan sheets
  build_report.json    timings, counts, validation
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "toolkit"))
sys.path.insert(0, str(HERE))

import plan as P  # noqa: E402
import terrain as T  # noqa: E402
import dam as DM  # noqa: E402
from zworld import World, anvil, validate, render2d, blocks  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE.parent / "out"))
    ap.add_argument("--no-anvil", action="store_true")
    ap.add_argument("--stop-after", default="")
    a = ap.parse_args()
    out = Path(a.out)
    (out / "maps").mkdir(parents=True, exist_ok=True)
    (out / "data").mkdir(exist_ok=True)
    rep, t0 = {"map": P.MAP, "stages": {}}, time.time()

    def stage(name, t):
        rep["stages"][name] = round(time.time() - t, 2)
        print(f"[{time.time() - t0:6.1f}s] {name}", flush=True)

    seed = P.MAP["seed"]
    rng = np.random.default_rng(seed)
    t = time.time()
    H, F = T.base_height(seed)
    H = T.apply_pads(H)
    roads = []
    road_z = np.zeros(T.SX)
    for r in P.ROADS:
        r = dict(r)
        if "contour" in r:
            cp = T.contour_pts(H, F, r["contour"])
            r["pts"] = r.get("head", []) + cp + r.get("tail", [])
            xs = np.array([p[0] for p in cp])[::-1]
            road_z = np.interp(np.arange(T.SX), xs, np.array([p[1] for p in cp])[::-1], left=0, right=0)
        roads.append(r)
    H, qmask = T.carve_quarry(H, F, road_z)
    H, kind, half, rroads = T.apply_roads(H, roads)
    w = World(T.SX, T.SZ, P.MAP["y_min"], P.MAP["y_max"] - P.MAP["y_min"] + 1)
    Hi, slope = T.voxelize(w, H, F, kind, half, qmask, rng)
    stage("terrain", t)
    ctx = dict(H=H, Hi=Hi, F=F, kind=kind, slope=slope, qmask=qmask, roads=rroads, rng=rng, rep=rep)

    if a.stop_after != "terrain":
        t = time.time()
        rep["dam"] = DM.build_dam(w, rng)
        rep["tunnels"] = {tn["id"]: T.carve_tunnel(w, tn["pts"], tn["w"], tn["h"]) for tn in P.TUNNELS}
        rep["water"] = T.fill_water(w, F)
        stage("dam+water", t)
    if a.stop_after not in ("terrain", "dam"):
        try:
            import structures as S
        except ModuleNotFoundError:
            S = None
        if S:
            t = time.time()
            rep["structures"] = S.build_all(w, ctx)
            stage("structures", t)

    t = time.time()
    from zworld.connect import fix_connections
    rep["connections_fixed"] = fix_connections(w)
    stage("connections", t)

    t = time.time()
    rep["unsupported_water_blocks"] = validate.water_containment(w)
    rpt = ROOT / ".cache" / "mc" / "blocks-1.21.1.json"
    if rpt.exists():
        from zworld.states import check_palette
        rep["block_states"] = check_palette(w, str(rpt))
    else:
        rep["block_states"] = "skipped: run tools/mc_server.py reports first"
    rep["palette_size"] = len(w.palette)
    rep["non_air_blocks"] = int((w.b != 0).sum())
    w.save(out / "world.npz")
    np.save(out / "heightmap.npy", w.surface().astype(np.int16))
    stage("cache", t)

    t = time.time()
    gp = ctx.get("gameplay")
    render2d.topdown(w, 2).save(out / "maps" / "spillway_topdown.png")
    render2d.elevation(w, 2).save(out / "maps" / "spillway_elevation.png")
    render2d.plan_map(w, P, gp, 2, "ZODIAC WORLD-001 SPILLWAY - master plan over built world data").save(
        out / "maps" / "spillway_masterplan.png")
    rep["preview_missing_colors"] = blocks.missing_colors()
    stage("maps", t)

    plan_json = {k: getattr(P, k) for k in ("MAP", "LEVELS", "RIVER", "DAM", "PADS", "QUARRY", "BRIDGES", "TUNNELS",
                                             "DISTRICTS", "BUILDINGS", "TANKS", "RUINS", "CHURCH", "LANDMARKS", "PYLONS")}
    plan_json["ROADS_RESOLVED"] = rroads
    plan_json["BUILDINGS_RESOLVED"] = ctx.get("buildings_resolved", [])
    (out / "data" / "masterplan.json").write_text(json.dumps(plan_json, indent=1))
    Pl = ctx.get("placements")
    if Pl:
        (out / "data" / "placements_layerB.json").write_text(json.dumps(dict(
            schema="zodiac.advantage.placements/0.1", map=P.MAP["id"], units="metres = blocks",
            axes="x east, y up, z south; pos is the asset origin (floor props: footprint centre on the floor top)",
            yaw="degrees, 0 = asset front faces south (+Z), 90 west, 180 north, 270 east",
            layers="Layer A = vanilla blocks in the world data (fallback_cells); Layer B = this manifest",
            items=Pl.items), indent=1))
        (out / "data" / "rooms.json").write_text(json.dumps(Pl.rooms, indent=1))
        t = time.time()
        from zworld import reach as RC
        rbox = (280, 55, 168, 372, 112, 312)
        res = RC.reach(w, rbox, [(360, 66, 182), (362, 66, 186)])
        targets = {k: v for k, v in Pl.anchors.items() if k != "containers"}
        targets.update({c["id"]: c["pos"] for c in Pl.anchors.get("containers", [])})
        rep["slice_reachability"] = RC.report(res, targets, Pl.rooms)
        stage("reachability", t)
    if gp:
        (out / "data" / "gameplay.json").write_text(json.dumps(gp, indent=1))

    if not a.no_anvil:
        t = time.time()
        rep["anvil"] = anvil.write_regions(w, str(out / "world" / "region"), P.MAP["data_version"], P.MAP["biome"])
        stage("anvil", t)
    rep["total_seconds"] = round(time.time() - t0, 1)
    (out / "build_report.json").write_text(json.dumps(rep, indent=1, default=str))
    print(json.dumps({k: v for k, v in rep.items() if k not in ("map",)}, indent=1, default=str)[:3000])


if __name__ == "__main__":
    main()
