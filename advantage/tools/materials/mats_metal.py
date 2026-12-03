"""Metal materials: worn paint on steel (two colourways), heavy rust, galvanised, checker plate."""
import numpy as np
from matkit import *

RUSTS = [col((138, 82, 48)), col((104, 62, 42)), col((66, 44, 36))]


def _plate_geometry(M, rows_y, cols_x, rivet_pitch_px, seam_h=0.0016, rivet_r=7.5, rivet_h=0.0022):
    """Lap seams (horizontal at rows_y, vertical at cols_x) with rivet lines. Returns (seam mask, rivet mask)."""
    seam = np.zeros((N, N), np.float32); riv = np.zeros((N, N), np.float32)
    for y in rows_y:
        d = YY - y
        d = ((d + N / 2) % N) - N / 2
        lip = np.where(d > 0, sm(d, 0, 2.0) * (1 - sm(d, 16, 18)), 0)   # raised plate above the lap
        M.h += lip * seam_h
        seam = np.maximum(seam, np.exp(-(d / 1.6) ** 2) + 0 * lip)
        for k in range(int(N / rivet_pitch_px)):
            cx = (k + 0.5) * rivet_pitch_px
            dd = np.hypot(pdist(XX, cx), d - 9)
            rv = sm(rivet_r - dd, 0, 1.4)
            dome = np.sqrt(np.clip(1 - (dd / rivet_r) ** 2, 0, 1))
            M.h += rv * dome * rivet_h
            riv = np.maximum(riv, rv)
    for x in cols_x:
        d = ((XX - x + N / 2) % N) - N / 2
        seam = np.maximum(seam, np.exp(-(d / 1.6) ** 2))
        M.h += np.exp(-(d / 2.2) ** 2) * -0.0008
    return seam, riv


def _paint_wear(M, paint, primer, old=None, amount=0.5, bare_ratio=0.35, rust_bias=1.0, drip_len=110, rust_pal=RUSTS):
    """Layer logic: top coat -> optional older coat -> primer -> bare steel (+rust).
    Chips come from convex exposure (edges, rivets, seams), scale with exposure, and rust bleeds downward."""
    r = M.rng
    ex = edge_exposure(M.h, M.px, 0.004) / 0.0012
    ex = np.clip(ex, 0, 1)
    big = fnoise(r, 1.6, kmax=120); small = fnoise(r, 1.0, kmax=330)
    imp = sm(fnoise(r, 1.2, kmax=40), 0.985, 0.995)                     # random impact bruises
    prob = amount * (0.03 + 1.15 * ex)
    n = rank01(0.55 * big + 0.45 * small)
    chip = sm(n - (1 - prob), 0.0, 0.03)
    chip = np.clip(np.maximum(chip, blur(imp, 1.2) * 3 * amount), 0, 1)
    wx, wy = warp_coords(r, 3, 30)
    chip = np.clip(blur(chip, 0.6), 0, 1)
    deep = chip * sm(fnoise(r, 1.4, kmax=100) + 0.35 * ex - 0.35, 1 - bare_ratio - 0.05, 1 - bare_ratio + 0.05)
    mid = chip * (1 - deep)
    M.paint(mid, primer, rough=0.78, metal=0.0, h=-0.0003)
    if old is not None:
        # a second, older colour peeks through some chips before the primer
        oldm = mid * sm(fnoise(r, 1.5, kmax=60), 0.4, 0.6)
        M.paint(oldm, old, rough=0.6)
    bare = deep
    M.paint(bare, (118, 118, 114), rough=0.42, metal=1.0, h=-0.0006)
    # rust: blooms from bare spots and chips, wet-edge runs below them
    t = fnoise(r, 2.0, kmax=60)
    rc = mix(rust_pal[1], rust_pal[0], t)
    halo = blur(bare + 0.4 * mid * (r.random() > -1), 5) * sm(fnoise(r, 1.3, kmax=90), 0.25, 0.7)
    M.paint(np.clip(halo * 1.6 * rust_bias, 0, 1) * 0.8, rc, rough=0.88, metal=0.0, h=-0.0004)
    runs = fnoise(r, 1.7, ax=0.4, ay=6.0, kmax=260)
    rr = drip(np.clip(bare * 1.4 + mid * 0.3, 0, 1), drip_len, 1.7) * sm(runs, 0.38, 0.78) * rust_bias
    M.paint(rr * 0.6, mix(rust_pal[1], rust_pal[2], t) * 1.15, rough=0.85)
    return chip, bare, runs


