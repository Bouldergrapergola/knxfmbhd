"""Contact sheets / galleries for artistic review (system python3 + Pillow).
usage: python3 pipeline/contact_sheet.py <asset>
"""
import os, sys, json, glob, math
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
short = sys.argv[1]
R = os.path.join(ROOT, "renders", short)
F = "/usr/share/fonts/truetype/roboto/unhinted/RobotoCondensed-Bold.ttf"
FM = "/usr/share/fonts/truetype/roboto/unhinted/RobotoCondensed-Medium.ttf"


def font(sz, bold=True): return ImageFont.truetype(F if bold else FM, sz)


def caption(img, text, sub=None):
    im = img.convert("RGB"); d = ImageDraw.Draw(im)
    h = 46 if not sub else 70
    d.rectangle([0, im.height - h, im.width, im.height], fill=(14, 14, 16))
    d.text((16, im.height - h + 8), text, font=font(26), fill=(225, 220, 205))
    if sub: d.text((16, im.height - h + 40), sub, font=font(20, False), fill=(150, 150, 150))
    return im


def sheet(files, cols, cell_w, title, out, labels=None):
    ims = [Image.open(f).convert("RGB") for f in files]
    cells = []
    for i, im in enumerate(ims):
        s = cell_w / im.width; im = im.resize((cell_w, int(im.height * s)), Image.LANCZOS)
        cells.append(caption(im, labels[i] if labels else os.path.basename(files[i])[:-4]))
    rows = math.ceil(len(cells) / cols)
    rh = [max(c.height for c in cells[r * cols:(r + 1) * cols]) for r in range(rows)]
    W = cols * cell_w + (cols + 1) * 12; H = sum(rh) + (rows + 1) * 12 + 80
    S = Image.new("RGB", (W, H), (22, 22, 25)); d = ImageDraw.Draw(S)
    d.text((16, 18), title, font=font(40), fill=(232, 226, 210))
    y = 80
    for r in range(rows):
        for c in range(cols):
            i = r * cols + c
            if i < len(cells): S.paste(cells[i], (12 + c * (cell_w + 12), y))
        y += rh[r] + 12
    S.save(out, optimize=True); print("SHEET", os.path.relpath(out, ROOT), S.size)


# first-person images are stamped so they are never mistaken for runtime screenshots
for f in glob.glob(os.path.join(R, "fp_sim_*.png")):
    if f.endswith("_captioned.png"): continue
    im = Image.open(f).convert("RGB"); d = ImageDraw.Draw(im)
    t = "BLENDER SIMULATED FIRST-PERSON PREVIEW - not a ZODIAC runtime capture (70 deg vFOV, placeholder environment)"
    d.rectangle([0, 0, im.width, 40], fill=(0, 0, 0)); d.text((14, 8), t, font=font(22), fill=(255, 200, 80))
    im.save(f[:-4] + "_captioned.png")

studio = sorted(glob.glob(os.path.join(R, "studio_*.png")))
close = sorted(glob.glob(os.path.join(R, "closeup_*.png")))
fp = sorted(glob.glob(os.path.join(R, "fp_sim_*_captioned.png")))
if studio + close + fp:
    sheet(studio + close + fp, 3, 900, f"ARMORY-001 - {short} - review contact sheet (Blender Cycles previews)", os.path.join(R, "CONTACT_SHEET.png"))
conds = [os.path.join(R, f"condition_{c}.png") for c in ("factory", "field", "worn", "repaint")]
if all(os.path.exists(c) for c in conds):
    sheet(conds, 2, 1000, f"{short} - visual condition variants (same mesh, regenerated textures)", os.path.join(R, "CONDITIONS_SHEET.png"),
          ["Factory new", "Field issue (default)", "Heavily worn", "Field repaint (olive over sand)"])

icons = json.load(open(os.path.join(ROOT, "work", short, "icons.json"))) if os.path.exists(os.path.join(ROOT, "work", short, "icons.json")) else {}
if icons:
    cell = 64
    items = list(icons.items())
    W = 1700; x = y = 20; rowh = 0; placed = []
    for k, v in items:
        im = Image.open(os.path.join(ROOT, v["path"])).convert("RGBA")
        cw, ch = v["cells"]; bw, bh = cw * cell * 2, ch * cell * 2
        s = min((bw - 12) / im.width, (bh - 12) / im.height); im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
        if x + bw > W - 20: x = 20; y += rowh + 46; rowh = 0
        placed.append((k, v, im, x, y, bw, bh)); x += bw + 16; rowh = max(rowh, bh)
    S = Image.new("RGB", (W, y + rowh + 70), (20, 21, 22)); d = ImageDraw.Draw(S)
    for k, v, im, x, y, bw, bh in placed:
        d.rectangle([x, y, x + bw, y + bh], fill=(34, 36, 36), outline=(70, 72, 70))
        for gx in range(1, v["cells"][0]): d.line([x + gx * cell * 2, y, x + gx * cell * 2, y + bh], fill=(44, 46, 46))
        for gy in range(1, v["cells"][1]): d.line([x, y + gy * cell * 2, x + bw, y + gy * cell * 2], fill=(44, 46, 46))
        S.paste(im, (x + (bw - im.width) // 2, y + (bh - im.height) // 2), im)
        d.text((x, y + bh + 6), f"{k.split('.')[-1]}  {v['cells'][0]}x{v['cells'][1]}", font=font(20, False), fill=(200, 195, 180))
    S.save(os.path.join(R, "ICONS_SHEET.png"), optimize=True); print("SHEET icons", S.size)
