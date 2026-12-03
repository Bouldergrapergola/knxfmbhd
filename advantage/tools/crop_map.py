#!/usr/bin/env python3
"""Zoomed top-down crop of a world box with a labelled 10 m grid and height contours.

  crop_map.py world.npz x0 z0 x1 z1 out.png [scale=6]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "toolkit"))
from zworld import World  # noqa: E402
from zworld.render2d import topdown, top_ids, _font  # noqa: E402

w = World.load(sys.argv[1])
x0, z0, x1, z1 = (int(v) for v in sys.argv[2:6])
out = sys.argv[6]
s = int(sys.argv[7]) if len(sys.argv) > 7 else 6
img = topdown(w, 1).crop((x0, z0, x1 + 1, z1 + 1)).resize(((x1 - x0 + 1) * s, (z1 - z0 + 1) * s), Image.NEAREST)
top, _ = top_ids(w)
d = ImageDraw.Draw(img)
f = _font(11)
for x in range(x0 - x0 % 10 + 10, x1 + 1, 10):
    d.line(((x - x0) * s, 0, (x - x0) * s, img.height), fill=(255, 255, 255), width=1)
    d.text(((x - x0) * s + 2, 2), str(x), font=f, fill=(255, 255, 0), stroke_width=1, stroke_fill=(0, 0, 0))
for z in range(z0 - z0 % 10 + 10, z1 + 1, 10):
    d.line((0, (z - z0) * s, img.width, (z - z0) * s), fill=(255, 255, 255), width=1)
    d.text((2, (z - z0) * s + 2), str(z), font=f, fill=(255, 255, 0), stroke_width=1, stroke_fill=(0, 0, 0))
for x in range(x0, x1 + 1, 10):
    for z in range(z0 + 5, z1 + 1, 10):
        d.text(((x - x0) * s + 3, (z - z0) * s), str(int(top[x, z])), font=f, fill=(255, 255, 255),
               stroke_width=1, stroke_fill=(0, 0, 0))
img.save(out)
print(out, img.size)
