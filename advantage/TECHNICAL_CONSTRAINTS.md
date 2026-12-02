# Technical Constraints

## Verified capabilities
- Generate Java 1.21.1 Anvil worlds from Python and load them in the official dedicated server:
  all 1792 chunks of SPILLWAY loaded, relit and saved with 0 block mismatches.
- Generate vanilla structure templates and place them with `/place template`, including a
  37 x 29 x 65 piece (larger than the 48-block structure-block limit).
- Generate Sponge v2 schematics (structure-checked; not loaded in WorldEdit).
- Headless Blender modelling, texturing, GLB export and Cycles CPU rendering.
- Render the whole map (about 2.1 M quads) in Cycles in 1.5-2.5 minutes per 1600 x 900 frame.
- Byte-reproducible world builds.
- Deliver archives through the chat file upload (approval per upload).

## Hard limits of this environment
- No GPU and no Minecraft client: no in-game screenshots, no client frame-rate or memory numbers,
  no check of how blocks actually look with game textures or lighting.
- 2 vCPU: long renders and prop bakes must be batched; commands time out at 10 minutes unless run
  in the background.
- No access to the ZODIAC game code: every gameplay binding is abstract.
- Shell policy blocks command substitution and inline interpreter heredocs.

## Unknowns that constrain design
- Target Minecraft version and mod loader (assumed 1.21.1, loader unknown).
- Whether original meshes can be rendered in the game, and at what cost.
- Whether the game uses vanilla textures, a resource pack, or shaders.
- Player movement model (step height, sprint speed, climbing), which decides stair and slope rules.

## Consequences
- The world uses vanilla blocks only and survives without any custom asset.
- Props ship as portable source (GLB, .blend, textures) plus placement metadata.
- Previews are honest about being ADVANTAGE renders, not game screenshots.
