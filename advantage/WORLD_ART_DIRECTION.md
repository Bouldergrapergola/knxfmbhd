# WORLD-001 SPILLWAY — Art Direction

## Pillars
1. **Mass and weather.** Big plain volumes (dam, panel blocks, cliffs) carry the image; detail is
   concentrated where players stand. Everything is damp, stained and a little too large for people.
2. **Function first.** Every structure is drawn from what it did. If a visitor cannot guess the
   purpose of a building from outside, it is not finished.
3. **Two palettes.** Upstream is drained of colour (grey mud, white mineral ring, black stumps).
   Downstream keeps faded civic colour (ochre stucco, brick red, copper green, coloured spandrels).
4. **The event is always visible.** From anywhere you can see at least one consequence of the
   drawdown: the ring, the jammed gate, the dead pylons, the dry intakes.

## Reference classes (principles only, nothing copied)
Mid-century hydroelectric schemes, Eastern-bloc mono-towns, drained reservoirs with re-exposed
villages. Extraction-shooter maps are studied for structure, not for look (see `research/`).

## Proportions (1 block = 1 m)
| Element | Standard |
|---|---|
| Residential storey | 4 (3 clear + slab); public 5-6; halls 6-9; turbine hall 18 |
| Doors | 1 x 2 flats and rooms, 2 x 2-3 entrances, 4-5 x 4-5 vehicle doors |
| Corridors | 2 wide minimum; galleries 3 x 4; tunnels 5 x 5 |
| Windows | 2 x 2 in a 4 m bay (housing), ribbons (admin), tall slots (industrial), 2 x 12 (powerhouse) |
| Streets | carriageway 6-7, building setbacks 10-20, courtyards 30-40 |
| Dam | lifts of 3 m, face 0.72:1, crest 10 wide |

## Material language (vanilla 1.21 blocks; a block is a material, not a colour swatch)
| Use | Blocks |
|---|---|
| Mass concrete | light_gray_concrete, stone and andesite seepage streaks, smooth_stone lift joints |
| Drowned concrete and rock | calcite and diorite ring (Y 112-122), stone and tuff below, packed_mud speckle |
| Reservoir floor | mud, clay, packed_mud, coarse_dirt, stripped log stumps |
| Asphalt | gray_concrete, smooth_basalt, polished_deepslate (+ half slabs on grades) |
| Panel housing | light_gray_concrete, smooth_stone floor bands, coloured terracotta spandrels, one accent per block |
| Public stucco | smooth_sandstone, cut_sandstone base, quartz_pillar, oxidised cut copper roofs |
| Brick industry | bricks with granite and terracotta variation, smooth_stone_slab roofs |
| Old settlement | spruce_planks, cobblestone plinth, deepslate tile roofs |
| Steelwork | polished_deepslate beams, yellow_terracotta cranes, cyan_terracotta machines, iron_bars lattice |
| Geology | stone, andesite, tuff strata tilted across the map; deepslate below Y 46 |

## Rules against the usual Minecraft-map failures
- No building without a floor plan. No room without a reason. No flat lawn without paths, edges or wear.
- A wall longer than 12 m needs a break: joint, pilaster, stain, opening or damage.
- Never one block type over more than about 60 % of a surface that a player can touch.
- Decoration must answer "who put this here and why". Clutter is placed by story, not by noise.
- Repetition is allowed at the scale of the system (panel blocks) and forbidden at the scale of
  the room (no identical dressed room twice in sight).

## Wear and storytelling vocabulary
Water: streaks under every joint and sill, the ring, silt lines indoors up to the flood mark.
Abandonment: 7 % of housing panes and 12 % of powerhouse panes are missing; half the lamps are dead.
The event: gate 3 racked in its slot, crane parked over it, unit 3 pit open with its rotor on the
erection bay, T2 burnt with a scorched bund, cordon chicane on the Valley Road.

## Lighting
Target mood is overcast late autumn: low contrast outdoors, deep interiors with pools of light.
In world data, lights are sparse block lights (lanterns); station power is an event, not a default.
Final lighting depends on the client (vanilla, shaders, custom biome fog and sky colours) and is an
integration decision; a datapack biome with cold fog and desaturated grass is recommended.

## Signage and graphics
Fictional and minimal: unit numbers (G1-G4), gate numbers, "VARDA HPP", hazard triangles, street
names in the documents. No real brands, institutions or trademarks.

## Original (non-block) assets
Props are modelled in Blender in metres, one PBR material each, with deliberate UV layout for
graphic faces. They are reference assets until an in-game rendering path is agreed. See
`assets/props/manifest.json`.

## Honest gap to the target
Current previews show a block world in ADVANTAGE's own flat colours with soft sky light. They are
proof of structure, not of final look. The art standard above is met today only in massing and
palette; surface detail, ground dressing, interiors and lighting are M4-M7 work.
