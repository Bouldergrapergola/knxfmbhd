import json,struct,gzip,nbtlib,trimesh,sys
out=[]
b=open("export/zodiac_storage_crate.glb","rb").read()
magic,ver,ln=struct.unpack("<4sII",b[:12]); out.append(f"GLB magic={magic} version={ver} declared_len={ln} actual_len={len(b)} match={ln==len(b)}")
cl,ct=struct.unpack("<II",b[12:20]); j=json.loads(b[20:20+cl])
out.append(f"meshes={len(j['meshes'])} materials={[m['name'] for m in j['materials']]} images={len(j['images'])} textures={len(j['textures'])}")
prim=j['meshes'][0]['primitives'][0]; out.append("attributes="+",".join(prim['attributes']))
out.append("material0="+json.dumps(j['materials'][0]))
s=trimesh.load("export/zodiac_storage_crate.glb"); g=list(s.geometry.values())[0]
out.append(f"trimesh verts={len(g.vertices)} faces={len(g.faces)} bounds={g.bounds.round(3).tolist()} has_uv={g.visual.uv is not None} uv_range=({g.visual.uv.min():.2f},{g.visual.uv.max():.2f})")
n=nbtlib.load("minecraft/zodiac_supply_shed.nbt"); out.append(f"NBT gzip ok size={list(n['size'])} blocks={len(n['blocks'])} palette={[str(p['Name']) for p in n['palette']]} DataVersion={n['DataVersion']}")
open("validation/validation_results.txt","w").write("\n".join(out)); print("\n".join(out))
