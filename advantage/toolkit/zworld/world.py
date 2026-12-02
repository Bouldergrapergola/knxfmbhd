"""Dense voxel world container.

Coordinates are Minecraft world coordinates: X east, Y up, Z south.
The array is indexed b[x, z, y - y0].  One block = one metre.
"""
import json

import numpy as np

AIR = "minecraft:air"


def norm_state(s):
    """Canonical block-state string: namespaced, properties sorted."""
    s = s.strip()
    name, _, props = s.partition("[")
    if ":" not in name:
        name = "minecraft:" + name
    if not props:
        return name
    items = sorted(p.split("=") for p in props.rstrip("]").split(","))
    return name + "[" + ",".join(f"{k}={v}" for k, v in items) + "]"


def split_state(s):
    name, _, props = s.partition("[")
    if not props:
        return name, {}
    return name, dict(p.split("=") for p in props.rstrip("]").split(","))


class World:
    def __init__(self, sx, sz, y0=32, sy=192):
        assert sx % 16 == 0 and sz % 16 == 0 and y0 % 16 == 0 and sy % 16 == 0
        self.sx, self.sz, self.y0, self.sy = sx, sz, y0, sy
        self.b = np.zeros((sx, sz, sy), np.uint16)
        self.palette = [AIR]
        self._idx = {AIR: 0}
        self._raw = {}
        self.block_entities = {}  # (x, y, z) -> dict (without x/y/z)

    # --- palette -----------------------------------------------------
    def bid(self, state):
        i = self._raw.get(state)
        if i is None:
            n = norm_state(state)
            i = self._idx.get(n)
            if i is None:
                i = len(self.palette)
                self.palette.append(n)
                self._idx[n] = i
            self._raw[state] = i
        return i

    # --- editing -----------------------------------------------------
    def inb(self, x, y, z):
        return 0 <= x < self.sx and 0 <= z < self.sz and self.y0 <= y < self.y0 + self.sy

    def set(self, x, y, z, state):
        if self.inb(x, y, z):
            self.b[x, z, y - self.y0] = self.bid(state)

    def get(self, x, y, z):
        return self.palette[self.b[x, z, y - self.y0]] if self.inb(x, y, z) else AIR

    def box(self, x0, y0, z0, x1, y1, z1):
        """Clipped array view for an inclusive box (any corner order)."""
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        return self.b[max(x0, 0):x1 + 1, max(z0, 0):z1 + 1,
                      max(y0 - self.y0, 0):max(y1 - self.y0 + 1, 0)]

    def fill(self, x0, y0, z0, x1, y1, z1, state):
        self.box(x0, y0, z0, x1, y1, z1)[...] = self.bid(state)

    def replace(self, x0, y0, z0, x1, y1, z1, src, dst):
        v = self.box(x0, y0, z0, x1, y1, z1)
        v[v == self.bid(src)] = self.bid(dst)

    def set_be(self, x, y, z, state, be):
        self.set(x, y, z, state)
        self.block_entities[(x, y, z)] = be

    def surface(self, mask=None):
        """Y of the highest non-air block per column (y0-1 where empty)."""
        solid = self.b != 0 if mask is None else mask
        top = self.sy - 1 - np.argmax(solid[:, :, ::-1], axis=2)
        top[~solid.any(axis=2)] = -1
        return top + self.y0

    # --- persistence (stage cache) ------------------------------------
    def save(self, path):
        be = [[list(k), v] for k, v in self.block_entities.items()]
        np.savez_compressed(path, b=self.b, y0=self.y0,
                            palette=np.array(self.palette),
                            be=np.array(json.dumps(be)))

    @classmethod
    def load(cls, path):
        d = np.load(path, allow_pickle=False)
        b = d["b"]
        w = cls(b.shape[0], b.shape[1], int(d["y0"]), b.shape[2])
        w.b = b
        w.palette = [str(s) for s in d["palette"]]
        w._idx = {s: i for i, s in enumerate(w.palette)}
        w.block_entities = {tuple(k): v for k, v in json.loads(str(d["be"]))}
        return w
