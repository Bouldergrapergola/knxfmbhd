"""Shared helpers for the procedural PBR material library.

All fields are float32 NxN, row 0 = top of the tile (gravity points to increasing row).
Every operation is wrap-aware so results tile seamlessly.  Heights are in metres.
"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

N = 1024
YY, XX = np.mgrid[0:N, 0:N].astype(np.float32)


def rng_for(name, seed=0):
    return np.random.default_rng(abs(hash_str(name)) % (2 ** 31) + seed)


def hash_str(s):  # stable (python's hash() is salted)
    h = 2166136261
    for ch in s.encode():
        h = ((h ^ ch) * 16777619) & 0xFFFFFFFF
    return h


def rank01(x):
    r = np.empty(x.size, np.float32)
    r[np.argsort(x.ravel(), kind="stable")] = np.linspace(0, 1, x.size, dtype=np.float32)
    return r.reshape(x.shape)


_FX = np.fft.fftfreq(N)[None, :] * N
_FY = np.fft.fftfreq(N)[:, None] * N


def fnoise(rng, beta=2.0, ax=1.0, ay=1.0, kmin=1.0, kmax=None, uniform=True):
    """Tileable spectral noise.  beta: spectrum slope (2 = cloudy, 1 = fine detail).
    ax/ay stretch features (ay=8 -> features 8x longer along y).  kmax: cycles/tile cutoff."""
    F = np.fft.fft2(rng.standard_normal((N, N)).astype(np.float32))
    k = np.sqrt((_FX * ax) ** 2 + (_FY * ay) ** 2)
    amp = np.maximum(k, kmin) ** (-beta / 2.0)
    amp[0, 0] = 0
    if kmax:
        amp = amp * np.exp(-(k / kmax) ** 4)
    z = np.fft.ifft2(F * amp).real.astype(np.float32)
    return rank01(z) if uniform else z / (z.std() + 1e-9)


def blur(a, s):
    return ndi.gaussian_filter(a, s, mode="wrap")


def sm(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def warp(a, rng, amp=6.0, size=64.0, order=1):
    """Domain-warp a field (or HxWxC) by tileable noise (amp in px)."""
    k = N / size
    dx = (fnoise(rng, 2.5, kmax=k, uniform=False) * amp).astype(np.float32)
    dy = (fnoise(rng, 2.5, kmax=k, uniform=False) * amp).astype(np.float32)
    c = np.stack([(YY + dy) % N, (XX + dx) % N])
    if a.ndim == 2:
        return ndi.map_coordinates(a, c, order=order, mode="grid-wrap")
    return np.stack([ndi.map_coordinates(a[..., i], c, order=order, mode="grid-wrap")
                     for i in range(a.shape[2])], -1)


def warp_coords(rng, amp=6.0, size=64.0):
    k = N / size
    dx = fnoise(rng, 2.5, kmax=k, uniform=False) * amp
    dy = fnoise(rng, 2.5, kmax=k, uniform=False) * amp
    return (XX + dx).astype(np.float32), (YY + dy).astype(np.float32)


def voronoi(rng, n, wx=None, wy=None, pts=None):
    """Periodic Voronoi.  Returns d1, d2 (px), cell id.  wx/wy: optional warped coordinates."""
    if pts is None:
        pts = rng.random((n, 2)).astype(np.float64) * N
    tree = cKDTree(pts, boxsize=N)
    x = (XX if wx is None else wx) % N
    y = (YY if wy is None else wy) % N
    q = np.stack([x.ravel(), y.ravel()], 1).astype(np.float64)
    d, i = tree.query(q, k=2, workers=2)
    sh = (N, N)
    return d[:, 0].reshape(sh).astype(np.float32), d[:, 1].reshape(sh).astype(np.float32), i[:, 0].reshape(sh)


def drip(src, length, gain=1.0):
    """Smear a source mask downward (water running from top) with an exponential tail."""
    k = np.exp(-np.arange(N) / max(length, 1.0)).astype(np.float32)
    k[N // 2:] = 0  # one-sided
    K = np.fft.rfft(k)[:, None]
    out = np.fft.irfft(np.fft.rfft(src, axis=0) * K, n=N, axis=0).astype(np.float32)
    out /= k.sum()
    return np.clip(out * gain, 0, 1)


def col(c):
    return np.array(c, np.float32) / 255.0


def mix(a, b, m):
    m = m[..., None] if m.ndim == 2 else m
    return a * (1 - m) + b * m


def tone(rng, amp=0.08, size=200.0):
    """Multiplicative low-frequency colour variation."""
    return (1 + amp * (fnoise(rng, 2.2, kmax=N / size * 2) - 0.5) * 2)[..., None]


def cavity(h, px_m, r_m=0.006):
    """Positive in recesses (height in metres)."""
    return np.maximum(blur(h, max(1.5, r_m / px_m)) - h, 0)


def edge_exposure(h, px_m, r_m=0.004):
    """Positive on convex edges/ridges."""
    return np.maximum(h - blur(h, max(1.5, r_m / px_m)), 0)


def rrect(cx, cy, hw, hh, r, soft=1.0):
    """Signed distance (px, negative inside) of rounded rectangle, periodic about centre."""
    dx = np.abs(((XX - cx + N / 2) % N) - N / 2) - (hw - r)
    dy = np.abs(((YY - cy + N / 2) % N) - N / 2) - (hh - r)
    return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r


def pdist(a, c, period=N):
    return np.abs(((a - c + period / 2) % period) - period / 2)


def hash_noise(shape, rng):
    return rng.random(shape).astype(np.float32)


class Mat:
    """Accumulates layers: albedo (HxWx3, 0-1), height (m), roughness, metallic, ao."""

    def __init__(self, mid, tile_m, base, rough=0.6, metal=0.0, seed=0):
        self.id = mid; self.tile_m = float(tile_m); self.px = self.tile_m / N
        self.rng = rng_for(mid, seed)
        self.a = np.ones((N, N, 3), np.float32) * col(base)
        self.h = np.zeros((N, N), np.float32)
        self.r = np.full((N, N), rough, np.float32)
        self.m = np.full((N, N), metal, np.float32)
        self.ao = np.ones((N, N), np.float32)
        self.extra = {}

    def paint(self, mask, colour, rough=None, metal=None, h=None, hmode="add"):
        mask = np.clip(mask, 0, 1)
        c = col(colour) if not isinstance(colour, np.ndarray) else colour
        self.a = mix(self.a, c, mask)
        if rough is not None:
            self.r = self.r * (1 - mask) + rough * mask
        if metal is not None:
            self.m = self.m * (1 - mask) + metal * mask
        if h is not None:
            self.h = self.h * (1 - mask) + h * mask if hmode == "set" else self.h + h * mask

    def finish(self, outdir, nstr=1.0, ao_cav=1.0, hscale=None):
        os.makedirs(outdir, exist_ok=True)
        h = self.h
        cav = cavity(h, self.px, 0.008)
        ao = np.clip(self.ao * (1 - ao_cav * cav / 0.004), 0.25, 1.0)
        gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * self.px)
        gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * self.px)
        nx, ny, nz = -gx * nstr, gy * nstr, np.ones_like(gx)
        L = np.sqrt(nx * nx + ny * ny + nz * nz)
        nrm = np.stack([nx / L, ny / L, nz / L], -1) * 0.5 + 0.5
        alb = np.clip(self.a, 0, 1)
        orm = np.stack([ao, np.clip(self.r, 0.04, 1), np.clip(self.m, 0, 1)], -1)
        hs = hscale if hscale else max(float(np.ptp(h)), 1e-6)
        hn = np.clip((h - h.min()) / hs, 0, 1)
        u8 = lambda x: (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)
        Image.fromarray(u8(alb)).save(os.path.join(outdir, f"{self.id}_albedo.png"), optimize=True)
        Image.fromarray(u8(nrm)).save(os.path.join(outdir, f"{self.id}_normal.png"), optimize=True)
        Image.fromarray(u8(orm)).save(os.path.join(outdir, f"{self.id}_orm.png"), optimize=True)
        Image.fromarray(u8(hn), "L").save(os.path.join(outdir, f"{self.id}_height.png"), optimize=True)
        for k, v in self.extra.items():
            Image.fromarray(u8(v), "L").save(os.path.join(outdir, f"{self.id}_{k}.png"), optimize=True)
        return dict(height_range_m=float(np.ptp(h)), mean_albedo=[round(float(x), 3) for x in alb.reshape(-1, 3).mean(0)])
