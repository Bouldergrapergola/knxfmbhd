"""Assemble final materials, save the editable master .blend and export GLBs.
usage: blender -b work/<a>/build.blend -P pipeline/assemble.py -- <asset> [condition]
"""
import bpy, sys, os, json, math
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import zscene as Z

argv = sys.argv[sys.argv.index("--") + 1:]
short = argv[0]; cond = argv[1] if len(argv) > 1 else "field"
spec = Z.load_spec(short)
LIB = json.load(open(os.path.join(ROOT, "library", "materials.json")))
manifest = json.load(open(os.path.join(ROOT, "assets", "textures", short, "texture_manifest.json")))
EXP = os.path.join(ROOT, "assets", "export"); os.makedirs(os.path.join(EXP, "glb", "att"), exist_ok=True)


def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


def gltf_out_group():
    ng = bpy.data.node_groups.get("glTF Material Output")
    if not ng:
        ng = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
        ng.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    return ng


def load_img(rel, noncolor):
    p = os.path.join(ROOT, rel)
    img = bpy.data.images.load(p, check_existing=True)
    if noncolor: img.colorspace_settings.name = "Non-Color"
    return img


def texset_material(ts):
    m = bpy.data.materials.new("M_" + ts); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    bsdf = N["Principled BSDF"]
    paths = manifest[ts][cond]
    bc = N.new("ShaderNodeTexImage"); bc.image = load_img(paths["BaseColor"], False); bc.name = "BaseColor"
    orm = N.new("ShaderNodeTexImage"); orm.image = load_img(paths["ORM"], True); orm.name = "ORM"
    nrm = N.new("ShaderNodeTexImage"); nrm.image = load_img(paths["Normal"], True); nrm.name = "Normal"
    sep = N.new("ShaderNodeSeparateColor")
    nm = N.new("ShaderNodeNormalMap")
    L.new(bc.outputs["Color"], bsdf.inputs["Base Color"])
    L.new(orm.outputs["Color"], sep.inputs[0])
    L.new(sep.outputs["Green"], bsdf.inputs["Roughness"]); L.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    L.new(nrm.outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    g = N.new("ShaderNodeGroup"); g.node_tree = gltf_out_group()
    L.new(sep.outputs["Red"], g.inputs["Occlusion"])
    m["zd_texset"] = ts; m["zd_condition"] = cond
    return m


def glass_material(name, tint, alpha):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(tint), 1); b.inputs["Roughness"].default_value = 0.03
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = 0.0
    m.blend_method = "BLEND"
    return m


def make_reticle_png(path, px=256):
    yy, xx = np.mgrid[0:px, 0:px].astype(np.float32)
    c = (px - 1) / 2; r = np.hypot(xx - c, yy - c)
    ring = np.clip(1 - np.abs(r - px * 0.36) / 2.2, 0, 1)
    dot = np.clip(1 - (r - px * 0.022) / 1.5, 0, 1)
    ticks = ((np.abs(xx - c) < 1.6) & (np.abs(r - px * 0.43) < px * 0.04)) | ((np.abs(yy - c) < 1.6) & (yy > c) & (np.abs(r - px * 0.43) < px * 0.04))
    a = np.clip(np.maximum(np.maximum(ring, dot), ticks.astype(np.float32)), 0, 1)
    img = bpy.data.images.new("T_reticle_ara", px, px, alpha=True)
    rgba = np.zeros((px, px, 4), np.float32); rgba[..., 0] = 1.0; rgba[..., 1] = 0.16; rgba[..., 2] = 0.06; rgba[..., 3] = a
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = path; img.file_format = "PNG"; img.save()
    # switch from in-memory generated image to the saved file, otherwise reopened masters show a blank reticle
    img.source = "FILE"; img.filepath = path; img.reload()
    return img


def emissive_reticle(path):
    img = make_reticle_png(path)
    m = bpy.data.materials.new("M_reticle_ara"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = img
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    L.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 6.0
    L.new(t.outputs["Alpha"], b.inputs["Alpha"])
    m.blend_method = "BLEND"
    return m


# ---------------------------------------------------------------- materials
mats = {ts: texset_material(ts) for ts in spec["texture_sets"]}
shared = os.path.join(ROOT, "assets", "textures", short, "shared"); os.makedirs(shared, exist_ok=True)
untex = {"glass": glass_material("M_glass_window", LIB["glass"]["base"], LIB["glass"]["alpha"]),
         "lens": glass_material("M_glass_lens", "#0a1416", 0.62),
         "reticle": emissive_reticle(os.path.join(shared, "T_reticle_ara.png"))}
for o in bpy.data.objects:
    if o.type != "MESH" or "zd_texset" not in o: continue
    o.data.materials.clear()
    if "zd_untextured" in o:
        o.data.materials.append(untex[o["zd_untextured"]])
        if o["zd_untextured"] == "reticle" and not o.data.uv_layers:
            # planar UV across the reticle quad (it is excluded from atlas unwrapping)
            uv = o.data.uv_layers.new(name="UVMap")
            xs = [v.co.x for v in o.data.vertices]; zs = [v.co.z for v in o.data.vertices]
            for l in o.data.loops:
                co = o.data.vertices[l.vertex_index].co
                uv.data[l.index].uv = ((co.x - min(xs)) / (max(xs) - min(xs)), (co.z - min(zs)) / (max(zs) - min(zs)))
    else:
        o.data.materials.append(mats[o["zd_texset"]])


# ---------------------------------------------------------------- export helpers
def export(path, objs, anims=False):
    for o in bpy.data.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True,
                              export_extras=True, export_yup=True, export_animations=anims,
                              export_animation_mode="ACTIONS", export_image_format="AUTO", export_tangents=False)
    return os.path.relpath(path, ROOT)


