"""World-data integrity checks that use an independent decoder (nbtlib)."""
import glob
import gzip
import io
import os

import numpy as np

from .anvil import iter_region, decode_section
from .world import split_state


def _compatible(mine, theirs):
    """Same block; every property we wrote is preserved (server may add defaults)."""
    n1, p1 = split_state(mine)
    n2, p2 = split_state(theirs)
    return n1 == n2 and all(p2.get(k) == v for k, v in p1.items())


def compare_regions(world, region_dir):
    """Compare every chunk in region_dir against the source World."""
    rep = {"chunks": 0, "chunks_missing": 0, "blocks_compared": 0, "mismatch_blocks": 0,
           "mismatch_pairs": {}, "light_on_chunks": 0, "chunks_with_skylight": 0,
           "status": {}, "data_versions": {}}
    seen = set()
    cache = {}
    for path in sorted(glob.glob(os.path.join(region_dir, "r.*.mca"))):
        _, rx, rz, _ = os.path.basename(path).split(".")
        for lx, lz, c in iter_region(path):
            cx, cz = int(rx) * 32 + lx, int(rz) * 32 + lz
            if not (0 <= cx < world.sx // 16 and 0 <= cz < world.sz // 16):
                continue
            seen.add((cx, cz))
            rep["chunks"] += 1
            st = str(c.get("Status", "?"))
            rep["status"][st] = rep["status"].get(st, 0) + 1
            dv = int(c.get("DataVersion", 0))
            rep["data_versions"][dv] = rep["data_versions"].get(dv, 0) + 1
            rep["light_on_chunks"] += int(c.get("isLightOn", 0))
            sky = False
            src = world.b[cx * 16:cx * 16 + 16, cz * 16:cz * 16 + 16, :]
            for sec in c["sections"]:
                sy = int(sec["Y"])
                sky = sky or "SkyLight" in sec
                k = sy - world.y0 // 16
                if "block_states" not in sec:
                    continue
                pal, idx = decode_section(sec)
                if 0 <= k < world.sy // 16:
                    mine = src[:, :, k * 16:k * 16 + 16].transpose(2, 1, 0)
                else:
                    mine = np.zeros((16, 16, 16), np.uint16)
                code = mine.astype(np.uint32) * 65536 + idx
                u, cnt = np.unique(code, return_counts=True)
                rep["blocks_compared"] += 4096
                for uc, n in zip(u, cnt):
                    a, b = world.palette[int(uc) >> 16], pal[int(uc) & 0xFFFF]
                    ok = cache.get((a, b))
                    if ok is None:
                        ok = cache[(a, b)] = _compatible(a, b)
                    if not ok:
                        rep["mismatch_blocks"] += int(n)
                        key = f"{a} -> {b}"
                        rep["mismatch_pairs"][key] = rep["mismatch_pairs"].get(key, 0) + int(n)
            rep["chunks_with_skylight"] += int(sky)
    rep["chunks_missing"] = (world.sx // 16) * (world.sz // 16) - len(seen)
    rep["ok"] = rep["mismatch_blocks"] == 0 and rep["chunks_missing"] == 0
    return rep


def check_structure(path):
    import nbtlib
    f = nbtlib.load(path)
    size = [int(v) for v in f["size"]]
    n = len(f["blocks"])
    pmax = max(int(b["state"]) for b in f["blocks"]) if n else 0
    inside = all(0 <= int(b["pos"][i]) < size[i] for b in f["blocks"] for i in range(3))
    return {"file": os.path.basename(path), "size": size, "blocks": n, "palette": len(f["palette"]),
            "DataVersion": int(f["DataVersion"]), "ok": bool(inside and pmax < len(f["palette"])),
            "block_entities": sum(1 for b in f["blocks"] if "nbt" in b)}


def check_schem(path):
    import nbtlib
    f = nbtlib.load(path)
    w, h, l = int(f["Width"]), int(f["Height"]), int(f["Length"])
    raw = np.asarray(f["BlockData"]).astype(np.uint8)
    n, i = 0, 0
    cont = raw >= 128
    n = int((~cont).sum())  # one terminating byte per varint
    return {"file": os.path.basename(path), "version": int(f["Version"]), "size": [w, h, l],
            "palette": len(f["Palette"]), "entries": n, "ok": n == w * h * l,
            "DataVersion": int(f["DataVersion"])}


def water_containment(world):
    """Count water blocks with air beside or below (would flow on update)."""
    wid = [i for i, s in enumerate(world.palette) if s.startswith("minecraft:water")]
    if not wid:
        return 0
    w = np.isin(world.b, wid)
    air = world.b == 0
    bad = np.zeros_like(w)
    bad[1:, :, :] |= w[1:, :, :] & air[:-1, :, :]
    bad[:-1, :, :] |= w[:-1, :, :] & air[1:, :, :]
    bad[:, 1:, :] |= w[:, 1:, :] & air[:, :-1, :]
    bad[:, :-1, :] |= w[:, :-1, :] & air[:, 1:, :]
    bad[:, :, 1:] |= w[:, :, 1:] & air[:, :, :-1]
    return int(bad.sum())
