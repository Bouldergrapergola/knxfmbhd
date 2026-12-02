"""Shared scene utilities: configuration assembly, light rigs, cameras, render settings."""
import bpy, math, json, os
from mathutils import Vector, Matrix, Euler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_spec(short):
    with open(os.path.join(ROOT, "work", short, "spec.json")) as f:
        return json.load(f)


def att_by_id(spec, att_id):
    return spec["attachments"][att_id]


def _copy_tree(src, coll, parent=None):
    c = src.copy()
    if c.type == "MESH": c.data = src.data
    coll.objects.link(c)
    c.parent = parent
    if parent is not None:
        c.matrix_parent_inverse = src.matrix_parent_inverse.copy()
    for ch in src.children:
        _copy_tree(ch, coll, c)
    return c


def build_config(spec, cfg_name, coll_name=None, base_visible=True):
    """Return (collection, list_of_mesh_objects). Attachments are linked-data copies parented to anchors."""
    cfg = spec["configs"][cfg_name] if isinstance(cfg_name, str) else cfg_name
    coll = bpy.data.collections.new(coll_name or ("CFG_" + (cfg_name if isinstance(cfg_name, str) else "custom")))
    bpy.context.scene.collection.children.link(coll)
    root = bpy.data.objects["WPN_ROOT"]
    slot_anchor = {v["slot"]: k for k, v in spec["anchors"].items()}
    for slot, att_id in cfg.items():
        a = spec["attachments"][att_id]
        src = bpy.data.objects[a["root"]]
        r = _copy_tree(src, coll)
        # parent to the anchor so the attachment follows weapon motion (FP pose, ANIM_* actions)
        r.parent = bpy.data.objects[slot_anchor[slot]]
        r.matrix_parent_inverse = Matrix.Identity(4)
        r.matrix_basis = Matrix.Identity(4)
    meshes = [o for o in coll.all_objects if o.type == "MESH"]
    if base_visible:
        meshes += [o for o in root.children_recursive if o.type == "MESH"]
    return coll, meshes


def hide_sources(spec):
    for a in spec["attachments"].values():
        c = bpy.data.collections.get("ATT_" + a["texset"])
        if c:
            c.hide_render = True; c.hide_viewport = True


def bbox(objs):
    bpy.context.view_layer.update()  # freshly parented/moved objects have stale matrix_world otherwise
    lo = Vector((1e9, 1e9, 1e9)); hi = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    return lo, hi


def render_settings(w, h, samples=64, transparent=False, exposure=0.0):
    s = bpy.context.scene
    s.render.engine = "CYCLES"; s.cycles.device = "CPU"
    s.cycles.samples = samples; s.cycles.use_denoising = True
    try: s.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.02
    s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 8
    s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100
    s.render.film_transparent = transparent
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    s.view_settings.view_transform = "AgX"
    try: s.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass
    s.view_settings.exposure = exposure


def area_light(name, loc, target, size, power, color=(1, 1, 1), coll=None):
    l = bpy.data.lights.new(name, "AREA"); l.size = size; l.energy = power; l.color = color
    l.shape = "DISK"
    o = bpy.data.objects.new(name, l)
    (coll or bpy.context.scene.collection).objects.link(o)
    o.location = loc
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return o


def camera(name, loc, target, lens=50, ortho=None, coll=None, clip_start=0.01):
    c = bpy.data.cameras.new(name); c.lens = lens; c.clip_start = clip_start; c.clip_end = 100
    if ortho:
        c.type = "ORTHO"; c.ortho_scale = ortho
    o = bpy.data.objects.new(name, c)
    (coll or bpy.context.scene.collection).objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o
    return o


def world_color(rgb=(0.02, 0.02, 0.022), strength=1.0):
    w = bpy.context.scene.world or bpy.data.worlds.new("W")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (*rgb, 1); bg.inputs[1].default_value = strength
    return w


def studio_rig(center, scale, coll=None, key=1.0):
    """Neutral inspection rig used for every studio/inventory render (fixed for consistency)."""
    c = Vector(center); s = scale
    area_light("key", c + Vector((1.2, -0.6, 1.1)) * s, c, 1.2 * s, 34 * key * s * s, (1.0, 0.97, 0.92), coll)
    area_light("fill", c + Vector((-1.4, -0.9, 0.4)) * s, c, 1.6 * s, 9 * key * s * s, (0.85, 0.9, 1.0), coll)
    area_light("rim", c + Vector((-0.3, 1.3, 1.0)) * s, c, 0.8 * s, 30 * key * s * s, (1.0, 1.0, 1.0), coll)
    area_light("kick", c + Vector((0.6, 0.9, -0.9)) * s, c, 0.9 * s, 8 * key * s * s, (0.95, 0.95, 1.0), coll)


def backdrop(z, coll=None, color=(0.035, 0.035, 0.037), size=8):
    me = bpy.data.meshes.new("backdrop")
    import bmesh
    bm = bmesh.new()
    pts = []
    for i in range(24):
        a = i / 23 * math.pi / 2
        pts.append((-math.cos(a) * 1.0 + 1.0, math.sin(a) * 1.0))
    rows = []
    for x in (-size, size):
        rows.append([bm.verts.new((x, 2.0 - p[0] * 1.0 - 1.0 + 1.0 - 3.0, z + p[1])) for p in pts])
    for i in range(len(pts) - 1):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    f0 = [bm.verts.new((-size, -size, z)), bm.verts.new((size, -size, z))]
    bm.faces.new((f0[0], f0[1], rows[1][0], rows[0][0]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("backdrop", me)
    (coll or bpy.context.scene.collection).objects.link(o)
    m = bpy.data.materials.new("backdrop"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = 0.6
    me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o


def clay_override():
    m = bpy.data.materials.get("CLAY") or bpy.data.materials.new("CLAY")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.42, 0.42, 0.43, 1); b.inputs["Roughness"].default_value = 0.45
    bpy.context.view_layer.material_override = m
