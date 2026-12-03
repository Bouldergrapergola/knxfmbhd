"""Quick look: albedo | normal / 2x2 tiled albedo | roughness. usage: peek.py id [id...] -> /tmp/peek_<id>.png"""
import sys, os
import numpy as np
from PIL import Image
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "materials"))
for mid in sys.argv[1:]:
    a = Image.open(f"{R}/{mid}/{mid}_albedo.png").convert("RGB")
    n = Image.open(f"{R}/{mid}/{mid}_normal.png").convert("RGB")
    o = np.asarray(Image.open(f"{R}/{mid}/{mid}_orm.png").convert("RGB"))
    g = Image.fromarray(o[..., 1]).convert("RGB")
    t = Image.new("RGB", (512, 512))
    for i in range(2):
        for j in range(2):
            t.paste(a.resize((256, 256), Image.LANCZOS), (i * 256, j * 256))
    c = Image.new("RGB", (1024, 1024))
    c.paste(a.resize((512, 512), Image.LANCZOS), (0, 0)); c.paste(n.resize((512, 512), Image.LANCZOS), (512, 0))
    c.paste(t, (0, 512)); c.paste(g.resize((512, 512), Image.LANCZOS), (512, 512))
    c.save(f"/tmp/peek_{mid}.png")
