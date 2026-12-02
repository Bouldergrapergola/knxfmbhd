#!/usr/bin/env python3
"""Copy current renders and map sheets into maps/<map>/previews as JPEG (small, committed)."""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
m = sys.argv[1] if len(sys.argv) > 1 else "spillway"
dst = ROOT / "maps" / m / "previews"
dst.mkdir(parents=True, exist_ok=True)
for src in sorted((ROOT / "maps" / m / "out" / "renders").glob("*.png")) + sorted((ROOT / "maps" / m / "out" / "maps").glob("*.png")):
    Image.open(src).convert("RGB").save(dst / (src.stem + ".jpg"), quality=88)
    print(dst / (src.stem + ".jpg"))
props = ROOT / "assets" / "props" / "contact_sheet.png"
if props.exists():
    Image.open(props).convert("RGB").save(dst / "props_contact_sheet.jpg", quality=88)
