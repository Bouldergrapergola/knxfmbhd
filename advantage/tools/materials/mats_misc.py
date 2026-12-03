"""Wood, rubber, glass, glazed wall tile and terrazzo."""
import numpy as np
from matkit import *
from mats_metal import RUSTS


def wood_planks_weathered():
    M = Mat("wood_planks_weathered", 1.0, (120, 104, 86), rough=0.8)
    r = M.rng
    n = 8; pw = N / n
    row = np.floor(YY / pw).astype(np.int32)
    yl = YY % pw
    # per-plank state
    tone = r.normal(0, 0.10, n); jx = r.random(n) * N; warmth = r.random(n)
    # butt joint per plank at jx: periodic board length = full tile
    # grain: growth-ring stripes distorted by noise; knots add ring distortion
    wy = (yl / pw)
    low = fnoise(r, 2.6, ax=0.05, ay=0.3, kmax=40, uniform=False)
    rings = np.sin(2 * np.pi * (wy * (2.2 + 1.5 * r.random(n)[row]) + 0.6 * low + r.random(n)[row]))
    fine = fnoise(r, 1.3, ax=0.012, ay=1.0, kmax=360)
    medg = fnoise(r, 2.0, ax=0.03, ay=0.5, kmax=120)
    # knots
    kn = np.zeros((N, N), np.float32)
    for _ in range(6):
        kx, ky = r.random() * N, r.random() * N
        dxk = ((XX - kx + N / 2) % N - N / 2) / 1.0; dyk = ((YY - ky + N / 2) % N - N / 2) * 0.55
        dk = np.hypot(dxk, dyk)
        kn = np.maximum(kn, np.exp(-(dk / 14) ** 2))
        rings = rings + 0.9 * np.sin(dk * 0.5) * np.exp(-(dk / 50) ** 2)
    silver = col((142, 134, 122)); brown = col((104, 84, 64)); dark = col((70, 56, 42))
    base = mix(brown, silver, np.clip(0.55 + 0.35 * (medg - 0.5) * 2 + 0.25 * (warmth[row] - 0.5), 0, 1))
    base = base * (1 + tone[row])[..., None]
    base = base * (1 + 0.12 * (rings * 0.5) + 0.10 * (fine - 0.5))[..., None]
    base = mix(base, dark, kn * 0.8)
    M.a = base
    # weathered grain: soft latewood ridges stand proud, earlywood erodes
    M.h += (rings * 0.5 + 0.5) * 0.0008 + (fine - 0.5) * 0.0010 - kn * 0.0006
    M.r = 0.82 + 0.1 * (fine - 0.5)
    # checks (cracks along the grain)
    ck = sm(fnoise(r, 1.4, ax=0.01, ay=1.0, kmax=300) - 0.88, 0, 0.01) * sm(fnoise(r, 2, kmax=20), 0.4, 0.7)
    M.paint(ck * 0.9, (36, 30, 24), h=-0.0020)
    # gaps between planks, butt joints, grime accumulated in them
    gap = np.exp(-(np.minimum(yl, pw - yl) / 1.8) ** 2)
    dxj = pdist(XX, jx[row])
    butt = np.exp(-(dxj / 1.6) ** 2)
    M.paint(np.clip(gap + butt, 0, 1) * 0.9, (28, 24, 20), rough=0.95, h=-0.004)
    M.paint(np.clip(blur(gap + butt, 3), 0, 1) * 0.25, (50, 44, 36))
    # nails near the butt joints and at regular joist spacing (every 0.5 m)
    for k in range(n):
        for jxx in (jx[k], (jx[k] + 512) % N):
            for off in (-0.3, 0.3):
                cx = jxx + (14 if jxx == jx[k] else 0); cy = (k + 0.5 + off * 0.6) * pw
                d = np.hypot(pdist(XX, cx), pdist(YY, cy))
                M.h += sm(3.2 - d, 0, 1.2) * 0.0012
                M.paint(sm(3.2 - d, 0, 1.0) * 0.9, (74, 70, 66), rough=0.5, metal=0.8)
                M.paint(np.exp(-(d / 9.0) ** 2) * 0.5, (36, 28, 22))
    # nail rust stains running along the grain, damp mould in the lower plank band
    rn = sm(fnoise(r, 1.6, ax=0.05, ay=0.4, kmax=100), 0.78, 0.9)
    M.paint(rn * 0.35, (80, 50, 34))
    mould = sm(fnoise(r, 2.5, kmax=9), 0.72, 0.85) * sm(fnoise(r, 1.3, kmax=140), 0.4, 0.75)
    M.paint(mould * 0.45, (60, 66, 52), rough=0.9)
    return M


