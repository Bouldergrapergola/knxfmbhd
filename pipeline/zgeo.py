"""ZGEO - ARMORY-001 hard-surface geometry kit for Blender (bpy/bmesh).

Conventions (see WEAPON_TECHNICAL_DESIGN.md):
  units metres, +Y forward (muzzle), +Z up, +X weapon right side.
  2D profile planes:  side=(y,z) extruded on x | top=(y,x) extruded on z | front=(x,z) extruded on y
All part meshes are authored in asset space with identity object transforms; origins are
moved to pivots only at the end (set_origin) so booleans never deal with transforms.
"""
import bpy, bmesh, math, json, os
from mathutils import Vector, Matrix

LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "library")
with open(os.path.join(LIB, "materials.json")) as f:
    MATLIB = json.load(f)
SURF = {name: i for i, name in enumerate(MATLIB["surfaces"].keys())}


# ---------------------------------------------------------------- 2D helpers
def _dedupe(pts, eps=1e-7):
    out = []
    for p in pts:
        if not out or (abs(out[-1][0] - p[0]) > eps or abs(out[-1][1] - p[1]) > eps):
            out.append(p)
    if len(out) > 2 and abs(out[0][0] - out[-1][0]) < eps and abs(out[0][1] - out[-1][1]) < eps:
        out.pop()
    return out


def fillet(pts, r, seg=4):
    """Round polygon corners. r: scalar or per-vertex list (0 = keep sharp)."""
    n = len(pts)
    rs = list(r) if isinstance(r, (list, tuple)) else [r] * n
    out = []
    for i in range(n):
        p = Vector(pts[i]); a = Vector(pts[i - 1]); b = Vector(pts[(i + 1) % n]); ri = rs[i]
        d1 = a - p; d2 = b - p; l1 = d1.length; l2 = d2.length
        if ri <= 0 or l1 < 1e-9 or l2 < 1e-9:
            out.append((p.x, p.y)); continue
        d1.normalize(); d2.normalize()
        ang = math.acos(max(-1.0, min(1.0, d1.dot(d2))))
        if ang < 1e-3 or abs(ang - math.pi) < 1e-3:
            out.append((p.x, p.y)); continue
        t = min(ri / math.tan(ang / 2), l1 * 0.49, l2 * 0.49)
        rr = t * math.tan(ang / 2)
        p1 = p + d1 * t; p2 = p + d2 * t
        c = p + (d1 + d2).normalized() * (rr / math.sin(ang / 2))
        a1 = math.atan2(p1.y - c.y, p1.x - c.x); a2 = math.atan2(p2.y - c.y, p2.x - c.x)
        da = a2 - a1
        while da > math.pi: da -= 2 * math.pi
        while da < -math.pi: da += 2 * math.pi
        for k in range(seg + 1):
            aa = a1 + da * k / seg
            out.append((c.x + rr * math.cos(aa), c.y + rr * math.sin(aa)))
    return _dedupe(out)


