"""Box-filter the 1920x1440 Cycles render (16 spp, no denoiser available) to the 960x720 preview.png.
Usage: python downsample_preview.py <props_root> <id>
"""
import os
import sys
import numpy as np
from PIL import Image

root, pid = sys.argv[1], sys.argv[2]
d = os.path.join(root, pid)
src = os.path.join(d, "preview_hi.png")
im = np.asarray(Image.open(src).convert("RGB"), np.float32)
lin = (im / 255.0) ** 2.2
H, W = lin.shape[0] // 2, lin.shape[1] // 2
lin = lin.reshape(H, 2, W, 2, 3).mean((1, 3))
out = (np.clip(lin, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8)
Image.fromarray(out).save(os.path.join(d, "preview.png"), optimize=True)
os.remove(src)
print(f"[{pid}] preview.png {W}x{H}")
