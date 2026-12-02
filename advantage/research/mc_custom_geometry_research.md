# Showing original 3D art in Minecraft Java Edition 1.21.x - research

Prepared for ZODIAC WORLD-001 (research date 2026-12-02). Web research only; nothing was executed against a Minecraft client.

**Conventions.** `SOURCED [Sn]` = read on the page listed as `Sn` in Sources. `UNVERIFIED` = not confirmed by a consulted source (may come from general knowledge or an inference). The Minecraft Wiki (minecraft.wiki) returned HTTP 403 to every fetch, so wiki claims below are from other pages, Mojang's own release notes, or search snippets (marked "snippet").

**Version context (important).** As of this research date the newest Java release in the sources is **26.3** (released 2026-09-15); after 1.21.11 Mojang switched to a "26.x" naming scheme. SOURCED [S1][S2]. "1.21.x" in the brief therefore ends at 1.21.11 (data version 4671). All 1.21.x releases require Java 21; 26.1 and newer require Java 25 (see section f).

## (a) Vanilla resource-pack JSON models

- **Element position limit.** Element `from`/`to` coordinates are clamped to -16 .. 32 (i.e. a cube may extend one block below/around and up to 3 blocks across: "3x3x3 blocks"). SOURCED [S3][S4][S9].
- **Rotation before 1.21.6.** One axis per element, angle in {-45, -22.5, 0, 22.5, 45}. SOURCED [S3].
- **Rotation relaxation 1 (snapshot 25w16a, which ships in 1.21.6).** "Block model rotations are no longer limited to multiples of 22.5"; `rotation.angle` can be any value from -45 to +45. SOURCED [S6] (Mojang notes); mapping 25w16a -> 1.21.6 SOURCED [S3].
- **Rotation relaxation 2 (snapshot 25w46a, resource-pack 74.0, snapshot for 1.21.11).** Elements can rotate around multiple axes via `x`, `y`, `z` float degrees (applied X, then Y, then Z); the [-45, 45] angle limit was removed; the old `axis`/`angle` fields still work and take precedence if both are present. SOURCED [S7] (Mojang notes); snapshot-for-1.21.11 SOURCED [S8 snippet]; the same change attributed to 1.21.11 SOURCED [S3].
- **Tool caveat.** Blockbench "Java Block/Item" and server plugins may still enforce the old rotation limits even though the game accepts the new ones. SOURCED [S3]. Blockbench's format table also footnotes "multiples of 22.5 before 1.21.6". SOURCED [S9].
- **Texture practice.** One texture pixel = one model unit; a block is 16x16x16 units = 1 m, so 1 px = 6.25 cm. Avoid "mixels" (elements below 1 px, or textures upscaled to fake detail). SOURCED [S10]. Textures are PNG, "generally power-of-two" (16x16, 32x32); modern Minecraft supports block/item textures larger than 16x16. SOURCED [S11]. Per-face UV is needed to keep mapping through 90-degree rotations; box UV cannot. SOURCED [S3].
- **Atlases.** Models share atlases (12 in the 26.3 client); the stitcher grows atlases in powers of two and crashes with a `StitcherException` if sprites cannot fit the GPU's maximum texture size; only the blocks atlas is mipmapped, and an oddly sized sprite can lower the mip level for the whole atlas. Resource reload is not incremental (all models are re-parsed and re-baked). SOURCED [S12] (verified against 26.3 by that page's author). Hard atlas-size cap value: UNVERIFIED.
- **Element count.** No hard vanilla cap was found; guidance is "keep element count as low as possible", defining shape with the model and detail with the texture. SOURCED [S10]. Measured real-world data: in 26.3 snapshot 10, 347 of 4,192 vanilla model files define elements. SOURCED [S3]. A single furniture model with 72 elements was reported as a possible client cost in one plugin issue (anecdotal). SOURCED [S13].
- **Item model definitions in 1.21.4+.** `minecraft:item_model` component selects a definition at `assets/<ns>/items/<path>.json`; the old `overrides` in item models were removed; models in `models/` are used only when referenced from `items/` or `blockstates/`. Resource pack format 46 for 1.21.4. SOURCED [S14] (Mojang release notes).
- **`custom_model_data` in 1.21.4+.** The component now holds four lists: `floats`, `flags`, `strings`, `colors` (RGB); item definitions can branch on them (select/condition/range types). SOURCED [S14]. Before 1.21.4: `overrides` + `predicate.custom_model_data` (integer; component form from 1.20.5-1.21.3, NBT tag `CustomModelData` before 1.20.5). SOURCED [S4].
- **Item definition kinds (26.3).** The client reads `ClientItem` files; model kinds include cuboid model, composite, empty, special (block-entity style) and select/condition/range-select; `DisplayContext` is a selectable property so one item can show a different model in hand, frame or GUI. SOURCED [S12].
- **Pack format numbers seen.** 1.21.4 = 46; 1.21.5 = 55 (snippet S8b); 25w46a = 74.0; 26.3 snapshot 10 = 97. SOURCED [S14][S8][S3]. Other 1.21.x resource-pack formats: UNVERIFIED (wiki blocked).

