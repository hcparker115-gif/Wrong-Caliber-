"""Compare available clearance at the right-angle feed under the 01 sling."""
from collections import Counter
import duster
dock.base('04')
hoses=[];routes=[]
bpy.data.objects.remove(parts.pop('04_AirLine'),do_unlink=True)
for rise in (8,12,16,20):
 for step in (19,22,25,28,31):
  variant=[(182+step*.56,-119,1082+rise*.53),(152+step,-144,1065+rise),(127+step*.64,-169,1040+rise*.74),(107,-203,1023+rise*.27)]
  routes.append(variant);duster.flex(variant)
  obj=parts.pop('04_AirLine');obj.name='hose'+str(len(hoses));hoses.append(obj)
fields=[]
for o in hoses:
 me=o.data;mask=np.array([v.co.y<-.068 and .973<v.co.z<1.19 for v in me.vertices])
 faces=np.empty(3*len(me.polygons),'i');me.polygons.foreach_get('vertices',faces);tri=faces.reshape(-1,3)
 f=tri[mask[tri].any(1)];lo=int(f.min());hi=int(f.max());fields.append((lo,hi,(f-lo).tolist()))
counts=[Counter() for _ in hoses]
for fr in frames:
 if fr['clip']=='Bind':dock.cleanpose(arm)
 else:motion.pose(arm,fr['clip'],(fr['frame']-1)/CLIPS[fr['clip']][0])
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 obs=['Sleeves','Yoke','02_SpatterCuffs','02_Gauntlets','Glove_r','Chain','Rag','Belt','Sling','02_KilnBib','03_Garters','04_DustTies','05_KnuckleStay']
 trees={k:BVHTree.FromObject(parts[k],dg) for k in obs}
 for j,o in enumerate(hoses):
  me=o.evaluated_get(dg).data
  vv=np.empty(3*len(me.vertices),'f');me.vertices.foreach_get('co',vv)
  lo,hi,f=fields[j];pts=vv.reshape(-1,3)[lo:hi+1].tolist()
  t=BVHTree.FromPolygons(pts,f,all_triangles=True)
  for k,b in trees.items():
   amt=len(t.overlap(b))
   if amt:counts[j][k]+=amt
print('paths',flush=True)
for j in sorted(range(len(counts)),key=lambda i:sum(counts[i].values())):print(j,routes[j],counts[j],flush=True)
