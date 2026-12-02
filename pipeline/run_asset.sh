#!/usr/bin/env bash
# ARMORY-001 end-to-end pipeline for one asset (geometry stage optional).
# usage: bash pipeline/run_asset.sh <asset> [--with-build] [--samples N]
set -euo pipefail
cd "$(dirname "$0")/.."
A="$1"; shift
SPP=40; BUILD=0
while [ $# -gt 0 ]; do case "$1" in --with-build) BUILD=1;; --samples) SPP="$2"; shift;; esac; shift; done
if [ "$BUILD" = 1 ]; then
  blender -b --factory-startup -P pipeline/build.py -- "$A" 2>&1 | grep -E "BUILD_OK|MODEL_DONE|Error|Trace" | cut -c1-300
  blender -b "work/$A/build.blend" -P pipeline/bake.py -- "$A" 2>&1 | grep -E "BAKE_OK|Error|Trace"
fi
python3 pipeline/texsynth.py "$A"
blender -b "work/$A/build.blend" -P pipeline/assemble.py -- "$A" field 2>&1 | grep -E "ASSEMBLE_OK|Error|Trace" | cut -c1-80
blender -b "assets/blend/$A.blend" -P pipeline/render.py -- "$A" studio,closeups,conditions,fp,icons --samples "$SPP" 2>&1 | grep -E "RENDERED|Error|Trace|line [0-9]|RENDER_OK"
blender -b "assets/blend/$A.blend" -P pipeline/validate_blend.py -- "$A" 2>&1 | grep -E "OK|Error|Trace|line [0-9]"
python3 pipeline/validate_glb.py "$A"
python3 pipeline/contact_sheet.py "$A"
echo FINAL_DONE
