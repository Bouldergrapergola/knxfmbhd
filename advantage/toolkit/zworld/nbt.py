"""Minimal, fast NBT writer for Minecraft Java Edition (big-endian).

Reading is deliberately left to the third-party `nbtlib` package so that
validation uses a decoder independent from this encoder.
"""
import gzip
import struct

import numpy as np


class Byte(int):
    pass


class Short(int):
    pass


class Int(int):
    pass


class Long(int):
    pass


class Float(float):
    pass


class Double(float):
    pass


class TList(list):
    """NBT list with an explicit element tag id."""

    def __init__(self, tag, items=()):
        super().__init__(items)
        self.tag = tag


class RawList:
    """NBT list whose element payloads are already encoded (bulk fast path)."""

    def __init__(self, tag, count, payload):
        self.tag, self.count, self.payload = tag, count, payload


_TAGS = {Byte: 1, Short: 2, Int: 3, Long: 4, Float: 5, Double: 6}
_FMT = {1: ">b", 2: ">h", 3: ">i", 4: ">q", 5: ">f", 6: ">d"}


def tag_of(v):
    t = type(v)
    if t in _TAGS:
        return _TAGS[t]
    if t is str:
        return 8
    if t is dict:
        return 10
    if t is TList or t is RawList:
        return 9
    if t is np.ndarray:
        if v.dtype in (np.int8, np.uint8):
            return 7
        if v.dtype == np.int32:
            return 11
        if v.dtype == np.int64:
            return 12
    raise TypeError(f"cannot encode {t} as NBT (use Byte/Short/Int/Long wrappers)")


def _wstr(out, s):
    b = s.encode("utf-8")
    out.append(struct.pack(">H", len(b)))
    out.append(b)


def _payload(out, v, t):
    if t <= 6:
        out.append(struct.pack(_FMT[t], v))
    elif t == 8:
        _wstr(out, v)
    elif t == 10:
        for k, x in v.items():
            tx = tag_of(x)
            out.append(bytes([tx]))
            _wstr(out, k)
            _payload(out, x, tx)
        out.append(b"\x00")
    elif t == 9:
        if type(v) is RawList:
            out.append(bytes([v.tag]) + struct.pack(">i", v.count))
            out.append(v.payload)
        else:
            out.append(bytes([v.tag if len(v) else 0]) + struct.pack(">i", len(v)))
            for x in v:
                _payload(out, x, v.tag)
    elif t == 7:
        out.append(struct.pack(">i", v.size))
        out.append(v.astype(np.int8).tobytes())
    elif t == 11:
        out.append(struct.pack(">i", v.size))
        out.append(v.astype(">i4").tobytes())
    elif t == 12:
        out.append(struct.pack(">i", v.size))
        out.append(v.astype(">i8").tobytes())


def dumps(root, name=""):
    out = [b"\x0a"]
    _wstr(out, name)
    _payload(out, root, 10)
    return b"".join(out)


def save_gzip(root, path, name=""):
    with gzip.open(path, "wb", compresslevel=6) as f:
        f.write(dumps(root, name))
