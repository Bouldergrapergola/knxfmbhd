"""Bake mesh maps (geometry buffers) per texture set.
usage: blender -b work/<a>/build.blend -P pipeline/bake.py -- <asset> [texset ...]
Writes work/<asset>/maps/<texset>.npz with:
  sid  (H,W) int16  surface id (library index), -1 = empty texel
  part (H,W) int16  part index within texture set
  pos  (H,W,3) f32  asset-space position (m)
  nrm  (H,W,3) f16  shading normal (asset space)
  ao   (H,W)   f16  ambient occlusion (20 mm)
  e1,e2 (H,W)  f16  edge curvature, narrow (0.8 mm) and wide (2.5 mm) bevel probes
Arrays are bottom-up (row 0 = v 0), matching Blender image buffers.
"""
import bpy, sys, os, json, time
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index("--") + 1:]
short = argv[0]
with open(os.path.join(ROOT, "work", short, "spec.json")) as f:
    spec = json.load(f)
only = set(argv[1:])
outdir = os.path.join(ROOT, "work", short, "maps"); os.makedirs(outdir, exist_ok=True)

sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.render.bake.margin = 0
sc.render.bake.use_clear = True

# ---- bake material
mat = bpy.data.materials.new("ZD_BAKE"); mat.use_nodes = True
nt = mat.node_tree; N = nt.nodes; L = nt.links
for n in list(N): N.remove(n)
out = N.new("ShaderNodeOutputMaterial")
emi = N.new("ShaderNodeEmission"); emi.inputs["Strength"].default_value = 1.0
L.new(emi.outputs[0], out.inputs["Surface"])
img_node = N.new("ShaderNodeTexImage"); N.active = img_node; img_node.select = True
geo = N.new("ShaderNodeNewGeometry")
a_sid = N.new("ShaderNodeAttribute"); a_sid.attribute_type = "GEOMETRY"; a_sid.attribute_name = "zd_surface"
a_part = N.new("ShaderNodeAttribute"); a_part.attribute_type = "OBJECT"; a_part.attribute_name = "zd_part_index"
c_id = N.new("ShaderNodeCombineXYZ")
L.new(a_sid.outputs["Fac"], c_id.inputs[0]); L.new(a_part.outputs["Fac"], c_id.inputs[1]); c_id.inputs[2].default_value = 1.0
ao = N.new("ShaderNodeAmbientOcclusion"); ao.samples = 6; ao.inputs["Distance"].default_value = 0.02


def edge(radius):
    bv = N.new("ShaderNodeBevel"); bv.samples = 6; bv.inputs["Radius"].default_value = radius
    dp = N.new("ShaderNodeVectorMath"); dp.operation = "DOT_PRODUCT"
    L.new(bv.outputs[0], dp.inputs[0]); L.new(geo.outputs["Normal"], dp.inputs[1])
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    L.new(dp.outputs["Value"], inv.inputs[1])
    return inv.outputs[0]


c_misc = N.new("ShaderNodeCombineXYZ")
L.new(ao.outputs["AO"], c_misc.inputs[0]); L.new(edge(0.0008), c_misc.inputs[1]); L.new(edge(0.0025), c_misc.inputs[2])
PASSES = {"id": (c_id.outputs[0], 1), "pos": (geo.outputs["Position"], 1), "nrm": (geo.outputs["Normal"], 1), "misc": (c_misc.outputs[0], 12)}

meshes = [o for o in bpy.data.objects if o.type == "MESH"]
report = {}
for ts, info in spec["texture_sets"].items():
    if only and ts not in only: continue
    t0 = time.time()
    objs = [bpy.data.objects[n] for n in info["objects"]]
    names = set(info["objects"])
    for o in meshes:
        o.hide_render = o.name not in names
    for c in bpy.data.collections:
        c.hide_render = False
    for o in objs:
        o.data.materials.clear(); o.data.materials.append(mat)
        o.hide_set(False); o.hide_viewport = False
    size = info["size"]
    img = bpy.data.images.new("bake_" + ts, size, size, alpha=True, float_buffer=True)
    img_node.image = img
    for o in bpy.data.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    res = {}
    for p, (sock, spp) in PASSES.items():
        for l in list(emi.inputs["Color"].links): L.remove(l)
        L.new(sock, emi.inputs["Color"])
        sc.cycles.samples = spp
        img.generated_color = (0, 0, 0, 0)
        bpy.ops.object.bake(type="EMIT", margin=0, use_clear=True)
        a = np.empty(size * size * 4, np.float32); img.pixels.foreach_get(a)
        res[p] = a.reshape(size, size, 4)
    cov = res["id"][..., 2] > 0.5
    sid = np.where(cov, np.rint(res["id"][..., 0]), -1).astype(np.int16)
    part = np.where(cov, np.rint(res["id"][..., 1]), -1).astype(np.int16)
    np.savez(os.path.join(outdir, ts + ".npz"), sid=sid, part=part, pos=res["pos"][..., :3].astype(np.float32),
             nrm=res["nrm"][..., :3].astype(np.float16), ao=res["misc"][..., 0].astype(np.float16),
             e1=res["misc"][..., 1].astype(np.float16), e2=res["misc"][..., 2].astype(np.float16))
    bpy.data.images.remove(img)
    report[ts] = {"size": size, "coverage": float(cov.mean()), "seconds": round(time.time() - t0, 1),
                  "knurl": {str(i): list(o["zd_knurl"]) for i, o in enumerate(objs) if "zd_knurl" in o}}
    print("BAKED", ts, report[ts], flush=True)
with open(os.path.join(outdir, "bake_report.json"), "w") as f:
    json.dump(report, f, indent=1)
print("BAKE_OK")
