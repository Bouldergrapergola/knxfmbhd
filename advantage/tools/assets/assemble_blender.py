"""Blender-side assembly: mesh.json + textures -> <id>.blend, <id>.glb, preview.png.

Run: blender -b -P assemble_blender.py -- <props_root> <id> [--no-render]
"""
import json
import math
import os
import sys
import time

import bpy
import mathutils
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
root, pid = argv[0], argv[1]
render = "--no-render" not in argv
d = os.path.join(root, pid)
tex_dir = os.path.join(d, "textures")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ------------------------------------------------------------------ material
mat = bpy.data.materials.new(f"M_{pid}")
mat.use_nodes = True
mat.use_backface_culling = True
nt = mat.node_tree
nodes, links = nt.nodes, nt.links
for n in list(nodes):
    nodes.remove(n)
out = nodes.new("ShaderNodeOutputMaterial"); out.location = (700, 0)
bsdf = nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (400, 0)
links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])


def load(name, cs):
    img = bpy.data.images.load(os.path.join(tex_dir, name), check_existing=True)
    img.colorspace_settings.name = cs
    img.pack()
    return img


def tex_node(img, x, y):
    t = nodes.new("ShaderNodeTexImage"); t.image = img; t.location = (x, y)
    t.interpolation = "Linear"; t.extension = "EXTEND"
    return t


alb = tex_node(load(f"{pid}_albedo.png", "sRGB"), -500, 300)
nrm = tex_node(load(f"{pid}_normal.png", "Non-Color"), -500, -100)
orm = tex_node(load(f"{pid}_orm.png", "Non-Color"), -500, -500)
links.new(alb.outputs["Color"], bsdf.inputs["Base Color"])
nmap = nodes.new("ShaderNodeNormalMap"); nmap.location = (100, -200); nmap.space = "TANGENT"
links.new(nrm.outputs["Color"], nmap.inputs["Color"])
links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
sep = nodes.new("ShaderNodeSeparateColor"); sep.location = (-150, -500)
links.new(orm.outputs["Color"], sep.inputs["Color"])
links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
# glTF occlusion channel (R) via the exporter's custom group
ng = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
ng.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
grp = nodes.new("ShaderNodeGroup"); grp.node_tree = ng; grp.location = (100, -500)
links.new(sep.outputs["Red"], grp.inputs["Occlusion"])
bsdf.inputs["Specular IOR Level"].default_value = 0.5

# ---------------------------------------------------------------------- mesh
data = json.load(open(os.path.join(d, "mesh.json")))
objs = []
for part, p in data["parts"].items():
    V = np.array(p["positions"], np.float32)
    Tr = np.array(p["tris"], np.int32)
    me = bpy.data.meshes.new(part)
    me.from_pydata(V.tolist(), [], Tr.tolist())
    me.update()
    uv = np.array(p["uvs"], np.float32)
    vi = np.zeros(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    layer = me.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", uv[vi].ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.use_auto_smooth = True
    me.normals_split_custom_set_from_vertices(np.array(p["normals"], np.float32).tolist())
    me.materials.append(mat)
    ob = bpy.data.objects.new(part, me)
    scene.collection.objects.link(ob)
    objs.append(ob)

# bounds
allv = np.concatenate([np.array(p["positions"]) for p in data["parts"].values()])
lo, hi = allv.min(0), allv.max(0)
center = (lo + hi) / 2
radius = float(np.linalg.norm(hi - lo) / 2)

# ----------------------------------------------------------------- save+export
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(d, f"{pid}.blend"), compress=True)
bpy.ops.export_scene.gltf(
    filepath=os.path.join(d, f"{pid}.glb"), export_format="GLB", export_yup=True,
    export_apply=False, export_normals=True, export_texcoords=True, export_materials="EXPORT",
    export_image_format="AUTO", export_cameras=False, export_lights=False)
print(f"[{pid}] blend + glb written")

if not render:
    sys.exit(0)

# --------------------------------------------------------------------- render
t0 = time.time()
# ground
bpy.ops.mesh.primitive_plane_add(size=90, location=(0, 0, 0))
ground = bpy.context.active_object
gm = bpy.data.materials.new("ground"); gm.use_nodes = True
gb = gm.node_tree.nodes["Principled BSDF"]
gb.inputs["Base Color"].default_value = (0.20, 0.20, 0.205, 1)
gb.inputs["Roughness"].default_value = 0.92
ground.data.materials.append(gm)
# world: soft cool sky
world = bpy.data.worlds.new("w"); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.62, 0.66, 0.72, 1); bg.inputs["Strength"].default_value = 0.8
# sun
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 2.2; sun.angle = math.radians(7)
sun.color = (1.0, 0.95, 0.88)
so = bpy.data.objects.new("sun", sun); scene.collection.objects.link(so)
so.rotation_euler = (math.radians(52), math.radians(8), math.radians(-38))
# fill area light
fill = bpy.data.lights.new("fill", "AREA"); fill.energy = 90; fill.size = 4
fo = bpy.data.objects.new("fill", fill); scene.collection.objects.link(fo)
fo.location = (3.0, -3.5, 2.0)
fo.rotation_euler = (math.radians(65), 0, math.radians(40))
# camera
cam = bpy.data.cameras.new("cam"); cam.lens = 50
co = bpy.data.objects.new("cam", cam); scene.collection.objects.link(co)
scene.camera = co
from bpy_extras.object_utils import world_to_camera_view
r = scene.render
r.resolution_x, r.resolution_y = 960, 720
dv = [-0.78, -1.0, 0.50]
for a in argv:
    if a.startswith("--camdir="):
        dv = [float(x) for x in a.split("=")[1].split(",")]
dirv = mathutils.Vector(dv).normalized()
cen = mathutils.Vector(center.tolist())
corners = [mathutils.Vector((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
dist = radius * 3.0
for _ in range(8):
    co.location = cen + dirv * dist
    co.rotation_euler = (cen - co.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    pts = [world_to_camera_view(scene, co, c) for c in corners]
    ext = max(max(abs(p.x - 0.5) for p in pts) * 2, max(abs(p.y - 0.5) for p in pts) * 2)
    dist *= ext / 0.86
    if abs(ext - 0.86) < 0.01:
        break
co.location = cen + dirv * dist
co.rotation_euler = (cen - co.location).to_track_quat("-Z", "Y").to_euler()
r.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 6
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1440, 100
r.threads_mode = "AUTO"
scene.view_settings.view_transform = "Filmic"
scene.view_settings.look = "Medium Contrast"
r.film_transparent = False
r.image_settings.file_format = "PNG"
r.filepath = os.path.join(d, "preview_hi.png")
bpy.ops.render.render(write_still=True)
print(f"[{pid}] render {time.time()-t0:.1f}s")

# optional close-up: --detail=px,py,pz,tx,ty,tz,lens  -> preview_detail.png (direct 960x720, 32 spp)
for a in argv:
    if a.startswith("--detail="):
        v = [float(x) for x in a.split("=")[1].split(",")]
        co.location = mathutils.Vector(v[0:3])
        co.rotation_euler = (mathutils.Vector(v[3:6]) - co.location).to_track_quat("-Z", "Y").to_euler()
        cam.lens = v[6]
        scene.cycles.samples = 40
        r.resolution_x, r.resolution_y = 960, 720
        r.filepath = os.path.join(d, "preview_detail.png")
        bpy.ops.render.render(write_still=True)
        print(f"[{pid}] detail render done")
