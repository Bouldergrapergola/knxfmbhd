"""SPILLWAY terrain: heightfield sculpting, circulation benches, voxelisation, water."""
import numpy as np
from scipy import ndimage as ndi

import plan as P

SX, SZ = P.MAP["size_x"], P.MAP["size_z"]
X, Z = np.meshgrid(np.arange(SX), np.arange(SZ), indexing="ij")


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def fbm(seed, base=64, octaves=4):
    rng = np.random.default_rng(seed)
    out, amp, tot = np.zeros((SX, SZ)), 1.0, 0.0
    for o in range(octaves):
        cell = base / 2 ** o
        g = rng.random((int(SX / cell) + 4, int(SZ / cell) + 4))
        out += amp * ndi.map_coordinates(g, [X / cell + 1, Z / cell + 1], order=3, mode="nearest")
        tot += amp
        amp *= 0.5
    return (out / tot - 0.5) * 2


def _st(xs, vals, sigma=8):
    return ndi.gaussian_filter1d(np.interp(np.arange(SX), xs, vals).astype(float), sigma, mode="nearest")


def base_height(seed):
    """Valley cross-section model -> float heightmap H and helper fields F."""
    R = P.RIVER
    zc, bed, cw = _st(R["x"], R["zc"]), _st(R["x"], R["bed"]), _st(R["x"], R["cw"])
    d = Z - zc[:, None]
    south = d > 0
    t = np.abs(d) - cw[:, None]

    def par(k):
        return np.where(south, _st(P.SIDE_X, P.SOUTH[k])[:, None], _st(P.SIDE_X, P.NORTH[k])[:, None])
    a_h, a_w, b_w, b_h, c_s, rim = (par(k) for k in ("a_h", "a_w", "b_w", "b_h", "c_s", "rim"))
    bedc = bed[:, None]
    tB, hB = a_w + b_w, bedc + a_h + b_h
    h_ch = bedc - 3 * smooth(-t / 4)
    h_bank = bedc + a_h * smooth(t / a_w)
    h_terr = bedc + a_h + b_h * np.clip((t - a_w) / b_w, 0, 1)
    h_hill = rim - (rim - hB) * np.exp(-c_s * np.maximum(t - tB, 0) / (rim - hB))
    H = np.where(t <= 0, h_ch, np.where(t < a_w, h_bank, np.where(t < tB, h_terr, h_hill)))
    hill = smooth((t - tB) / 30)
    n1, n2, n3 = fbm(seed, 110, 4), fbm(seed + 1, 24, 3), fbm(seed + 2, 60, 2)
    H = H + hill * (9 * n1 + 2.5 * n2) + (1 - hill) * 0.7 * n2 * (t > 0)
    H = np.where((hill > 0.5) & (n3 > 0.1), H * 0.6 + np.round(H / 6) * 6 * 0.4, H)  # rock ledges
    # The Slide: landslide mass that closes the upper valley (west boundary)
    slide_h = 140 - 1.05 * X - 0.10 * np.abs(d) + 7 * n3 + 3 * n2
    slide = (X < 96) & (slide_h > H)
    H = np.where(slide, slide_h, H)
    # unclimbable rim along map edges; the east river corridor stays open (cordon line)
    de = np.minimum(Z, SZ - 1 - Z)
    H = H + 34 * smooth((12 - de) / 10) + 30 * smooth((10 - X) / 8)
    corridor = t < tB + 4
    H = H + np.where(corridor, 0, 30 * smooth((10 - (SX - 1 - X)) / 8))
    F = dict(zc=zc, bed=bed, cw=cw, d=d, t=t, tB=tB, a_w=a_w, hill=hill, slide=slide,
             n1=n1, n2=n2, n3=n3, corridor=corridor)
    return H, F


