# ARMORY-001 — Weapon Art Direction

## Pillars
1. **Grounded, handled, owned.** Every weapon looks like it has a maker, a service life and an owner.
   Wear tells a story: hands, holsters, rails, mag changes. It is never random noise.
2. **Readable at three distances.** The silhouette reads in a 64 px inventory cell. Material blocks read
   in third person. Machining, markings and texture read in first person at 25–60 cm.
3. **Manufacturer before model.** Shapes, finishes and markings come from a maker's design language, so
   new models feel like part of a family.
4. **Original fiction.** There are no real brands, trademarks or replicated designs. Generic genre cues (rails, slotted
   handguards, pistol grips) are fine as silhouettes. Specific real products are not.

## Lighting and value rules
* Black finishes sit at 8–12% sRGB value, never pure black. Sand and FDE sit at 45–55%. Bare metal shows only
  through wear.
* Roughness separates materials when hue does not: anodized 0.45, nitride 0.40, polymer 0.6,
  stippled polymer 0.75, rubber 0.85+, glass 0.03.
* At least two clearly separated finishes per weapon (for example black anodized + sand coat). At most one accent.

## Manufacturer languages
| Maker | Shape language | Finish palette | Markings |
|---|---|---|---|
| **Kestrel Mechanica (KMC)** | Faceted machined alloy, elongated-hex lightening cuts, facet ledges, crisp 0.5–0.7 mm chamfers | Black anodized + "Kestrel sand" cerakote, nitride steel | Laser-engraved hex-kestrel mark, condensed caps, serial `ZX-####-K` |
| **Gorizont Works (GRZ)** | Stamped sheet, rivets, ribbed covers, slab sides | Grey-black enamel, plum polymer, laminated wood | Stamped Cyrillic-flavoured fictional glyphs, arsenal triangle |
| **Corvane Polymer Systems (CVN)** | Sculpted flowing polymer, organic grip panels | Black, OD, ranger green | Moulded logo, embossed text |
| **Ashgrove Salvage (ASH)** | Welded tube, bolted plate, tape, wire, mismatched parts | Rust-free weathered paint, mixed finishes | Hand-painted stencils, scratched tally marks |
| **Lumen Ostra (optics)** | Rounded hooded housings, knurled turrets | Black anodized, rubber armour | White pad-printed condensed caps |

## Condition variants (texture-only, same mesh)
* **Factory:** sharp coat, faint cavity dust, no scratches.
* **Field issue (default):** edge chips on high-contact edges, handling wear at the magwell, rail and
  support hand, light dust, carbon at the muzzle.
* **Heavily worn:** coat through to substrate on edges, sun fade on top surfaces, polished handling zones.
* **Field repaint:** an owner-applied olive rattle-can coat over everything except rubber, knurling and glass.
  It chips back to the factory finish underneath, and covers markings except where chipped.

## Wear grammar
* Wear accumulates where things touch: edges (baked curvature), authored handling zones, rail tops
  and the muzzle.
* Coated parts chip to the undercoat, then to bare metal (a layered model). Anodizing wears to bright aluminium
  without chipping. Polymer scuffs lighter and polishes smoother. Rubber only collects dirt.
* Dirt collects in cavities (AO) and dust on up-facing surfaces. Scratches are sparse, short and mostly
  run along the weapon axis.

## Presentation standards
* **Studio:** dark neutral cyclorama, four-light rig scaled to asset size, AgX Medium High Contrast.
* **Inventory icons:** right side, muzzle right, orthographic, transparent, identical rig for every item,
  fit to a 64 px/cell grid.
* **First person:** 70° vertical FOV (a Minecraft-like default), weapon lower-right, simulated daylight
  concrete set. Always labelled as a simulation.

## References (principles only, no assets used)
See `reference/REFERENCE_LIBRARY.md`.