def _grime(M, runs, k=1.0):
    r = M.rng
    cav = cavity(M.h, M.px, 0.006)
    M.a = M.a * (1 - 0.40 * np.clip(cav / 0.0015, 0, 1) * k)[..., None]
    # dust/oil grime in recesses and a dark film running from the top edge
    top = sm(fnoise(r, 2.2, kmax=12), 0.55, 0.8)
    M.a = M.a * (1 - 0.18 * drip(top * 0.6, 220, 1.0) * sm(runs, 0.3, 0.8) * k)[..., None]


def paint_steel_reseda_worn():
    M = Mat("paint_steel_reseda_worn", 1.0, (82, 97, 78), rough=0.5)
    r = M.rng
    n_lo = fnoise(r, 2.4, kmax=10); n_hi = fnoise(r, 1.2, kmax=340)
    # orange-peel brush texture + faded top coat (sun side lighter)
    M.a = M.a * (1 + 0.14 * (n_lo - 0.5) + 0.05 * (n_hi - 0.5))[..., None]
    M.h += (n_hi - 0.5) * 0.0004
    M.r = 0.46 + 0.14 * n_lo
    seam, riv = _plate_geometry(M, [0, 512], [], 64)
    # vertical butt strap (raised 3 mm) with a rivet column on each side
    dxs = ((XX - 512 + N / 2) % N) - N / 2
    strap = sm(34 - np.abs(dxs), 0, 1.5)
    M.h += strap * 0.0030
    for sx_ in (-24, 24):
        for k in range(16):
            dd = np.hypot(dxs - sx_, YY - (k + 0.5) * 64 + 0)
            dd = np.hypot(dxs - sx_, pdist(YY, (k + 0.5) * 64))
            M.h += sm(7 - dd, 0, 1.4) * np.sqrt(np.clip(1 - (dd / 7) ** 2, 0, 1)) * 0.0022
    M.h += -np.exp(-((np.abs(dxs) - 34) / 1.5) ** 2) * 0.0004
    # sun-fading and chalking on the upper part of the plate
    chalk = sm(fnoise(r, 2.6, kmax=7), 0.55, 0.9)
    M.paint(chalk * 0.30, (118, 128, 108), rough=0.7)
    # hand/shoulder rub polish band
    rub = np.exp(-(pdist(YY, 300) / 70) ** 2) * sm(fnoise(r, 1.8, ax=0.1, kmax=60), 0.4, 0.8)
    M.r -= 0.12 * rub; M.a = M.a * (1 + 0.05 * rub)[..., None]
    chip, bare, runs = _paint_wear(M, None if False else (84, 38, 30), (112, 60, 44), old=(150, 146, 120), amount=0.9, bare_ratio=0.3, rust_bias=1.4)
    # seam paint cracks along the weld/lap line
    M.paint(seam * 0.5 * sm(fnoise(r, 1.2, kmax=200), 0.35, 0.7), (40, 42, 38), rough=0.7)
    _grime(M, runs)
    return M


