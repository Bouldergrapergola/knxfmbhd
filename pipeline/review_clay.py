"""Blockout/clay review renders straight from work/<asset>/build.blend (geometry review before texturing).
usage: blender -b work/<a>/build.blend -P pipeline/review_clay.py -- <asset> <outdir> [samples]
"""
import bpy, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import zscene as Z
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
short, outdir = args[0], args[1]
samples = int(args[2]) if len(args) > 2 else 24
os.makedirs(outdir, exist_ok=True)
spec = Z.load_spec(short)
Z.hide_sources(spec)
Z.clay_override()
Z.world_color((0.18, 0.18, 0.19), 1.0)
for cfg in spec["configs"]:
    coll, objs = Z.build_config(spec, cfg)
    lo, hi = Z.bbox(objs); c = (lo + hi) / 2; L = (hi - lo).length
    lights = bpy.data.collections.new("L_" + cfg); bpy.context.scene.collection.children.link(lights)
    Z.studio_rig(c, L, lights)
    Z.render_settings(1600, 800, samples)
    Z.camera("cam_side", c + Vector((L * 2.2, 0, 0)), c, ortho=L * 1.08, coll=lights)
    bpy.context.scene.render.filepath = os.path.join(outdir, f"{cfg}_side.png"); bpy.ops.render.render(write_still=True)
    Z.camera("cam_34", c + Vector((0.55, -0.62, 0.30)) * L * 1.25, c, lens=50, coll=lights)
    bpy.context.scene.render.filepath = os.path.join(outdir, f"{cfg}_34.png"); bpy.ops.render.render(write_still=True)
    Z.camera("cam_34b", c + Vector((-0.62, 0.55, 0.25)) * L * 1.25, c, lens=50, coll=lights)
    bpy.context.scene.render.filepath = os.path.join(outdir, f"{cfg}_34L.png"); bpy.ops.render.render(write_still=True)
    for o in list(coll.all_objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(coll)
    for o in list(lights.all_objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(lights)
print("CLAY_OK")
