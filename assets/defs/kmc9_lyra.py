"""ADV.WPN.CARBINE.KMC9_LYRA - Kestrel Mechanica KMC-9 "Lyra" (fictional, non-functional game art).

Exterior-only visual geometry. Every dimension is an artistic proportion choice in asset
space (metres), not a specification. Interior volumes are omitted; parts that appear
hollow are visual shells only.
"""
import math
from mathutils import Vector

ASSET_ID = "adv.wpn.carbine.kmc9_lyra"
SHORT = "kmc9_lyra"
BODY = "kmc9_body"

X_RIGHT = lambda c, n: n.x > 0.6
X_LEFT = lambda c, n: n.x < -0.6
SIDES = lambda c, n: abs(n.x) > 0.6


def build(S):
    C = S.coll("KMC9_base")
    root = S.empty("WPN_ROOT", collection=C, size=0.05)
    root["zd_asset"] = ASSET_ID
    parts = []

    def P(o, name, part_of=BODY, pivot=None, **kw):
        o.name = name; o.data.name = name
        S.tag(o, part_of, name, **kw)
        if pivot is not None: S.set_origin(o, pivot)
        o.parent = root
        if o.name not in C.objects: C.objects.link(o)
        for c in list(o.users_collection):
            if c != C: c.objects.unlink(o)
        parts.append(o)
        return o

    # ------------------------------------------------------------------ upper shell
    up = S.solid3(
        side=S.fillet([(-0.106, -0.016), (0.104, -0.016), (0.104, 0.0205), (-0.099, 0.0205), (-0.106, 0.012)],
                      [0, 0, 0, 0.002, 0.0012]),
        front=[(-0.0145, -0.016), (0.0145, -0.016), (0.0145, 0.011), (0.0105, 0.0205), (-0.0105, 0.0205), (-0.0145, 0.011)])
    S.boolean(up, S.bm_prism(S.rrect(0.012, -0.0015, 0.064, 0.0175, 0.0022), "side", 0.0134, 0.03))   # port-cover pocket R
    g = S.bm_prism(S.rrect(-0.010, 0.0045, 0.150, 0.0018, 0.0008), "side", -0.03, -0.0139)              # long flute L
    S.bm_prism(S.rrect(-0.010, -0.0085, 0.150, 0.0018, 0.0008), "side", -0.03, -0.0139, g)
    ledge = S.fillet([(-0.092, 0.0078), (0.097, 0.0078), (0.097, 0.0135), (-0.088, 0.0135)], [0.002, 0.002, 0, 0], 3)
    S.bm_prism(ledge, "side", 0.0137, 0.03, g)                                                        # Kestrel facet ledge
    S.bm_prism(ledge, "side", -0.03, -0.0137, g)
    S.boolean(up, g)
    S.surface(up, "alu_anod_black")
    S.finish(up, 0.0007, 2)
    P(up, "upper")

    cover = S.obj("cover", S.bm_prism(S.rrect(0.0125, -0.0010, 0.059, 0.0135, 0.0017), "side", 0.0128, 0.01405))
    hinge = S.bm_lathe([(-0.019, 0), (-0.019, 0.0010), (0.043, 0.0010), (0.043, 0)], 10, "y", center=(0.01395, -0.0088))
    S.boolean(cover, hinge, "UNION")
    S.surface(cover, "steel_nitride")
    S.finish(cover, 0.0004, 2)
    P(cover, "port_cover")

    tab = S.solid3(side=S.fillet([(-0.116, 0.011), (-0.096, 0.011), (-0.096, 0.0245), (-0.113, 0.0245), (-0.116, 0.021)], 0.0015),
                   top=S.fillet([(-0.116, -0.019), (-0.109, -0.019), (-0.105, -0.007), (-0.096, -0.007), (-0.096, 0.007),
                                 (-0.105, 0.007), (-0.109, 0.019), (-0.116, 0.019)], [0.002, 0.002, 0.002, 0, 0, 0.002, 0.002, 0.002]))
    S.boolean(tab, S.bm_prism(S.rrect(-0.1125, 0.0, 0.003, 0.034, 0.0008), "top", 0.0225, 0.03))   # finger groove
    S.surface(tab, "alu_anod_black")
    S.finish(tab, 0.0005, 2)
    P(tab, "rear_tab")

    # ------------------------------------------------------------------ lower shell
    lo = S.solid3(
        side=S.fillet([(-0.104, -0.0155), (0.074, -0.0155), (0.074, -0.024), (0.060, -0.031), (0.057, -0.081), (0.061, -0.0875),
                       (-0.013, -0.0875), (-0.011, -0.081), (-0.009, -0.047), (-0.086, -0.047), (-0.104, -0.036)],
                      [0.0, 0.001, 0.003, 0.004, 0.002, 0.0015, 0.0015, 0.002, 0.003, 0.006, 0.004]),
        front=[(-0.0155, 0.0), (0.0155, 0.0), (0.0155, -0.072), (0.0182, -0.0875), (-0.0182, -0.0875), (-0.0155, -0.072)])
    S.boolean(lo, S.bm_box(-0.0125, 0.0125, -0.0050, 0.0525, -0.10, -0.034))                     # magwell opening
    S.boolean(lo, S.bm_prism([(-0.0062, -0.0875 - 0.01), (0.0562, -0.0975), (0.0538, -0.0855), (-0.0038, -0.0855)], "side", -0.0146, 0.0146))
    pk = S.bm_prism(S.rrect(0.0235, -0.0555, 0.050, 0.0265, 0.003), "side", 0.0148, 0.03)        # magwell side panels
    S.bm_prism(S.rrect(0.0235, -0.0555, 0.050, 0.0265, 0.003), "side", -0.03, -0.0148, pk)
    S.bm_prism(S.rrect(-0.058, -0.0245, 0.040, 0.006, 0.002), "side", 0.0149, 0.03, pk)           # trigger-area flute (R only)
    for k in range(9):                                                                            # magwell front serrations
        z = -0.040 - k * 0.004
        fy = 0.060 - (-0.031 - z) * 0.06
        S.bm_box(-0.02, 0.02, fy - 0.0011, 0.07, z - 0.0006, z + 0.0006, pk)
    S.boolean(lo, pk)
    S.surface(lo, "alu_anod_black")
    S.finish(lo, 0.0007, 2)
    P(lo, "lower")

    # trigger guard (open loop between magwell and grip)
    tg = S.obj("tg", S.bm_prism(S.fillet([(-0.050, -0.045), (-0.006, -0.045), (-0.006, -0.050), (-0.012, -0.068), (-0.046, -0.068), (-0.050, -0.064)],
                                         [0, 0, 0.002, 0.006, 0.004, 0.003]), "side", -0.0055, 0.0055))
    S.boolean(tg, S.bm_prism(S.fillet([(-0.046, -0.040), (-0.011, -0.040), (-0.011, -0.049), (-0.0145, -0.0645), (-0.044, -0.0645), (-0.046, -0.060)], [0, 0, 0.002, 0.004, 0.003, 0.002]),
                             "side", -0.02, 0.02))
    S.surface(tg, "alu_anod_black")
    S.finish(tg, 0.0006, 2)
    P(tg, "trigger_guard")

    trg_pts = S.quad_curve((-0.0245, -0.0465), (-0.0240, -0.056), (-0.0195, -0.0615), 6) + \
        list(reversed(S.quad_curve((-0.0285, -0.0465), (-0.0285, -0.058), (-0.0215, -0.0628), 6)))
    trg = S.obj("trg", S.bm_prism(trg_pts, "side", -0.0028, 0.0028))
    S.surface(trg, "steel_nitride")
    S.finish(trg, 0.0005, 2)
    P(trg, "trigger", pivot=(0, -0.026, -0.044))

    # small exterior details: castle ring, end plate, selector, release button, pin heads
    det = S.bm_lathe([(-0.1035, 0), (-0.1035, 0.0178), (-0.1075, 0.0178), (-0.1075, 0)], 32, "y", center=(0.0, -0.004))
    nut = S.obj("nut", S.bm_lathe([(-0.1075, 0), (-0.1075, 0.0168), (-0.1175, 0.0168), (-0.1175, 0)], 32, "y", center=(0.0, -0.004)))
    import bmesh
    nb = bmesh.new()
    for k in range(6):
        b = S.bm_box(-0.0025, 0.0025, -0.1185, -0.1125, 0.0125, 0.020)
        S.bm_xform(b, S.mv(0, 0, -0.004) @ S.rot("y", 60 * k + 30))
        S.bm_append(nb, b); b.free()
    S.boolean(nut, nb)
    S.boolean(nut, det, "UNION")
    S.surface(nut, "steel_nitride")
    S.finish(nut, 0.0005, 2)
    P(nut, "castle_ring")

    sel = S.bm_lathe([(0, 0), (0, 0.0062), (0.0012, 0.0062), (0.0018, 0.0050), (0.0018, 0)], 24, "x", center=(-0.075, -0.030))
    S.bm_xform(sel, S.mv(-0.0155, 0, 0) @ S.rot("y", 180, (0, -0.075, -0.030)))
    lever = S.bm_prism(S.fillet([(-0.077, -0.0335), (-0.072, -0.0265), (-0.056, -0.0215), (-0.054, -0.0255)], 0.0012, 3), "side", -0.0185, -0.0165)
    S.bm_append(sel, lever); lever.free()
    so = S.obj("sel", sel)
    S.surface(so, "steel_nitride")
    S.finish(so, 0.0004, 2)
    P(so, "selector", pivot=(-0.017, -0.075, -0.030))

    rb = S.bm_lathe([(0, 0), (0, 0.0047), (0.0010, 0.0047), (0.0014, 0.0041), (0.0014, 0)], 24, "x", center=(0.002, -0.034))
    S.bm_xform(rb, S.mv(0.0154, 0, 0))
    ro = S.obj("rel", rb)
    S.boolean(ro, S.bm_prism(S.rrect(0.002, -0.034, 0.0065, 0.0012, 0.0003), "side", 0.0163, 0.02))
    S.surface(ro, "steel_nitride")
    S.finish(ro, 0.0003, 2)
    P(ro, "release_button", pivot=(0.0155, 0.002, -0.034))

    pins = bmesh.new()
    for (y, z) in [(0.068, -0.0205), (-0.097, -0.0215), (-0.034, -0.0365), (-0.016, -0.0365)]:
        for sx in (1, -1):
            S.bm_append(pins, S.screw_head(0.0153 * sx, y, z, "x" if sx > 0 else "-x", r=0.0021, h=0.0008, seg=16))
    po = S.obj("pins", pins)
    S.surface(po, "steel_nitride")
    S.finish(po, 0.0, wn=True)
    P(po, "pin_heads")

    # ------------------------------------------------------------------ handguard
    outer = [(-0.022, -0.014), (-0.012, -0.026), (0.012, -0.026), (0.022, -0.014), (0.022, 0.010), (0.014, 0.020), (-0.014, 0.020), (-0.022, 0.010)]
    inner = [(-0.0195, -0.0128), (-0.0110, -0.0235), (0.0110, -0.0235), (0.0195, -0.0128), (0.0195, 0.0092), (0.0128, 0.0178), (-0.0128, 0.0178), (-0.0195, 0.0092)]
    hg = S.solid3(side=S.fillet([(0.1045, -0.028), (0.383, -0.028), (0.396, -0.0165), (0.396, 0.0215), (0.1045, 0.0215)], [0, 0.002, 0.003, 0, 0]),
                  front=S.fillet(outer, 0.0015, 2))
    S.boolean(hg, S.bm_prism(S.fillet(inner, 0.001, 2), "front", 0.1115, 0.41))
    S.boolean(hg, S.bm_lathe([(0.09, 0), (0.09, 0.0104), (0.12, 0.0104), (0.12, 0)], 32, "y"))       # closed rear wall, barrel pass-through
    cut = bmesh.new()
    for y in (0.136, 0.181, 0.226, 0.271, 0.316, 0.361):
        S.bm_prism(S.hexslot(y, -0.0015, 0.030, 0.0092), "side", 0.015, 0.03, cut)
        S.bm_prism(S.hexslot(y, -0.0015, 0.030, 0.0092), "side", -0.03, -0.015, cut)
    for y in (0.1585, 0.2035, 0.2485, 0.2935, 0.3385):
        for sx, ang in ((1, 39.7), (-1, -39.7)):
            c = S.bm_lathe([(-0.006, 0), (-0.006, 0.0029), (0.006, 0.0029), (0.006, 0)], 16, "x")
            S.bm_xform(c, S.mv(0.017 * sx, y, -0.0200) @ S.rot("y", ang))
            S.bm_append(cut, c); c.free()
    for y in (0.160, 0.250, 0.340):
        S.bm_prism(S.hexslot(y, 0.0, 0.036, 0.0085), "top", -0.035, -0.020, cut)
    S.boolean(hg, cut)
    S.surface(hg, "alu_coat_sand")
    S.finish(hg, 0.0006, 2)
    P(hg, "handguard")

    sc = bmesh.new()
    for sx in (1, -1):
        for z in (0.0042, -0.0072):
            S.bm_append(sc, S.screw_head(0.0221 * sx, 0.1145, z, "x" if sx > 0 else "-x", r=0.0027, h=0.0009, seg=16))
    so = S.obj("hgs", sc)
    S.surface(so, "steel_nitride")
    S.finish(so, 0.0, wn=True)
    P(so, "handguard_screws")

    # ------------------------------------------------------------------ barrel, rail, tube
    br = S.obj("br", S.bm_lathe([(0.100, 0), (0.100, 0.0098), (0.300, 0.0098), (0.305, 0.0088), (0.3985, 0.0088), (0.3985, 0.0132),
                                (0.4015, 0.0142), (0.4175, 0.0142), (0.4205, 0.0132), (0.4205, 0.0088), (0.4545, 0.0088),
                                (0.4565, 0.0078), (0.4685, 0.0078), (0.4685, 0)], 32, "y"))
    flute = bmesh.new()
    for k in range(6):
        b = S.bm_box(-0.0016, 0.0016, 0.312, 0.392, 0.0078, 0.012)
        S.bm_xform(b, S.rot("y", 60 * k))
        S.bm_append(flute, b); b.free()
    S.boolean(br, flute)
    S.boolean(br, S.bm_prism(S.rrect(0.4095, 0.0, 0.010, 0.0035, 0.0012), "side", 0.0115, 0.03))  # collar flat
    S.surface(br, "steel_nitride", [(lambda c, n: c.y > 0.398 and c.y < 0.421, "steel_nitride")])
    S.finish(br, 0.0005, 2)
    P(br, "barrel")

    rail = S.obj("rail", S.bm_prism([(-0.0098, 0.0195), (0.0098, 0.0195), (0.0098, 0.0235), (0.0108, 0.0253), (0.0082, 0.0283),
                                     (-0.0082, 0.0283), (-0.0108, 0.0253), (-0.0098, 0.0235)], "front", -0.097, 0.392))
    rc = bmesh.new()
    y = -0.0905
    while y < 0.388:
        S.bm_box(-0.02, 0.02, y - 0.0026, y + 0.0026, 0.0256, 0.031, rc)
        y += 0.010
    S.boolean(rail, rc)
    S.surface(rail, "alu_anod_black")
    S.finish(rail, 0.0004, 2, angle=30)
    P(rail, "top_rail")

    tube = S.obj("tube", S.bm_lathe([(-0.1035, 0), (-0.1035, 0.0143), (-0.296, 0.0143), (-0.2995, 0.0128), (-0.301, 0.0095), (-0.301, 0)],
                                    32, "y", center=(0.0, -0.004)))
    tb = bmesh.new()
    S.bm_box(-0.004, 0.004, -0.290, -0.130, -0.0205, -0.0165, tb)                                  # index channel
    S.boolean(tube, tb)
    S.surface(tube, "alu_anod_black")
    S.finish(tube, 0.0005, 2)
    P(tube, "stock_tube")

    # ------------------------------------------------------------------ anchors (visual mount points)
    anchors = {
        "ANC_optic": ((0, 0.000, 0.0283), "optic"),
        "ANC_muzzle": ((0, 0.4545, 0.0), "muzzle"),
        "ANC_grip": ((0, -0.066, -0.047), "grip"),
        "ANC_stock": ((0, -0.1035, -0.004), "stock"),
        "ANC_mag": ((0, 0.0235, -0.034), "magazine"),
        "HND_primary": ((0, -0.080, -0.085), "hand_ref"),
        "HND_support": ((0, 0.300, -0.030), "hand_ref"),
    }
    for n, (loc, slot) in anchors.items():
        e = S.empty(n, loc, C, 0.012, parent=root)
        e["zd_slot"] = slot

    # ------------------------------------------------------------------ attachments
    atts = {}
    atts.update(build_grips(S))
    atts.update(build_stocks(S))
    atts.update(build_mags(S))
    atts.update(build_muzzles(S))
    atts.update(build_optics(S))

    decals = [
        {"texset": BODY, "type": "logo", "center": [0.0149, 0.0065, -0.0555], "normal": [1, 0, 0], "up": [0, 0, 1], "height": 0.011, "mode": "engrave", "color": "#c8c6bf", "depth": 1.2e-4},
        {"texset": BODY, "type": "text", "text": "KESTREL MECHANICA", "font": "RobotoCondensed-Bold", "center": [0.0149, 0.0285, -0.0505], "normal": [1, 0, 0], "up": [0, 0, 1], "height": 0.0033, "mode": "engrave", "color": "#c8c6bf", "depth": 1.0e-4},
        {"texset": BODY, "type": "text", "text": "KMC-9  LYRA", "font": "RobotoCondensed-Bold", "center": [0.0149, 0.0285, -0.0585], "normal": [1, 0, 0], "up": [0, 0, 1], "height": 0.0052, "mode": "engrave", "color": "#c8c6bf", "depth": 1.2e-4},
        {"texset": BODY, "type": "text", "text": "ZX-0417-K", "font": "RobotoCondensed-Bold", "center": [-0.0149, 0.0235, -0.0510], "normal": [-1, 0, 0], "up": [0, 0, 1], "height": 0.0040, "mode": "engrave", "color": "#c8c6bf", "depth": 1.0e-4},
        {"texset": BODY, "type": "text", "text": "ADVANTAGE ARMORY \u00b7 ZODIAC", "font": "RobotoCondensed-Medium", "center": [-0.0149, 0.0235, -0.0595], "normal": [-1, 0, 0], "up": [0, 0, 1], "height": 0.0026, "mode": "engrave", "color": "#c8c6bf", "depth": 0.8e-4},
        {"texset": BODY, "type": "text", "text": "LYRA", "font": "RobotoCondensed-Bold", "center": [0.0221, 0.250, 0.0066], "normal": [1, 0, 0], "up": [0, 0, 1], "height": 0.0040, "mode": "engrave", "color": "#202022", "depth": 0.6e-4},
        {"texset": BODY, "type": "glyphs", "text": "\u25cb  \u25cf", "font": "DejaVuSans-Bold", "center": [-0.0156, -0.0640, -0.0215], "normal": [-1, 0, 0], "up": [0, 0, 1], "height": 0.0030, "mode": "paint", "color": "#d6d0bd", "depth": 0.0},
    ]
    zones = [
        {"texset": BODY, "center": [0, 0.300, -0.026], "radius": 0.07, "strength": 0.8},
        {"texset": BODY, "center": [0, 0.056, -0.086], "radius": 0.03, "strength": 1.0},
        {"texset": BODY, "center": [0, -0.110, 0.020], "radius": 0.02, "strength": 0.8},
        {"texset": BODY, "center": [-0.016, -0.072, -0.028], "radius": 0.014, "strength": 0.9},
        {"texset": BODY, "center": [0, -0.028, -0.066], "radius": 0.02, "strength": 0.7},
        {"texset": BODY, "center": [0, 0.0, 0.028], "radius": 0.05, "strength": 0.5},
        {"texset": BODY, "center": [0, 0.395, 0.0], "radius": 0.02, "strength": 0.7},
    ]
    for a in atts.values():
        decals += a.pop("decals", [])
        zones += a.pop("zones", [])

    return {
        "asset_id": ASSET_ID, "short": SHORT,
        "display_name": "Kestrel Mechanica KMC-9 \"Lyra\"",
        "category": "carbine", "family": "kmc9", "manufacturer": "kestrel_mechanica",
        "texsets": {BODY: {"target_density": 2400, "max_size": 2048}},
        "anchors": {n: {"loc": list(v[0]), "slot": v[1]} for n, v in anchors.items()},
        "attachments": atts,
        "decals": decals, "zones": zones,
        "configs": {
            "cfg_standard": {"optic": "adv.att.optic.lo1_ara", "muzzle": "adv.att.muzzle.kmc_tri_comp", "grip": "adv.att.grip.kmc_g1",
                             "stock": "adv.att.stock.kmc_s1", "magazine": "adv.att.mag.kmc_p30"},
            "cfg_recon": {"optic": "adv.att.optic.lo4_norma", "muzzle": "adv.att.muzzle.kmc_prong", "grip": "adv.att.grip.kmc_g2",
                          "stock": "adv.att.stock.kmc_s2_lupus", "magazine": "adv.att.mag.kmc_s30_od"},
        },
        "default_config": "cfg_standard",
    }


