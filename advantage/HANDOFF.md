# HANDOFF — ZODIAC WORLD-001 SPILLWAY (stage M3: verified blockout)

From ADVANTAGE to the ZODIAC main developer. Everything here was produced without access to the
game code. **Nothing has been tested in the ZODIAC runtime.**

## What this package is
A complete, loadable **blockout** of the first ZODIAC territory: terrain, the dam landmark, 31
buildings with real floor plans, circulation, vegetation, abstract gameplay metadata, six original
reference props, the tools that rebuild all of it, and the evidence of what was tested.
It is not a finished map. Read `docs/WORLD_STATUS.md` for the defect list.

## Contents
| Path | What |
|---|---|
| `world/spillway_1.21.1_source_build/` | region files exactly as written by the build + `level.dat` |
| `world/spillway_1.21.1_relit_by_server/` | the same chunks after a vanilla 1.21.1 server loaded, lit and saved them |
| `structures/*.nbt` | vanilla structure templates: powerhouse, dam centre, drowned church, House of Culture, apartment block 3 |
| `structures/*.schem` | the same pieces as Sponge v2 schematics (not load-tested) |
| `data/masterplan.json` | districts, roads with heights, buildings with floor/top Y, landmarks |
| `data/gameplay.json` | spawns, extracts, NPC regions, loot zones, containers, quests, interactions, restricted regions, events, prop placements |
| `previews/maps/` | top-down, elevation and annotated master-plan sheets rendered from the world data |
| `previews/renders/` | Cycles renders of the built world (ADVANTAGE colours, not game textures) |
| `assets/props/` | six props: `.blend`, `.glb`, PBR textures, previews, manifest, validation |
| `validation/` | build report, server load reports, template placement report, reproducibility hashes |
| `source/` | toolkit, tools and map build scripts; `source/setup.sh` installs the environment |
| `docs/` | all project documents and research notes |
| `MANIFEST.json` | size and sha256 of every file |

## Conventions
- Minecraft Java 1.21.1, DataVersion 3955, vanilla blocks only.
- 1 block = 1 m. X east, Y up, Z south. Map occupies x 0..895, z 0..511 (chunks 0..55, 0..31);
  built Y range 32..223; terrain 59..190. Region files `r.0.0.mca` and `r.1.0.mca`.
- All metadata positions are absolute block coordinates in that frame.

## How to load it
**As a world:** copy `world/spillway_1.21.1_relit_by_server/` (or the source build) to a server's
`world/` folder. Chunks outside the map do not exist; use a void generator so nothing natural
generates around it. The tested `server.properties` lines are:
```
level-type=minecraft:flat
generator-settings={"layers":[{"block":"minecraft:air","height":1}],"biome":"minecraft:the_void"}
generate-structures=false
```
The included `level.dat` was written by that test server (void flat generator; game rules
doFireTick, doMobSpawning, doDaylightCycle, doWeatherCycle off and randomTickSpeed 0). Set the world
spawn yourself; a good first look is `/tp 452 118 338` facing west (dam face) or `/tp 267 127 130`.
**As pieces:** put a `.nbt` file in `world/generated/zodiac/structures/` and run
`/place template zodiac:spillway_powerhouse <x> <y> <z>`. (The test copied the file to both
`structures/` and `structure/`; which of the two 1.21.1 reads was not isolated.)
**Rebuild from source:** `bash source/setup.sh`, then see `docs/WORLD_PRODUCTION_PIPELINE.md`.

## What was tested, exactly
- Official 1.21.1 dedicated server: all 1792 chunks loaded, relit and saved; 487 block-state probes
  passed; the saved regions match the source voxel data block for block.
- `/place template` of the powerhouse piece: 120 probes passed.
- Two clean builds are byte-identical.
Not tested: any client, any other version, WorldEdit, any mod loader, the ZODIAC runtime.

## Assumptions to confirm or correct
1. Target version 1.21.1. If different, tell us; the build re-exports in seconds, and worlds
   upgrade forward automatically (downgrade is not possible).
2. Vanilla blocks and textures. If ZODIAC ships a resource pack or custom blocks, we will remap the palette.
3. Movement is vanilla-like (1-block jump, 0.6 step with slabs). Roads use half-slab grades; the
   dam shaft is a ladder; the dam face is deliberately unclimbable.
4. 10-14 players and 35-40 minute raids. Only a design target.
5. Gameplay ids (keys, tiers, archetypes, events) are placeholder tags, not bindings.

## What we need from you
- Minecraft version and mod loader; whether meshes (OBJ/glTF/GeckoLib) or display entities are available for props.
- Preferred world offset and dimension, and how extraction volumes, spawns and loot are declared in your systems.
- Movement parameters (step height, sprint speed, climbing, swimming) and whether water is a hazard.
- A screenshot from the real client at `/tp 452 118 338` would tell us more than any render we can make.

## Known limitations
- Blockout: rooms are undressed, ground is undetailed, lighting is minimal (see defect list).
- Rivers are level pools separated by stone riffles; the east river edge is sealed with barrier blocks.
- The east valley exit has no physical boundary yet: enforce it with a world border or volume.
- Lighting is computed by the server on first load of the source build (a few seconds for the whole map).
- Block placeholders stand in for props (for example `iron_block` lockers, slab desks).
- Loot containers are five vanilla barrels in the powerhouse; everything else is zone metadata.

## Provenance and licensing
- All world data, scripts, textures, models and images were generated by ADVANTAGE in this
  workspace for ZODIAC. No third-party models or textures were used.
- No Mojang assets are included: previews use ADVANTAGE's own colour table. The Minecraft server
  jar was downloaded from Mojang only to run load tests and is not redistributed; running it
  required setting `eula=true` in the throwaway test directory. `level.dat` is data written by that server.
- Reference games were studied for design principles only (`docs/research/`); no maps, names or assets were copied.
- Annotations on map sheets use the DejaVu Sans font (rendered into images only).
- Python libraries used at build time: numpy, scipy, Pillow, trimesh, nbtlib (not redistributed).
- Rights in the delivered content belong to the project owner; no licence has been attached.
