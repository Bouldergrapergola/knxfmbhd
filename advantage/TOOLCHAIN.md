# Toolchain

Verified in this environment on 2026-12-02. Reinstall with `bash .hoplite/setup.sh`.

| Tool | Version | Use | Notes |
|---|---|---|---|
| Ubuntu | 24.04 (gVisor sandbox, root) | host | 2 vCPU, 8 GiB RAM, no GPU |
| Python (venv `/tmp/venv`) | 3.12 | builds, validation, packaging | numpy, pillow, scipy, trimesh, nbtlib |
| Blender | 4.0.2 (apt) | prop modelling, Cycles CPU renders | uses system Python; needs apt `python3-numpy` |
| OpenJDK | 21 (apt) and 17 | Minecraft server load tests | 1.21.x needs 21; releases from 26.1 need 25 (not installed) |
| Minecraft server | 1.21.1 official jar | load tests | downloaded on demand to `advantage/.cache/mc`, sha1 checked, never committed or shipped |
| Git, gh, Node 24, zip | preinstalled | | |

Own tools: `advantage/toolkit/zworld` and `advantage/tools` (see `WORLD_TECHNICAL_DESIGN.md`).

Evaluated and not adopted: Amulet (unneeded; own Anvil writer is verified), `bpy` from pip (no
wheel for this Python), MCglTF (no 1.21 release). Not yet evaluated: WorldEdit/FAWE on a Paper or
Fabric server for `.schem` loading, Blockbench (GUI), a headless Minecraft client for screenshots.
