"""Show the grip datums against the source receivers without the old fused hands."""
from studio import *
import hand2 as h
studio()
h.materials()
for i in range(4):
 start=set(bpy.data.objects)
 if i%2:
  h.compact(False);h.bolt(72);h.compactmag(False)
 else:
  h.pistol(False);h.pistol_slide(False);h.pistol_mag(False)
 guns=[o for o in bpy.data.objects if o not in start and o.type=='MESH' and not o.get('cutter')]
 y=(i%2-.5)*.89;z=(1-i//2)*.56+.06
 a=actor(make,[SLOTS['Sleeve'][i],SLOTS['Grip'][i]],(0,y,z),111,None,i)
 for o in guns:
  o.parent=a
 for o in a.children:
  if o.hide_render or o in guns:continue
  o.data=o.data.copy()
  # The support component is switched off on the small pistol and the main hand lowered on the compact.
  bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
  vg=o.vertex_groups['hand_l'].index
  left={v.index for v in o.data.vertices if any(g.group==vg for g in v.groups)}
  if not i%2:bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index in left],context='VERTS')
  else:
   for v in bm.verts:
    if v.index not in left:v.co+=V((-.001,0,-.016))
  bm.to_mesh(o.data);bm.free()
shot('FirstPerson',(0,0,.24),0,23,1650,1030,2.08,4,False)