def paint_steel_ivory_worn():
    M = Mat("paint_steel_ivory_worn", 1.0, (204, 197, 168), rough=0.42)
    r = M.rng
    n_lo = fnoise(r, 2.4, kmax=9); n_hi = fnoise(r, 1.2, kmax=340)
    M.a = M.a * (1 + 0.07 * (n_lo - 0.5))[..., None]
    M.h += (n_hi - 0.5) * 0.0002
    # four instrument-panel sheets with butt gaps, corner screws, mounting lips
    for cx in (0, 512):
        d = ((XX - cx + N / 2) % N) - N / 2
        M.h += -np.exp(-(d / 1.6) ** 2) * 0.0018 + np.exp(-((np.abs(d) - 6) / 2.2) ** 2) * 0.0004
        M.paint(np.exp(-(d / 1.2) ** 2) * 0.85, (30, 30, 28), rough=0.8)
    for cy in (0, 512):
        d = ((YY - cy + N / 2) % N) - N / 2
        M.h += -np.exp(-(d / 1.6) ** 2) * 0.0018 + np.exp(-((np.abs(d) - 6) / 2.2) ** 2) * 0.0004
        M.paint(np.exp(-(d / 1.2) ** 2) * 0.85, (30, 30, 28), rough=0.8)
    scr = np.zeros((N, N), np.float32)
    for px_ in (40, 472, 552, 984):
        for py_ in (40, 472, 552, 984):
            dd = np.hypot(pdist(XX, px_), pdist(YY, py_))
            sc = sm(6 - dd, 0, 1.2)
            scr = np.maximum(scr, sc)
            M.h += sc * (0.0010 - 0.0016 * np.exp(-(np.abs(XX - px_) / 0.8) ** 2) * (dd < 5))
            M.paint(sc * 0.9, (150, 148, 140), rough=0.35, metal=0.8)
            M.paint(np.exp(-((dd - 7.5) / 2.5) ** 2) * 0.45, (120, 100, 70))   # grease halo around each screw
    # yellowing with age + nicotine-brown tint toward panel tops, hand grease near edges
    yel = 0.5 + 0.5 * np.cos(2 * np.pi * (YY % 512) / 512)
    M.paint(sm(yel, 0.5, 1.0) * 0.20 * (0.5 + n_lo), (196, 170, 112))
    handle = np.maximum(np.exp(-(np.abs(((XX % 512) - 512) % 512) / 30) ** 2), 0) * sm(fnoise(r, 1.6, kmax=40), 0.5, 0.8)
    M.paint(handle * 0.35, (150, 120, 84), rough=0.55)
    # craze network in the enamel
    d1, d2, _ = voronoi(r, 140, *warp_coords(r, 10, 120))
    craze = (1 - sm(d2 - d1, 0.4, 1.4)) * sm(fnoise(r, 2.2, kmax=10), 0.35, 0.6)
    M.paint(craze * 0.5, (120, 110, 90), rough=0.6)
    # chips reveal the older reseda coat first, then primer
    chip, bare, runs = _paint_wear(M, None, (120, 60, 44), old=(84, 100, 80), amount=0.45, bare_ratio=0.2, rust_bias=0.6)
    _grime(M, runs, k=0.8)
    return M