def apply_pads(H):
    for p in P.PADS:
        x0, z0, x1, z1 = p["rect"]
        m = np.zeros((SX, SZ), bool)
        m[x0:x1 + 1, z0:z1 + 1] = True
        w = smooth(1 - ndi.distance_transform_edt(~m) / p["blend"])
        H = H * (1 - w) + p["y"] * w
    return H


def carve_quarry(H, F, road_z):
    q = P.QUARRY
    r = np.hypot(X - q["cx"], (Z - q["cz"]) * 1.1) + 5 * F["n2"]
    north = Z < (road_z[:, None] - 5)
    mask = np.zeros((SX, SZ), bool)
    for rad, y in q["benches"]:
        m = (r < rad) & north
        H = np.where(m, np.minimum(H, y), H)
        mask |= m
    floor_y = q["benches"][0][1]
    ent = (np.abs(X - q["cx"]) < 9) & (Z > q["cz"]) & (Z < road_z[:, None] + 1)
    H = np.where(ent, np.minimum(H, floor_y), H)
    return H, mask | ent


def contour_pts(H, F, c):
    """Hillside road that climbs steadily while following the terrain contour."""
    xs = np.arange(c["x_from"], c["x_to"] - 1, -6)
    ys = c["y_from"] + (c["y_to"] - c["y_from"]) * (c["x_from"] - xs) / (c["x_from"] - c["x_to"])
    zs = []
    for x, y in zip(xs, ys):
        zc = int(F["zc"][x])
        col = H[x, :zc][::-1] if c["side"] == "N" else H[x, zc:]
        i = np.nonzero(col >= y)[0]
        i = int(i[0]) if len(i) else len(col) - 20
        zs.append(zc - 1 - i if c["side"] == "N" else zc + i)
    zs = ndi.gaussian_filter1d(np.array(zs, float), 2.0, mode="nearest")
    return [(int(x), float(z), float(y)) for x, z, y in zip(xs, zs, ys)]


def _dense(pts, step=0.5):
    out = []
    for (x0, z0, y0), (x1, z1, y1) in zip(pts, pts[1:]):
        n = max(int(np.hypot(x1 - x0, z1 - z0) / step), 1)
        for i in range(n):
            f = i / n
            out.append((x0 + (x1 - x0) * f, z0 + (z1 - z0) * f,
                        np.nan if (y0 is None or y1 is None) else y0 + (y1 - y0) * f))
    x, z, y = pts[-1]
    out.append((x, z, np.nan if y is None else y))
    return np.array(out, float)


KIND = {"asphalt": 1, "dirt": 2, "rail": 3}


