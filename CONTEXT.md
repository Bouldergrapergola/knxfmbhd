# CONTEXT — ARMORY-001

**ZODIAC** is an original extraction shooter (Tarkov-class ambition) built on Minecraft as its technology
platform. The main codebase is developed separately (GPT/Codex, local `D:\ZODIAC`, unavailable to this
sandbox). Another ADVANTAGE session produces environments (WORLD-001 SPILLWAY).

**ARMORY-001** (this repository) produces the weapon and equipment art library: editable Blender masters,
portable GLB exports, PBR textures, icons, previews, metadata and validation reports. It also maintains a
reproducible, script-driven pipeline that can scale to 40–55 base weapons and about 200 cosmetic attachments.

Chosen method: script-authored mid-poly hard surface (exact booleans, angle-limited bevels, weighted
normals), then mesh-map bakes, then NumPy procedural layered PBR textures in asset space with
3D-projected markings and 4 condition variants. Rationale: `WEAPON_MASTER_PLAN.md` §2, `DECISIONS.md`.

Produced so far: **KMC-9 "Lyra"** carbine (Kestrel Mechanica) and 10 cosmetic attachments (2 optics,
2 muzzles, 2 grips, 2 stocks, 2 magazines) in 2 configurations. Status and numbers are in `WEAPON_STATUS.md`.

Document map: master plan · art direction · technical design · pipeline · quality standard ·
catalogue (`WEAPON_CATALOG.json`) · status · integration pending · decisions · handoff · toolchain.
