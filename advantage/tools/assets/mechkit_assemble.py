"""Blender assembly for mounted props: runs assemble_blender.py unchanged but patches the preview scene.

blender -b -P mechkit_assemble.py -- <props_root> <id> [--mount=floor|wall|ceiling|linear] [--ground=z]
        [--camdir=x,y,z] [--detail=...] [--no-render]
wall:    plaster wall plane behind the back face (y=0), floor at z=-0.9
ceiling: small ceiling slab at z=0, floor far below
linear:  floor 1.0 m below the module axis
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index("--") + 1:]
mount = "floor"
ground = None
for a in argv:
    if a.startswith("--mount="):
        mount = a.split("=")[1]
    if a.startswith("--ground="):
        ground = float(a.split("=")[1])
if ground is None:
    ground = {"floor": 0.0, "wall": -0.9, "ceiling": -2.3, "linear": -1.0}[mount]

src = open(os.path.join(HERE, "assemble_blender.py")).read()
old = "bpy.ops.mesh.primitive_plane_add(size=90, location=(0, 0, 0))"
assert old in src
src = src.replace(old, f"bpy.ops.mesh.primitive_plane_add(size=90, location=(0, 0, {ground}))")

extra = '''
def _surface(name, rgb, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt2 = m.node_tree
    b = nt2.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    noise = nt2.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 7.0
    noise.inputs["Detail"].default_value = 6.0
    ramp = nt2.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (rgb[0] * 0.78, rgb[1] * 0.78, rgb[2] * 0.78, 1)
    ramp.color_ramp.elements[1].color = (rgb[0] * 1.12, rgb[1] * 1.12, rgb[2] * 1.12, 1)
    nt2.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt2.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m

if MOUNT == "wall":
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.06, 0.65))
    w = bpy.context.active_object; w.scale = (5.0, 0.12, 3.4)
    w.data.materials.append(_surface("wall", (0.36, 0.38, 0.36), 0.93))
elif MOUNT == "ceiling":
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.06))
    w = bpy.context.active_object; w.scale = (1.5, 1.5, 0.12)
    w.data.materials.append(_surface("ceiling", (0.40, 0.40, 0.38), 0.95))
g = ground
ground.data.materials.clear()
ground.data.materials.append(_surface("floor", (0.22, 0.22, 0.22), 0.9))
'''
extra = extra.replace("g = ground\n", "")
marker = "# world: soft cool sky"
assert marker in src
src = src.replace(marker, extra + "\n" + marker)
exec(compile("MOUNT = %r\n" % mount + src, "assemble_blender_patched", "exec"), {"__name__": "__main__", "MOUNT": mount})