def steel_rust_heavy():
    M = Mat("steel_rust_heavy", 1.0, (88, 62, 48), rough=0.7, metal=0.9)
    r = M.rng
    low = fnoise(r, 2.6, kmax=8); mid = fnoise(r, 2.0, kmax=40)
    cov = sm(0.7 * low + 0.3 * mid + 0.05 * (fnoise(r, 1.4, kmax=150) - 0.5), 0.36, 0.52)   # corroded fraction
    # blisters (pustules) = cell bumps, rupture dark in the middle
    wx, wy = warp_coords(r, 6, 60)
    d1, d2, cid = voronoi(r, 1100, wx, wy)
    bump = np.clip(1 - d1 / 20.0, 0, 1)
    rup = (r.random(1100)[cid] > 0.55)
    # scale layers
    t = fnoise(r, 1.8, kmax=80); t2 = fnoise(r, 1.2, kmax=250)
    rc = mix(mix(RUSTS[1], RUSTS[0], t), RUSTS[2], sm(t2, 0.65, 0.95))
    rc = rc * (0.85 + 0.3 * fnoise(r, 1.5, kmax=300))[..., None]
    M.a = mix(M.a, rc, cov)
    M.r = M.r * (1 - cov) + (0.86 + 0.12 * t2) * cov
    M.m = M.m * (1 - cov * 0.92)
    M.h += cov * (bump * 0.0045 + (t2 - 0.5) * 0.0018)
    crater = sm(5 - d1, 0, 2) * rup * cov * (bump > 0.7)
    M.paint(crater * 0.8, (44, 30, 24), h=-0.0030)
    # flaked-off scale reveals pitted metal; edge of flake raised
    flake = sm(fnoise(r, 1.6, kmax=40) - 0.86, 0.0, 0.01) * cov
    M.paint(flake, (96, 72, 58), rough=0.6, metal=0.4, h=-0.0035)
    rim = np.clip(blur(flake, 1.6) - flake, 0, 1) * 4
    M.h += np.clip(rim, 0, 1) * 0.002 * cov
    # remnants of the old green paint where corrosion has not yet won (edges of patches)
    paint_keep = sm(0.5 - cov, 0.0, 0.5) * sm(fnoise(r, 1.7, kmax=60), 0.7, 0.85) * (1 - cov)
    M.paint(paint_keep * 0.8, (78, 92, 72), rough=0.55, metal=0.0, h=0.0006)
    # pitting
    pit = sm(fnoise(r, 0.8, kmax=380), 0.975, 0.99)
    M.paint(blur(pit, 0.8) * 2 * cov, (40, 28, 24), h=-0.0018)
    # run-off
    runs = fnoise(r, 1.7, ax=0.4, ay=7.0, kmax=260)
    rr = drip(cov * sm(low, 0.5, 0.9), 200, 1.2) * sm(runs, 0.4, 0.8)
    M.paint(rr * 0.35 * (1 - cov), (120, 64, 36), rough=0.85, metal=0.0)
    return M


def steel_galvanised():
    M = Mat("steel_galvanised", 1.0, (158, 164, 166), rough=0.4, metal=1.0)
    r = M.rng
    # spangles
    wx, wy = warp_coords(r, 5, 50)
    d1, d2, cid = voronoi(r, 1500, wx, wy)
    kk = r.random(1500)
    ang = r.random(1500) * np.pi
    sh = (0.86 + 0.22 * kk)[cid]
    # directional sheen inside each crystal: dendrite-like streaks via cell-local angle
    ca = np.cos(ang)[cid] * (XX - XX.mean()) + np.sin(ang)[cid] * (YY - YY.mean())
    den = 0.5 + 0.5 * np.sin(ca * 0.55 + kk[cid] * 12)
    M.a = M.a * (sh * (0.975 + 0.05 * den))[..., None]
    M.r = 0.34 + 0.14 * kk[cid] + 0.03 * den
    M.paint(np.exp(-((d2 - d1) / 1.4) ** 2) * 0.22, (120, 126, 128))         # crystal boundaries
    M.h += np.clip(d2 - d1, 0, 6) * 0.00005
    # oxidised dull patches (white rust) cluster near sources of moisture and seams
    src = np.maximum(np.exp(-(pdist(YY, 960) / 18) ** 2), sm(fnoise(r, 2.8, kmax=7), 0.8, 0.9))
    low = fnoise(r, 2.2, kmax=24)
    wr = np.clip(drip(src * 0.8, 160, 1.4) * 0.6 + 0.5 * sm(low, 0.72, 0.9), 0, 1) * sm(fnoise(r, 1.6, kmax=120), 0.35, 0.7)
    M.paint(wr * 0.85, (196, 196, 188), rough=0.82, metal=0.25)
    dark = sm(fnoise(r, 2.4, kmax=12), 0.7, 0.85)
    M.paint(dark * 0.28, (112, 114, 116), rough=0.55)
    # scratches (periodic straight lines) exposing steel; rare rust specks at scratch ends
    sc = np.zeros((N, N), np.float32)
    for _ in range(22):
        x0, y0 = r.random() * N, r.random() * N
        a = r.normal(0, 0.25) + (np.pi / 2 if r.random() < 0.3 else 0)
        L = 60 + r.random() * 280
        u = np.cos(a) * pdist(XX, x0) * np.sign(((XX - x0 + N / 2) % N) - N / 2) + np.sin(a) * pdist(YY, y0) * np.sign(((YY - y0 + N / 2) % N) - N / 2)
        v = -np.sin(a) * (((XX - x0 + N / 2) % N) - N / 2) + np.cos(a) * (((YY - y0 + N / 2) % N) - N / 2)
        sc = np.maximum(sc, np.exp(-(v / 0.8) ** 2) * (np.abs(u - L / 2) < L / 2) * (0.5 + 0.5 * r.random()))
    M.paint(sc * 0.7, (210, 214, 216), rough=0.25)
    rust = sm(fnoise(r, 0.9, kmax=360), 0.985, 0.995) * (blur(sc, 4) > 0.05)
    M.paint(blur(rust, 1.0) * 4, (130, 70, 40), rough=0.9, metal=0.0)
    return M


