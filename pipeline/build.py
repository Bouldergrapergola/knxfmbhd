"""Blender entry: build an asset from its definition module.
usage: blender -b --factory-startup -P pipeline/build.py -- <asset_short>            (model + uv)
       blender -b work/<a>/model.blend -P pipeline/build.py -- <asset_short> --uv-only  (re-run uv stage)
Outputs work/<asset>/model.blend, build.blend and spec.json
"""
import bpy, sys, os, json, math, importlib, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "pipeline"), os.path.join(ROOT, "assets", "defs")]
import zgeo as S

S.bpy = bpy
argv = sys.argv[sys.argv.index("--") + 1:]
short = argv[0]
out = os.path.join(ROOT, "work", short); os.makedirs(out, exist_ok=True)
t0 = time.time()

if "--uv-only" not in argv:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
    bpy.context.scene.unit_settings.system = "METRIC"
    mod = importlib.import_module(short)
    meta = mod.build(S)
    meta["model_seconds"] = {"model": round(time.time() - t0, 2), **{k: round(v, 2) for k, v in S.TIMING.items()}}
    print("MODEL_DONE", meta["model_seconds"])
    if "--meta-only" in argv:
        # refresh decals/zones/anchors/configs in spec.json without touching geometry or UVs
        sp = os.path.join(out, "spec.json"); spec = json.load(open(sp))
        for k in ("decals", "zones", "anchors", "configs", "default_config", "display_name", "category", "family", "manufacturer"):
            spec[k] = meta[k]
        for aid, a in meta["attachments"].items():
            spec["attachments"][aid].update({k: v for k, v in a.items() if k not in ("objects", "root")})
        json.dump(spec, open(sp, "w"), indent=1)
        print("META_OK"); sys.exit(0)
    with open(os.path.join(out, "model_meta.json"), "w") as f:
        json.dump(meta, f, indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "model.blend"), compress=True)
    if "--model-only" in argv:
        print("MODEL_ONLY_OK"); sys.exit(0)
else:
    with open(os.path.join(out, "model_meta.json")) as f:
        meta = json.load(f)

# ---- texture sets: gather, unwrap, size by texel density
texsets = {}
for o in bpy.data.objects:
    if o.type == "MESH" and "zd_texset" in o and "zd_untextured" not in o:
        texsets.setdefault(o["zd_texset"], []).append(o)

policy = dict(meta["texsets"])
for a in meta["attachments"].values():
    policy.update(a["texsets"])


def tri_area(me, mw):
    me.calc_loop_triangles()
    a3 = 0.0; auv = 0.0
    uv = me.uv_layers.active.data if me.uv_layers else None
    for t in me.loop_triangles:
        v = [mw @ me.vertices[i].co for i in t.vertices]
        a3 += ((v[1] - v[0]).cross(v[2] - v[0])).length / 2
        if uv:
            p = [uv[l].uv for l in t.loops]
            auv += abs((p[1].x - p[0].x) * (p[2].y - p[0].y) - (p[2].x - p[0].x) * (p[1].y - p[0].y)) / 2
    return a3, auv


t1 = time.time()
ts_out = {}
for name, objs in texsets.items():
    print("UVSTART", name, [(o.name, o.visible_get(), o.data.users, len(o.data.polygons)) for o in objs], flush=True)
    tt = time.time(); S.uv_unwrap(objs); print("UV", name, len(objs), round(time.time() - tt, 2), flush=True)
    a3 = auv = 0.0
    for o in objs:
        x, y = tri_area(o.data, o.matrix_world)
        a3 += x; auv += y
    pol = policy.get(name, {"target_density": 2400, "max_size": 1024})
    size = 256
    while size < pol["max_size"] and size * math.sqrt(auv / a3) < pol["target_density"] * 0.92:
        size *= 2
    ts_out[name] = {"objects": [o.name for o in objs], "size": size, "area_m2": a3, "uv_coverage": auv,
                    "density_px_per_m": size * math.sqrt(auv / a3), "target_density": pol["target_density"]}
    for i, o in enumerate(objs):
        o["zd_part_index"] = i

stats = {}
for o in bpy.data.objects:
    if o.type == "MESH":
        o.data.calc_loop_triangles()
        stats[o.name] = {"tris": len(o.data.loop_triangles), "verts": len(o.data.vertices)}

meta["texture_sets"] = ts_out
meta["build_stats"] = stats
meta["uv_seconds"] = round(time.time() - t1, 2)
with open(os.path.join(out, "spec.json"), "w") as f:
    json.dump(meta, f, indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "build.blend"), compress=True)
print("BUILD_OK", short, "tris_total", sum(v["tris"] for v in stats.values()), "texsets",
      {k: (v["size"], round(v["density_px_per_m"])) for k, v in ts_out.items()}, "uv_s", meta["uv_seconds"])
