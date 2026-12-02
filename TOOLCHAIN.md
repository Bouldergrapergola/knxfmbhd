# TOOLCHAIN (verified 2026-12-02 in the Hoplite Modal sandbox)

| Tool | Version | Status | Notes |
|---|---|---|---|
| Ubuntu | 24.04.4 LTS | verified | 2 vCPU, 8 GiB RAM, no GPU |
| Blender | 4.2.3 LTS (official build) | verified | `curl -L -o /tmp/blender.tar.xz https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz && tar xf /tmp/blender.tar.xz -C /opt && ln -sf /opt/blender-4.2.3-linux-x64/blender /usr/local/bin/blender` |
| Cycles CPU + OpenImageDenoise | bundled | verified | EEVEE/Workbench not used (need GPU context) |
| glTF exporter | bundled io_scene_gltf2 | verified | GLB, extras, actions, KHR_materials_emissive_strength |
| Python (system) | 3.12.3 | verified | `pip3 install --break-system-packages numpy scipy pillow trimesh pygltflib` |
| NumPy / SciPy / Pillow / trimesh | 2.5 / – / 13.0 / 5.2 | verified | texsynth, validation, contact sheets |
| Blender's bundled Python NumPy | 1.24.3 | verified | used inside bake/validate |
| Fonts | Roboto Condensed (Apache-2.0), DejaVu (free) | verified | `apt-get install fonts-roboto fonts-dejavu-core` |
| Blockbench | — | not installed | not needed; cuboid formats rejected as master format |

Measured costs on this box: model build about 3 s, UV pack about 5 min, bake about 2.5 min (2048 body 76 s),
texsynth about 1.5 min for 11 sets × 4 conditions (peak RSS 1.2 GB), 1600×900 Cycles 40 spp about 40–60 s.
Headless gotcha: `uv.smart_project` needs a VIEW_3D context override (`zgeo.uv_unwrap`).