root = bpy.data.objects["WPN_ROOT"]
base_objs = [root] + list(root.children_recursive)
exports = {"base": export(os.path.join(EXP, "glb", f"{short}__base.glb"), base_objs), "attachments": {}, "configs": {}}
for att_id, a in spec["attachments"].items():
    r = bpy.data.objects[a["root"]]
    exports["attachments"][att_id] = export(os.path.join(EXP, "glb", "att", att_id.replace(".", "_") + ".glb"), [r] + list(r.children_recursive))

cfg_colls = {}
for cfg in spec["configs"]:
    coll, objs = Z.build_config(spec, cfg)
    cfg_colls[cfg] = coll
    allobjs = base_objs + list(coll.all_objects)
    exports["configs"][cfg] = export(os.path.join(EXP, "glb", f"{short}__{cfg}.glb"), allobjs)
    if cfg != spec["default_config"]:
        coll.hide_render = True; coll.hide_viewport = True

# ---- LOD1 (third person / mid distance) via collapse decimation of the default config
lod_coll = bpy.data.collections.new("LOD1"); bpy.context.scene.collection.children.link(lod_coll)
lod_objs = []; lod_tris = 0
dcfg = list(base_objs) + list(cfg_colls[spec["default_config"]].all_objects)
for o in dcfg:
    if o.type != "MESH": continue
    c = o.copy(); c.data = o.data.copy(); c.parent = None; c.matrix_world = o.matrix_world.copy()
    lod_coll.objects.link(c)
    if "zd_untextured" not in o and len(c.data.polygons) > 60:
        d = c.modifiers.new("dec", "DECIMATE"); d.ratio = 0.35; d.use_collapse_triangulate = True
    lod_objs.append(c)
dg = bpy.context.evaluated_depsgraph_get()
for c in lod_objs:
    me = c.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); lod_tris += len(me.loop_triangles); c.evaluated_get(dg).to_mesh_clear()
os.makedirs(os.path.join(EXP, "lod"), exist_ok=True)
exports["lod1"] = export(os.path.join(EXP, "lod", f"{short}__{spec['default_config']}__LOD1.glb"), lod_objs)
exports["lod1_tris"] = lod_tris
for c in lod_objs: bpy.data.objects.remove(c, do_unlink=True)
bpy.data.collections.remove(lod_coll)

# ---- animation-readiness demo: two named actions on the default configuration
mag_root = next(o for o in cfg_colls[spec["default_config"]].all_objects if o.get("zd_slot") == "magazine" and o.type == "EMPTY")
sc = bpy.context.scene; sc.render.fps = 30
root.rotation_mode = "XYZ"
root.animation_data_create(); act = bpy.data.actions.new("ANIM_inspect"); root.animation_data.action = act
for f, (rx, ry, rz) in [(1, (0, 0, 0)), (24, (0.25, -0.55, 0.35)), (54, (0.25, -0.55, 0.35)), (78, (0, 0, 0))]:
    root.rotation_euler = (rx, ry, rz); root.keyframe_insert("rotation_euler", frame=f)
mag_root.animation_data_create(); act2 = bpy.data.actions.new("ANIM_mag_cycle"); mag_root.animation_data.action = act2
z0 = mag_root.location.z
for f, dz in [(1, 0), (10, -0.012), (22, -0.18), (40, -0.18), (52, -0.012), (60, 0)]:
    mag_root.location.z = z0 + dz; mag_root.keyframe_insert("location", index=2, frame=f)
os.makedirs(os.path.join(EXP, "anim"), exist_ok=True)
exports["anim_demo"] = export(os.path.join(EXP, "anim", f"{short}__anim_demo.glb"), base_objs + list(cfg_colls[spec["default_config"]].all_objects), anims=True)
sc.frame_set(1)
for o in (root, mag_root):
    o.animation_data.action = None
root.rotation_euler = (0, 0, 0); mag_root.location.z = z0
for a in (act, act2): a.use_fake_user = True

# ---------------------------------------------------------------- save master
Z.hide_sources(spec)
os.makedirs(os.path.join(ROOT, "assets", "blend"), exist_ok=True)
bpy.ops.file.make_paths_relative()
blend = os.path.join(ROOT, "assets", "blend", f"{short}.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True, relative_remap=True)
exports["blend"] = os.path.relpath(blend, ROOT); exports["condition"] = cond
json.dump(exports, open(os.path.join(ROOT, "work", short, "exports.json"), "w"), indent=1)
print("ASSEMBLE_OK", json.dumps(exports)[:400])