# ====================================================================== attachments
def _att(S, att_id, slot, texset, display, objs, collection, extra=None, density=2400, max_size=1024):
    root = S.empty("ATT_" + texset, (0, 0, 0), collection, 0.02)
    root["zd_asset"] = att_id; root["zd_slot"] = slot
    for o in objs:
        o.parent = root
    d = {"slot": slot, "texset": texset, "display_name": display, "root": root.name,
         "objects": [o.name for o in objs], "texsets": {texset: {"target_density": density, "max_size": max_size}}}
    if extra: d.update(extra)
    return {att_id: d}


def _part(S, o, name, texset, collection=None):
    o.name = name; o.data.name = name
    S.tag(o, texset, name)
    return o


def build_grips(S):
    import bmesh
    out = {}
    for gid, ts, disp, tilt, prof, mats in [
        ("adv.att.grip.kmc_g1", "att_grip_g1", "KMC G1 stippled grip", -16,
         S.fillet([(0.019, 0.0), (-0.024, 0.0), (-0.032, -0.004), (-0.031, -0.012), (-0.024, -0.017), (-0.026, -0.090), (-0.021, -0.099),
                   (0.012, -0.099), (0.0165, -0.093), (0.0125, -0.071), (0.016, -0.057), (0.0125, -0.042), (0.016, -0.027), (0.0175, -0.010)],
                  [0.001, 0.002, 0.004, 0.004, 0.006, 0.008, 0.004, 0.004, 0.006, 0.008, 0.008, 0.008, 0.008, 0.004], 4),
         ("polymer_black", "polymer_stipple")),
        ("adv.att.grip.kmc_g2", "att_grip_g2", "KMC G2 overmolded grip", -9,
         S.fillet([(0.017, 0.0), (-0.022, 0.0), (-0.025, -0.006), (-0.022, -0.020), (-0.024, -0.088), (-0.020, -0.096), (0.012, -0.096),
                   (0.016, -0.090), (0.012, -0.079), (0.0165, -0.070), (0.012, -0.059), (0.0165, -0.050), (0.012, -0.039), (0.0165, -0.030),
                   (0.015, -0.008)],
                  [0.001, 0.002, 0.004, 0.004, 0.006, 0.004, 0.004, 0.006, 0.0045, 0.004, 0.0045, 0.004, 0.0045, 0.004, 0.003], 4),
         ("polymer_black", "rubber_black")),
    ]:
        C = S.coll("ATT_" + ts)
        g = S.solid3(side=prof, front=S.fillet([(-0.0132, 0.002), (0.0132, 0.002), (0.0142, -0.032), (0.0132, -0.092), (0.0110, -0.102),
                                                 (-0.0110, -0.102), (-0.0132, -0.092), (-0.0142, -0.032)], 0.002, 2))
        if ts == "att_grip_g1":
            S.boolean(g, S.bm_prism(S.rrect(-0.006, 0.0, 0.026, 0.017, 0.004), "top", -0.104, -0.0965))  # base pocket
        g.data.transform(S.rot("x", tilt))
        S.boolean(g, S.bm_box(-0.05, 0.05, -0.1, 0.1, 0.0, 0.05))  # re-flatten the raked top onto the receiver contact plane
        zmin = -0.014
        rules = [(lambda c, n, zmin=zmin: abs(n.x) > 0.55 and c.z < zmin, mats[1])]
        S.surface(g, mats[0], rules)
        S.finish(g, 0.0022, 3, angle=28, profile=0.55)
        o = _part(S, g, "grip_" + ts[-2:], ts)
        C.objects.link(o); S.bpy.context.scene.collection.objects.unlink(o) if o.name in S.bpy.context.scene.collection.objects else None
        out.update(_att(S, gid, "grip", ts, disp, [o], C,
                        {"zones": [{"texset": ts, "center": [0, -0.012, -0.050], "radius": 0.05, "strength": 0.6}], "decals": []},
                        density=2400, max_size=1024))
    return out


