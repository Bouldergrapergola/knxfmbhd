# ARMORY-001 — Weapon Quality Standard

An asset is **complete (A3 quality)** only when every automated gate passes **and** the art review
below has been written against fresh renders with no open "must fix" items.

## 1. Automated gates (implemented in `pipeline/validate_blend.py` + `pipeline/validate_glb.py`)
| Area | Gate | Threshold |
|---|---|---|
| Export | Every GLB loads (trimesh + pygltflib) | 100% |
| Export | Base GLB contains all anchors (`ANC_*`, `HND_*`) | 100% |
| Geometry | Non-manifold edges / degenerate faces per object | 0 / 0 |
| UV | Overlapping texels (unique unwrap) | ≤ 0.2% of used texels |
| UV | Triangles with UVs outside 0–1 | 0 |
| UV | Area-weighted 95th percentile anisotropic stretch (σmax/σmin) | ≤ 2.0 |
| UV | Area with texel density outside ±35% of the set median | ≤ 15% |
| Texture | Maximum texture size | ≤ 2048 (4096 only by documented exception) |
| Texture | LOD0 median texel density | ≥ 2,000 px/m (target 2,400) |
| Performance | First-person configuration triangles | ≤ 60,000 |
| Performance | LOD1 / LOD0 triangle ratio | ≤ 0.45 |
| Modularity | Attachment ↔ base triangle intersections in every shipped config | 0 pairs |
| Animation | Demo GLB contains ≥ 2 named `ANIM_*` animations | yes |

## 2. Art review checklist (manual, against renders in `renders/<asset>/`)
Each item is scored Pass / Minor / Must-fix with a note.
1. **Silhouette:** recognisable and distinct from other library items in the side-profile icon at 64 px/cell.
2. **Proportions:** parts relate believably (grip to hand size, optic height, stock length).
3. **Detail density:** no large unbroken flat area larger than about 6×6 cm without a break line,
   pocket, marking or material change at first-person distance.
4. **Shading:** no faceting artefacts, pinching or smoothing errors on chamfers in close-ups.
5. **Materials:** at least two finishes clearly separated under studio and daylight lighting.
6. **Wear:** wear follows contact logic (edges, zones). No uniform noise, swirl or contour patterns.
   Scratches are sparse.
7. **Markings:** legible in close-up, not clipped, not repeated, physically plausible placement.
8. **Close range:** simulated first-person view shows no texture blur, stretching or seams.
9. **Modularity:** each attachment sits on its anchor with no gaps or floating parts in all configs.
10. **Icons:** consistent angle, framing, lighting and transparency, readable at 1x.
11. **Conditions:** the four variants are clearly different and keep the material identity.
12. **Consistency:** matches library value ranges (Art Direction §Lighting and value rules).

## 3. Performance reporting
Report measured numbers only: triangles, vertices, texture sizes, file sizes, bake, texsynth and render times.
Runtime frame cost is **not** measured until a ZODIAC build exists. Any runtime figure must be
labelled as an estimate.
