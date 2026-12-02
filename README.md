# ARMORY-001 — ADVANTAGE weapon asset production for ZODIAC

Original, non-functional weapon and equipment **game art** for ZODIAC, an extraction shooter
on a Minecraft technology base. This repo holds the editable sources, the reproducible production pipeline and
the produced assets.

* Start here: `AGENTS.md` → `CONTEXT.md` → `WEAPON_STATUS.md` → `WEAPON_HANDOFF.md`
* Plan and standards: `WEAPON_MASTER_PLAN.md`, `WEAPON_ART_DIRECTION.md`, `WEAPON_TECHNICAL_DESIGN.md`,
  `WEAPON_PRODUCTION_PIPELINE.md`, `WEAPON_QUALITY_STANDARD.md`
* Catalogue: `WEAPON_CATALOG.json` · Open runtime questions: `INTEGRATION_PENDING.md`
* First asset: Kestrel Mechanica KMC-9 "Lyra" carbine + 10 attachments
  (`assets/blend/kmc9_lyra.blend`, `assets/export/glb/`, `renders/kmc9_lyra/CONTACT_SHEET.png`)

Rebuild everything for an asset: `./pipeline/run_asset.sh kmc9_lyra --with-build`. Requirements are listed in `TOOLCHAIN.md`.
