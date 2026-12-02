#!/bin/bash
# Usage: build_one.sh <prop_id> [extra assemble args]   (e.g. --detail=...)
set -e
HERE=/tmp/hoplite/workspace/advantage/tools/assets
ROOT=/tmp/hoplite/workspace/advantage/assets/props
ID=$1
shift
/tmp/venv/bin/python $HERE/build_$ID.py $ROOT
blender -b -P $HERE/assemble_blender.py -- $ROOT $ID "$@" 2>&1 | grep -E "^\[|Traceback|Error|error" || true
/tmp/venv/bin/python $HERE/downsample_preview.py $ROOT $ID
