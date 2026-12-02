import bpy, bmesh, math, os
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
parts=[]
def box(name,size,loc,bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object
    o.scale=size; bpy.ops.object.transform_apply(scale=True); o.name=name
    if bevel:
        m=o.modifiers.new('b','BEVEL'); m.width=bevel; m.segments=2; m.limit_method='ANGLE'
        bpy.ops.object.modifier_apply(modifier='b')
    parts.append(o); return o
def cyl(name,r,d,loc,rot=(0,math.pi/2,0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=loc,rotation=rot,vertices=24)
    o=bpy.context.object;o.name=name;parts.append(o);return o
W,D,H=1.2,0.8,0.6
box("body",(W,D,H*0.8),(0,0,H*0.4),0.012)
box("lid",(W+0.03,D+0.03,H*0.2),(0,0,H*0.9),0.015)
# corrugation ribs on long sides and ends
for s in (-1,1):
    for i in range(-5,6):
        box(f"rib_f{s}_{i}",(0.045,0.016,H*0.62),(i*0.105,s*(D/2+0.006),H*0.4),0.004)
    for i in range(-3,4):
        box(f"rib_e{s}_{i}",(0.016,0.045,H*0.62),(s*(W/2+0.006),i*0.105,H*0.4),0.004)
# corner posts, skids
for sx in(-1,1):
    for sy in(-1,1):
        box("post",(0.07,0.07,H*0.82),(sx*(W/2-0.01),sy*(D/2-0.01),H*0.41),0.01)
for sy in(-1,1):
    box("skid",(W+0.06,0.07,0.05),(0,sy*(D/2-0.1),0.025),0.01)
# lid straps
for x in(-0.4,0.4): box("strap",(0.08,D+0.04,0.012),(x,0,H*1.0+0.004),0.004)
hw=[]
# handles on ends
for s in(-1,1):
    cyl("hk",0.012,0.18,(s*(W/2+0.06),0,H*0.62),rot=(math.pi/2,0,0))
    for y in(-0.09,0.09): box("hm",(0.06,0.03,0.04),(s*(W/2+0.03),y,H*0.62),0.005)
# latches
for x in(-0.3,0.3):
    box("latch",(0.06,0.02,0.09),(x,D/2+0.03,H*0.72),0.004)
    cyl("latchpin",0.012,0.03,(x,D/2+0.03,H*0.78),rot=(math.pi/2,0,0))
# hinges at back
for x in(-0.4,0.4): cyl("hinge",0.016,0.12,(x,-D/2-0.03,H*0.8))
# materials
mat=bpy.data.materials.new("ZODIAC_Crate_PaintedSteel"); mat.use_nodes=True
nt=mat.node_tree; bsdf=nt.nodes["Principled BSDF"]
def tex(name,cs):
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f"{R}/textures/{name}"); t.image.colorspace_settings.name=cs; return t
a=tex("crate_albedo.png","sRGB"); o=tex("crate_orm.png","Non-Color"); n=tex("crate_normal.png","Non-Color")
nt.links.new(a.outputs['Color'],bsdf.inputs['Base Color'])
sep=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(o.outputs['Color'],sep.inputs['Color'])
nt.links.new(sep.outputs['Green'],bsdf.inputs['Roughness']); nt.links.new(sep.outputs['Blue'],bsdf.inputs['Metallic'])
nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(n.outputs['Color'],nm.inputs['Color']); nt.links.new(nm.outputs['Normal'],bsdf.inputs['Normal'])
# UVs + material
for p in parts:
    p.data.materials.append(mat)
    bpy.ops.object.select_all(action='DESELECT'); p.select_set(True); bpy.context.view_layer.objects.active=p
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.cube_project(cube_size=1.0); bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.shade_smooth()
bpy.ops.object.select_all(action='DESELECT')
for p in parts: p.select_set(True)
bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); c=bpy.context.object; c.name="ZODIAC_StorageCrate"
print("VERTS",len(c.data.vertices),"TRIS",sum(len(p.vertices)-2 for p in c.data.polygons),"UV",c.data.uv_layers.active.name)
bpy.ops.wm.save_as_mainfile(filepath=f"{R}/src/zodiac_storage_crate.blend")
bpy.ops.export_scene.gltf(filepath=f"{R}/export/zodiac_storage_crate.glb",export_format='GLB',export_apply=True)
# render scene
sc=bpy.context.scene
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.35,0.4,0.5,1); w.node_tree.nodes["Background"].inputs[1].default_value=1.0
bpy.ops.mesh.primitive_plane_add(size=10,location=(0,0,0)); g=bpy.context.object
gm=bpy.data.materials.new("g"); gm.diffuse_color=(0.2,0.2,0.2,1); g.data.materials.append(gm)
bpy.ops.object.light_add(type='SUN',location=(3,-3,5),rotation=(math.radians(50),0,math.radians(35))); bpy.context.object.data.energy=4
bpy.ops.object.camera_add(location=(2.1,-2.3,1.3)); cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,0.3))-cam.location).to_track_quat('-Z','Y').to_euler(); sc.camera=cam
sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.cycles.device='CPU'; sc.cycles.use_denoising=False
sc.render.resolution_x=1280; sc.render.resolution_y=720; sc.render.filepath=f"{R}/preview/crate_preview.png"
bpy.ops.render.render(write_still=True)