def steel_checker_plate():
    M = Mat("steel_checker_plate", 1.0, (84, 86, 84), rough=0.5, metal=0.9)
    r = M.rng
    n = 32; pitch = N / n
    ci = np.floor(XX / pitch).astype(np.int32); cj = np.floor(YY / pitch).astype(np.int32)
    lx = (XX % pitch) - pitch / 2; ly = (YY % pitch) - pitch / 2
    # two lugs per cell at +-45deg alternate rows: bar along X in even cells, along Y in odd cells
    horiz = ((ci + cj) % 2 == 0)
    ux = np.where(horiz, lx, ly); vx = np.where(horiz, ly, lx)
    hl, hw = pitch * 0.40, pitch * 0.09
    dx = np.abs(ux) - (hl - hw); dy = np.abs(vx)
    sdf = np.hypot(np.maximum(dx, 0), dy) - hw
    prof = np.clip(1 - np.maximum(sdf, 0) / 3.2, 0, 1) * (sdf < 3.2)          # sloped flanks
    lug = prof * (1 - 0.15 * (np.abs(ux) / hl) ** 2)
    M.h += lug * 0.0030
    top = sm(-sdf, -1, 2)
    # painted/dark-oxidised plate; traffic polishes bare steel on lug crowns along walking lanes
    n_lo = fnoise(r, 2.4, kmax=10); n_hi = fnoise(r, 1.2, kmax=300)
    M.a = M.a * (1 + 0.18 * (n_lo - 0.5) + 0.06 * (n_hi - 0.5))[..., None]
    lane = np.clip(np.exp(-(pdist(XX, 310) / 130) ** 2) + 0.7 * np.exp(-(pdist(XX, 800) / 90) ** 2), 0, 1)
    lane = np.clip(lane * (0.55 + 0.8 * fnoise(r, 1.8, ay=3, kmax=50)), 0, 1)
    pol = top * sm(lane + 0.3 * (n_hi - 0.5), 0.35, 0.6)
    M.paint(pol, (146, 148, 146), rough=0.28, metal=1.0)
    M.paint(top * (1 - pol) * 0.35, (96, 98, 94), rough=0.45)
    # grime & oil packed into the valleys, rust at lower-traffic pockets
    val = (1 - top) * (1 - lug)
    dirt = blur(val, 1.5)
    M.a = M.a * (1 - 0.45 * dirt * (0.5 + 0.5 * n_lo))[..., None]
    M.r = M.r * (1 - 0.5 * dirt) + 0.8 * 0.5 * dirt
    rust = sm(fnoise(r, 2.2, kmax=15), 0.88, 0.95) * (1 - sm(lane, 0.2, 0.5))
    rc = mix(RUSTS[1], RUSTS[0], fnoise(r, 1.8, kmax=90))
    M.paint(rust * (0.4 + 0.5 * val) * 0.85, rc, rough=0.88, metal=0.0)
    # oil patches
    oil = sm(fnoise(r, 2.6, kmax=10), 0.97, 0.985)
    M.paint(oil * 0.45, (30, 30, 30), rough=0.25)
    return M
