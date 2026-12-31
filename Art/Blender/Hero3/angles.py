import json
from mathutils import Vector
data={}
for name,(n,_) in CLIPS.items():
 rows=[]
 for frame in range(n+1):
  motion.pose(arm,name,frame/n)
  bpy.context.view_layer.update()
  inv=arm.pose.bones['pelvis'].matrix.inverted();row=[]
  for side0 in ['_r','_l']:
   for b in ('thigh','calf'):
    q=arm.data.bones['pelvis'].matrix_local@inv@arm.pose.bones[b+side0].tail
    row.extend([round(1000*k,3) for k in q])
  rows.append(row)
 data[name]=rows
 print(name,len(rows),flush=True)
(h/'swingpaths.json').write_text(json.dumps(data))
