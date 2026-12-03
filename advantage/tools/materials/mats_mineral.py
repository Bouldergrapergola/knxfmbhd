"""Mineral materials: cast concrete, spalled concrete, asphalt, painted floor, brick, plaster."""
import numpy as np
from matkit import *


def _concrete_base(M, base=(128, 126, 119), fine=0.06):
    r = M.rng
    n_lo = fnoise(r, 2.4, kmax=14)
    n_mid = fnoise(r, 2.0, kmax=60)
    n_hi = fnoise(r, 1.2, kmax=300)
    M.a = M.a * (1 + 0.16 * (n_lo - 0.5) + 0.07 * (n_mid - 0.5) + fine * (n_hi - 0.5))[..., None]
    M.r[:] = 0.88 + 0.08 * (n_mid - 0.5)
    M.h += (n_hi - 0.5) * 0.0006 + (n_mid - 0.5) * 0.0005
    # bug holes: air voids, mostly in upper part of a lift
    pits = sm(fnoise(r, 0.6, kmax=420), 0.9965, 0.9985)
    pits = blur(pits, 0.8) * 3
    M.paint(pits, (74, 72, 68), rough=0.95, h=-0.0016)
    return n_lo, n_mid, n_hi


def concrete_cast_aged():
    M = Mat("concrete_cast_aged", 2.0, (128, 126, 119))
    r = M.rng
    n_lo, n_mid, n_hi = _concrete_base(M)
    # formwork boards 0.125 m, horizontal, per-board tone, butt joints, grain imprint
    bh = 64
    brow = (YY // bh).astype(np.int32)
    tone_b = r.normal(0, 0.06, 16)
    M.a = M.a * (1 + tone_b[brow])[..., None]
    grain = fnoise(r, 1.6, ax=0.02, ay=0.6, kmax=200)
    M.h += (grain - 0.5) * 0.0010
    M.a = M.a * (1 + 0.05 * (grain - 0.5))[..., None]
    yl = YY % bh
    groove = np.exp(-((yl - 1.0) / 1.3) ** 2)                     # fine fin/groove at the board joint
    fin = np.exp(-((yl - 4.0) / 1.2) ** 2) * (r.random(16)[brow] > 0.45)   # grout leak ridge on some joints
    M.h += fin * 0.0016 - groove * 0.0007
    M.paint(groove * 0.5, (84, 82, 77), rough=0.95)
    # board end butt joints
    bx = r.random(16) * N
    bj = np.exp(-(pdist(XX, bx[brow]) / 0.9) ** 2) * 0.6
    M.paint(bj, (92, 90, 85)); M.h -= bj * 0.0005
    # panel seams (plywood sheet edges): vertical at x=0 and 1.0 m
    seam = np.exp(-(np.minimum(pdist(XX, 0), pdist(XX, 512)) / 1.4) ** 2)
    M.h += seam * 0.0012; M.paint(seam * 0.35, (90, 88, 83))
    # lift joint (cold joint) at 1.25 m, wavy, small step either side, sags downward
    wy = (YY + fnoise(r, 2.5, kmax=40, uniform=False) * 5 + 2 * fnoise(r, 1.5, kmax=250, uniform=False))
    lj = pdist(wy, 640)
    line = np.exp(-(lj / 2.2) ** 2)
    step = np.where(((wy - 640 + N / 2) % N - N / 2) > 0, -0.0012, 0.0)  # lower lift sits slightly back
    M.h += step + line * -0.001
    M.paint(line * 0.8, (66, 64, 60), rough=0.9)
    # efflorescence + wet staining running down from the lift joint
    src = np.clip(line * (0.4 + 0.9 * fnoise(r, 1.5, ax=0.2, ay=0.02, kmax=120)), 0, 1)
    runs = fnoise(r, 1.7, ax=0.35, ay=6.0, kmax=260)
    eff = np.clip(drip(src, 70, 1.8) * sm(runs, 0.4, 0.75), 0, 1)
    M.paint(eff * 0.95, (214, 212, 200), rough=0.97)
    M.h += eff * 0.0004
    wet = np.clip(drip(src, 190, 1.2) * sm(runs, 0.2, 0.6), 0, 1)
    M.a = M.a * (1 - 0.22 * wet[..., None]); M.r -= 0.12 * wet
    # tie holes: 2x2, half plugged with lighter mortar, half open with rust trails
    ties = [(256, 205), (768, 205), (256, 870), (768, 870)]
    plug = [False, True, True, False]
    rust_src = np.zeros((N, N), np.float32)
    for (cx, cy), p in zip(ties, plug):
        cx += r.normal(0, 4); cy += r.normal(0, 4)
        d = np.hypot(pdist(XX, cx), pdist(YY, cy))
        if p:
            M.paint(sm(14 - d, 0, 3), (150, 146, 136), rough=0.9, h=-0.0004)
            M.paint(np.exp(-((d - 14) / 1.5) ** 2) * 0.6, (70, 68, 64))
        else:
            hole = sm(11 - d, 0, 2.5)
            M.paint(hole, (44, 40, 36), rough=0.9, h=-0.014 * (1 - d / 11).clip(0, 1) ** 0.5, hmode="add")
            rust_src += np.exp(-(d / 7) ** 2)
    rt = drip(np.clip(rust_src, 0, 1), 110, 2.2) * sm(runs, 0.25, 0.7)
    M.paint(rt * 0.75, (122, 78, 50), rough=0.9)
    # grime gathering in recesses (grooves, voids) and darker low-frequency dirt
    cav = cavity(M.h, M.px, 0.008)
    M.a = M.a * (1 - 0.35 * np.clip(cav / 0.0012, 0, 1))[..., None]
    # a few hairline cracks that follow a low-frequency mask
    d1, d2, _ = voronoi(r, 40, *warp_coords(r, 40, 220))
    crack = (d2 - d1 < 0.9) & (fnoise(r, 2.5, kmax=10) > 0.9)
    crack = blur(crack.astype(np.float32), 0.7)
    M.paint(crack * 0.6, (76, 74, 70)); M.h -= crack * 0.0007
    # long water-run staining from the wall head: dark damp tracks + lime bleed
    rs = fnoise(r, 1.8, ax=0.5, ay=9.0, kmax=300)
    top_src = sm(fnoise(r, 2.6, kmax=9), 0.6, 0.9) * (0.5 + 0.5 * fnoise(r, 1.4, ax=0.2, ay=0.02, kmax=80))
    track = drip(top_src, 280, 1.3) * sm(rs, 0.5, 0.82)
    M.a = M.a * (1 - 0.28 * track)[..., None]; M.r -= 0.1 * track
    lime = drip(sm(fnoise(r, 2.6, kmax=9), 0.8, 0.95), 120, 1.0) * sm(rs, 0.65, 0.9)
    M.paint(lime * 0.4, (190, 188, 178))
    return M


def concrete_spalled():
    M = Mat("concrete_spalled", 2.0, (122, 120, 114))
    r = M.rng
    _concrete_base(M, fine=0.08)
    # reinforcement layout: bars 0.25 m both ways; cover 30 mm (horizontal layer) / 42 mm (vertical)
    sp = 128
    hb = pdist(YY, 64 + 128 * np.round((YY - 64) / 128))
    vb = pdist(XX, 64 + 128 * np.round((XX - 64) / 128))
    hbar = sm(6.5 - hb, 0, 1.2); vbar = sm(6.5 - vb, 0, 1.2)
    # corrosion cracking and rust staining along the bars (hidden bars show through)
    along = fnoise(r, 2.0, kmax=50)
    stain = np.maximum(np.exp(-(hb / 5) ** 2), np.exp(-(vb / 5) ** 2)) * sm(along, 0.55, 0.85)
    M.paint(stain * 0.55, (128, 90, 62), rough=0.9)
    # spall mask: patches concentrated on bars, hard fractured edges
    low = fnoise(r, 2.8, kmax=7)
    bias = np.maximum(np.exp(-(hb / 40) ** 2), np.exp(-(vb / 40) ** 2))
    fr = fnoise(r, 1.5, kmax=70)
    field = low * 0.75 + 0.2 * bias + 0.18 * (fr - 0.5)
    depth_f = sm(field, 0.80, 0.86)
    spall = depth_f > 0.02
    # depth: shallow chips at the rim, deep (rebar exposed) in the middle
    dd = ndi.distance_transform_edt(np.pad(spall, N // 4, mode="wrap"))[N // 4:-N // 4, N // 4:-N // 4].astype(np.float32)
    depth = np.minimum(dd / 22.0, 1.0) ** 0.7 * (0.014 + 0.036 * fnoise(r, 2, kmax=30)) * spall
    depth = blur(depth, 1.0)
    M.h -= depth
    inner = sm(depth, 0.001, 0.003)
    # exposed aggregate inside the spall (cell stones)
    d1, d2, cid = voronoi(r, 2600)
    stone = sm((d2 - d1), 0.5, 3.0)
    stc = r.random(2600)[cid]
    stone_col = np.stack([0.50 + 0.18 * stc, 0.48 + 0.16 * stc, 0.44 + 0.12 * stc], -1)
    M.a = mix(M.a, mix(col((168, 160, 146)), stone_col, stone * 0.8), inner * 0.95)
    M.h += inner * (stone - 0.5) * 0.0035
    M.r = M.r * (1 - inner) + 0.96 * inner
    # rim: pale fresh-fracture dust
    rim = sm(depth, 0.0002, 0.0012) * (1 - inner)
    M.paint(rim * 0.5, (196, 192, 180))
    # rebar visible where the spall reaches the cover depth
    hz, vz = 0.030, 0.042
    hex_ = hbar * sm(depth, hz - 0.004, hz)
    vex = vbar * sm(depth, vz - 0.004, vz)
    prof_h = np.sqrt(np.clip(1 - (hb / 6.5) ** 2, 0, 1)) * 0.011
    prof_v = np.sqrt(np.clip(1 - (vb / 6.5) ** 2, 0, 1)) * 0.011
    bar_h = -hz + prof_h; bar_v = -vz + prof_v
    ex = np.maximum(hex_, vex)
    M.h = np.where(hex_ > 0.5, np.maximum(M.h, bar_h * 0 + (-hz + prof_h)), M.h)
    M.h = np.where(vex > 0.5, np.maximum(M.h, -vz + prof_v), M.h)
    flake = fnoise(r, 1.4, kmax=240)
    rust_c = mix(col((112, 62, 38)), col((150, 88, 48)), flake)
    M.a = mix(M.a, rust_c, blur(ex, 0.6))
    M.r = M.r * (1 - ex) + 0.8 * ex
    M.h += ex * (flake - 0.5) * 0.002
    # rust run-off beneath exposed bars; efflorescence at spall rims
    runs = fnoise(r, 1.7, ax=0.35, ay=6.0, kmax=260)
    rr = drip(np.clip(ex + 0.6 * inner * bias, 0, 1), 120, 1.6) * sm(runs, 0.3, 0.7)
    M.paint(rr * 0.6 * (1 - inner), (126, 80, 52))
    eff = drip(np.clip(rim * 1.2, 0, 1), 60, 1.2) * sm(runs, 0.45, 0.8)
    M.paint(eff * 0.6 * (1 - inner), (200, 198, 188))
    cav = cavity(M.h, M.px, 0.008)
    M.a = M.a * (1 - 0.3 * np.clip(cav / 0.003, 0, 1))[..., None]
    return M


def asphalt_cracked():
    M = Mat("asphalt_cracked", 2.0, (62, 62, 64), rough=0.92)
    r = M.rng
    n_lo = fnoise(r, 2.4, kmax=16); n_hi = fnoise(r, 1.0, kmax=380); n_mid = fnoise(r, 1.8, kmax=90)
    M.a = M.a * (1 + 0.20 * (n_lo - 0.5) + 0.10 * (n_mid - 0.5))[..., None]
    # bitumen binder + exposed aggregate chips (lighter), more exposed where traffic polishes
    spk = sm(n_hi, 0.86, 0.95)
    lanes = np.exp(-(pdist(XX, 340) / 70) ** 2) + np.exp(-(pdist(XX, 780) / 70) ** 2)
    lane_w = np.clip(lanes, 0, 1) * (0.5 + 0.5 * fnoise(r, 2, ay=4.0, kmax=40))
    M.paint(spk * (0.5 + 0.5 * lane_w), (126, 124, 120), rough=0.7)
    M.h += (n_hi - 0.5) * 0.0015
    M.a = M.a * (1 + 0.14 * lane_w)[..., None]         # wheel paths: bleached/polished
    M.r -= 0.10 * lane_w
    # patched repairs: crisp-edged rectangles with sealed (tarred) edges, fresher darker mix
    patches = [(300, 220, 150, 90), (790, 600, 110, 150), (160, 860, 120, 60)]
    for (cx, cy, hw, hh) in patches:
        cx += r.normal(0, 3); 
        d = rrect(cx, cy, hw, hh, 6)
        pm = sm(-d, 0, 1.2)
        M.paint(pm * 0.9, (50, 50, 53), rough=0.82, h=0.0010, hmode="add")
        M.paint(pm * spk * 0.5, (110, 108, 106), rough=0.7)
        M.h += (n_hi - 0.5) * 0.0010 * pm
        bead = np.exp(-((d + 3) / 2.0) ** 2)
        M.paint(bead * 0.85, (30, 30, 33), rough=0.28)               # sealed joint, glossy
        M.paint(np.exp(-((d - 3) / 2.5) ** 2) * 0.5, (36, 36, 38), rough=0.5)
    # crack network: alligator zone (small cells) + long linear cracks
    wx, wy = warp_coords(r, 14, 150)
    d1, d2, _ = voronoi(r, 260, wx, wy)
    zone = sm(fnoise(r, 2.8, kmax=6), 0.62, 0.72)
    allig = (1 - sm(d2 - d1, 0.6, 2.4)) * zone
    d1b, d2b, _ = voronoi(r, 9, *warp_coords(r, 28, 120))
    lin = 1 - sm(d2b - d1b, 0.6, 2.0)
    lin = lin * sm(fnoise(r, 2.2, kmax=8), 0.45, 0.6)
    crack = np.clip(np.maximum(allig, lin), 0, 1)
    wid = blur(crack, 1.0)
    M.paint(crack * 0.7, (24, 24, 25), rough=0.95, h=-0.006, hmode="add")
    M.paint(np.clip(blur(crack, 2.5) - crack, 0, 1) * 0.5, (96, 94, 88), rough=0.95)  # dust/weathered lips
    # oil stains
    oil = sm(fnoise(r, 2.6, kmax=12), 0.955, 0.975)
    M.paint(oil * 0.5, (30, 30, 33), rough=0.35)
    # small pothole
    d = np.hypot(pdist(XX, 520), pdist(YY, 430))
    nz = fnoise(r, 2, kmax=40, uniform=False)
    hole = sm(34 - d + nz * 9, 0, 3)
    M.paint(hole, (96, 90, 82), rough=0.96, h=-0.025, hmode="add")
    M.h += hole * (n_hi - 0.5) * 0.01
    M.paint(sm(d - 30, 0, 6) * (1 - sm(d - 46, 0, 8)) * 0.35, (30, 30, 32))
    return M


def floor_industrial_painted():
    M = Mat("floor_industrial_painted", 2.0, (150, 146, 138), rough=0.8)   # bare slab beneath
    r = M.rng
    n_lo = fnoise(r, 2.4, kmax=12); n_hi = fnoise(r, 1.1, kmax=300); n_mid = fnoise(r, 2.0, kmax=70)
    slab = (150, 146, 138)
    M.a = M.a * (1 + 0.14 * (n_lo - 0.5) + 0.07 * (n_hi - 0.5))[..., None]
    paint_c = col((88, 106, 90))
    pv = (1 + 0.08 * (n_mid - 0.5) * 2)[..., None]
    pm = np.ones((N, N), np.float32)
    # traffic paths: two routes as wrapped sinusoid corridors; wear scales with proximity
    def route(y0, amp, ph, width):
        yc = y0 + amp * np.sin(2 * np.pi * XX / N + ph)
        return np.exp(-(pdist(YY, yc) / width) ** 2)
    path = np.clip(route(400, 90, 0.7, 70) + 0.8 * route(900, 50, 2.0, 55) + 0.55 * np.exp(-(pdist(XX, 700) / 45) ** 2), 0, 1)
    path = np.clip(path * (0.55 + 0.9 * fnoise(r, 1.8, ay=2.5, kmax=70)), 0, 1)
    wear = sm(path + 0.35 * (n_mid - 0.5), 0.40, 0.62)
    # speckled partial loss around the fringe of worn zones
    spec = sm(fnoise(r, 1.0, kmax=200), 0.5, 0.7) * sm(path, 0.15, 0.5)
    lost = np.clip(np.maximum(wear, spec * 0.8), 0, 1)
    lost = blur(lost, 0.8)
    # yellow edge line (safety lane) along y=1.82 m, 100 mm, mostly eaten where crossed by paths
    yl = sm(51 - pdist(YY, 930), 0, 1.5) * sm(fnoise(r, 1.5, ax=0.1, kmax=100), 0.18, 0.3)
    yline = yl * (1 - 0.92 * lost)
    # compose paint
    M.a = mix(M.a, paint_c * pv, (1 - lost))
    M.paint((1 - lost) * 0, (0, 0, 0))
    M.r = M.r * lost + (1 - lost) * 0.55
    M.r -= 0.25 * lost * path       # polished slab in the traffic lane
    M.paint(yline, (190, 156, 40), rough=0.5)
    # paint edge flakes (lifted rim around lost areas) and darker slab where paint is gone
    rim = np.clip(blur(lost, 2.5) - lost, 0, 1) * (1 - lost)
    M.h += (1 - lost) * 0.0003 + rim * 0.0004
    M.paint(lost * 0.18 * sm(n_mid, 0.4, 0.8), (110, 106, 98))
    # control/saw-cut joints every 1.0 m, chipped arrises, dirt packed in the gap
    j = np.minimum(pdist(XX, 0), pdist(XX, 512)); jy = np.minimum(pdist(YY, 0), pdist(YY, 512))
    joint = np.maximum(sm(2.2 - j, 0, 1), sm(2.2 - jy, 0, 1))
    chip = sm(fnoise(r, 1.0, kmax=120), 0.7, 0.82)
    jw = np.maximum(sm(9 - j, 0, 6), sm(9 - jy, 0, 6)) * chip
    M.h -= joint * 0.004 + jw * 0.0025
    M.paint(joint * 0.9, (36, 34, 30), rough=0.95)
    M.paint(jw * 0.8, (156, 152, 144), rough=0.9)       # exposed concrete at chipped paint
    # forklift tyre arcs and oil spots
    arc = np.exp(-((np.hypot(pdist(XX, 260), pdist(YY, 640)) - 150) / 7) ** 2)
    arc *= sm(np.arctan2(YY - 640, XX - 260), 0.3, 1.2) * (1 - sm(np.arctan2(YY - 640, XX - 260), 1.8, 2.3))
    M.paint(arc * 0.45, (30, 30, 31), rough=0.8)
    oil = sm(fnoise(r, 2.6, kmax=10), 0.955, 0.975)
    M.paint(oil * 0.55, (34, 34, 32), rough=0.25)
    # stains / dust collect where water ponds (low-frequency)
    M.a = M.a * (1 - 0.12 * sm(n_lo, 0.55, 0.9))[..., None]
    return M


def _brick_layout(rows=14, per=4, jitter=None):
    """Return brick field helpers for a running-bond wall on the N tile."""
    ch = N / rows; bw = N / per
    row = np.floor(YY / ch).astype(np.int32)
    xs = XX - (row % 2) * bw / 2
    colI = np.floor((xs % N) / bw).astype(np.int32)
    lx = (xs % bw); ly = YY % ch
    return row, colI, lx, ly, bw, ch


def brick_red_weathered():
    M = Mat("brick_red_weathered", 1.0, (150, 146, 134), rough=0.9)
    r = M.rng
    rows, per = 14, 4
    row, ci, lx, ly, bw, ch = _brick_layout(rows, per)
    jw = 9.0 / 2                              # half joint width in px
    # distance to brick border (px, +inside)
    ed = np.minimum(np.minimum(lx, bw - lx), np.minimum(ly, ch - ly)) - jw
    brick = sm(ed, 0, 1.2)
    bid = (row * per + ci) % 997
    rr = np.random.default_rng(7).random(1000)
    pal = np.array([(152, 72, 52), (132, 60, 46), (168, 88, 60), (112, 52, 42), (140, 66, 50), (96, 50, 42)], np.float32) / 255
    pick = np.array([0, 0, 1, 1, 2, 2, 3, 4, 4, 5])[(rr[bid] * 10).astype(int)]
    bc = pal[pick] * (0.92 + 0.16 * rr[(bid * 7) % 1000])[..., None]
    sand = fnoise(r, 1.2, kmax=320); mott = fnoise(r, 2.2, kmax=40)
    bc = bc * (1 + 0.16 * (sand - 0.5) + 0.20 * (mott - 0.5))[..., None]
    mortar = col((150, 146, 134)) * (1 + 0.20 * (fnoise(r, 1.1, kmax=300) - 0.5))[..., None]
    M.a = mix(mortar, bc, brick)
    M.r = 0.9 - 0.04 * brick
    # brick faces: chamfered arrises, slightly dished; mortar recessed 5 mm and eroded
    M.h = brick * 0.0 - (1 - brick) * 0.005 - (1 - sm(ed, 0, 5)) * brick * 0.0016
    M.h += (sand - 0.5) * 0.0012 * brick - (1 - brick) * fnoise(r, 1.2, kmax=200) * 0.002
    # spalled faces: whole face flakes off leaving rough lighter core
    sp = (rr[(bid * 13) % 1000] > 0.93) & (brick > 0.5)
    inside = sm(ed - 2 + 8 * (fnoise(r, 1.6, kmax=60) - 0.5), 1, 4) * sp
    M.paint(inside * 0.8, (170, 100, 74), rough=0.95, h=-0.0035)
    M.h += inside * (sand - 0.5) * 0.003
    # efflorescence on some bricks, rising from the lower edge of the brick and from the joint
    ef = (rr[(bid * 29) % 1000] > 0.82).astype(np.float32)
    eff = ef * brick * sm(fnoise(r, 2.0, ax=0.6, ay=2.5, kmax=30), 0.4, 0.85) * (0.15 + 0.85 * (1 - ly / ch) ** 2)
    M.paint(eff * 0.5, (206, 202, 190), rough=0.97)
    # soot/grime settles on the upper arris of each brick and washes out in vertical runs
    top = np.exp(-(ly / 6.0) ** 2) * brick
    runs = fnoise(r, 1.7, ax=0.4, ay=6.0, kmax=240)
    M.a = M.a * (1 - 0.30 * drip(top * (0.3 + 0.7 * fnoise(r, 2, kmax=60)), 120, 1.4) * sm(runs, 0.4, 0.8))[..., None]
    # dark vitrified headers / burnt ends
    M.a = M.a * (1 - 0.18 * np.exp(-(np.minimum(lx, bw - lx) / 10) ** 2) * (rr[(bid * 5) % 1000] > 0.8) * brick)[..., None]
    # mortar joints: darker where damp/weathered
    M.a = M.a * (1 - 0.18 * (1 - brick) * sm(fnoise(r, 2, kmax=30), 0.5, 0.9))[..., None]
    return M


def plaster_peeling():
    M = Mat("plaster_peeling", 1.0, (176, 178, 158), rough=0.82)
    r = M.rng
    # underlying layers
    top = col((176, 180, 160)); old = col((176, 150, 96)); pl = col((190, 184, 170))
    # brick substrate (same scale as brick_red_weathered)
    row, ci, lx, ly, bw, ch = _brick_layout(14, 4)
    ed = np.minimum(np.minimum(lx, bw - lx), np.minimum(ly, ch - ly)) - 4.5
    brk = sm(ed, 0, 1.2)
    bid = (row * 4 + ci) % 997
    rr = np.random.default_rng(11).random(1000)
    bcol = np.array([(150, 70, 52), (130, 60, 46), (166, 84, 58)], np.float32)[(rr[bid] * 3).astype(int)] / 255
    bcol = bcol * (1 + 0.2 * (fnoise(r, 1.2, kmax=300) - 0.5))[..., None]
    brick_a = mix(col((142, 138, 128)), bcol, brk)
    brick_h = -0.008 - (1 - brk) * 0.004
    # peel masks: concentrated at the top (water ingress), edges frayed
    top_bias = 0.5 + 0.5 * np.cos(2 * np.pi * (YY / N - 0.12))
    f_lo = fnoise(r, 2.7, kmax=8)
    f_fr = fnoise(r, 1.4, kmax=90)
    drips = drip(sm(f_lo, 0.7, 0.8), 150, 1.0)
    fld = 0.55 * f_lo + 0.20 * top_bias + 0.20 * drips + 0.12 * (f_fr - 0.5)
    L1 = sm(fld, 0.60, 0.605)      # top coat gone
    L2 = sm(fld - 0.07 + 0.06 * (f_fr - 0.5), 0.60, 0.605)  # plaster gone, brick shows
    L1 = blur(L1, 0.8); L2 = blur(L2, 0.8)
    # compose
    a = np.ones((N, N, 3), np.float32) * top
    a = a * (1 + 0.10 * (fnoise(r, 2.2, kmax=50) - 0.5))[..., None]
    h = np.zeros((N, N), np.float32)
    # older yellow coat shows in the first stage, with plaster flecks
    oldc = mix(old * (0.9 + 0.2 * f_fr[..., None]), pl, sm(fnoise(r, 1.5, kmax=120), 0.55, 0.8) * 0.6)
    a = mix(a, oldc, L1); h = h - 0.0004 * L1
    a = mix(a, brick_a, L2); h = h * (1 - L2) + brick_h * L2
    # curled paint lips around the peel boundary (raised, lighter underside), then shadow below
    lip = np.clip(blur(L1, 1.5) - L1, 0, 1) * 4
    M.a = a; M.h = h + np.clip(lip, 0, 1) * 0.0012
    M.paint(np.clip(lip, 0, 1) * 0.5, (206, 208, 190))
    # salts at the plaster edge, damp tide marks from the top
    edge2 = np.clip(blur(L2, 2) - L2, 0, 1) * 3
    M.paint(np.clip(edge2, 0, 1) * 0.55 * sm(f_fr, 0.3, 0.7), (218, 216, 204))
    damp = drip(sm(f_lo, 0.55, 0.65), 180, 1.1) * sm(fnoise(r, 1.7, ax=0.4, ay=6.0, kmax=200), 0.3, 0.7)
    M.a = M.a * (1 - 0.18 * damp * (1 - L2))[..., None]
    # fine cracking in intact paint
    d1, d2, _ = voronoi(r, 70, *warp_coords(r, 20, 140))
    crack = (1 - sm(d2 - d1, 0.5, 1.6)) * (1 - L1) * sm(fnoise(r, 2.2, kmax=12), 0.55, 0.75)
    M.paint(crack * 0.6, (96, 98, 84)); M.h -= crack * 0.0004
    M.r = 0.84 - 0.04 * L1 + 0.1 * L2
    cav = cavity(M.h, M.px, 0.006)
    M.a = M.a * (1 - 0.35 * np.clip(cav / 0.004, 0, 1))[..., None]
    return M