def rubber_black_worn():
    M = Mat("rubber_black_worn", 0.4, (30, 30, 31), rough=0.82)
    r = M.rng
    n = 16; pitch = N / n
    lx = (XX % pitch) - pitch / 2; ly = (YY % pitch) - pitch / 2
    d = np.hypot(lx, ly)
    stud_r = pitch * 0.34
    # traffic wear: worn studs flattened and shiny in some zones
    wearz = sm(0.6 * fnoise(r, 2.6, kmax=6) + 0.4 * fnoise(r, 1.5, ax=1.0, ay=3.0, kmax=24), 0.5, 0.75)
    prof = np.clip(1 - (d / stud_r) ** 2.4, 0, 1) ** 0.6
    h = prof * 0.0016 * (1 - 0.65 * wearz)
    M.h = h + (fnoise(r, 1.0, kmax=360) - 0.5) * 0.0003
    cell_id = (np.floor(XX / pitch) * 31 + np.floor(YY / pitch) * 17).astype(np.int32)
    cv = np.random.default_rng(3).random(1024)[cell_id % 1024]
    top = sm(stud_r - d, -1.5, 1.5)
    base = col((26, 26, 27)) * (1 + 0.10 * (fnoise(r, 2, kmax=30) - 0.5))[..., None]
    M.a = base
    # stud crowns grey from dust/oxidation, brighter where worn by shoes
    M.paint(top * (0.18 + 0.5 * wearz) * (0.7 + 0.3 * cv), (84, 84, 86), rough=0.5 - 0.15 * wearz)
    M.r = M.r * (1 - top) + (0.84 - 0.34 * wearz) * top
    # scuffs: dragged black streaks and pale rub marks
    sc = sm(fnoise(r, 1.3, ax=0.6, ay=0.05, kmax=200), 0.88, 0.96) * wearz
    M.paint(sc * 0.5, (14, 14, 15), rough=0.6)
    M.paint(sm(fnoise(r, 1.3, ax=0.05, ay=0.5, kmax=200), 0.9, 0.97) * top * 0.4, (110, 108, 106), rough=0.45)
    # dust collected in the valleys, plus a cut/tear through the pattern
    val = (1 - top)
    M.paint(val * 0.35 * sm(fnoise(r, 2, kmax=20), 0.3, 0.8), (88, 84, 76), rough=0.95)
    tear = sm(1.2 - np.abs((XX - 600) + 0.25 * (YY - 400) - np.sin(YY / 37.0) * 3), 0, 0.8) * (pdist(YY, 400) < 70)
    M.paint(tear, (8, 8, 8), h=-0.002)
    return M


def glass_dirty():
    M = Mat("glass_dirty", 1.0, (168, 190, 182), rough=0.06)
    r = M.rng
    # dirt accumulates toward the bottom of the pane, clean streaks run down from the top
    yprof = 0.5 + 0.5 * np.cos(2 * np.pi * (YY / N - 0.88))
    dust = fnoise(r, 2.2, kmax=20)
    runs = fnoise(r, 1.6, ax=0.5, ay=7.0, kmax=300)
    dirt = np.clip(0.10 + 0.55 * yprof + 0.25 * (dust - 0.5), 0, 1)
    dirt = dirt * (1 - 0.7 * sm(runs, 0.55, 0.8))                 # water tracks wash clean lines
    # bottom tide edge at the end of drips
    dirt += 0.3 * np.exp(-(pdist(YY, 905) / 10) ** 2) * sm(runs, 0.35, 0.6)
    # corner/edge grime from a missing frame seal: top-left corner soot
    cg = np.exp(-(np.hypot(pdist(XX, 0), pdist(YY, 0)) / 160) ** 2)
    dirt = np.clip(dirt + 0.5 * cg * (0.4 + 0.6 * dust), 0, 1)
    # hand-wiped arc
    arc = np.exp(-((np.hypot(XX - 680, YY - 380) - 190) / 22) ** 2) * sm(XX - 560, 0, 60) * (1 - sm(XX - 820, 0, 40))
    dirt = dirt * (1 - 0.8 * arc)
    # water spots (dried droplets with a rim)
    spots = np.zeros((N, N), np.float32)
    for _ in range(120):
        cx, cy, rr_ = r.random() * N, r.random() * N * 0.8 + N * 0.15, 2 + r.random() * 4
        d = np.hypot(pdist(XX, cx) if False else np.minimum(np.abs(XX - cx), N - np.abs(XX - cx)), np.minimum(np.abs(YY - cy), N - np.abs(YY - cy)))
        spots = np.maximum(spots, np.exp(-((d - rr_) / 0.9) ** 2) * 0.6 + sm(rr_ - d, 0, 1) * 0.25) if d.min() < 7 else spots
    dirt = np.clip(dirt + spots * 0.5, 0, 1)
    fine = fnoise(r, 1.0, kmax=320)
    dirt = np.clip(dirt * (0.85 + 0.3 * fine), 0, 1)
    sc = np.zeros((N, N), np.float32)
    for _ in range(18):
        x0, y0 = r.random() * N, r.random() * N; a = r.random() * np.pi; L = 40 + r.random() * 200
        dx_ = ((XX - x0 + N / 2) % N) - N / 2; dy_ = ((YY - y0 + N / 2) % N) - N / 2
        u = np.cos(a) * dx_ + np.sin(a) * dy_; v = -np.sin(a) * dx_ + np.cos(a) * dy_
        sc = np.maximum(sc, np.exp(-(v / 0.7) ** 2) * (np.abs(u) < L / 2) * (0.3 + 0.7 * r.random()))
    glass = col((158, 184, 176)); dustc = col((122, 112, 96))
    M.a = mix(glass, dustc * (0.8 + 0.4 * fine[..., None]), np.clip(dirt * 1.0, 0, 0.92))
    M.paint(sc * 0.35, (230, 236, 232), rough=0.3)
    M.r = np.clip(0.05 + 0.75 * dirt + 0.25 * sc, 0.04, 0.95)
    M.m[:] = 0.0
    M.h = dirt * 0.0003 * fine
    # transmission weight: 1 = clear glass, falls as dirt opacity rises (translucent material)
    M.extra["transmission"] = np.clip(1 - 0.85 * dirt - 0.1 * sc, 0.03, 1)
    return M


