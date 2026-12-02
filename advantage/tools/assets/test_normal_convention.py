"""Throw-away verification that the baked normal maps use the glTF/OpenGL convention.
A raised square + a recessed circle are painted on a quad facing -Y; the preview sun comes from the front-left-above,
so a correct map shows light on the LEFT/TOP slopes of the raised square and dark on the RIGHT/BOTTOM slopes.
Outputs to /tmp/normal_test (not part of the deliverables).
Run: python test_normal_convention.py ; blender -b -P assemble_blender.py -- /tmp/normal_test nt --camdir=0,-1,0.0
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from propkit import *   # noqa

OUT = "/tmp/normal_test"
kit = Kit("nt", seed=5, flood_h=None)
flat = dict(wear=0.0, rust=0.0, dust=0.0, grime=0.0, streak=0.0, flood=None)


def art(P):
    P.fill(Ink((140, 140, 140), 0.6, 0.0, 0.5))
    P.rect(0.15, 0.15, 0.55, 0.55, Ink((140, 140, 140), 0.6, 0.0, 0.95))        # raised square
    P.circle(0.8, 0.35, 0.12, Ink((140, 140, 140), 0.6, 0.0, 0.05))            # recessed disc
    P.text("R", 0.35, 0.8, 0.12, Ink((140, 140, 140), 0.6, 0.0, 0.9))          # raised, must read as 'R' not mirrored


kit.box("quad", (-0.5, -0.01, 0.0), (0.5, 0.0, 1.0), "ivory", faces={"front": {"paint": [art], "mult": 1.0}}, **flat)
kit.bake(os.path.join(OUT, "nt"))
