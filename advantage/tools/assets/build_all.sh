#!/bin/bash
# Rebuild all six SPILLWAY props from scratch: geometry+textures (python) -> .blend/.glb/render (blender) -> validation.
# Requirements: /usr/bin/blender (4.0.2), /tmp/venv/bin/python (numpy, scipy, pillow, trimesh).
set -e
HERE=/tmp/hoplite/workspace/advantage/tools/assets
ROOT=/tmp/hoplite/workspace/advantage/assets/props
PY=/tmp/venv/bin/python
mkdir -p $ROOT

$PY $HERE/build_relay_cabinet_a.py $ROOT
blender -b -P $HERE/assemble_blender.py -- $ROOT relay_cabinet_a --detail=-0.25,-1.25,1.5,0.0,-0.3,1.3,60
$PY $HERE/downsample_preview.py $ROOT relay_cabinet_a

$PY $HERE/build_control_desk_a.py $ROOT
blender -b -P $HERE/assemble_blender.py -- $ROOT control_desk_a --detail=0.1,-0.9,1.3,0.3,-0.35,0.8,50
$PY $HERE/downsample_preview.py $ROOT control_desk_a

$PY $HERE/build_steel_locker_double.py $ROOT
blender -b -P $HERE/assemble_blender.py -- $ROOT steel_locker_double --camdir=-0.3,-1.0,0.42 --detail=0.55,-1.0,1.3,0.15,0.0,1.2,40
$PY $HERE/downsample_preview.py $ROOT steel_locker_double

$PY $HERE/build_gate_valve_dn300.py $ROOT
blender -b -P $HERE/assemble_blender.py -- $ROOT gate_valve_dn300 --camdir=-0.9,-1.0,0.45 --detail=-0.3,-0.9,1.25,0.0,0.0,0.9,50
$PY $HERE/downsample_preview.py $ROOT gate_valve_dn300

$PY $HERE/build_oil_drum_200l.py $ROOT
blender -b -P $HERE/assemble_blender.py -- $ROOT oil_drum_200l --detail=-0.4,-0.9,0.65,0.0,0.0,0.5,50
$PY $HERE/downsample_preview.py $ROOT oil_drum_200l

$PY $HERE/build_distribution_transformer_a.py $ROOT
blender -b -P $HERE/assemble_blender.py -- $ROOT distribution_transformer_a --camdir=-0.9,-1.0,0.5 --detail=-0.2,-1.1,1.0,0.0,-0.1,0.9,50
$PY $HERE/downsample_preview.py $ROOT distribution_transformer_a

$PY $HERE/finish_assets.py $ROOT