def tile_ceramic_white_glazed():
    M = Mat("tile_ceramic_white_glazed", 0.9, (232, 232, 224), rough=0.12)
    r = M.rng
    n = 6; tw = N / n; g = 3.2                          # 150 mm tiles, ~3 mm grout joint
    ti = np.floor(XX / tw).astype(np.int32); tj = np.floor(YY / tw).astype(np.int32)
    lx = XX % tw; ly = YY % tw
    ed = np.minimum(np.minimum(lx, tw - lx), np.minimum(ly, tw - ly)) - g / 2
    tile = sm(ed, 0, 1.2)
    tid = (tj * n + ti)
    rr = np.random.default_rng(5).random(64)[tid]
    # per-tile variation: slight tone, a few replaced yellower tiles
    rep = (rr > 0.9)
    tint = col((232, 232, 224)) * (0.97 + 0.04 * np.random.default_rng(8).random(64)[tid])[..., None]
    tint = np.where(rep[..., None], col((226, 218, 196)), tint)
    pil = np.clip(1 - (2 * ed / tw) ** 2, 0, 1)             # slight pillow dish
    # glaze undulation and orange-peel
    und = fnoise(r, 2.4, kmax=40); hi = fnoise(r, 1.0, kmax=300)
    M.a = tint * (1 + 0.04 * (und - 0.5))[..., None]
    M.h = tile * (0.0016 + pil * 0.0004) + (hi - 0.5) * 0.00008 * tile - (1 - tile) * 0.0
    M.r = 0.10 + 0.05 * (hi - 0.5) + 0.06 * und
    # grout: cement grey with mottled dark grime, rough
    gr = col((150, 146, 136)) * (0.8 + 0.4 * fnoise(r, 1.3, kmax=260))[..., None]
    grime = sm(fnoise(r, 2.0, kmax=30), 0.3, 0.8)
    gr = mix(gr, col((82, 78, 68)), grime * 0.7)
    M.a = mix(gr, M.a, tile)
    M.r = M.r * tile + 0.92 * (1 - tile)
    # crazing: hairline cracks per tile, orientation random
    wx, wy = warp_coords(r, 6, 60)
    d1, d2, _ = voronoi(r, 220, wx, wy)
    craze = (1 - sm(d2 - d1, 0.3, 1.0)) * tile * sm(fnoise(r, 1.6, kmax=20), 0.55, 0.8) * (rr > 0.45)
    M.paint(craze * 0.45, (150, 146, 130), rough=0.3)
    # chipped corners/edges, size by exposure (corners bigger), reveal buff biscuit
    corner = np.minimum(np.minimum(lx, tw - lx), 1e3) ** 2 + np.minimum(np.minimum(ly, tw - ly), 1e3) ** 2
    cd = np.sqrt(np.minimum(lx, tw - lx) ** 2 + np.minimum(ly, tw - ly) ** 2)
    nz = fnoise(r, 1.3, kmax=140)
    chip = sm((12 + 14 * rr * (rr > 0.5)) * (0.5 + nz) - cd, 0, 1.5) * tile * (rr > 0.3)
    chip = chip * sm(fnoise(r, 1.2, kmax=40) + 0.15, 0.55, 0.6)
    edgechip = sm(ed < 2.5 + 3 * nz, 0, 1) if False else ((ed < 2.0 + 4.0 * nz) & (fnoise(r, 1.3, kmax=100) > 0.82)).astype(np.float32) * tile
    ch = np.clip(np.maximum(chip, blur(edgechip, 0.6)), 0, 1)
    M.paint(ch, (206, 184, 150), rough=0.8, h=-0.0012)
    M.paint(sm(blur(ch, 2.5) - ch, 0, 0.3) * 0.5, (140, 120, 90))
    # two missing tiles: bare mortar bed
    for (mi, mj) in ((4, 1), (2, 5)):
        sel = ((ti == mi) & (tj == mj)).astype(np.float32) * tile
        M.paint(sel, col((150, 142, 126)) * (0.85 + 0.3 * hi[..., None]), rough=0.95, h=-0.0022)
    # grime film and soap/water streaks; rust trails from a pipe bracket at the top left of the panel
    runs = fnoise(r, 1.7, ax=0.4, ay=6.0, kmax=260)
    top = sm(fnoise(r, 2.5, kmax=10), 0.55, 0.85)
    M.a = M.a * (1 - 0.14 * drip(top, 210, 1.2) * sm(runs, 0.35, 0.8))[..., None]
    rsrc = np.exp(-(np.hypot(pdist(XX, 770), pdist(YY, 60)) / 14) ** 2)
    rt = drip(rsrc, 280, 2.5) * sm(runs, 0.25, 0.7)
    M.paint(rt * 0.7, (136, 86, 54), rough=0.5)
    M.paint(rsrc * 0.9, (110, 56, 34), rough=0.8, h=0.0012)
    return M


