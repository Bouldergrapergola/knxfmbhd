# World Technical Design

## Decisions in force
| Topic | Decision | Basis |
|---|---|---|
| Target | Minecraft Java 1.21.1, DataVersion 3955, vanilla blocks only | provisional; long-lived modding version, loads forward |
| Primary world format | Anvil region files written by `zworld.anvil` | load-tested in the real server, 0 mismatches |
| Secondary formats | vanilla structure template `.nbt`, Sponge schematic v2 `.schem` | `.nbt` placed in the real server; `.schem` structure-checked only |
| Source of truth | Python build scripts + `plan.py` | rebuild takes about 6 s; no hand-edited world state |
| Third-party world libs | none for writing; `nbtlib` for independent reading | Amulet is unnecessary here and has a reported 1.21.4 parsing bug (research) |
| Lighting | not written; `isLightOn=0` so the server relights on first load | verified: 1792/1792 chunks lit after load |
| Preview | own colour table + Blender Cycles; no Mojang assets | legal and deterministic |

## Toolkit `toolkit/zworld`
| Module | Purpose |
|---|---|
| `world.py` | dense voxel array `b[x, z, y-y0]` (uint16 palette ids), block-state normalisation, block entities, npz cache |
| `nbt.py` | minimal big-endian NBT encoder, bulk fast path for structure block lists |
| `anvil.py` | 1.18+ chunk encoder (non-spanning packed longs), region writer, nbtlib-based reader |
| `export.py` | structure template and Sponge v2 writers for any box of the world |
| `validate.py` | round-trip comparison against region files, structure/schematic checks, water containment |
| `blocks.py` | preview colours and coarse shapes (slab, stair, pane, wall, door...) |
| `render2d.py` | top-down, elevation and annotated master-plan sheets from world data |
| `mesh.py` | exposed-face mesh arrays for Blender |

## Tools `tools/`
`mc_server.py` (download official server, start headless void world, RCON probes, template placement,
load every chunk, save, compare), `make_probes.py`, `pipeline_smoketest.py`, `render_shots.py` +
`blender_render.py`, `package.py`, `report_summary.py`, `assets/` (prop builders).

## World layout
- Bounds x 0..895, z 0..511 -> chunks 0..55 x 0..31 -> `r.0.0.mca`, `r.1.0.mca`.
- Voxel array covers Y 32..223; sections -4..19 are always written (air outside the array).
- Bedrock at Y 32, deepslate to 45, tilted stone/andesite/tuff strata above.
- Biome: `minecraft:taiga` in every section (placeholder for a custom biome).
- Chunk fields written: DataVersion, x/y/zPos, Status `minecraft:full`, sections (block_states,
  biomes), block_entities, empty Heightmaps/structures/ticks, isLightOn 0.
- Connected blocks (panes, bars, walls) carry explicit connection properties because nothing
  updates them on load. Leaves are `persistent=true`. Water is source blocks only.

## Stability rules enforced by code
- Every water block has solid or water on all four sides and below (`water_containment` = 0).
  Leaks are sealed with riffle stones; the east river edge is sealed with barrier blocks.
- Tunnels convert gravity blocks in their roofs to stone.
- The server round-trip confirms nothing changed after load and save with random ticks off.
Not yet enforced: gravity blocks over later-carved voids elsewhere, plant support, door halves.

## Metadata
`masterplan.json` (districts, roads resolved with heights, buildings with floor/top Y, landmarks)
and `gameplay.json` (schema `zodiac.advantage.gameplay/0.1`). Positions are absolute block
coordinates; a single translation moves the whole map if the integrator needs an offset.

## Custom geometry (not yet in the world)
Options and their costs are in `research/mc_custom_geometry_research.md`. Working assumption:
props stay as GLB + `.blend` + placement metadata (`prop_instances`), with a block placeholder in
the world, until the main developer names the loader. Display entities are reserved for hero props
because their client cost is unmeasured.

## Performance figures
| Item | Value | Kind |
|---|---|---|
| Full build incl. maps and Anvil | 5-6 s | measured |
| Region files | 7.1 MB (2 files) | measured |
| Voxel cache | 2.0 MB npz | measured |
| Palette | 98 block states | measured |
| Server start + load all 1792 chunks + save + stop | 19-28 s | measured, vanilla 1.21.1, 2 vCPU |
| Server tick with all chunks forced, no players | 2.2-4.0 ms average (two runs) | measured |
| Preview render 1600x900 | 80-150 s | measured, Cycles CPU |
| Client frame rate, memory, chunk mesh cost | unknown | not measurable here (no client, no GPU) |
