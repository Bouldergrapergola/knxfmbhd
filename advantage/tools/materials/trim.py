"""Industrial trim sheet: 8 horizontal bands of 128 px (1 px = 1 mm, 1.024 m along U, tileable in U only)."""
import json
import os
import numpy as np
from matkit import *
from mats_metal import RUSTS

BANDS = ["hazard_stripe", "painted_edge_strip", "bolt_row", "rubber_gasket",
         "cable_tray_rail", "kick_plate", "door_frame_steel", "primer_red_strip"]


def build(outdir):
    M = Mat("trim_industrial", 1.024, (90, 90, 88), rough=0.6, seed=3)
    r = M.rng
    b = np.floor(YY / 128).astype(np.int32)
    ly = YY % 128
    cy = ly - 64
    ed = np.minimum(ly, 127 - ly)                       # distance to band edge
    B = lambda k: (b == k).astype(np.float32)
    n_lo = fnoise(r, 2.2, kmax=14); n_hi = fnoise(r, 1.1, kmax=330)
    brush = fnoise(r, 1.5, ax=6.0, ay=1.0, kmax=360)    # brush/grain along U

    # ---- band 0: hazard stripe (45 deg, 64 px stripes) with steel edge strips
    s = (np.floor((XX + ly) / 64) % 2).astype(np.float32)
    inner = sm(ed - 9, 0, 1.2)
    yel = col((206, 164, 34)) * (0.92 + 0.12 * n_lo)[..., None]
    blk = col((24, 23, 22))
    haz = mix(yel, blk, s)
    M.a = mix(M.a, mix(col((120, 122, 120)), haz, inner), B(0))
    M.r = np.where(b == 0, 0.5 - 0.15 * s, M.r)
    M.h += B(0) * (inner * 0.0008)
    # stripe edges slightly raised paint; chips down to primer/steel near edges
    chipn = rank01(0.6 * fnoise(r, 1.5, kmax=100) + 0.4 * fnoise(r, 1.0, kmax=330))
    ex0 = np.exp(-(np.minimum(ed - 9, 40).clip(0) / 5.0) ** 2) * B(0)
    chip0 = sm(chipn - (1 - 0.55 * ex0 - 0.03), 0, 0.03) * B(0) * inner
    M.paint(chip0, (104, 56, 42), rough=0.8)
    M.paint(chip0 * sm(fnoise(r, 1.4, kmax=60), 0.6, 0.75), (116, 116, 112), rough=0.4, metal=1.0)
    M.paint(B(0) * sm(fnoise(r, 2.4, kmax=10), 0.65, 0.9) * 0.4 * inner, (120, 104, 70))   # sun-faded
    # ---- band 1: painted edge strip (reseda) with rounded folded edges
    prof = np.clip(np.minimum(ed, 14) / 14.0, 0, 1)
    M.paint(B(1), (80, 95, 77), rough=0.5)
    M.a = M.a * (1 + B(1)[..., None] * (0.14 * (n_lo - 0.5)[..., None] + 0.10 * (prof - 0.8)[..., None]))
    M.h += B(1) * np.sqrt(np.clip(1 - (1 - prof) ** 2, 0, 1)) * 0.0020
    ex1 = np.exp(-(ed / 6.0) ** 2) * B(1)
    chip1 = sm(chipn - (1 - 0.8 * ex1 - 0.02), 0, 0.03) * B(1)
    M.paint(chip1, (150, 150, 130), rough=0.7)                                    # older cream coat
    M.paint(chip1 * sm(fnoise(r, 1.4, kmax=80), 0.45, 0.7), (112, 60, 44), rough=0.8)  # primer
    M.paint(chip1 * sm(fnoise(r, 1.4, kmax=80), 0.7, 0.8), (120, 120, 116), rough=0.4, metal=1.0)
    M.paint(drip(chip1, 40, 1.0) * B(1) * sm(brush, 0.3, 0.8) * 0.4, (118, 76, 50))
    M.paint(B(1) * np.exp(-((ed - 3) / 1.0) ** 2) * 0.12, (170, 180, 160), rough=0.4)  # edge highlight
    # ---- band 2: bolt row on galvanised flat bar
    M.paint(B(2), (150, 156, 158), rough=0.42, metal=1.0)
    M.a = M.a * (1 + B(2)[..., None] * (0.16 * (n_hi - 0.5))[..., None])
    for k in range(16):
        cx = k * 64 + 32
        dx = pdist(XX, cx); dy = YY - (2 * 128 + 64)
        wash = sm(23 - np.hypot(dx, dy), 0, 1.3)
        a6 = np.arctan2(dy, dx + 1e-6)
        hexd = np.hypot(dx, dy) * np.cos(((a6 + np.pi) % (np.pi / 3)) - np.pi / 6)
        hx = sm(15 - hexd, 0, 1.2)
        M.h += wash * 0.0006 + hx * 0.0030 * (1 - 0.5 * np.clip(np.hypot(dx, dy) / 17, 0, 1))
        M.paint(hx * 0.9, (96, 98, 96), rough=0.45, metal=1.0)
        M.paint(np.exp(-((np.hypot(dx, dy) - 24) / 2.5) ** 2) * 0.5, (46, 42, 38), rough=0.9)
        if r.random() < 0.4:   # rusting bolt, bleed running down
            M.paint(drip(np.exp(-(np.hypot(dx, dy) / 14) ** 2), 40, 1.5) * B(2) * 0.8, RUSTS[1], rough=0.9, metal=0.0)
    # ---- band 3: rubber gasket, half-round bulb
    bulb = np.sqrt(np.clip(1 - (cy / 40.0) ** 2, 0, 1))
    flange = sm(56 - np.abs(cy), 0, 2) * (1 - sm(40 - np.abs(cy), 0, 1))
    M.paint(B(3), (40, 40, 41), rough=0.8, metal=0.0)
    M.a = M.a * (1 + B(3)[..., None] * (0.25 * (n_lo - 0.5) + 0.22 * (bulb - 0.5))[..., None])
    M.h += B(3) * (bulb * 0.0060 + flange * 0.0008)
    M.paint(B(3) * bulb ** 3 * 0.55 * (0.5 + 0.5 * n_lo), (96, 96, 98), rough=0.5)      # sun-chalked crown
    M.paint(B(3) * (1 - bulb) * 0.3, (64, 62, 58), rough=0.95)                             # dust in the valleys
    cr = sm(fnoise(r, 1.2, ax=0.9, ay=0.05, kmax=120), 0.93, 0.98) * B(3) * (bulb > 0.4)
    M.paint(blur(cr, 0.6) * 3, (10, 10, 10), h=-0.0008)
    # ---- band 4: slotted cable-tray rail
    M.paint(B(4), (152, 158, 160), rough=0.45, metal=1.0)
    M.a = M.a * (1 + B(4)[..., None] * (0.14 * (n_hi - 0.5))[..., None])
    slot = np.zeros((N, N), np.float32)
    for k in range(16):
        slot = np.maximum(slot, sm(-rrect(k * 64 + 32, 4 * 128 + 64, 22, 7.5, 7.5), -1.2, 0.4))
    flg = np.maximum(sm(14 - ly, 0, 1.2), sm(ly - 114, 0, 1.2)) * B(4)
    M.h += B(4) * (0.0012 * flg - 0.0040 * slot)
    M.paint(slot * B(4), (22, 22, 22), rough=0.9, metal=0.0)
    M.paint(B(4) * np.exp(-(cavity(M.h, M.px, 0.006) / 0.0008) ** 2 * 0) * 0, (0, 0, 0))
    M.paint(drip(slot * B(4), 36, 0.8) * B(4) * 0.18, (110, 74, 54), rough=0.8)
    wr = sm(fnoise(r, 2.2, kmax=18), 0.7, 0.9) * B(4)
    M.paint(wr * 0.5, (198, 198, 190), rough=0.8, metal=0.3)
    # ---- band 5: kick plate (brushed steel), screws, scuffs
    M.paint(B(5), (132, 134, 132), rough=0.36, metal=1.0)
    M.a = M.a * (1 + B(5)[..., None] * (0.20 * (brush - 0.5) + 0.06 * (n_lo - 0.5))[..., None])
    M.r = np.where(b == 5, 0.30 + 0.25 * brush, M.r)
    scr = np.zeros((N, N), np.float32)
    for k in range(4):
        for (px_, py_) in ((k * 256 + 40, 5 * 128 + 24), (k * 256 + 40, 5 * 128 + 104), (k * 256 + 216, 5 * 128 + 24), (k * 256 + 216, 5 * 128 + 104)):
            dd = np.hypot(pdist(XX, px_), YY - py_)
            M.h += sm(8 - dd, 0, 1.2) * 0.0010 - sm(1.2 - np.abs(YY - py_), 0, 0.4) * (dd < 6) * 0.0014
            M.paint(sm(8 - dd, 0, 1.2) * 0.9, (96, 98, 96), rough=0.4, metal=1.0)
            M.paint(np.exp(-((dd - 10) / 3) ** 2) * 0.35, (50, 46, 40))
    sc = sm(fnoise(r, 1.3, ax=5.0, ay=1.0, kmax=200) - 0.93, 0, 0.05) * B(5)
    M.paint(sc * 0.6, (22, 22, 22), rough=0.7, metal=0.0)         # rubber scuffs from boots/trolleys
    M.paint(sm(fnoise(r, 1.2, ax=1.0, ay=5.0, kmax=300), 0.94, 0.99) * B(5) * 0.5, (190, 192, 190), rough=0.2)
    dent = sm(np.hypot(pdist(XX, 612), YY - (5 * 128 + 64)) , 0, 1) * 0 + np.exp(-(np.hypot(pdist(XX, 612), (YY - (5 * 128 + 64)) * 1.6) / 22) ** 2)
    M.h -= dent * B(5) * 0.0018
    # ---- band 6: door-frame steel profile (rebate, bevel, weld seams) painted reseda
    pf = np.zeros_like(ly)
    pf = np.where(ly < 26, 0.0, pf)
    pf = np.where((ly >= 26) & (ly < 40), -(ly - 26) / 14.0 * 0.004, pf)
    pf = np.where((ly >= 40) & (ly < 88), -0.004, pf)
    pf = np.where((ly >= 88) & (ly < 102), -0.004 + (ly - 88) / 14.0 * 0.0060, pf)
    pf = np.where(ly >= 102, 0.002, pf)
    M.h += B(6) * pf
    M.paint(B(6), (76, 90, 72), rough=0.5)
    shade = np.where(ly < 26, 1.04, np.where(ly < 40, 0.92, np.where(ly < 88, 0.78, np.where(ly < 102, 1.0, 1.05))))
    M.a = M.a * (1 + B(6)[..., None] * ((shade - 1) + 0.10 * (n_lo - 0.5))[..., None])
    wseam = np.exp(-(np.minimum(pdist(XX, 120), pdist(XX, 632)) / 3.0) ** 2) * B(6)
    M.h += wseam * 0.0020; M.paint(wseam * 0.5, (58, 56, 50), rough=0.7)
    ex6 = np.exp(-(np.minimum(np.abs(ly - 26), np.minimum(np.abs(ly - 102), np.abs(ly - 127))) / 3.0) ** 2) * B(6)
    chip6 = sm(chipn - (1 - 0.7 * ex6 - 0.02), 0, 0.03) * B(6)
    M.paint(chip6, (112, 60, 44), rough=0.8)
    M.paint(chip6 * sm(fnoise(r, 1.4, kmax=80), 0.6, 0.75), (118, 118, 114), rough=0.4, metal=1.0)
    M.paint(drip(chip6, 35, 1.0) * B(6) * 0.4, (120, 78, 50))
    # ---- band 7: oxide red primer strip with brush marks and drip tears
    M.paint(B(7), (116, 56, 42), rough=0.84)
    M.a = M.a * (1 + B(7)[..., None] * (0.18 * (brush - 0.5) + 0.08 * (n_lo - 0.5))[..., None])
    M.h += B(7) * (brush - 0.5) * 0.0008
    for k in range(8):
        t = pdist(XX, k * 128 + 20 + 40 * r.random())
        M.paint(B(7) * np.exp(-(t / 4) ** 2) * sm(ly, 0, 20) * 0.3, (150, 140, 120))      # pale measuring ticks
    M.paint(B(7) * sm(fnoise(r, 1.8, kmax=40), 0.8, 0.95) * 0.7, (150, 82, 56), rough=0.7)
    # ---- band separators (dark gutters so adjacent bands never bleed in mips)
    gut = np.exp(-(np.minimum(ly, 127 - ly) / 1.6) ** 2)
    M.paint(gut * 0.8, (20, 20, 20), rough=0.9, h=-0.0010)
    # shared grime in recesses and a final film of dust
    cav = cavity(M.h, M.px, 0.006)
    M.a = M.a * (1 - 0.4 * np.clip(cav / 0.0012, 0, 1))[..., None]
    stats = M.finish(outdir, nstr=0.8)
    bands = [dict(index=i, name=n, v_range_px=[i * 128, i * 128 + 127],
                  v_range_uv=[round(1 - (i + 1) * 0.125, 4), round(1 - i * 0.125, 4)]) for i, n in enumerate(BANDS)]
    json.dump(dict(bands=bands, tile_m_u=1.024, band_height_m=0.128, tileable="u-only"), open(os.path.join(outdir, "trim_bands.json"), "w"), indent=1)
    return stats
