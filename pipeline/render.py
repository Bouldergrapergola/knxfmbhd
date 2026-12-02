"""Preview renders + inventory icons from the master .blend (Cycles CPU).
usage: blender -b assets/blend/<a>.blend -P pipeline/render.py -- <asset> [jobs,comma,separated] [--samples N]
jobs: studio, closeups, fp, conditions, icons (default all)
All first-person images are SIMULATED Blender previews, not ZODIAC runtime captures.
"""
import bpy, sys, os, json, math, time
from mathutils import Vector, Matrix
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import zscene as Z

argv = sys.argv[sys.argv.index("--") + 1:]
short = argv[0]
jobs = set(argv[1].split(",")) if len(argv) > 1 and not argv[1].startswith("--") else {"studio", "closeups", "fp", "conditions", "icons"}
SPP = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 64
spec = Z.load_spec(short)
manifest = json.load(open(os.path.join(ROOT, "assets", "textures", short, "texture_manifest.json")))
OUT = os.path.join(ROOT, "renders", short); os.makedirs(OUT, exist_ok=True)
ICON = os.path.join(ROOT, "assets", "icons", short); os.makedirs(ICON, exist_ok=True)
sc = bpy.context.scene
root = bpy.data.objects["WPN_ROOT"]
log = {}

for c in bpy.data.collections:
    if c.name.startswith("CFG_"):
        for o in list(c.all_objects): bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
Z.hide_sources(spec)
CFG = {}
for cfg in spec["configs"]:
    coll, objs = Z.build_config(spec, cfg)
    CFG[cfg] = (coll, objs)


def show_cfg(name):
    for k, (c, _) in CFG.items():
        c.hide_render = k != name; c.hide_viewport = k != name
    for o in root.children_recursive:
        if o.type == "MESH": o.hide_render = name is None and False
    return CFG[name][1] if name else [o for o in root.children_recursive if o.type == "MESH"]


def set_condition(cond):
    for m in bpy.data.materials:
        ts = m.get("zd_texset")
        if not ts: continue
        for nm in ("BaseColor", "ORM", "Normal"):
            img = m.node_tree.nodes[nm].image
            img.filepath = os.path.join(ROOT, manifest[ts][cond][nm]); img.reload()


rig = bpy.data.collections.new("RIG"); sc.collection.children.link(rig)


def clear_rig():
    for o in list(rig.all_objects): bpy.data.objects.remove(o, do_unlink=True)


def render(path, w, h, spp=SPP, transparent=False, exposure=0.0):
    Z.render_settings(w, h, spp, transparent, exposure)
    sc.render.filepath = path
    t = time.time(); bpy.ops.render.render(write_still=True)
    log[os.path.relpath(path, ROOT)] = round(time.time() - t, 1)
    print("RENDERED", os.path.relpath(path, ROOT), log[os.path.relpath(path, ROOT)], flush=True)