def build_stocks(S):
    import bmesh
    out = {}
    # S1: solid cheek-riser polymer stock
    C = S.coll("ATT_att_stock_s1")
    st = S.solid3(
        side=S.fillet([(-0.088, 0.011), (-0.112, 0.0205), (-0.196, 0.0215), (-0.2045, 0.019), (-0.2045, -0.066), (-0.198, -0.0715),
                       (-0.150, -0.043), (-0.112, -0.023), (-0.088, -0.019)], [0.003, 0.010, 0.004, 0.002, 0.002, 0.004, 0.02, 0.01, 0.003], 4),
        top=[(-0.085, -0.0185), (-0.2045, -0.0215), (-0.2045, 0.0215), (-0.085, 0.0185)],
        front=S.fillet([(-0.0215, -0.08), (0.0215, -0.08), (0.0215, 0.009), (0.0145, 0.0225), (-0.0145, 0.0225), (-0.0215, 0.009)],
                       [0, 0, 0.003, 0.004, 0.004, 0.003], 3))
    hole = bmesh.new()
    S.bm_prism(S.fillet([(-0.190, -0.0215), (-0.190, -0.0545), (-0.160, -0.0300), (-0.170, -0.0215)], 0.004, 4), "side", -0.05, 0.05, hole)
    S.bm_prism(S.fillet([(-0.150, -0.0235), (-0.150, -0.0335), (-0.124, -0.0235)], 0.003, 4), "side", -0.05, 0.05, hole)
    S.bm_lathe([(0.01, 0), (0.01, 0.0150), (-0.1975, 0.0150), (-0.1975, 0)], 32, "y", hole)
    S.boolean(st, hole)
    side_pocket = bmesh.new()
    sp = S.fillet([(-0.120, 0.0072), (-0.190, 0.0072), (-0.190, -0.0035), (-0.120, -0.0015)], 0.003, 3)
    S.bm_prism(sp, "side", 0.0186, 0.05, side_pocket)
    S.bm_prism(sp, "side", -0.05, -0.0186, side_pocket)
    S.boolean(st, side_pocket)
    S.surface(st, "polymer_black")
    S.finish(st, 0.0012, 3, angle=30)
    o1 = _part(S, st, "stock_s1_body", "att_stock_s1")
    latch = S.obj("latch", S.bm_prism(S.fillet([(-0.094, -0.0185), (-0.128, -0.0215), (-0.128, -0.0265), (-0.100, -0.0255), (-0.094, -0.022)],
                                                0.0012, 3), "side", -0.0075, 0.0075))
    S.surface(latch, "polymer_black")
    S.finish(latch, 0.0006, 2)
    o2 = _part(S, latch, "stock_s1_latch", "att_stock_s1")
    pad = S.solid3(side=S.fillet([(-0.2035, 0.0225), (-0.2215, 0.0230), (-0.2215, -0.0705), (-0.2035, -0.0700)], [0.002, 0.004, 0.004, 0.002], 3),
                   front=S.fillet([(-0.0225, -0.074), (0.0225, -0.074), (0.0225, 0.010), (0.016, 0.024), (-0.016, 0.024), (-0.0225, 0.010)],
                                  [0.004, 0.004, 0.004, 0.006, 0.006, 0.004], 3))
    S.surface(pad, "rubber_black", [(lambda c, n: n.y < -0.7, "rubber_ribbed")])
    S.finish(pad, 0.0015, 3)
    o3 = _part(S, pad, "stock_s1_pad", "att_stock_s1")
    for o in (o1, o2, o3):
        C.objects.link(o); S.bpy.context.scene.collection.objects.unlink(o)
    out.update(_att(S, "adv.att.stock.kmc_s1", "stock", "att_stock_s1", "KMC S1 cheek-riser stock", [o1, o2, o3], C,
                    {"zones": [{"texset": "att_stock_s1", "center": [0, -0.16, 0.022], "radius": 0.05, "strength": 0.7},
                               {"texset": "att_stock_s1", "center": [0, -0.205, -0.07], "radius": 0.03, "strength": 0.9}],
                     "decals": [{"texset": "att_stock_s1", "type": "logo", "center": [0.0186, -0.155, 0.0019], "normal": [1, 0, 0], "up": [0, 0, 1],
                                 "height": 0.0075, "mode": "emboss", "color": "#2a2b2c", "depth": 1.5e-4}]}))

    # S2 "Lupus": skeletal frame stock in FDE polymer
    C = S.coll("ATT_att_stock_s2")
    outer = S.fillet([(-0.088, 0.010), (-0.115, 0.019), (-0.200, 0.019), (-0.2045, 0.014), (-0.2045, -0.064), (-0.198, -0.069),
                      (-0.112, -0.024), (-0.088, -0.020)], [0.003, 0.012, 0.004, 0.002, 0.002, 0.004, 0.01, 0.003], 4)
    fr = S.solid3(side=outer, front=S.fillet([(-0.0125, -0.08), (0.0125, -0.08), (0.0125, 0.012), (0.009, 0.021), (-0.009, 0.021), (-0.0125, 0.012)], 0.002, 3))
    hb = bmesh.new()
    S.bm_prism(S.fillet([(-0.120, -0.0215), (-0.192, -0.0215), (-0.192, -0.056), (-0.140, -0.030)], [0.004, 0.004, 0.006, 0.006], 4), "side", -0.05, 0.05, hb)
    S.bm_lathe([(0.01, 0), (0.01, 0.0150), (-0.1975, 0.0150), (-0.1975, 0)], 32, "y", hb)
    S.boolean(fr, hb)
    S.surface(fr, "polymer_fde")
    S.finish(fr, 0.0010, 3)
    f1 = _part(S, fr, "stock_s2_frame", "att_stock_s2")
    collar = S.obj("collar", S.bm_lathe([(-0.086, 0), (-0.086, 0.0185), (-0.088, 0.0195), (-0.112, 0.0195), (-0.114, 0.0185), (-0.114, 0)], 32, "y"))
    S.boolean(collar, S.bm_lathe([(0.0, 0), (0.0, 0.0150), (-0.2, 0.0150), (-0.2, 0)], 32, "y"))
    S.surface(collar, "polymer_fde_stipple", [(lambda c, n: abs(n.y) > 0.7, "polymer_fde")])
    S.finish(collar, 0.0008, 2)
    f2 = _part(S, collar, "stock_s2_collar", "att_stock_s2")
    pad = S.solid3(side=S.fillet([(-0.2035, 0.020), (-0.2155, 0.020), (-0.2155, -0.0685), (-0.2035, -0.068)], [0.002, 0.003, 0.003, 0.002], 3),
                   front=S.fillet([(-0.017, -0.072), (0.017, -0.072), (0.017, 0.023), (-0.017, 0.023)], 0.005, 3))
    S.surface(pad, "rubber_black", [(lambda c, n: n.y < -0.7, "rubber_ribbed")])
    S.finish(pad, 0.0012, 3)
    f3 = _part(S, pad, "stock_s2_pad", "att_stock_s2")
    for o in (f1, f2, f3):
        C.objects.link(o); S.bpy.context.scene.collection.objects.unlink(o)
    out.update(_att(S, "adv.att.stock.kmc_s2_lupus", "stock", "att_stock_s2", "KMC S2 \"Lupus\" skeletal stock", [f1, f2, f3], C,
                    {"zones": [{"texset": "att_stock_s2", "center": [0, -0.16, 0.02], "radius": 0.05, "strength": 0.7}], "decals": []}))
    return out


