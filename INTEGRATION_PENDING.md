# INTEGRATION_PENDING — unresolved runtime questions

Classification: **V** verified · **P** provisional assumption (used in current exports) · **U** unresolved

| # | Topic | Class | Current assumption / question for the ZODIAC developer |
|---|---|---|---|
| 1 | Minecraft version + mod loader | U | Unknown (Fabric/NeoForge/Forge?). Exports are loader-agnostic. |
| 2 | Weapon renderer | U | Custom mesh renderer (e.g. GeckoLib/own GL pipeline) vs. vanilla item JSON? Vanilla cuboid models cannot represent these assets. |
| 3 | Model format | P | GLB 2.0 (Y-up, metres, −Z forward). Is OBJ/GeckoLib `.geo.json`/custom binary needed? |
| 4 | Scale | P | 1 Blender unit = 1 m = 1 block. Rifle ≈ 0.86 m. Does the FP renderer want a different unit? |
| 5 | PBR support | U | ORM + normal maps shipped. Does the runtime support metal/rough + normals (Iris/Oculus shader packs?) or need unlit/baked-lighting diffuse? |
| 6 | Texture limits | U | Max texture size and atlas policy? Body uses 2048. Attachments 256–1024. |
| 7 | Alpha | U | Glass uses alpha blend and the reticle uses emissive + alpha. Is blended transparency available in FP rendering? |
| 8 | Attachment interface | P | Anchors are named empties (`ANC_<slot>`), attachment roots have origin = mount point, slot names in glTF extras. Confirm the slot list and naming. |
| 9 | Hand/IK placement | P | `HND_primary`, `HND_support` empties provided. Does the FP rig use IK targets or baked arm animations? |
| 10 | ADS alignment | P | Optics carry `EYE_*` empties. Does the camera align to the eye point or to a sight-plane anchor? |
| 11 | Animation runtime | U | Demo actions exported as glTF animations at 30 fps. Format (glTF, GeckoLib keyframes, procedural)? |
| 12 | Inventory rendering | P | Pre-rendered transparent PNG icons on a 64 px/cell grid with proposed cell sizes. Or live 3D icons? |
| 13 | Asset IDs / registry | P | Independent `adv.*` namespace. Mapping to runtime IDs pending. |
| 14 | Draw-call budget | U | About 7–8 materials per configured weapon (1 per texture set + glass). Should attachments be merged into one runtime atlas? |
| 15 | LODs | P | LOD1 provided (≈0.35–0.45×). Who selects LODs? Is LOD2 needed for dropped items? |
| 16 | Condition variants | P | Shipped as texture swaps on the same mesh. Is a per-item wear parameter wanted instead? |

**V (verified in this sandbox):** GLBs load in trimesh/pygltflib with embedded textures, anchors present
as nodes, animations present. None of this has been loaded in ZODIAC.