def floor(z, color=(0.03, 0.03, 0.032)):
    me = bpy.data.meshes.new("floor")
    me.from_pydata([(-6, -6, z), (6, -6, z), (6, 6, z), (-6, 6, z)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new("floor", me); rig.objects.link(o)
    m = bpy.data.materials.new("floor"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = 0.55
    me.materials.append(m)


def studio(objs, key=1.0):
    lo, hi = Z.bbox(objs); c = (lo + hi) / 2; L = (hi - lo).length
    Z.world_color((0.035, 0.036, 0.04), 1.0)
    Z.studio_rig(c, L, rig, key)
    return lo, hi, c, L


def fit_dist(L, lens, frac=0.56):
    return L * frac / math.tan(math.atan(18 / lens)) / 0.9


# ------------------------------------------------------------------ studio
if "studio" in jobs:
    for cfg in spec["configs"]:
        objs = show_cfg(cfg); clear_rig()
        lo, hi, c, L = studio(objs, 1.7)
        floor(lo.z - 0.03)
        d = Vector((0.86, 0.34, 0.30)).normalized()
        Z.camera("cam", c + d * fit_dist(L, 70, 0.52), c, lens=70, coll=rig)
        render(os.path.join(OUT, f"studio_34_{cfg}.png"), 1920, 1080)
        Z.camera("cam", c + Vector((L * 2.5, 0, 0)), c, ortho=(hi.y - lo.y) * 1.08, coll=rig)
        render(os.path.join(OUT, f"studio_side_{cfg}.png"), 1920, 860)
    objs = show_cfg(spec["default_config"]); clear_rig()
    lo, hi, c, L = studio(objs, 1.7); floor(lo.z - 0.03)
    d = Vector((-0.80, 0.42, 0.33)).normalized()
    Z.camera("cam", c + d * fit_dist(L, 70, 0.52), c, lens=70, coll=rig)
    render(os.path.join(OUT, f"studio_34L_{spec['default_config']}.png"), 1920, 1080)

# ------------------------------------------------------------------ close-ups
CLOSE = [("receiver_R", (0.012, 0.012, -0.035), (0.30, -0.06, 0.05), 55),
         ("receiver_L", (-0.012, -0.02, -0.035), (-0.29, 0.06, 0.06), 55),
         ("optic_rear", (0.0, -0.01, 0.065), (0.15, -0.22, 0.15), 60),
         ("handguard_muzzle", (0.0, 0.40, 0.0), (0.17, 0.58, 0.07), 55),
         ("grip_stock", (0.0, -0.14, -0.035), (0.30, -0.02, -0.03), 50)]
if "closeups" in jobs:
    objs = show_cfg(spec["default_config"]); clear_rig()
    lo, hi, c, L = studio(objs, 1.8)
    for name, tgt, cam, lens in CLOSE:
        Z.camera("cam", cam, tgt, lens=lens, coll=rig)
        render(os.path.join(OUT, f"closeup_{name}.png"), 1600, 1100)

# ------------------------------------------------------------------ conditions
if "conditions" in jobs:
    objs = show_cfg(spec["default_config"]); clear_rig()
    lo, hi, c, L = studio(objs, 1.8)
    Z.camera("cam", (0.34, 0.16, 0.07), (0.0, 0.11, -0.02), lens=40, coll=rig)
    for cond in ["factory", "field", "worn", "repaint"]:
        set_condition(cond)
        render(os.path.join(OUT, f"condition_{cond}.png"), 1400, 900)
    set_condition("field")

# ------------------------------------------------------------------ simulated first-person
if "fp" in jobs:
    objs = show_cfg(spec["default_config"]); clear_rig()
    w = Z.world_color((0.5, 0.55, 0.6), 1.0)
    nt = w.node_tree; bg = nt.nodes["Background"]
    sky = nt.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"; sky.sun_elevation = math.radians(28); sky.sun_rotation = math.radians(200)
    nt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.12
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 2.2; sun.angle = math.radians(1.5)
    so = bpy.data.objects.new("sun", sun); rig.objects.link(so); so.rotation_euler = (math.radians(55), math.radians(12), math.radians(200))
    # simple concrete spillway-like set (placeholder environment, not WORLD-001 geometry)
    cm = bpy.data.materials.new("concrete"); cm.use_nodes = True
    N = cm.node_tree.nodes; Lk = cm.node_tree.links; b = N["Principled BSDF"]
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 8
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (0.16, 0.155, 0.145, 1); ramp.color_ramp.elements[1].color = (0.3, 0.29, 0.27, 1)
    Lk.new(nz.outputs["Fac"], ramp.inputs[0]); Lk.new(ramp.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.9
    def slab(name, x0, x1, y0, y1, z0, z1):
        me = bpy.data.meshes.new(name)
        v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        me.from_pydata(v, [], f); me.materials.append(cm)
        o = bpy.data.objects.new(name, me); rig.objects.link(o)
    slab("ground", -30, 30, -10, 60, -1.72, -1.62)
    slab("wall_l", -7.5, -6.5, -10, 60, -1.7, 2.5)
    slab("wall_r", 6.5, 7.5, 2, 60, -1.7, 3.5)
    slab("block", -2.0, 0.4, 9, 10.5, -1.7, -0.6)
    slab("block2", 1.4, 3.6, 16, 18, -1.7, 0.4)
    slab("back", -30, 30, 40, 41, -1.7, 6)
    cam = Z.camera("fpcam", (0, 0, 0), (0, 1, 0), coll=rig, clip_start=0.01)
    cam.data.sensor_fit = "VERTICAL"; cam.data.angle_y = math.radians(70)
    root.location = (0.082, 0.30, -0.112); root.rotation_euler = (math.radians(2.0), math.radians(-3.0), math.radians(4.5))
    render(os.path.join(OUT, "fp_sim_ready.png"), 1600, 900, exposure=-0.6)
    # ADS: align the optic eye point with the camera
    eye = next(o for o in CFG[spec["default_config"]][0].all_objects if o.name.startswith("EYE_"))
    root.location = (0, 0, 0); root.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
    e = eye.matrix_world.translation.copy()
    root.location = -e
    cam.data.angle_y = math.radians(55)
    render(os.path.join(OUT, "fp_sim_ads.png"), 1600, 900, exposure=-0.6)
    root.location = (0, 0, 0)
    w.node_tree.links.remove(bg.inputs[0].links[0]); bg.inputs[1].default_value = 1.0

# ------------------------------------------------------------------ inventory icons (transparent, fixed rig)
def icon(objs, path, px_per_m=1400, maxw=1280):
    clear_rig()
    lo, hi, c, L = studio(objs, 1.25)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 3.0
    wy, hz = (hi.y - lo.y), (hi.z - lo.z)
    pad = 1.10
    W = int(min(maxw, max(256, wy * px_per_m * pad))); H = int(max(128, W * hz / wy))
    Z.camera("icam", c + Vector((L * 3, 0, 0)), c, ortho=max(wy, hz) * pad, coll=rig)
    render(path, W, H, spp=48, transparent=True)
    return {"cells": [max(1, math.ceil(wy / 0.17)), max(1, math.ceil(hz / 0.17))], "px": [W, H]}


if "icons" in jobs:
    icons = {}
    for cfg in spec["configs"]:
        objs = show_cfg(cfg)
        icons[cfg] = {"path": f"assets/icons/{short}/{short}__{cfg}.png", **icon(objs, os.path.join(ICON, f"{short}__{cfg}.png"))}
    for k, (c, _) in CFG.items(): c.hide_render = True
    base_meshes = [o for o in root.children_recursive if o.type == "MESH"]
    icons["base"] = {"path": f"assets/icons/{short}/{short}__base.png", **icon(base_meshes, os.path.join(ICON, f"{short}__base.png"))}
    for o in base_meshes: o.hide_render = True
    for att_id, a in spec["attachments"].items():
        coll = bpy.data.collections["ATT_" + a["texset"]]
        coll.hide_render = False
        objs = [o for o in coll.all_objects if o.type == "MESH"]
        p = os.path.join(ICON, att_id.replace(".", "_") + ".png")
        icons[att_id] = {"path": os.path.relpath(p, ROOT), **icon(objs, p, px_per_m=4200, maxw=640)}
        coll.hide_render = True
    for o in base_meshes: o.hide_render = False
    json.dump(icons, open(os.path.join(ROOT, "work", short, "icons.json"), "w"), indent=1)

prev = os.path.join(ROOT, "work", short, "render_log.json")
old = json.load(open(prev)) if os.path.exists(prev) else {}
old.update(log); json.dump(old, open(prev, "w"), indent=1)
print("RENDER_OK", len(log))
