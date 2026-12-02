import nbtlib
from nbtlib import Compound, List, Int, String
# 5x4x5 supply shed: stone brick walls, oak floor, door gap, crate (barrel) inside
pal=["minecraft:air","minecraft:stone_bricks","minecraft:oak_planks","minecraft:barrel","minecraft:spruce_slab"]
blocks=[]
def put(x,y,z,s): blocks.append(Compound({"pos":List[Int]([x,y,z]),"state":Int(s)}))
for x in range(5):
  for z in range(5):
    put(x,0,z,2)
    edge = x in(0,4) or z in(0,4)
    for y in(1,2):
      if edge and not (x==2 and z==0 and y<=2): put(x,y,z,1)
    put(x,3,z,4)
put(2,1,2,3)
root=Compound({"DataVersion":Int(3955),"size":List[Int]([5,4,5]),
 "palette":List[Compound]([Compound({"Name":String(n)}) for n in pal]),
 "blocks":List[Compound](blocks),"entities":List[Compound]([])})
nbtlib.File(root,gzipped=True).save("minecraft/zodiac_supply_shed.nbt")