def rrect(cx, cy, w, h, r, seg=4):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    return fillet([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r, seg)


def hexslot(cx, cy, length, h, r=0.0008, seg=3):
    """Elongated hexagonal slot - Kestrel Mechanica signature cut."""
    l2, h2 = length / 2, h / 2
    pts = [(cx - l2 + h2, cy - h2), (cx + l2 - h2, cy - h2), (cx + l2, cy),
           (cx + l2 - h2, cy + h2), (cx - l2 + h2, cy + h2), (cx - l2, cy)]
    return fillet(pts, r, seg)


def circle(cx, cy, r, seg=24):
    return [(cx + r * math.cos(2 * math.pi * k / seg), cy + r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]


def quad_curve(p0, p1, p2, n=12):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [k / n for k in range(n + 1)]]


# ---------------------------------------------------------------- bmesh builders
def _map(plane, a, b, d):
    if plane == "side": return (d, a, b)
    if plane == "top": return (b, a, d)
    if plane == "front": return (a, d, b)
    raise ValueError(plane)


def bm_prism(pts, plane, d0, d1, bm=None):
    bm = bm or bmesh.new()
    pts = _dedupe(pts)
    v0 = [bm.verts.new(_map(plane, a, b, d0)) for a, b in pts]
    v1 = [bm.verts.new(_map(plane, a, b, d1)) for a, b in pts]
    n = len(pts)
    new = [bm.faces.new(v0), bm.faces.new(list(reversed(v1)))]
    for i in range(n):
        j = (i + 1) % n
        new.append(bm.faces.new((v0[i], v0[j], v1[j], v1[i])))
    bmesh.ops.recalc_face_normals(bm, faces=new)
    return bm


def _axis_pt(axis, t, u, v):
    if axis == "y": return (u, t, v)
    if axis == "z": return (u, v, t)
    if axis == "x": return (t, u, v)


def bm_lathe(prof, seg=32, axis="y", bm=None, phase=0.0, center=(0.0, 0.0)):
    """prof: [(axial, radius)], radius 0 entries become poles. Closed if first/last r==0."""
    bm = bm or bmesh.new()
    rings = []
    for t, r in prof:
        if r < 1e-7:
            rings.append([bm.verts.new(_axis_pt(axis, t, center[0], center[1]))])
        else:
            rings.append([bm.verts.new(_axis_pt(axis, t, center[0] + r * math.cos(phase + 2 * math.pi * k / seg),
                                                center[1] + r * math.sin(phase + 2 * math.pi * k / seg)))
                          for k in range(seg)])
    new = []
    for A, B in zip(rings[:-1], rings[1:]):
        if len(A) == 1 and len(B) == 1: continue
        if len(A) == 1:
            for k in range(seg): new.append(bm.faces.new((A[0], B[k], B[(k + 1) % seg])))
        elif len(B) == 1:
            for k in range(seg): new.append(bm.faces.new((A[k], A[(k + 1) % seg], B[0])))
        else:
            for k in range(seg): new.append(bm.faces.new((A[k], A[(k + 1) % seg], B[(k + 1) % seg], B[k])))
    if len(rings[0]) > 1: new.append(bm.faces.new(list(reversed(rings[0]))))
    if len(rings[-1]) > 1: new.append(bm.faces.new(rings[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=new)
    return bm


def bm_box(x0, x1, y0, y1, z0, z1, bm=None):
    return bm_prism([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], "side", x0, x1, bm)


def bm_xform(bm, mat):
    bmesh.ops.transform(bm, matrix=mat, verts=bm.verts)
    return bm


def bm_append(dst, src, mat=None):
    vmap = {}
    for v in src.verts:
        vmap[v] = dst.verts.new(mat @ v.co if mat else v.co)
    for f in src.faces:
        dst.faces.new([vmap[v] for v in f.verts])
    return dst


def rot(axis, deg, pivot=(0, 0, 0)):
    p = Vector(pivot)
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, axis.upper()) @ Matrix.Translation(-p)


def mv(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


# ---------------------------------------------------------------- objects
def coll(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    par = parent or bpy.context.scene.collection
    if c.name not in [x.name for x in par.children]:
        par.children.link(c)
    return c


def obj(name, bm, collection=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(o)
    return o


def empty(name, loc=(0, 0, 0), collection=None, size=0.01, parent=None, rot_euler=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "ARROWS"; e.empty_display_size = size
    e.location = loc; e.rotation_euler = rot_euler
    (collection or bpy.context.scene.collection).objects.link(e)
    if parent: e.parent = parent
    return e


def apply_mods(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    old = o.data
    o.modifiers.clear()
    o.data = me
    me.name = o.name
    if old.users == 0: bpy.data.meshes.remove(old)
    return o


def remove(o):
    me = o.data if o.type == "MESH" else None
    bpy.data.objects.remove(o, do_unlink=True)
    if me is not None and me.users == 0: bpy.data.meshes.remove(me)


TIMING = {"boolean": 0.0, "finish": 0.0, "n_boolean": 0}


def boolean(o, cutter_bm, op="DIFFERENCE"):
    """cutter_bm: bmesh (consumed) or object. Exact solver, applied immediately."""
    import time
    t = time.time()
    try:
        return _boolean(o, cutter_bm, op)
    finally:
        TIMING["boolean"] += time.time() - t; TIMING["n_boolean"] += 1


def _boolean(o, cutter_bm, op):
    c = obj(o.name + "_cut", cutter_bm, o.users_collection[0]) if not isinstance(cutter_bm, bpy.types.Object) else cutter_bm
    m = o.modifiers.new("bool", "BOOLEAN"); m.operation = op; m.object = c; m.solver = "EXACT"
    apply_mods(o)
    remove(c)
    return o


def cleanup(o, dist=2e-6):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bmesh.ops.dissolve_degenerate(bm, dist=dist, edges=bm.edges)
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(o.data); bm.free()


def surface(o, default, rules=()):
    """Assign the integer face attribute zd_surface (material-library surface id).
    rules: [(fn(center, normal)->bool, surface_name)], later rules win."""
    me = o.data
    a = me.attributes.get("zd_surface") or me.attributes.new("zd_surface", "INT", "FACE")
    for p in me.polygons:
        s = default
        for fn, sid in rules:
            if fn(p.center, p.normal): s = sid
        a.data[p.index].value = SURF[s]
    return o


def finish(o, width=0.0007, segments=2, angle=32, profile=0.6, wn=True):
    """Mid-poly finishing: chamfer hard edges (angle limited), harden + weighted normals, apply."""
    import time
    t = time.time()
    _finish(o, width, segments, angle, profile, wn)
    TIMING["finish"] += time.time() - t
    return o


def _finish(o, width, segments, angle, profile, wn):
    cleanup(o)
    for p in o.data.polygons: p.use_smooth = True
    if width > 0:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width = width; b.segments = segments; b.limit_method = "ANGLE"; b.angle_limit = math.radians(angle)
        b.harden_normals = True; b.miter_outer = "MITER_ARC"; b.profile = profile; b.use_clamp_overlap = True
    if wn:
        w = o.modifiers.new("wn", "WEIGHTED_NORMAL"); w.keep_sharp = True; w.mode = "FACE_AREA"; w.weight = 50
    apply_mods(o)
    # bevel + boolean seams leave sub-10-micron slivers; collapse them (custom normals survive as loop data)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.dissolve_degenerate(bm, dist=1.2e-5, edges=bm.edges)
    for _ in range(3):  # long thin slivers survive edge-length dissolve: collapse their shortest edge
        bad = [f for f in bm.faces if f.is_valid and f.calc_area() < 1e-11]
        if not bad: break
        edges = {min(f.edges, key=lambda e: e.calc_length()) for f in bad}
        bmesh.ops.collapse(bm, edges=[e for e in edges if e.is_valid], uvs=True)
    bm.to_mesh(o.data); bm.free()
    return o


def degenerate_count(o, area=1e-11):
    return sum(1 for p in o.data.polygons if p.area < area)


def set_origin(o, point):
    p = Vector(point)
    o.data.transform(Matrix.Translation(-p))
    o.location = o.location + p
    return o


def tag(o, texset, part=None, **props):
    o["zd_texset"] = texset
    o["zd_part"] = part if part is not None else o.name
    for k, v in props.items(): o[k] = v
    return o


def parent_keep(child, parent):
    mw = child.matrix_world.copy()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()
    child.matrix_world = mw


# ---------------------------------------------------------------- composite helpers
def solid3(side=None, top=None, front=None, ext=0.5):
    """Three-view boolean intersection modelling (profiles in asset space)."""
    shapes = []
    if side: shapes.append(bm_prism(side, "side", -ext, ext))
    if top: shapes.append(bm_prism(top, "top", -ext, ext))
    if front: shapes.append(bm_prism(front, "front", -ext, ext))
    o = obj("_s3", shapes[0])
    for s in shapes[1:]:
        boolean(o, s, "INTERSECT")
    return o


def screw_head(x, y, z, axis="x", r=0.0022, h=0.0008, seg=16, slot=True):
    """Low-profile cosmetic screw head (bmesh) with hex socket cut by caller-free geometry."""
    sgn = 1 if h >= 0 else -1
    h = abs(h)
    prof = [(0, 0), (0, r), (h * 0.6, r), (h, r * 0.82), (h, r * 0.42), (h * 0.45, r * 0.42), (h * 0.45, 0)]
    bm = bm_lathe(prof, seg, "z")
    if sgn < 0: bm_xform(bm, rot("x", 180))
    m = {"z": Matrix.Identity(4), "x": rot("y", 90), "-x": rot("y", -90), "y": rot("x", -90), "-y": rot("x", 90)}[axis]
    bm_xform(bm, mv(x, y, z) @ m)
    return bm


def uv_unwrap(objs, angle=52, margin=0.004):
    """Smart-project + uniform texel density + pack, across all objects of one texture set."""
    vl = bpy.context.view_layer
    for o in vl.objects: o.select_set(False)
    for o in objs:
        if not o.data.uv_layers: o.data.uv_layers.new(name="UVMap")
        o.select_set(True)
    vl.objects.active = objs[0]
    # headless: smart_project polls for a 3D viewport, borrow the startup window's one
    win = bpy.context.window_manager.windows[0]
    area = next(a for a in win.screen.areas if a.type == "VIEW_3D")
    region = next(r for r in area.regions if r.type == "WINDOW")
    with bpy.context.temp_override(window=win, area=area, region=region):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0.0, area_weight=0.0,
                                 correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=margin, shape_method="CONVEX")
        bpy.ops.object.mode_set(mode="OBJECT")
    for o in objs: o.select_set(False)
