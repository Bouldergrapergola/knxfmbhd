"""Anvil region writer/reader for Minecraft Java 1.18+ chunk format.

Writer: own encoder (nbt.py).  Reader: nbtlib, so read-back checks are
independent from the encoder.
"""
import io
import os
import struct
import time
import zlib

import numpy as np

from . import nbt
from .nbt import Byte, Int, Long, TList
from .world import norm_state, split_state

DATA_VERSIONS = {"1.21": 3953, "1.21.1": 3955}
MIN_SECTION, MAX_SECTION = -4, 19


def _palette_entry(state):
    name, props = split_state(state)
    e = {"Name": name}
    if props:
        e["Properties"] = dict(props)
    return e


def pack_indices(idx, n_palette):
    """Pack 4096 palette indices into the 1.16+ non-spanning long array."""
    bits = max(4, int(n_palette - 1).bit_length())
    per = 64 // bits
    n = -(-4096 // per)
    buf = np.zeros(n * per, np.uint64)
    buf[:4096] = idx
    shifts = (np.arange(per, dtype=np.uint64) * np.uint64(bits))
    longs = np.bitwise_or.reduce(buf.reshape(n, per) << shifts, axis=1)
    return longs.view(np.int64)


def unpack_indices(longs, n_palette):
    bits = max(4, int(n_palette - 1).bit_length())
    per = 64 // bits
    u = np.asarray(longs).astype(np.int64).view(np.uint64)
    shifts = (np.arange(per, dtype=np.uint64) * np.uint64(bits))
    vals = (u[:, None] >> shifts) & np.uint64((1 << bits) - 1)
    return vals.reshape(-1)[:4096].astype(np.uint16)


def chunk_nbt(world, cx, cz, data_version, biome, pal_cache):
    sub = world.b[cx * 16:cx * 16 + 16, cz * 16:cz * 16 + 16, :]
    s0 = world.y0 // 16
    sections = TList(10)
    for sy in range(MIN_SECTION, MAX_SECTION + 1):
        k = sy - s0
        sec = {"Y": Byte(sy)}
        if 0 <= k < world.sy // 16:
            arr = sub[:, :, k * 16:k * 16 + 16].transpose(2, 1, 0).reshape(-1)  # y,z,x
            uniq, inv = np.unique(arr, return_inverse=True)
        else:
            uniq, inv = np.zeros(1, np.uint16), None
        pal = TList(10)
        for u in uniq:
            e = pal_cache.get(int(u))
            if e is None:
                e = pal_cache[int(u)] = _palette_entry(world.palette[int(u)])
            pal.append(e)
        bs = {"palette": pal}
        if len(uniq) > 1:
            bs["data"] = pack_indices(inv, len(uniq))
        sec["block_states"] = bs
        sec["biomes"] = {"palette": TList(8, [biome])}
        sections.append(sec)
    bes = TList(10)
    x0, z0 = cx * 16, cz * 16
    for (x, y, z), be in world.block_entities.items():
        if x0 <= x < x0 + 16 and z0 <= z < z0 + 16:
            d = {"x": Int(x), "y": Int(y), "z": Int(z), "keepPacked": Byte(0)}
            d.update(be)
            bes.append(d)
    return {
        "DataVersion": Int(data_version),
        "xPos": Int(cx), "yPos": Int(MIN_SECTION), "zPos": Int(cz),
        "Status": "minecraft:full",
        "LastUpdate": Long(0), "InhabitedTime": Long(0),
        "isLightOn": Byte(0),  # server recomputes light on first load
        "sections": sections,
        "block_entities": bes,
        "Heightmaps": {},
        "structures": {"References": {}, "starts": {}},
        "block_ticks": TList(10), "fluid_ticks": TList(10),
    }


def write_regions(world, out_dir, data_version=3955, biome="minecraft:taiga"):
    """Write world as region/r.X.Z.mca files. Returns stats dict."""
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    # bucket block entities per chunk once
    be_by_chunk = {}
    for (x, y, z), be in world.block_entities.items():
        be_by_chunk.setdefault((x >> 4, z >> 4), {})[(x, y, z)] = be
    all_be = world.block_entities
    regions, pal_cache, total = {}, {}, 0
    for cx in range(world.sx // 16):
        for cz in range(world.sz // 16):
            world.block_entities = be_by_chunk.get((cx, cz), {})
            raw = nbt.dumps(chunk_nbt(world, cx, cz, data_version, biome, pal_cache))
            regions.setdefault((cx >> 5, cz >> 5), {})[(cx & 31, cz & 31)] = zlib.compress(raw, 6)
    world.block_entities = all_be
    stamp = 0  # fixed timestamp keeps builds byte-reproducible
    files = {}
    for (rx, rz), chunks in regions.items():
        loc, ts, body, sector = bytearray(4096), bytearray(4096), [], 2
        for (lx, lz), data in sorted(chunks.items()):
            payload = struct.pack(">IB", len(data) + 1, 2) + data
            n = -(-len(payload) // 4096)
            body.append(payload + b"\0" * (n * 4096 - len(payload)))
            i = 4 * (lx + lz * 32)
            loc[i:i + 4] = struct.pack(">I", (sector << 8) | n)
            ts[i:i + 4] = struct.pack(">I", stamp)
            sector += n
            total += 1
        path = os.path.join(out_dir, f"r.{rx}.{rz}.mca")
        with open(path, "wb") as f:
            f.write(bytes(loc) + bytes(ts) + b"".join(body))
        files[os.path.basename(path)] = os.path.getsize(path)
    return {"chunks": total, "files": files, "seconds": round(time.time() - t0, 2),
            "data_version": data_version}


# --- reading (validation only) ----------------------------------------
def iter_region(path):
    """Yield (local_x, local_z, parsed nbtlib root) for each chunk."""
    import nbtlib
    with open(path, "rb") as f:
        data = f.read()
    for i in range(1024):
        off = struct.unpack(">I", data[4 * i:4 * i + 4])[0]
        if off == 0:
            continue
        s = (off >> 8) * 4096
        ln, comp = struct.unpack(">IB", data[s:s + 5])
        raw = data[s + 5:s + 4 + ln]
        raw = zlib.decompress(raw) if comp == 2 else __import__("gzip").decompress(raw)
        yield i % 32, i // 32, nbtlib.File.parse(io.BytesIO(raw))


def decode_section(sec):
    """Return (palette state strings, (16,16,16) index array as [y,z,x])."""
    bs = sec["block_states"]
    pal = []
    for e in bs["palette"]:
        props = e.get("Properties")
        s = str(e["Name"])
        if props:
            s += "[" + ",".join(f"{k}={v}" for k, v in sorted((str(k), str(v)) for k, v in props.items())) + "]"
        pal.append(norm_state(s))
    if "data" in bs and len(pal) > 1:
        idx = unpack_indices(np.asarray(bs["data"]), len(pal))
    else:
        idx = np.zeros(4096, np.uint16)
    return pal, idx.reshape(16, 16, 16)