def _mag_profile(S, front_end, back_end, bend=1.0):
    f = S.quad_curve((0.026, 0.0), (0.0275, -0.085), front_end, 14)
    b = S.quad_curve((-0.026, 0.0), (-0.0245, -0.090), back_end, 14)
    return f, b


def build_mags(S):
    import bmesh
    out = {}
    for mid, ts, disp, fe, be, half, mat, plate_mat in [
        ("adv.att.mag.kmc_p30", "att_mag_p30", "KMC P30 polymer magazine", (0.050, -0.165), (-0.002, -0.1787), 0.0115, "polymer_black", "polymer_black"),
        ("adv.att.mag.kmc_s30_od", "att_mag_s30", "KMC S30 steel magazine (OD)", (0.040, -0.162), (-0.010, -0.169), 0.0112, "steel_painted_od", "steel_painted_od"),
    ]:
        C = S.coll("ATT_" + ts)
        f, b = _mag_profile(S, fe, be)
        poly = f + list(reversed(b))
        body = S.obj("mag", S.bm_prism(S.fillet(poly, [0.0015] + [0] * (len(poly) - 2) + [0.0015], 2), "side", -half, half))

        def lerp_curve(s, t0, t1, n=10):
            pts = []
            for k in range(n + 1):
                t = t0 + (t1 - t0) * k / n
                i = t * (len(f) - 1); i0 = int(min(i, len(f) - 2)); fr = i - i0
                pf = (f[i0][0] * (1 - fr) + f[i0 + 1][0] * fr, f[i0][1] * (1 - fr) + f[i0 + 1][1] * fr)
                pb = (b[i0][0] * (1 - fr) + b[i0 + 1][0] * fr, b[i0][1] * (1 - fr) + b[i0 + 1][1] * fr)
                pts.append((pb[0] + (pf[0] - pb[0]) * s, pb[1] + (pf[1] - pb[1]) * s))
            return pts

        if mat == "polymer_black":
            panel = lerp_curve(0.14, 0.40, 0.93) + list(reversed(lerp_curve(0.86, 0.40, 0.93)))
            pb = bmesh.new()
            S.bm_prism(S.fillet(panel, 0.003, 3), "side", half - 0.001, half + 0.0007, pb)
            S.bm_prism(S.fillet(panel, 0.003, 3), "side", -half - 0.0007, -half + 0.001, pb)
            S.boolean(body, pb, "UNION")
            gr = bmesh.new()
            for k in range(11):
                t = 0.45 + k * 0.042
                ln = lerp_curve(0.0, t, t, 1)[0]; rn = lerp_curve(1.0, t, t, 1)[0]
                ang = math.degrees(math.atan2(rn[1] - ln[1], rn[0] - ln[0]))
                bx = S.bm_box(half + 0.0002, half + 0.004, -0.04, 0.04, -0.0007, 0.0007)
                S.bm_box(-half - 0.004, -half - 0.0002, -0.04, 0.04, -0.0007, 0.0007, bx)
                S.bm_xform(bx, S.mv(0, (ln[0] + rn[0]) / 2, (ln[1] + rn[1]) / 2) @ S.rot("x", ang))
                S.bm_append(gr, bx); bx.free()
            S.boolean(body, gr)
        else:
            rb = bmesh.new()
            for s0, s1 in ((0.22, 0.34), (0.62, 0.74)):
                rib = lerp_curve(s0, 0.36, 0.95) + list(reversed(lerp_curve(s1, 0.36, 0.95)))
                S.bm_prism(S.fillet(rib, 0.0035, 3), "side", half - 0.001, half + 0.0008, rb)
                S.bm_prism(S.fillet(rib, 0.0035, 3), "side", -half - 0.0008, -half + 0.001, rb)
            S.boolean(body, rb, "UNION")
        S.surface(body, mat)
        S.finish(body, 0.0007, 2)
        o1 = _part(S, body, "mag_" + ts[-3:] + "_body", ts)

        tang = math.degrees(math.atan2(f[-1][0] - f[-2][0], -(f[-1][1] - f[-2][1])))
        cx, cz = (fe[0] + be[0]) / 2, (fe[1] + be[1]) / 2
        L = math.hypot(fe[0] - be[0], fe[1] - be[1])
        plate = S.solid3(side=S.fillet([(-L / 2 - 0.0035, 0.0015), (L / 2 + 0.0045, 0.0015), (L / 2 + 0.0045, -0.0045), (L / 2 + 0.001, -0.0075),
                                        (-L / 2 - 0.0035, -0.0075)], [0.001, 0.001, 0.002, 0.002, 0.002], 3),
                         front=S.fillet([(-half - 0.0022, 0.003), (half + 0.0022, 0.003), (half + 0.0022, -0.008), (-half - 0.0022, -0.008)], 0.0018, 3))
        S.boolean(plate, S.bm_prism(S.rrect(0.0, 0.0, L * 0.55, 0.012, 0.004), "top", -0.0095, -0.0062))
        plate.data.transform(S.mv(0, cx, cz) @ S.rot("x", tang))
        S.surface(plate, plate_mat)
        S.finish(plate, 0.0008, 2)
        o2 = _part(S, plate, "mag_" + ts[-3:] + "_plate", ts)
        for o in (o1, o2):
            C.objects.link(o); S.bpy.context.scene.collection.objects.unlink(o)
        dec = []
        if mat == "polymer_black":
            dec.append({"texset": ts, "type": "text", "text": "KMC \u00b7 P30", "font": "RobotoCondensed-Bold", "center": [half + 0.0001, 0.010, -0.0615],
                        "normal": [1, 0, 0], "up": [0, 0, 1], "height": 0.0040, "mode": "emboss", "color": "#2c2d2e", "depth": 1.2e-4, "rotate": -4})
        else:
            dec.append({"texset": ts, "type": "text", "text": "S30", "font": "RobotoCondensed-Bold", "center": [half + 0.0001, 0.008, -0.075],
                        "normal": [1, 0, 0], "up": [0, 0, 1], "height": 0.0050, "mode": "paint", "color": "#d9d3bf", "depth": 0.0, "rotate": -4})
        out.update(_att(S, mid, "magazine", ts, disp, [o1, o2], C,
                        {"zones": [{"texset": ts, "center": [0, cx, cz], "radius": 0.03, "strength": 1.0},
                                   {"texset": ts, "center": [0, 0.02, -0.06], "radius": 0.03, "strength": 0.6}], "decals": dec},
                        max_size=1024))
    return out


