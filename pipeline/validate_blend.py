"""Geometry / UV / anchor / intersection validation inside Blender.
usage: blender -b assets/blend/<a>.blend -P pipeline/validate_blend.py -- <asset>
Writes reports/<asset>/validate_blend.json
"""
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils.bvhtree import BVHTree
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import zscene as Z

short = sys.argv[sys.argv.index("--") + 1]
spec = Z.load_spec(short)
rep = {"asset": spec["asset_id"], "texture_sets": {}, "objects": {}, "anchors": {}, "intersections": {}}


def raster_overlap(tris_uv, res=1024):
    cnt = np.zeros((res, res), np.uint16)
    for t in tris_uv:
        p = t * res
        x0, y0 = np.floor(p.min(0)).astype(int); x1, y1 = np.ceil(p.max(0)).astype(int)
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, res), min(y1, res)
        if x1 <= x0 or y1 <= y0: continue
        xs, ys = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        a, b, c = p
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-12: continue
        l1 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / d
        l2 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / d
        inside = (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
        cnt[y0:y1, x0:x1] += inside.astype(np.uint16)
    return cnt


for ts, info in spec["texture_sets"].items():
    tris_uv = []; aniso = []; dens = []; areas = []; oob = 0
    for n in info["objects"]:
        o = bpy.data.objects[n]; me = o.data; me.calc_loop_triangles(); uv = me.uv_layers.active.data
        mw = o.matrix_world
        for t in me.loop_triangles:
            P = [mw @ me.vertices[i].co for i in t.vertices]
            U = np.array([uv[l].uv[:] for l in t.loops], np.float64)
            if (U < -1e-4).any() or (U > 1 + 1e-4).any(): oob += 1
            tris_uv.append(U)
            e1 = P[1] - P[0]; e2 = P[2] - P[0]
            a3 = e1.cross(e2).length / 2
            if a3 < 1e-12: continue
            # local 2D frame of the 3D triangle
            ex = e1.normalized(); ez = e1.cross(e2).normalized(); ey = ez.cross(ex)
            X = np.array([[0, 0], [e1.dot(ex), e1.dot(ey)], [e2.dot(ex), e2.dot(ey)]])
            Mx = np.array([X[1] - X[0], X[2] - X[0]]).T; Mu = np.array([U[1] - U[0], U[2] - U[0]]).T
            try: J = Mu @ np.linalg.inv(Mx)
            except np.linalg.LinAlgError: continue
            s = np.linalg.svd(J, compute_uv=False) * info["size"]
            if s[1] <= 0: continue
            aniso.append(s[0] / s[1]); dens.append(math.sqrt(s[0] * s[1])); areas.append(a3)
    cnt = raster_overlap(tris_uv)
    used = (cnt > 0).sum(); over = (cnt > 1).sum()
    aniso = np.array(aniso); dens = np.array(dens); w = np.array(areas) / np.sum(areas)
    med = float(np.median(dens))
    order = np.argsort(aniso); cw = np.cumsum(w[order])
    p95 = float(aniso[order][np.searchsorted(cw, 0.95)])
    out_band = float(w[(dens < med * 0.65) | (dens > med * 1.35)].sum())
    rep["texture_sets"][ts] = {"size": info["size"], "uv_fill": float(used / cnt.size), "uv_overlap_frac": float(over / max(used, 1)),
                               "uv_out_of_bounds_tris": oob, "density_median_px_per_m": med, "stretch_aniso_p95": p95,
                               "area_frac_density_outside_35pct": out_band}

for o in bpy.data.objects:
    if o.type != "MESH" or "zd_texset" not in o or "." in o.name or "zd_untextured" in o: continue
    bm = bmesh.new(); bm.from_mesh(o.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    loose = sum(1 for v in bm.verts if not v.link_faces)
    degen = sum(1 for f in bm.faces if f.calc_area() < 1e-11)
    o.data.calc_loop_triangles()
    rep["objects"][o.name] = {"texset": o["zd_texset"], "tris": len(o.data.loop_triangles), "verts": len(o.data.vertices),
                              "non_manifold_edges": nm, "loose_verts": loose, "degenerate_faces": degen,
                              "custom_normals": o.data.has_custom_normals, "materials": [m.name for m in o.data.materials if m]}
    bm.free()

for n, a in spec["anchors"].items():
    rep["anchors"][n] = {"exists": n in bpy.data.objects, "slot": a["slot"]}


def bvh(objs, inset=0.0):
    """inset > 0 pulls vertices inward along their normals: coplanar mount contact is not penetration."""
    verts = []; polys = []; off = 0
    for o in objs:
        me = o.data; mw = o.matrix_world; nm = mw.to_3x3().normalized()
        verts += [mw @ (v.co - v.normal * inset) if inset else mw @ v.co for v in me.vertices]
        polys += [[i + off for i in p.vertices] for p in me.polygons]
        off += len(me.vertices)
    return BVHTree.FromPolygons(verts, polys, epsilon=0.0)


for c in list(bpy.data.collections):
    if c.name.startswith("CFG_"):
        for o in list(c.all_objects): bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
base = [o for o in bpy.data.objects["WPN_ROOT"].children_recursive if o.type == "MESH"]
base_t = bvh(base)
for cfg in spec["configs"]:
    coll, objs = Z.build_config(spec, cfg)
    bpy.context.view_layer.update()
    for att_id in spec["configs"][cfg].values():
        root_name = spec["attachments"][att_id]["root"]
        roots = [o for o in coll.all_objects if o.get("zd_asset") == att_id]
        meshes = [o for o in roots[0].children_recursive if o.type == "MESH"]
        pairs = base_t.overlap(bvh(meshes, inset=0.0002))
        rep["intersections"][f"{cfg}:{att_id}"] = {"tri_pairs_with_base": len(pairs)}

json_path = os.path.join(ROOT, "reports", short); os.makedirs(json_path, exist_ok=True)
json.dump(rep, open(os.path.join(json_path, "validate_blend.json"), "w"), indent=1)
print("VALIDATE_BLEND_OK")
