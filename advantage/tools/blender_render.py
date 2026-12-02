"""Blender (headless, Cycles CPU) renderer for zworld mesh arrays.

  blender -b -P blender_render.py -- mesh.npz shots.json out_dir

shots.json: [{"name", "cam":[x,y,z], "target":[x,y,z], "lens":35, "res":[1600,900],
              "samples":48, "ortho":null, "sun_elev":32, "sun_rot":150}]  (Minecraft coords)
"""
import json
import math
import sys
import time

import bpy
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
mesh_path, shots_path, out_dir = argv[:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
d = np.load(mesh_path)


def mc(p):
    return Vector((p[0], -p[2], p[1]))


def material(name, kind):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    if kind in ("opaque", "emissive"):
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name = "Col"
        nt.links.new(a.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.9
        if kind == "emissive":
            nt.links.new(a.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = 12.0
    elif kind == "water":
        bsdf.inputs["Base Color"].default_value = (0.012, 0.035, 0.04, 1)
        bsdf.inputs["Roughness"].default_value = 0.07
    elif kind == "glass":
        bsdf.inputs["Base Color"].default_value = (0.02, 0.035, 0.045, 1)
        bsdf.inputs["Roughness"].default_value = 0.04
    return m


t0 = time.time()
for g in ("opaque", "water", "glass", "emissive"):
    v, c = d[g + "_v"], d[g + "_c"]
    if not len(v):
        continue
    n = len(v) // 4
    me = bpy.data.meshes.new(g)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.ravel())
    me.loops.add(len(v))
    me.loops.foreach_set("vertex_index", np.arange(len(v), dtype=np.int32))
    me.polygons.add(n)
    me.polygons.foreach_set("loop_start", np.arange(0, len(v), 4, dtype=np.int32))
    try:
        me.polygons.foreach_set("loop_total", np.full(n, 4, dtype=np.int32))
    except Exception:
        pass
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    cc = np.ones((len(v), 4), np.float32)
    cc[:, :3] = np.repeat(c, 4, axis=0)
    ca.data.foreach_set("color", cc.ravel())
    me.update()
    ob = bpy.data.objects.new(g, me)
    sc.collection.objects.link(ob)
    me.materials.append(material(g, g))
    print(f"mesh {g}: {n} quads", flush=True)
print(f"meshes built in {time.time() - t0:.1f}s", flush=True)

world = bpy.data.worlds.new("sky")
sc.world = world
world.use_nodes = True
wn = world.node_tree
sky = wn.nodes.new("ShaderNodeTexSky")
sky.sky_type = "NISHITA"
sky.air_density, sky.dust_density, sky.ozone_density = 1.3, 4.0, 1.5
wn.links.new(sky.outputs["Color"], wn.nodes["Background"].inputs["Color"])
wn.nodes["Background"].inputs["Strength"].default_value = 0.16

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.05
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.render.use_persistent_data = True
try:
    sc.cycles.use_denoising = bool(bpy.app.build_options.openimagedenoise)
    print("denoise:", sc.cycles.use_denoising, flush=True)
except Exception:
    sc.cycles.use_denoising = False
try:
    sc.view_settings.view_transform = "Filmic"
    sc.view_settings.look = "Medium High Contrast"
except Exception as e:
    print("view transform fallback", e)

cam_d = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam
cam_d.clip_start, cam_d.clip_end = 0.5, 4000

for s in json.load(open(shots_path)):
    t1 = time.time()
    cam.location = mc(s["cam"])
    cam.rotation_euler = (mc(s["target"]) - cam.location).to_track_quat("-Z", "Y").to_euler()
    if s.get("ortho"):
        cam_d.type, cam_d.ortho_scale = "ORTHO", s["ortho"]
    else:
        cam_d.type, cam_d.lens = "PERSP", s.get("lens", 35)
    sky.sun_elevation = math.radians(s.get("sun_elev", 30))
    sky.sun_rotation = math.radians(s.get("sun_rot", 140))
    sky.sun_intensity = s.get("sun_int", 0.3)
    sc.view_settings.exposure = s.get("exposure", 0.0)
    sc.cycles.samples = s.get("samples", 48)
    sc.render.resolution_x, sc.render.resolution_y = s.get("res", [1600, 900])
    sc.render.filepath = f"{out_dir}/{s['name']}.png"
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {s['name']} in {time.time() - t1:.1f}s", flush=True)