def build_muzzles(S):
    import bmesh
    out = {}
    C = S.coll("ATT_att_muzzle_tri")
    m = S.obj("comp", S.bm_lathe([(0.0145, 0), (0.0145, 0.0090), (0, 0.0090), (0, 0.0100), (0.004, 0.0113), (0.0505, 0.0113), (0.0545, 0.0100), (0.0545, 0.0049),
                                  (0.034, 0.0049), (0.034, 0)], 32, "y"))
    S.boolean(m, S.bm_lathe([(0.017, 0), (0.017, 0.0076), (0.046, 0.0076), (0.046, 0)], 24, "y"))
    cut = bmesh.new()
    for y in (0.0205, 0.0295, 0.0385):
        S.bm_lathe([(0.0, 0), (0.0, 0.0021), (0.03, 0.0021), (0.03, 0)], 14, "z", cut, center=(0.0, y))
    for sx in (1, -1):
        S.bm_prism(S.rrect(0.030, 0.0, 0.0215, 0.0078, 0.0025), "side", 0.0 if sx > 0 else -0.03, 0.03 if sx > 0 else 0.0, cut)
    S.bm_box(0.0095, 0.03, 0.0035, 0.0125, -0.03, 0.03, cut)
    S.bm_box(-0.03, -0.0095, 0.0035, 0.0125, -0.03, 0.03, cut)
    S.boolean(m, cut)
    S.surface(m, "steel_nitride")
    S.finish(m, 0.0004, 2)
    o = _part(S, m, "muzzle_tri", "att_muzzle_tri")
    C.objects.link(o); S.bpy.context.scene.collection.objects.unlink(o)
    out.update(_att(S, "adv.att.muzzle.kmc_tri_comp", "muzzle", "att_muzzle_tri", "KMC Tri-port compensator", [o], C,
                    {"soot": [{"center": [0, 0.055, 0], "radius": 0.035}],
                     "zones": [{"texset": "att_muzzle_tri", "center": [0, 0.054, 0], "radius": 0.01, "strength": 0.6}], "decals": []}, max_size=512))

    C = S.coll("ATT_att_muzzle_prong")
    m = S.obj("prong", S.bm_lathe([(0.0145, 0), (0.0145, 0.0090), (0, 0.0090), (0, 0.0098), (0.004, 0.0106), (0.022, 0.0106), (0.026, 0.0101),
                                   (0.0565, 0.0097), (0.0585, 0.0088), (0.0585, 0.0068), (0.016, 0.0068), (0.016, 0)], 32, "y"))
    cut = bmesh.new()
    for a in (45, 135):
        bx = S.bm_box(-0.03, 0.03, 0.031, 0.07, -0.00125, 0.00125)
        S.bm_xform(bx, S.rot("y", a)); S.bm_append(cut, bx); bx.free()
    for k in range(8):
        bx = S.bm_box(-0.0008, 0.0008, 0.006, 0.020, 0.0100, 0.02)
        S.bm_xform(bx, S.rot("y", 22.5 + 45 * k)); S.bm_append(cut, bx); bx.free()
    S.boolean(m, cut)
    S.surface(m, "steel_nitride")
    S.finish(m, 0.0004, 2)
    o = _part(S, m, "muzzle_prong", "att_muzzle_prong")
    C.objects.link(o); S.bpy.context.scene.collection.objects.unlink(o)
    out.update(_att(S, "adv.att.muzzle.kmc_prong", "muzzle", "att_muzzle_prong", "KMC four-prong flash cap", [o], C,
                    {"soot": [{"center": [0, 0.058, 0], "radius": 0.03}], "zones": [], "decals": []}, max_size=512))
    return out


