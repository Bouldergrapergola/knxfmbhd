"""Varda Dam: gravity dam body, spillway, stilling basin, intakes, penstocks, galleries."""
import numpy as np

import plan as P
from terrain import carve_tunnel

Z0, Z1 = 100, 412  # z-window that can contain dam concrete


def face_x(y):
    D = P.DAM
    k = (D["crest_y"] - y) // D["lift"]
    return D["x_up"] + D["crest_w"] - 1 + int(round(D["slope"] * D["lift"] * k))


def build_dam(w, rng):
    D, y0 = P.DAM, w.y0
    cy, xu, sill = D["crest_y"], D["x_up"], P.LEVELS["spill_sill"]
    bid = w.bid
    C, ST, AN, JO = bid("light_gray_concrete"), bid("stone"), bid("andesite"), bid("smooth_stone")
    piers, pw = D["spill_piers"], D["pier_w"]
    wall_z = np.zeros(w.sz, bool)
    for p in (piers[0], piers[-1]):
        wall_z[p:p + pw] = True
    streak = np.convolve(rng.random(w.sz), np.ones(3) / 3, "same")
    cells = 0
    for y in range(52, cy + 1):
        x1 = face_x(y)
        rr = rng.random(w.sz)
        mat = np.full(w.sz, C, np.uint16)
        mat[(streak > 0.62) & (rr > 0.35)] = ST          # vertical seepage streaks
        mat[rr > 0.94] = AN
        if (cy - y) % D["lift"] == D["lift"] - 1:         # construction lift joint
            mat[rr < 0.8] = JO
        lay = w.b[xu:x1 + 1, Z0:Z1, y - y0]
        air = lay == 0
        lay[air] = np.broadcast_to(mat[Z0:Z1][None, :], lay.shape)[air]
        cells += int(air.sum())
        if y < sill + 2:                                   # spillway training walls
            ext = w.b[x1 + 1:x1 + 4, :, y - y0]
            ext[(ext == 0) & wall_z[None, :]] = JO
        if y <= P.LEVELS["reservoir_full"]:               # drowned upstream face
            rz = rng.random(Z1 - Z0)
            if y > 112:
                m2 = np.where(rz < .5, bid("calcite"), np.where(rz < .8, bid("diorite"), C))
            elif y > 88:
                m2 = np.where(rz < .45, ST, np.where(rz < .7, AN, C))
            else:
                m2 = np.where(rz < .4, bid("packed_mud"), np.where(rz < .7, ST, bid("tuff")))
            up = w.b[xu, Z0:Z1, y - y0]
            up[air[0]] = m2[air[0]].astype(np.uint16)

    # --- spillway: four gated bays cut down to the sill ------------------
    bays = [(piers[i] + pw, piers[i + 1] - 1) for i in range(len(piers) - 1)]
    chute = [bid("polished_andesite"), bid("smooth_stone"), bid("andesite")]
    for i, (za, zb) in enumerate(bays):
        w.fill(xu, sill + 1, za, face_x(sill + 1), cy, zb, "air")
        w.fill(xu + 1, cy, za, xu + D["crest_w"] - 1, cy, zb, "smooth_stone")       # bridge deck
        w.fill(xu + 1, cy - 1, za, xu + 1, cy - 1, zb, "polished_deepslate")          # deck girder
        w.fill(xu + D["crest_w"] - 1, cy - 1, za, xu + D["crest_w"] - 1, cy - 1, zb, "polished_deepslate")
        for z in range(za, zb + 1):
            off = 0 if i != D["jammed_bay"] else 4 + (z - za) // 3     # bay 3 gate jammed, racked
            w.fill(xu, sill + 1 + off, z, xu, min(cy - 2, sill + 9 + off), z, "brown_terracotta")
            for x in range(xu, face_x(56) + 1):                        # water-polished chute
                col = w.b[x, z, :sill + 1 - y0]
                nz = np.nonzero(col)[0]
                if len(nz) and col[nz[-1]] in (C, ST, AN, JO):
                    col[nz[-1]] = chute[int(rng.integers(0, 3))]

    # --- crest road, parapets, lamp standards ----------------------------
    asphalt = [bid("gray_concrete"), bid("smooth_basalt"), bid("polished_deepslate")]
    for z in range(118, 394):
        for x in range(xu + 3, xu + 9):
            if w.b[x, z, cy - y0] != 0:
                w.b[x, z, cy - y0] = asphalt[int(rng.integers(0, 3))]
        in_bay = any(za <= z <= zb for za, zb in bays)
        for x in ((xu + 1) if in_bay else xu, xu + D["crest_w"] - 1):
            if w.b[x, z, cy - y0] != 0 and w.b[x, z, cy + 1 - y0] == 0:
                w.set(x, cy + 1, z, "andesite_wall[north=low,south=low,up=true]")
        if z % 14 == 0 and w.b[xu + 9, z, cy - y0] != 0:
            w.fill(xu + 9, cy + 1, z, xu + 9, cy + 4, z, "andesite_wall[up=true]")
            w.set(xu + 9, cy + 5, z, "lantern[hanging=false]" if rng.random() < 0.5 else "polished_deepslate_slab[type=bottom]")

    # --- gantry crane over the jammed bay (landmark L03) -----------------
    for zz in (284, 291):
        for xx in (xu + 1, xu + 9):
            w.fill(xx, cy + 1, zz, xx, cy + 11, zz, "yellow_terracotta")
        w.fill(xu, cy + 12, zz, xu + 10, cy + 12, zz, "yellow_terracotta")
    for xx in (xu + 1, xu + 9):
        w.fill(xx, cy + 12, 284, xx, cy + 12, 291, "yellow_terracotta")
    w.fill(xu + 4, cy + 11, 287, xu + 5, cy + 12, 288, "cyan_terracotta")
    w.fill(xu, cy + 7, 287, xu, cy + 11, 287, "chain[axis=y]")
    w.fill(xu, cy + 12, 287, xu + 4, cy + 12, 287, "yellow_terracotta")

    # --- stilling basin ---------------------------------------------------
    bx0, bz0, bx1, bz1 = D["basin"]
    fy = D["basin_floor"]
    w.fill(bx0 - 1, fy, bz0, bx1, 67, bz1, "air")
    w.fill(bx0 - 4, fy - 1, bz0 - 2, bx1 + 2, fy - 1, bz1 + 2, "light_gray_concrete")
    w.fill(bx0 - 4, fy, bz0 - 2, bx1 + 2, 66, bz0 - 1, "light_gray_concrete")
    w.fill(bx0 - 4, fy, bz1 + 1, bx1 + 2, 66, bz1 + 2, "light_gray_concrete")
    w.fill(bx1 + 1, fy, bz0 - 2, bx1 + 2, 63, bz1 + 2, "smooth_stone")
    for z in range(bz0 + 2, bz1 - 1, 4):
        w.fill(bx0 + 8, fy, z, bx0 + 9, fy + 1, z + 1, "smooth_stone")
    v = w.box(bx0 - 1, fy, bz0, bx1, 63, bz1)
    v[v == 0] = bid("water[level=0]")

    # --- intakes (upstream) and penstocks (downstream) per generating unit -
    for zu in D["units_z"]:
        v = w.box(xu - 5, 60, zu - 3, xu - 1, 108, zu + 3)
        v[v == 0] = C
        w.fill(xu - 5, 92, zu - 2, xu - 4, 103, zu + 2, "air")
        w.fill(xu - 5, 92, zu - 2, xu - 5, 103, zu + 2, "iron_bars[north=true,south=true]")
        w.fill(xu - 5, 109, zu - 3, xu - 1, 109, zu + 3, "smooth_stone_slab[type=bottom]")
        for y in range(84, 104):
            x = face_x(y)
            w.fill(x + 1, y, zu - 1, x + 2, y, zu + 1, "gray_concrete" if y % 6 == 0 else "cyan_terracotta")
        w.fill(face_x(84) + 1, 82, zu - 1, 317, 84, zu + 1, "cyan_terracotta")

    # --- inspection galleries, shaft, adits ---------------------------------
    gl, gh = D["gallery_low"], D["gallery_high"]
    n = carve_tunnel(w, [(gl["x"], gl["y"], gl["z0"]), (gl["x"], gl["y"], gl["z1"])], 3, 4)
    n += carve_tunnel(w, [(gh["x"], gh["y"], gh["z0"]), (gh["x"], gh["y"], gh["z1"])], 3, 4)
    sx0, sz0, sx1, sz1 = D["shaft"]
    w.fill(sx0, gl["y"], sz0, sx1, cy + 3, sz1, "air")
    w.fill(sx0, gl["y"], sz0, sx0, cy + 1, sz0, "ladder[facing=east]")
    w.fill(sx1 + 1, gl["y"], sz0, sx1 + 1, gl["y"] + 2, sz1, "air")
    # head-house on the crest
    w.fill(sx0 - 1, cy + 1, sz0 - 1, sx1 + 1, cy + 4, sz1 + 1, "light_gray_concrete")
    w.fill(sx0, cy + 1, sz0, sx1, cy + 3, sz1, "air")
    w.fill(sx0, cy + 1, sz0, sx0, cy + 1, sz0, "ladder[facing=east]")
    w.fill(sx1 + 1, cy + 1, sz1, sx1 + 1, cy + 2, sz1, "air")
    w.fill(sx0 - 1, cy + 5, sz0 - 1, sx1 + 1, cy + 5, sz1 + 1, "smooth_stone_slab[type=bottom]")
    n += carve_tunnel(w, [(gl["x"] + 2, gl["y"], 250), (317, 66, 250)], 3, 3)      # to powerhouse
    n += carve_tunnel(w, [(gl["x"] + 2, gl["y"], 310), (face_x(67) + 1, 67, 310)], 3, 3)  # south toe door
    fx = face_x(gh["y"])
    n += carve_tunnel(w, [(gh["x"] + 2, gh["y"], 180), (fx + 1, gh["y"], 180)], 3, 3)  # face balcony
    w.fill(fx + 1, gh["y"] - 1, 178, fx + 3, gh["y"] - 1, 182, "smooth_stone_slab[type=top]")
    w.fill(fx + 3, gh["y"], 178, fx + 3, gh["y"], 182, "iron_bars[north=true,south=true]")
    lamps = 0
    for g in (gl, gh):
        for z in range(g["z0"] + 6, g["z1"], 12):
            if rng.random() < 0.4:
                w.set(g["x"], g["y"] + 3, z, "lantern[hanging=true]")
                lamps += 1
    return {"dam_concrete_blocks": cells, "gallery_blocks_carved": n, "gallery_lamps": lamps,
            "crest_length": 394 - 118, "bays": bays}
