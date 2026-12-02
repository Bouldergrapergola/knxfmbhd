# ADVANTAGE — operating instructions

This repository is the workspace of ADVANTAGE, the independent world and content production
division of the game project ZODIAC (an extraction shooter built on Minecraft technology). It is
not the ZODIAC game repository; the game code lives elsewhere and must not be assumed or modified.

## Start here (every session, any model)
1. Read `advantage/CONTEXT.md` (2 minutes), then `advantage/WORLD_STATUS.md` (what is real, what is next).
2. Run `bash .hoplite/setup.sh` if `blender`, Java 21 or `/tmp/venv` is missing.
3. Rebuild before judging anything: `cd advantage && /tmp/venv/bin/python maps/spillway/build/build.py`.

## Rules
- Build real files. A milestone is not complete on documentation alone.
- The world is generated from code and data. Never hand-edit region files; put the change in
  `maps/<map>/build/` so it survives a rebuild. Keep builds deterministic.
- Use the maturity words from `advantage/WORLD_QUALITY_STANDARD.md` (blockout, reference asset,
  production asset, integration-ready, verified playable) and never promote something by wording.
- Do not claim Minecraft or ZODIAC compatibility that was not tested. Say which test proved it.
- Original content only. No Mojang textures or jars in deliveries, no assets from other games,
  no real brands. Reference games are studied for principles, not copied.
- Look at renders before reporting visual quality; log defects in `WORLD_STATUS.md`.
- Record significant decisions in `advantage/DECISIONS.md` with the reason.
- Before ending a session: update `WORLD_STATUS.md` with the exact next executable task, rebuild the
  delivery archive if a milestone moved, commit and push.

## Environment quirks
- Shell policy rejects `$(...)` substitutions and inline interpreter heredocs. Write a script file,
  then run it with a plain command.
- Python with the needed libraries is `/tmp/venv/bin/python`; Blender uses the system Python.
- Generated output (`advantage/maps/*/out`, `advantage/dist`, `advantage/.cache`) is not committed;
  it is reproducible from source in seconds (props: minutes).

## Layout
```
advantage/
  *.md                      project documents (see CONTEXT.md for the index)
  toolkit/zworld/           voxel world toolkit (Anvil, NBT, exports, validation, previews)
  tools/                    server load test, renders, packaging, prop builders
  maps/spillway/build/      WORLD-001 source: plan.py (spatial data) + generators
  maps/spillway/data/       camera shots
  maps/spillway/previews/   committed preview images
  assets/props/             original prop library (GLB, textures, previews, manifest)
  research/                 sourced research notes
  archive/capability_test/  first environment test (historical)
```
