"""Floor clearance and opposite boot intersections on evaluated geometry in Blender centimetres."""
from mathutils.bvhtree import BVHTree
import numpy as np
arm=rig.create()
objs={n:make(n,arm) for n in ['Drill','Boiler','Beacon','Hide','Ellis','Mags','Shift','Rolltop','Hopper','Frame','Relay']}
report={}
for name in ['StrafeL','StrafeR','Fall','Run','Walk','Carry','Drive','Crouch','Sit']:
 frames=CLIPS[name][0]
 seq=[];floor=[];cross=[]
 for j in range(frames+1):
  rig.pose(arm,name,j/frames);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  data={}
  for n,o in objs.items():
   if name!='Fall' and n!='Shift':continue
   mesh=o.evaluated_get(dg).data
   a=np.empty(len(mesh.vertices)*3,dtype='f');mesh.vertices.foreach_get('co',a)
   data[n]=round(float(a[2::3].min()*100),3)
   if n=='Shift' and name.startswith('Strafe'):
    if j==0:
     lr=[1 if o.data.vertices[v.index].co.y>0 else -1 for v in mesh.vertices]
     idx=[[list(p.vertices) for p in mesh.polygons if lr[p.vertices[0]]==s] for s in signs]
    trees=[BVHTree.FromPolygons(a.reshape(-1,3).tolist(),f,all_triangles=True) for f in idx]
    cross.append(len(trees[0].overlap(trees[1])))
  seq.append(data)
 report[name]=dict(worst={n:min(row[n] for row in seq) for n in seq[0]},end=seq[-1],bootContacts=max(cross or [0]))
 print(name,report[name],flush=True)
(OUT/'floor.json').write_text(json.dumps(report,indent=1))