def apply_roads(H, roads):
    """Bench every road into the terrain. Returns H, kind map, half-step map, resolved roads."""
    kind = np.zeros((SX, SZ), np.uint8)
    half = np.zeros((SX, SZ), bool)
    skip = np.zeros((SX, SZ), bool)
    for b in P.BRIDGES:
        if b["axis"] == "z":
            skip[b["x"] - b["w"] // 2 - 6:b["x"] + b["w"] // 2 + 7, b["z0"]:b["z1"] + 1] = True
    resolved = []
    for r in roads:
        s = _dense(r["pts"])
        xi = np.clip(np.round(s[:, 0]).astype(int), 0, SX - 1)
        zi = np.clip(np.round(s[:, 1]).astype(int), 0, SZ - 1)
        y = np.where(np.isnan(s[:, 2]), H[xi, zi], s[:, 2])
        auto = np.isnan(s[:, 2])
        ys = ndi.gaussian_filter1d(y, 14, mode="nearest")
        y = np.where(auto, ys, y)
        img = np.full((SX, SZ), np.nan)
        img[xi, zi] = y
        m = ~np.isnan(img)
        dist, idx = ndi.distance_transform_edt(~m, return_indices=True)
        yt = img[idx[0], idx[1]]
        hw = r["w"] / 2
        bl = 5 if r["kind"] != "dirt" else 3
        core = (dist <= hw) & ~skip
        wgt = np.where(core, 1.0, smooth(1 - (dist - hw) / bl)) * ~skip
        H = H * (1 - wgt) + yt * wgt
        yq = np.round(yt * 2) / 2 if r["kind"] == "asphalt" else np.round(yt)
        H = np.where(core, np.floor(yq), H)
        kind[core] = KIND[r["kind"]]
        half[core] = (yq - np.floor(yq))[core] > 0
        resolved.append(dict(id=r["id"], name=r["name"], kind=r["kind"], w=r["w"],
                             pts=[[round(float(a), 1), round(float(c), 1), round(float(b), 1)]
                                  for a, b, c in zip(s[::16, 0], y[::16], s[::16, 1])]))
    return H, kind, half, resolved


STRATA = ["stone", "stone", "andesite", "stone", "tuff", "stone", "stone", "andesite"]


def voxelize(w, H, F, kind, half, quarry, rng):
    """Fill the voxel array from the heightmap with geology and surface materials."""
    Hi = np.round(H).astype(np.int32)
    gx, gz = np.gradient(ndi.gaussian_filter(H, 2.0))
    slope = np.hypot(gx, gz)
    r = rng.random((SX, SZ))
    up = X < P.DAM["x_up"]
    draw = up & (Hi <= P.LEVELS["reservoir_full"]) & ~F["slide"]
    bid = w.bid

    def pick(choices):
        out = np.zeros((SX, SZ), np.uint16)
        acc = 0.0
        for name, p in choices:
            out[(r >= acc) & (out == 0)] = bid(name)
            acc += p
        out[out == 0] = bid(choices[-1][0])
        return out
    strata_off = (5 * F["n1"] + 0.04 * X).astype(int)

    def rock(y):
        i = ((y + strata_off) // 4) % len(STRATA)
        out = np.zeros((SX, SZ), np.uint16)
        for k, n in enumerate(STRATA):
            out[i == k] = bid(n)
        return out
    surf = pick([("grass_block", .80), ("podzol", .09), ("coarse_dirt", .07), ("moss_block", .04)])
    forest = pick([("grass_block", .52), ("podzol", .24), ("moss_block", .14), ("coarse_dirt", .10)])
    surf = np.where(F["hill"] > 0.6, forest, surf)
    cliff = slope > 1.45
    scree = (slope > 1.1) & ~cliff
    surf = np.where(scree, pick([("coarse_dirt", .4), ("cobblestone", .25), ("podzol", .2), ("andesite", .15)]), surf)
    mud_lo = pick([("mud", .55), ("clay", .15), ("packed_mud", .15), ("coarse_dirt", .15)])
    mud_hi = pick([("packed_mud", .40), ("coarse_dirt", .28), ("mud", .14), ("dirt", .10), ("cobblestone", .08)])
    surf = np.where(draw, np.where(Hi < 88, mud_lo, mud_hi), surf)
    ring = draw & (slope > 0.9)
    surf = np.where(ring, np.where(Hi >= 110, pick([("calcite", .5), ("diorite", .3), ("stone", .2)]),
                                   pick([("stone", .4), ("diorite", .25), ("andesite", .2), ("tuff", .15)])), surf)
    surf = np.where(F["slide"], pick([("cobblestone", .34), ("coarse_dirt", .24), ("andesite", .18),
                                      ("tuff", .12), ("mossy_cobblestone", .12)]), surf)
    surf = np.where(quarry, pick([("stone", .45), ("andesite", .25), ("cobblestone", .2), ("coarse_dirt", .1)]), surf)
    surf = np.where(kind == 1, pick([("gray_concrete", .5), ("smooth_basalt", .34), ("polished_deepslate", .16)]), surf)
    surf = np.where(kind == 2, pick([("dirt_path", .55), ("coarse_dirt", .30), ("packed_mud", .15)]), surf)
    surf = np.where(kind == 3, pick([("cobblestone", .5), ("andesite", .3), ("tuff", .2)]), surf)
    rocky = cliff & (kind == 0)
    sub = np.where(draw, bid("mud"), bid("dirt")).astype(np.uint16)
    y0 = w.y0
    for k in range(w.sy):
        y = y0 + k
        dep = Hi - y
        rk = rock(y)
        if y < 46:
            rk = np.full((SX, SZ), bid("deepslate"), np.uint16)
        lay = np.where(dep < 0, 0, np.where(dep == 0, np.where(rocky, rk, surf),
                                            np.where((dep <= 3) & ~rocky, sub, rk)))
        if k == 0:
            lay = np.full((SX, SZ), bid("bedrock"), np.uint16)
        w.b[:, :, k] = lay
    # half-height road steps
    hx, hz = np.nonzero(half)
    w.b[hx, hz, Hi[hx, hz] + 1 - y0] = bid("polished_deepslate_slab[type=bottom]")
    return Hi, slope


def fill_water(w, F):
    """Residual reservoir pool, tailwater pools; guarantees every water block is contained."""
    y0 = w.y0
    wid = w.bid("water[level=0]")
    solid = w.b != 0
    top = w.surface()
    lv = P.LEVELS["reservoir_now"]
    xs, zs = np.nonzero((X < P.DAM["x_up"]) & (top < lv) & (X > 60))
    for x, z in zip(xs, zs):
        w.b[x, z, top[x, z] + 1 - y0:lv + 1 - y0] = wid
    lvl = np.minimum.accumulate(np.round(F["bed"]).astype(int) - 1)
    lvl = np.minimum(lvl, P.LEVELS["tailwater"])
    zone = (X >= P.DAM["basin"][2] + 1) & (F["t"] <= F["a_w"]) & (top < lvl[:, None])
    xs, zs = np.nonzero(zone)
    for x, z in zip(xs, zs):
        w.b[x, z, top[x, z] + 1 - y0:lvl[x] + 1 - y0] = wid
    # contain: any water cell with a horizontal air neighbour becomes a riffle/bank stone
    wm = w.b == wid
    air = w.b == 0
    leak = np.zeros_like(wm)
    leak[1:] |= wm[1:] & air[:-1]
    leak[:-1] |= wm[:-1] & air[1:]
    leak[:, 1:] |= wm[:, 1:] & air[:, :-1]
    leak[:, :-1] |= wm[:, :-1] & air[:, 1:]
    w.b[leak] = w.bid("cobblestone")
    edge = w.b[SX - 1] == wid
    w.b[SX - 1][edge] = w.bid("barrier")
    return {"water_blocks": int((w.b == wid).sum()), "riffle_blocks": int(leak.sum()),
            "edge_barriers": int(edge.sum()), "tail_levels": sorted({int(v) for v in lvl[347:]})}


def carve_tunnel(w, pts, width, height, floor="smooth_stone", lining=None):
    """Carve a tunnel along a 3D polyline (x, y_floor_walk, z)."""
    r = width // 2
    air, fl = 0, w.bid(floor)
    grav = [w.bid(n) for n in ("gravel", "sand")]
    n_carved = 0
    for (x0, y0, z0), (x1, y1, z1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(z1 - z0), 1) * 2)
        for i in range(n + 1):
            f = i / n
            x, y, z = round(x0 + (x1 - x0) * f), round(y0 + (y1 - y0) * f), round(z0 + (z1 - z0) * f)
            v = w.box(x - r, y, z - r, x + r, y + height - 1, z + r)
            n_carved += int((v != 0).sum())
            v[...] = air
            below = w.box(x - r, y - 1, z - r, x + r, y - 1, z + r)
            below[below != 0] = fl
            below[below == 0] = fl
            above = w.box(x - r, y + height, z - r, x + r, y + height, z + r)
            for g in grav:
                above[above == g] = w.bid("stone")
            if lining:
                above[above != 0] = w.bid(lining)
    return n_carved