def _rail_mount(S, y0, y1, top):
    """Clamp base that sits on the rail top (local z=0) with claws down the flanks."""
    m = S.solid3(side=S.fillet([(y0, -0.0036), (y1, -0.0036), (y1, top), (y0, top)], 0.0015, 2),
                 front=S.fillet([(-0.0135, -0.0036), (0.0135, -0.0036), (0.0135, top - 0.002), (0.011, top), (-0.011, top), (-0.0135, top - 0.002)], 0.001, 2))
    S.boolean(m, S.bm_prism([(-0.0114, -0.01), (0.0114, -0.01), (0.0114, 0.0), (-0.0114, 0.0)], "front", y0 - 0.01, y1 + 0.01))
    return m


def build_optics(S):
    import bmesh
    out = {}
    # ---------------- LO-1 "Ara" open-window holographic-style sight
    ts = "att_optic_ara"; C = S.coll("ATT_" + ts)
    base = _rail_mount(S, -0.030, 0.030, 0.0095)
    S.surface(base, "alu_anod_black")
    S.finish(base, 0.0005, 2)
    o_base = _part(S, base, "ara_mount", ts)
    knob = S.obj("knob", S.bm_lathe([(0.0134, 0), (0.0134, 0.0060), (0.0195, 0.0060), (0.0215, 0.0050), (0.0215, 0)], 28, "x", center=(0.0, 0.0010)))
    S.surface(knob, "alu_knurl", [(lambda c, n: abs(n.x) > 0.7, "alu_anod_black")])
    S.finish(knob, 0.0004, 2)
    o_knob = _part(S, knob, "ara_knob", ts); o_knob["zd_knurl"] = [0, 0.0, 0.0010]
    hous = S.solid3(side=S.fillet([(-0.040, 0.0085), (0.040, 0.0085), (0.040, 0.0215), (0.034, 0.0245), (-0.040, 0.0245)], [0.002, 0.002, 0.002, 0.003, 0.002], 3),
                    front=S.fillet([(-0.0185, 0.0085), (0.0185, 0.0085), (0.0185, 0.025), (-0.0185, 0.025)], [0.002, 0.002, 0.004, 0.004], 3))
    S.boolean(hous, S.bm_prism(S.rrect(-0.018, 0.0, 0.026, 0.040, 0.003), "top", 0.0238, 0.03))      # top recess under hood
    S.surface(hous, "alu_anod_black")
    S.finish(hous, 0.0006, 2)
    o_h = _part(S, hous, "ara_housing", ts)
    hood = S.solid3(side=S.fillet([(-0.0045, 0.019), (0.0365, 0.019), (0.0365, 0.0575), (-0.0045, 0.0555)], [0, 0, 0.002, 0.002], 2),
                    front=S.fillet([(-0.0195, 0.019), (0.0195, 0.019), (0.0195, 0.057), (-0.0195, 0.057)], [0.001, 0.001, 0.008, 0.008], 4))
    S.boolean(hood, S.bm_prism(S.fillet([(-0.0155, 0.0235), (0.0155, 0.0235), (0.0155, 0.0530), (-0.0155, 0.0530)], [0.002, 0.002, 0.005, 0.005], 4),
                               "front", -0.02, 0.05))
    S.boolean(hood, S.bm_prism(S.rrect(0.016, 0.0575, 0.030, 0.006, 0.0015), "side", -0.004, 0.004))   # top sight notch groove
    S.surface(hood, "alu_anod_black")
    S.finish(hood, 0.0006, 2)
    o_hood = _part(S, hood, "ara_hood", ts)
    caps = bmesh.new()
    S.bm_lathe([(-0.0185, 0), (-0.0185, 0.0070), (-0.0245, 0.0070), (-0.0255, 0.0062), (-0.0255, 0)], 28, "x", caps, center=(-0.018, 0.0165))
    cap = S.obj("cap", caps)
    S.surface(cap, "alu_knurl", [(lambda c, n: abs(n.x) > 0.7, "alu_anod_black")])
    S.finish(cap, 0.0004, 2)
    o_cap = _part(S, cap, "ara_battery_cap", ts); o_cap["zd_knurl"] = [0, -0.018, 0.0165]
    bt = bmesh.new()
    for x in (-0.0075, 0.0075):
        S.bm_prism(S.rrect(x, 0.0165, 0.0095, 0.0065, 0.0022), "front", -0.0418, -0.0390, bt)
    btn = S.obj("btn", bt)
    S.surface(btn, "rubber_black")
    S.finish(btn, 0.0006, 2)
    o_btn = _part(S, btn, "ara_buttons", ts)
    glass = S.obj("glass", S.bm_prism(S.fillet([(-0.0157, 0.0233), (0.0157, 0.0233), (0.0157, 0.0532), (-0.0157, 0.0532)], [0.002, 0.002, 0.005, 0.005], 4),
                                      "front", 0.0300, 0.0312))
    S.surface(glass, "glass_lens"); S.finish(glass, 0.0, wn=False)
    o_glass = _part(S, glass, "ara_glass", ts); o_glass["zd_untextured"] = "glass"
    ret = S.obj("reticle", S.bm_prism([(-0.009, 0.0295), (0.009, 0.0295), (0.009, 0.0475), (-0.009, 0.0475)], "front", 0.0296, 0.02961))
    S.surface(ret, "emissive_red")
    S.finish(ret, 0.0, wn=False)
    o_ret = _part(S, ret, "ara_reticle", ts); o_ret["zd_untextured"] = "reticle"
    objs = [o_base, o_knob, o_h, o_hood, o_cap, o_btn, o_glass, o_ret]
    for o in objs:
        C.objects.link(o); S.bpy.context.scene.collection.objects.unlink(o)
    eye = S.empty("EYE_ara", (0, -0.20, 0.0385), C, 0.01)
    out.update(_att(S, "adv.att.optic.lo1_ara", "optic", ts, "Lumen Ostra LO-1 \"Ara\" window sight", objs, C,
                    {"eye": "EYE_ara", "zones": [{"texset": ts, "center": [0.02, 0.0, 0.002], "radius": 0.012, "strength": 0.8}],
                     "decals": [{"texset": ts, "type": "text", "text": "LUMEN OSTRA", "font": "RobotoCondensed-Bold", "center": [0.0186, -0.010, 0.0160],
                                 "normal": [1, 0, 0], "up": [0, 0, 1], "height": 0.0030, "mode": "paint", "color": "#cfc9b8", "depth": 0.0},
                                {"texset": ts, "type": "text", "text": "LO-1 ARA", "font": "RobotoCondensed-Bold", "center": [-0.0186, 0.010, 0.0160],
                                 "normal": [-1, 0, 0], "up": [0, 0, 1], "height": 0.0032, "mode": "paint", "color": "#cfc9b8", "depth": 0.0}]}))
    eye.parent = S.bpy.data.objects["ATT_" + ts]

    # ---------------- LO-4 "Norma" low-power magnified scope
    ts = "att_optic_norma"; C = S.coll("ATT_" + ts)
    zc = 0.035
    tube = S.obj("tube", S.bm_lathe([(-0.098, 0), (-0.098, 0.0150), (-0.0965, 0.0168), (-0.0945, 0.0168), (-0.0945, 0.0190), (-0.0925, 0.0197),
                                     (-0.0625, 0.0197), (-0.0590, 0.0187), (-0.0510, 0.0136), (-0.0450, 0.0127), (0.0420, 0.0127),
                                     (0.0540, 0.0152), (0.0610, 0.0176), (0.0890, 0.0179), (0.0920, 0.0168), (0.0920, 0.0150),
                                     (0.0860, 0.0150), (0.0860, 0)], 40, "y", center=(0.0, zc)))
    S.boolean(tube, S.bm_lathe([(-0.1, 0), (-0.1, 0.0150), (-0.0925, 0.0150), (-0.0925, 0)], 40, "y", center=(0.0, zc)))
    S.surface(tube, "alu_anod_black", [(lambda c, n: -0.0915 < c.y < -0.0650 and abs(n.y) < 0.3, "alu_knurl")])
    S.finish(tube, 0.0005, 2, angle=30)
    o_t = _part(S, tube, "norma_tube", ts); o_t["zd_knurl"] = [1, 0.0, zc]
    sad = S.solid3(side=S.fillet([(-0.017, zc - 0.004), (0.017, zc - 0.004), (0.017, zc + 0.0165), (-0.017, zc + 0.0165)], 0.003, 3),
                   front=S.fillet([(-0.0150, zc - 0.004), (0.0150, zc - 0.004), (0.0150, zc + 0.0165), (-0.0150, zc + 0.0165)], [0, 0, 0.006, 0.006], 3))
    S.surface(sad, "alu_anod_black")
    S.finish(sad, 0.0006, 2)
    o_s = _part(S, sad, "norma_saddle", ts)
    tur = bmesh.new()
    S.bm_lathe([(zc + 0.016, 0), (zc + 0.016, 0.0090), (zc + 0.0285, 0.0090), (zc + 0.0300, 0.0080), (zc + 0.0300, 0)], 32, "z", tur)
    tur_o = S.obj("tur", tur)
    S.surface(tur_o, "alu_knurl", [(lambda c, n: n.z > 0.7, "alu_anod_black")])
    S.finish(tur_o, 0.0004, 2)
    o_tu = _part(S, tur_o, "norma_turret_top", ts); o_tu["zd_knurl"] = [2, 0.0, 0.0]
    tur = bmesh.new()
    S.bm_lathe([(0.0145, 0), (0.0145, 0.0090), (0.0270, 0.0090), (0.0285, 0.0080), (0.0285, 0)], 32, "x", tur, center=(0.0, zc))
    tur_o = S.obj("turs", tur)
    S.surface(tur_o, "alu_knurl", [(lambda c, n: n.x > 0.7, "alu_anod_black")])
    S.finish(tur_o, 0.0004, 2)
    o_ts = _part(S, tur_o, "norma_turret_side", ts); o_ts["zd_knurl"] = [0, 0.0, zc]
    lev = S.obj("lev", S.bm_prism(S.fillet([(-0.084, zc + 0.017), (-0.072, zc + 0.017), (-0.074, zc + 0.027), (-0.082, zc + 0.027)], 0.0015, 3), "side", -0.0022, 0.0022))
    S.surface(lev, "alu_anod_black"); S.finish(lev, 0.0004, 2)
    o_lev = _part(S, lev, "norma_throw_lever", ts)
    mt = _rail_mount(S, -0.042, 0.042, 0.010)
    for y in (-0.030, 0.030):  # overlapping operands must be unioned one at a time (exact solver, no self-intersection)
        S.boolean(mt, S.bm_box(-0.0105, 0.0105, y - 0.006, y + 0.006, 0.006, zc), "UNION")
        S.boolean(mt, S.bm_lathe([(y - 0.006, 0), (y - 0.006, 0.0168), (y + 0.006, 0.0168), (y + 0.006, 0)], 40, "y", center=(0.0, zc)), "UNION")
    S.boolean(mt, S.bm_lathe([(-0.05, 0), (-0.05, 0.01285), (0.05, 0.01285), (0.05, 0)], 40, "y", center=(0.0, zc)))
    S.boolean(mt, S.bm_box(-0.03, 0.03, -0.05, 0.05, zc - 0.0004, zc + 0.0004))                        # ring split line
    S.surface(mt, "alu_anod_black")
    S.finish(mt, 0.0006, 2)
    o_m = _part(S, mt, "norma_mount", ts)
    sc = bmesh.new()
    for y in (-0.030, 0.030):
        for sx in (1, -1):
            S.bm_append(sc, S.screw_head(0.0155 * sx, y, zc + 0.0055, "x" if sx > 0 else "-x", r=0.0019, h=0.0012, seg=14))
    sco = S.obj("scr", sc); S.surface(sco, "steel_nitride"); S.finish(sco, 0.0, wn=True)
    o_sc = _part(S, sco, "norma_ring_screws", ts)
    lens = bmesh.new()
    S.bm_lathe([(0.0866, 0), (0.0866, 0.0149), (0.0874, 0.0149), (0.0874, 0)], 40, "y", lens, center=(0.0, zc))
    S.bm_lathe([(-0.0935, 0), (-0.0935, 0.0149), (-0.0927, 0.0149), (-0.0927, 0)], 40, "y", lens, center=(0.0, zc))
    lo_ = S.obj("lens", lens); S.surface(lo_, "glass_lens"); S.finish(lo_, 0.0, wn=False)
    o_l = _part(S, lo_, "norma_lenses", ts); o_l["zd_untextured"] = "lens"
    objs = [o_t, o_s, o_tu, o_ts, o_lev, o_m, o_sc, o_l]
    for o in objs:
        C.objects.link(o); S.bpy.context.scene.collection.objects.unlink(o)
    eye = S.empty("EYE_norma", (0, -0.17, zc), C, 0.01)
    out.update(_att(S, "adv.att.optic.lo4_norma", "optic", ts, "Lumen Ostra LO-4 \"Norma\" scope", objs, C,
                    {"eye": "EYE_norma", "zones": [{"texset": ts, "center": [0, -0.08, zc], "radius": 0.02, "strength": 0.8},
                                                   {"texset": ts, "center": [0, 0.0, zc + 0.03], "radius": 0.012, "strength": 0.8}],
                     "decals": [{"texset": ts, "type": "text", "text": "LUMEN OSTRA", "font": "RobotoCondensed-Bold", "center": [0.0179, 0.075, zc],
                                 "normal": [1, 0, 0], "up": [0, 0, 1], "height": 0.0028, "mode": "paint", "color": "#cfc9b8", "depth": 0.0, "max_dist": 0.0015},
                                {"texset": ts, "type": "text", "text": "LO-4 NORMA", "font": "RobotoCondensed-Bold", "center": [-0.0179, 0.075, zc],
                                 "normal": [-1, 0, 0], "up": [0, 0, 1], "height": 0.0028, "mode": "paint", "color": "#cfc9b8", "depth": 0.0, "max_dist": 0.0015}]},
                    max_size=1024))
    eye.parent = S.bpy.data.objects["ATT_" + ts]
    return out
