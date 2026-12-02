"""Portable structure exports: vanilla structure template (.nbt) and
Sponge schematic v2 (.schem, WorldEdit/FAWE)."""
import struct

import numpy as np

from . import nbt
from .nbt import Int, Short, TList, RawList
from .world import split_state


def _sub(world, x0, y0, z0, x1, y1, z1):
    return world.b[x0:x1 + 1, z0:z1 + 1, y0 - world.y0:y1 - world.y0 + 1]  # [x,z,y]


def write_structure(world, box, path, data_version=3955, include_air=True):
    """Vanilla structure template. `box` = (x0,y0,z0,x1,y1,z1) inclusive."""
    x0, y0, z0, x1, y1, z1 = box
    sub = _sub(world, *box)
    uniq, inv = np.unique(sub, return_inverse=True)
    inv = inv.reshape(sub.shape)
    pal = TList(10)
    for u in uniq:
        name, props = split_state(world.palette[int(u)])
        e = {"Name": name}
        if props:
            e["Properties"] = dict(props)
        pal.append(e)
    xs, zs, ys = np.nonzero(np.ones_like(sub, bool) if include_air else sub != 0)
    st = inv[xs, zs, ys]
    # 36-byte fixed record: List 'pos'[3 ints], Int 'state', End
    rec = np.zeros((len(xs), 36), np.uint8)
    head = b"\x09\x00\x03pos\x03\x00\x00\x00\x03"
    mid = b"\x03\x00\x05state"
    rec[:, :len(head)] = np.frombuffer(head, np.uint8)
    o = len(head)
    for a in (xs, ys, zs):
        rec[:, o:o + 4] = a.astype(">i4").view(np.uint8).reshape(-1, 4)
        o += 4
    rec[:, o:o + len(mid)] = np.frombuffer(mid, np.uint8)
    o += len(mid)
    rec[:, o:o + 4] = st.astype(">i4").view(np.uint8).reshape(-1, 4)
    # block entities ride along as separate entries overriding the same pos
    extra, n_extra = [], 0
    for (x, y, z), be in world.block_entities.items():
        if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1:
            ent = {"pos": TList(3, [Int(x - x0), Int(y - y0), Int(z - z0)]),
                   "state": Int(int(inv[x - x0, z - z0, y - y0])), "nbt": dict(be)}
            buf = []
            nbt._payload(buf, ent, 10)
            extra.append(b"".join(buf))
            n_extra += 1
    if n_extra:
        # drop the plain records for those positions to avoid duplicates
        keep = np.ones(len(xs), bool)
        for (x, y, z) in world.block_entities:
            if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1:
                keep &= ~((xs == x - x0) & (ys == y - y0) & (zs == z - z0))
        rec = rec[keep]
    root = {
        "DataVersion": Int(data_version),
        "size": TList(3, [Int(x1 - x0 + 1), Int(y1 - y0 + 1), Int(z1 - z0 + 1)]),
        "palette": pal,
        "blocks": RawList(10, len(rec) + n_extra, rec.tobytes() + b"".join(extra)),
        "entities": TList(10),
    }
    nbt.save_gzip(root, path)
    return {"size": [x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1], "blocks": len(rec) + n_extra,
            "palette": len(uniq)}


def _varints(a):
    a = a.astype(np.uint32)
    if a.max(initial=0) < 128:
        return a.astype(np.uint8)
    assert a.max() < 16384
    two = np.stack([(a & 0x7F) | 0x80, a >> 7], axis=1).astype(np.uint8)
    small = a < 128
    two[small, 0] = a[small]
    mask = np.ones(two.shape, bool)
    mask[small, 1] = False
    return two[mask]


def write_schem(world, box, path, data_version=3955):
    """Sponge schematic v2."""
    x0, y0, z0, x1, y1, z1 = box
    sub = _sub(world, *box)
    uniq, inv = np.unique(sub, return_inverse=True)
    inv = inv.reshape(sub.shape)  # [x,z,y]
    data = _varints(inv.transpose(2, 1, 0).reshape(-1))  # index = x + z*W + y*W*L
    bes = TList(10)
    for (x, y, z), be in world.block_entities.items():
        if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1:
            d = {"Pos": np.array([x - x0, y - y0, z - z0], np.int32), "Id": be.get("id", "")}
            d.update({k: v for k, v in be.items() if k != "id"})
            bes.append(d)
    root = {
        "Version": Int(2), "DataVersion": Int(data_version),
        "Width": Short(x1 - x0 + 1), "Height": Short(y1 - y0 + 1), "Length": Short(z1 - z0 + 1),
        "Offset": np.array([0, 0, 0], np.int32),
        "PaletteMax": Int(len(uniq)),
        "Palette": {world.palette[int(u)]: Int(i) for i, u in enumerate(uniq)},
        "BlockData": data.astype(np.int8),
        "BlockEntities": bes,
        "Metadata": {"WEOffsetX": Int(0), "WEOffsetY": Int(0), "WEOffsetZ": Int(0)},
    }
    nbt.save_gzip(root, path, name="Schematic")
    return {"size": [x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1], "palette": len(uniq)}
