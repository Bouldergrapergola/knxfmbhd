"""usage: peek4.py out.png id1 id2 id3 id4  (albedo 2x2 at 512px)"""
import sys, os
from PIL import Image
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "materials"))
c = Image.new("RGB", (1024, 1024))
for k, mid in enumerate(sys.argv[2:6]):
    a = Image.open(f"{R}/{mid}/{mid}_albedo.png").convert("RGB").resize((512, 512), Image.LANCZOS)
    c.paste(a, ((k % 2) * 512, (k // 2) * 512))
c.save(sys.argv[1])