def terrazzo_floor():
    M = Mat("terrazzo_floor", 1.0, (198, 190, 172), rough=0.3)
    r = M.rng
    mat = col((198, 190, 172)) * (1 + 0.06 * (fnoise(r, 1.5, kmax=120) - 0.5))[..., None]
    M.a = mat
    pal = np.array([(232, 228, 216), (226, 222, 210), (94, 122, 100), (60, 66, 62), (172, 112, 88), (140, 144, 140), (206, 198, 160)], np.float32) / 255
    for n, shrink, seedoff in ((420, 3.5, 0), (1800, 1.6, 1), (5200, 0.8, 2)):
        wx, wy = warp_coords(r, 5 + 3 * (seedoff == 0), 40)
        d1, d2, cid = voronoi(r, n, wx, wy)
        sel = np.random.default_rng(seedoff + 21).random(n)
        fill = (sel[cid] < (0.34 if seedoff else 0.22)).astype(np.float32)
        chip = sm((d2 - d1) * 0.5 - shrink * (0.7 + 0.6 * fnoise(r, 1.3, kmax=150)) + 0.0, 0, 1.4) * fill
        pc = pal[(np.random.default_rng(seedoff + 31).random(n)[cid] * len(pal)).astype(int)]
        pc = pc * (0.92 + 0.14 * np.random.default_rng(seedoff + 41).random(n)[cid])[..., None]
        M.a = mix(M.a, pc, chip)
        M.h += chip * 0.0
    # brass divider strips on the 1 m grid
    for ax_ in (XX, YY):
        s = np.exp(-(pdist(ax_, 0) / 2.2) ** 4)
        M.paint(s, (176, 134, 66), rough=0.35, metal=1.0, h=0.0002)
        M.paint(np.exp(-(pdist(ax_, 0) / 4.2) ** 2) * 0.25, (90, 80, 66))
    # polish by traffic: dull, dirty path; glossy elsewhere
    path = sm(0.5 + 0.5 * np.cos(2 * np.pi * (YY / N + 0.1 * np.sin(2 * np.pi * XX / N))), 0.75, 1.0) * (0.5 + 0.5 * fnoise(r, 2.0, kmax=24))
    M.r = 0.24 + 0.35 * path + 0.12 * (fnoise(r, 1.4, kmax=200) - 0.5)
    M.a = M.a * (1 - 0.14 * path)[..., None]
    # scuffs, grime in hairline cracks, one long crack
    sc = sm(fnoise(r, 1.2, ax=0.1, ay=0.6, kmax=240), 0.9, 0.97)
    M.paint(sc * 0.35, (150, 144, 130), rough=0.6)
    wx, wy = warp_coords(r, 30, 200)
    d1, d2, _ = voronoi(r, 4, wx, wy)
    crack = (1 - sm(d2 - d1, 0.6, 1.8)) * sm(fnoise(r, 2.2, kmax=7), 0.35, 0.5)
    M.paint(crack * 0.9, (58, 54, 46), rough=0.9, h=-0.0008)
    M.paint(blur(crack, 2.0) * 0.5, (120, 112, 96))
    # scattered pits where chips popped out
    pit = blur(sm(fnoise(r, 0.8, kmax=380), 0.985, 0.994), 0.7) * 3
    M.paint(pit, (110, 100, 86), rough=0.9, h=-0.0006)
    return M