**Takeaway.** Pure vanilla supports detailed *cuboid* sculpture up to 3x3x3 blocks per model, arbitrary scale/rotation through display entities (below), no triangle meshes, no custom shaders without a mod/pack trick. UNVERIFIED claim to test later: whether vanilla core-shader packs (resource-pack shader overrides) can be used for emissive/ AO tricks in the target version.

## (b) item_display / block_display entities

- **Introduced** in Java 1.19.4 (snapshot 23w06a, pack_format 12). They are non-interactive, no AI/collision/gravity, and fully controllable via a transformation (translation, rotation, scale; exact matrix/shear semantics UNVERIFIED here) with client-side interpolation. SOURCED [S15].
- **item_display** shows an item stack with a chosen display context (`none`, `fixed`, `head`, `gui`, `ground`, `thirdperson_*`, `firstperson_*`); combined with `item_model` (1.21.4+) it can render any pack model at any scale/rotation. The item_model combination is the natural usage but the source page does not describe it: UNVERIFIED. Display mode list SOURCED [S15].
- **Culling/range controls.** `view_range` (float multiplier of render distance, default 1.0); `width`/`height` define a culling box, default 0 which means "no culling". SOURCED [S15].
- **Performance evidence is anecdotal, not benchmarked.** One plugin issue: about 200 furniture pieces across several chunks went from about 60 FPS (item_frame) to about 15 FPS (item_display); the maintainer attributed part of it to default render size 0 = always render; a fix set the culling size from the furniture hitbox and the problem was reduced for newly spawned entities. SOURCED [S13] (reporter's observation, no profiler). A Discord thread says display entities are comparable to armor stands (entities that tick) but allow smoother movement/scaling; no figures. SOURCED [S16]. Paper maintainers discussed an option to stop display entities ticking because they tick unnecessarily unless used as passengers. SOURCED [S17 snippet].
- **Limits.** The sources give no entity-count cap, no maximum scale, and no maximum interpolation duration: UNVERIFIED. Teleport duration is clamped to 0-59 ticks. SOURCED [S15].
- **Implication.** Fine for a few hundred hero props with explicit culling sizes, risky for thousands of small props (each is an entity that the server tracks and the client renders individually). Bulk geometry should be real blocks or block-model variants. This is my inference from S13/S16, not a measurement.

## (c) Blockbench as authoring tool

- **Formats.** "Java Block/Item" is the format that exports vanilla model JSON (enforces the 3x3x3 limit, one rotation axis, per-face and box UV, texture animation, no model animation); "Generic Model" is unlimited size, 3-axis rotation, animations, but is not a Minecraft Java target; "GeckoLib Model" targets mods running Blockbench animations (needs GeckoLib). SOURCED [S9].
- **Export to other tools.** OBJ, glTF/glb, FBX (ASCII; Blender cannot import it), STL, DAE (Collada). glTF supports hierarchy, animation, materials and embedded textures, but quads become triangles and vertices are not shared between faces; no native Unity/Unreal support. SOURCED [S18].
- **Project file.** `.bbmodel` is JSON, Blockbench's own project format; Minecraft does not load it (server plugins may convert it). Format versions break (Blockbench 5.0 separated groups/outliner). SOURCED [S3].
- **glTF in.** A glTF Importer plugin brings a .glb into a Generic Model project; for vanilla use you need a "Mesh to Cube" style conversion (a plugin family), i.e. a Blender mesh does not become vanilla geometry losslessly. SOURCED [S19] (vendor doc); conversion quality UNVERIFIED.
- **Bridge from ZODIAC's Blender pipeline.** Blender -> GLB -> (Blockbench import) -> manual cuboid rebuild is the only vanilla route; automated voxel/cuboid decomposition is UNVERIFIED as a quality route.

## (d) Mod-side options (mod loader not yet chosen)

| Option | Status / evidence |
|---|---|
| NeoForge `neoforge:obj` loader | Built in alongside `neoforge:composite` and `neoforge:empty`; loads .obj + .mtl; documented for NeoForge 26.1 (docs page labelled 26.1). SOURCED [S20]. `ObjLoader` exists in the NeoForge 1.21.1 javadoc. SOURCED [S21]. A 1.21.4 OBJ texture issue was opened and closed within a day by the reporter (use confirmed on 1.21.4). SOURCED [S22]. |
| NeoForge custom loaders | Implement `UnbakedModelLoader`, register on `ModelEvent.RegisterLoaders`. SOURCED [S20]. |
| Forge OBJ loader | Existed historically; status on 1.21.x Forge: UNVERIFIED. |
| Fabric | Fabric API "Model Loading API v1" (`ModelLoadingPlugin`) exists for 1.21 and 1.21.11 and lets a mod add/replace models; a 1.21.4 bug where extra models loaded only the top level was filed and closed. SOURCED [S23][S24]. A built-in OBJ/glTF loader in Fabric API: UNVERIFIED (none seen). |
| GeckoLib | MIT-licensed animation/rendering library for entities, blocks, items, armor; loaders Forge, Fabric, NeoForge, Quilt; very active (updated 2026-11-30): 1.21.1 build 4.9.6; 26.3 NeoForge build 5.5.7; Modrinth lists 1.21-1.21.1, 1.21.3-1.21.8, 1.21.10-1.21.11, 26.1-26.3. SOURCED [S25][S26]. Models are Blockbench GeckoLib format (cuboids + animations). |
| MCglTF (glTF loader) | Original mod by protoxy22: CurseForge 1.19.x Forge/Fabric, last update Feb 2023; Modrinth lists 1.19.3 / 1.18.2 / 1.16.x / 1.12.2 and "last updated 3 years ago"; GitHub default branch 1.19.3-Forge; an open issue "I tried to port it to 1.21 but something went wrong"; a third-party Forge 1.20.1 port exists (created 2026-04). **No 1.21.x release found: effectively unmaintained for 1.21.x.** SOURCED [S27][S28][S29][S30]. |
| Polymer (Fabric, server-side) | Library for server-side blocks/items/entities that work for vanilla clients, auto-generates a resource pack; LGPL-3.0; Modrinth lists 1.21.x and 26.1-26.3; updated 28 days before the research date. SOURCED [S31][S32]. Useful if ZODIAC wants vanilla-client compatibility; it is still bound to vanilla model limits for appearance. |
| Other glTF loaders for 1.21 NeoForge/Fabric | Not found in this research; UNVERIFIED that none exist. |

## (e) World formats for shipping maps

**Vanilla structure `.nbt`**
- Structure block save/load limit: 48 x 48 x 48. SOURCED [S33][S34].
- `/place template` has no size limit per one guide (page title: "/place 不限大小", i.e. "/place has no size limit"); another page is silent. SOURCED [S33]; independent confirmation: UNVERIFIED. Template placement is also bound by loaded-chunk behaviour: UNVERIFIED.
- Jigsaw: `max_distance_from_center` hard maximum 128 blocks; jigsaw size/`max_depth` capped at 20 (was 7 through 1.20.2). SOURCED [S34].
- Datapack folder: from 1.21 `data/<ns>/structure/` (singular) for .nbt; world-gen definitions in `worldgen/structure/`. SOURCED [S34]. The save folder for structure blocks is `generated/<ns>/structures/` through 1.21.11 and `.../structure/` from 26.1 according to one page; another page says it found no folder change in 26.1: conflicting, UNVERIFIED. SOURCED [S33][S34].
- Block states in 26.3 templates use `id`/`properties` inside palettes (not `Name`/`Properties`), and some templates have multiple `palettes`. SOURCED [S34] (26.3 only).

**Sponge Schematic (.schem)**
- Gzip NBT; root `""` -> `Schematic` compound. v2 adds entities, biomes and `DataVersion`; v3 adds 3D biome data, a `Blocks` container (`Palette`, `Data` varints, `BlockEntities`) and `Metadata` (Name, Author, Date, RequiredMods). Width/Height/Length are unsigned shorts (0-65,535); index = `x + z*Width + y*Width*Length`; optional `Offset`. SOURCED [S35][S36].
- WorldEdit: reads/writes Sponge v3 since PR #1750 (merged 2022-01-23); a 7.3.7 fix covered v3 files missing `BlockEntities`; 7.3.18 added 1.21.11 support; 7.3.19 is described as the final 7.3.x release before 7.4, with preparation for MC 26.1; Bukkit adapters for 1.21.3 were dropped. SOURCED [S37][S38]. Fabric/NeoForge WorldEdit parity for 26.x: UNVERIFIED.
- A third-party generator ships v3 `.schem` with 1.21.11 blocks (pastes into 1.21.11 and newer). SOURCED [S39] (vendor claim).

**Anvil region format (1.21)**
- `.mca` region: 4,096-byte sectors, 8,192-byte header (location table + timestamp table), 32 x 32 = 1,024 chunks per region; compression IDs 1 gzip, 2 zlib, 3 none, 4 LZ4. SOURCED [S40]. Which game version first writes LZ4 by default: UNVERIFIED.
- Chunk NBT (no `Level` wrapper since 1.18): `DataVersion`, `xPos`, `zPos`, `yPos` (lowest section; -4 for the overworld's -64), `Status` (must be `minecraft:full` for a finished chunk), `LastUpdate`, `InhabitedTime`, `sections` (every section in the world height, including empty ones), `block_entities`, `Heightmaps`, `structures`, tick lists, `PostProcessing`, `blending_data`. SOURCED [S40][S41][S42 snippet]. Overworld column is 16 x 384 x 16 (snippet S42).
- Section fields: `Y` (byte), `block_states{palette[], data[]}`, `biomes{palette[], data[]}`, optional light arrays. Packed longs: bits per entry = max(ceil(log2(palette size)), 4); entries do not cross 64-bit boundaries; 4,096 entries per section. SOURCED [S40]. Light/`isLightOn` handling when absent: UNVERIFIED.
- Whether 1.21.2+ and 1.21.5 changed chunk serialization details: UNVERIFIED (a Fabric 1.21.5 `SerializedChunk` class exists in S43, indicating serialization was refactored; details not read).
- **DataVersion** (SOURCED [S2][S44][S45]): 1.21 = 3953; 1.21.1 = 3955; 1.21.2 = 4080; 1.21.3 = 4082; 1.21.4 = 4189; 1.21.5 = 4325; 1.21.6 = 4435; 1.21.7 = 4438; 1.21.8 = 4440; 1.21.9 = 4554; 1.21.10 = 4556; 1.21.11 = 4671; 26.1 = 4786; 26.1.2 = 4790; 26.2 = 4903; 26.3 = 5023. (1.21.2 value from S44 only.)
- Practical rule: write chunks with the DataVersion of the target game; the game upgrades older chunks via DataFixers when loaded, newer-than-client data is refused with a warning. Upgrade behaviour: general knowledge, UNVERIFIED in this session.

**Amulet editor**
- Supports "every version since Java 1.12 and Bedrock 1.7". The author announced the editor is no longer free: the site links the last free version and sells the current one (Payhip/Gumroad). Python API (`amulet-core`, PyPI v1.9.52, Python >= 3.11) and `amulet-map-editor` (PyPI 0.10.67; GitHub pre-releases 0.10.68b0/b1 in November) remain published. SOURCED [S46][S47][S48][S49]. Exact newest supported Minecraft version: not found.
- Open bug reports: chunks failing to load in the 3D view on Java 1.21 (closed June 2024, version 0.10.32), and a server failing to parse chunks generated with Amulet-Core on a 1.21.4 server (open, April 2025; cause not established). SOURCED [S50][S51]. Treat Amulet-written 1.21.x chunks as UNVERIFIED until a real server load test passes.

## (f) Java version per Minecraft release

| Minecraft Java | Required Java | Status |
|---|---|---|
| 1.20.5 | 21 | SOURCED [S52] |
| 1.21 - 1.21.11 | 21 | SOURCED [S44][S2] |
| 26.1, 26.1.1, 26.1.2, 26.2, 26.3 | 25 | SOURCED [S2][S44] |
| 1.18 - 1.20.4 | 17 | UNVERIFIED (not shown by a consulted page) |

- The launcher bundles Microsoft's OpenJDK 25 from 26.1 on; a separate JDK is needed for dedicated servers and the Fabric installer jar. SOURCED [S53][S54].
- ZODIAC implication: mods built for 1.21.x need a Java 21 toolchain; 26.x needs Java 25. SOURCED as above; build tooling versions (Gradle, NeoForge/Fabric Loom): UNVERIFIED.

## Recommendation matrix

| Technique | Needs mod? | Geometry fidelity | Performance risk | Tooling maturity |
|---|---|---|---|---|
| Vanilla block-model JSON in resource pack (placed as blocks via blockstates) | No (pack only; server or datapack must supply blocks) | Cuboids only, 3x3x3-block cap per model, now free rotation (1.21.6+/1.21.11); 16 px/m texel density by convention | Low: baked into chunk meshes; atlas growth is the main cost | High: Blockbench Java format, official notes [S3][S6][S7][S10] |
| `item_display` / `block_display` with item_model/custom_model_data | No | Same cuboid fidelity, arbitrary scale/rotation/position | Medium-High if used in the thousands (always-render by default, entity tracking); anecdotal 60->15 FPS on ~200 pieces [S13] | Medium: 1.19.4+; item_model path is 1.21.4+ [S14][S15] |
| Polymer / server-side resource-pack generation | Server mod (Fabric); vanilla clients | Cuboid; as above | Same as above; fewer client-side risks | Medium-High, actively updated [S31][S32] |
| NeoForge OBJ loader / custom loader | Yes (NeoForge client+server) | Triangle meshes, UVs, materials via .mtl | Medium: baked quads in chunk render, high poly counts are your responsibility | Medium: built in, documented [S20][S21][S22] |
| Fabric Model Loading API plugin | Yes (Fabric client mod) | Whatever your parser bakes (you write the glTF/OBJ baking) | Medium | Medium: API stable since 1.20; bug history on 1.21.4 [S23][S24] |
| GeckoLib | Yes (any loader) | Cuboid-based with animation (Blockbench GeckoLib format) | Low-Medium for entities/block entities | High: active, multi-loader [S25][S26] |
| MCglTF | Yes (Forge/Fabric) | Full glTF (PBR, animation) | Medium | Low for 1.21.x: no 1.21 release found [S27][S28][S29][S30] |
| Vanilla structure `.nbt` (via structure block, `/place`, jigsaw) | No | Block-level only | Low load cost; placement into loaded chunks | High; 48^3 structure-block cap, 128 jigsaw radius [S33][S34] |
| Sponge `.schem` v2/v3 | No (WorldEdit or similar tool to paste) | Block-level + biomes + block entities | Low | High for v3 on WorldEdit 7.3.x; v3 reader fix 7.3.7 [S35][S37][S38] |
| Anvil region files (`.mca`) written by own tool | No | Block-level; fullest control over a ready-made world | Chunk-count/size bound; lighting must be valid | Medium: format known, own writer risk; must set Status=full and the right DataVersion [S40][S44] |
| Amulet (editor/API) | No | Block-level | n/a | Low-Medium for 1.21.x: paid current builds, open chunk-parse bug on 1.21.4 [S46][S49][S51] |

**Recommended layering for a project whose loader is unknown (my judgement):** (1) author hero props as Blockbench Java-format cuboid models and keep the Blender source as the editable master; (2) ship the world as Anvil or `.nbt`/`.schem` so geometry does not depend on a loader; (3) keep prop placement metadata in a loader-independent file so props can be bound to display entities now or to a mesh loader (NeoForge OBJ, Fabric plugin) once the loader is known; (4) do not depend on MCglTF for 1.21.x; (5) run a real server load test on whichever format is produced before claiming compatibility.

## Sources

- S1 https://mctoolbox.net/minecraft-versions (snippet only; shows latest release 26.3, 2026-09-15, data version 5023)
- S2 https://mcreference.com/tools/world-version
- S3 https://elkonia.com/datapack_codex/bbmodel.html
- S4 https://cubeinsquare.com/wiki-blockbench-custom-model/
- S6 https://www.minecraft.net/en-us/article/minecraft-snapshot-25w16a
- S7 https://www.minecraft.net/en-us/article/minecraft-snapshot-25w46a
- S8 https://minecraft.wiki/w/Java_Edition_25w46a (snippet only; 403 on fetch). S8b https://minecraft.wiki/w/Java_Edition_1.21.5 and https://minecraft.wiki/w/Java_Edition_1.21.4 (snippets only: pack format, data version, Java 21)
- S9 https://blockbench.net/wiki/blockbench/formats/
- S10 https://blockbench.net/wiki/guides/minecraft-style-guide/
- S11 https://docs.neoforged.net/docs/1.21.11/resources/client/textures/
- S12 https://minecraftdocs.dev/systems/rendering/models-and-atlases
- S13 https://github.com/PluginBugs/Issues-ItemsAdder/issues/4711
- S14 https://www.minecraft.net/en-us/article/minecraft-java-edition-1-21-4
- S15 https://elkonia.com/datapack_codex/display-entities.html
- S16 https://www.answeroverflow.com/m/1362275771691040778
- S17 https://github.com/PaperMC/Paper/discussions/10533 (snippet only)
- S18 https://blockbench.net/wiki/guides/export-formats/
- S19 https://forge.myrlin.io/docs/blockbench/glb-to-bbmodel (snippet only)
- S20 https://docs.neoforged.net/docs/resources/client/models/modelloaders/
- S21 https://lexxie.dev/neoforge/1.21.1/net/neoforged/neoforge/client/model/obj/ObjLoader.html (snippet only)
- S22 https://github.com/neoforged/NeoForge/issues/1841 (snippet only)
- S23 https://maven.fabricmc.net/docs/fabric-api-0.141.2+1.21.11/net/fabricmc/fabric/api/client/model/loading/v1/ModelLoadingPlugin.Context.html (snippet only)
- S24 https://github.com/FabricMC/fabric-api/issues/4332 (snippet only)
- S25 https://www.curseforge.com/minecraft/mc-mods/geckolib (snippet only)
- S26 https://modrinth.com/mod/geckolib (snippet only)
- S27 https://modrinth.com/mod/mcgltf
- S28 https://github.com/ModularMods/MCglTF
- S29 https://www.curseforge.com/minecraft/mc-mods/mcgltf (snippet only)
- S30 https://github.com/ModularMods/MCglTF/issues and https://github.com/CCC-Development/MCglTF (snippets only)
- S31 https://modrinth.com/project/xGdtZczs (snippet only)
- S32 https://github.com/Patbox/polymer (snippet only)
- S33 https://www.shulkr.com/zh/guides/how-to-load-nbt-structures
- S34 https://elkonia.com/datapack_codex/structures.html
- S35 https://github.com/SpongePowered/Schematic-Specification/blob/master/versions/schematic-3.md
- S36 https://github.com/SpongePowered/Schematic-Specification/blob/master/versions/schematic-2.md
- S37 https://github.com/EngineHub/WorldEdit/pull/1750 (snippet only)
- S38 https://github.com/EngineHub/WorldEdit/blob/version/7.3.x/CHANGELOG.txt and https://hangar.papermc.io/EngineHub/WorldEdit/versions/7.3.7 (snippets only)
- S39 https://schemsmith.com/guides/worldedit-schem (snippet only)
- S40 https://docs.rs/nucleation/latest/src/nucleation/formats/anvil.rs.html
- S41 https://docs.rs/mca-parser/latest/mca_parser/nbt/struct.ChunkNbt.html
- S42 https://minecraft.wiki/w/Chunk_format (snippet only; 403 on fetch)
- S43 https://maven.fabricmc.net/docs/yarn-1.21.5+build.1/net/minecraft/world/chunk/SerializedChunk.html (snippet only)
- S44 https://dbs.afox.moe/en/resources/version-profile
- S45 https://docs.rs/mcdata/latest/mcdata/data_version/index.html (snippet only: 1.21 = 3953)
- S46 https://www.amuletmc.com/
- S47 https://github.com/Amulet-Team/Amulet-Map-Editor
- S48 https://pypi.org/project/amulet-core/ and https://pypi.org/project/amulet-map-editor/ (snippets only)
- S49 https://github.com/Amulet-Team/Amulet-Map-Editor/releases (snippet only)
- S50 https://github.com/Amulet-Team/Amulet-Map-Editor/issues/1068 (snippet only)
- S51 https://github.com/Amulet-Team/Amulet-Map-Editor/issues/1149 (snippet only)
- S52 https://mcreference.com/compatibility/1.20.5
- S53 https://minecraft.wiki/w/Tutorial:Update_Java (snippet only)
- S54 https://docs.fabricmc.net/players/installing-java/windows (snippet only)
- Not fetchable (HTTP 403): minecraft.wiki pages for Model, Data_version, Item_model, Structure_file, Anvil_file_format.
