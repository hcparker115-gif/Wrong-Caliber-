# Reproject the original crown. Geometry, shape and skinning remain identical.
from math import hypot
load_scene(scenes/'Hero3_05.blend')
enamel=bpy.data.objects['05_Kettle']
uv0=enamel.data.uv_layers[0].data
for f in enamel.data.polygons:
 a,b=uv0[f.loop_start].uv
 if int(a*4)+4*(3-int(4*b))!=15:continue
 for j in f.loop_indices:
  p=enamel.data.vertices[enamel.data.loops[j].vertex_index].co
  if enamel.data.loops[j].vertex_index<660:
   x=(p.x+.006)*.95;y=p.y*1.08;r=max(.0001,hypot(x,y));d=.25*atan2(r,p.z-1.671)
   uv0[j].uv=uv(15,.5+d*x/r,.5+d*y/r)
enamel.data.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(scenes/'Hero3_05.blend'),relative_remap=True,compress=True)
sc.render.use_persistent_data=True
shot('05_Figure',(0,0,903),-41,2,570,1254,1888,5)
def blackout():
 for ob in list(sc.objects):
  if ob.type=='LIGHT' or ob.name.startswith('Shadow catcher'):bpy.data.objects.remove(ob,do_unlink=True)
blackout();light(1.49)
shot('05_Portrait',(35,0,1603),-44,-6,772,840,485,6)
blackout();light(1.28);dock.cleanpose(arm)
for j,c,a,e,r in [(0,(129,0,1756),-34,8,154),(1,(115,-28,1640),-31,-7,182),(2,(14,-115,1626),-77,-9,132),(3,(-66,-88,1693),-114,12,182),(11,(22,-58,1745),-72,37,217)]:
 shot('05_Detail'+str(j),c,a,e,446,448,r,4)
folder=modules/'05';auditfile=folder/'Geometry.json';data=json.loads(auditfile.read_text())
for j,factor in enumerate([1,.50,.20,.07]):
 o=simplify(enamel,factor) if j else enamel
 row=audit(o,j>0)
 assert row['tris']==data['05_Kettle'][j]['tris']
 send(o,folder/('SK_05_Kettle'+('_LOD'+str(j) if j else '')+'.fbx'))
 if j:bpy.data.objects.remove(o,do_unlink=True)
 print('polar',j,row['tris'],flush=True)
