import sys,os
sys.dont_write_bytecode=True
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]
from shop import *
from match_common import clear,args,load,old
import bpy
if 'probe' in args:
 clear()
 for n in ['BW_Bogie','BW_Link','BW_BigWheel','BW_SmallWheel','BW3_Hull']:
  o=load(n,old)
  v=np.array([ue(o.matrix_world@q.co*100) for q in o.data.vertices])
  print(n,v.min(0),v.max(0))
  if n=='BW3_Hull':
   tri=v[np.array([q.vertices[:] for q in o.data.polygons])];lo=tri.min(1);hi=tri.max(1)
   for x in [-900,900]:
    for y in [620,640,660,665,670,675,680,690,700,750,800,820,870,920,940,950,960,970]:
     chosen=np.where((lo[:,0]<x+240)&(hi[:,0]>x-240)&(lo[:,1]<y+2)&(hi[:,1]>y-2))[0]
     if len(chosen):print(x,y,lo[chosen,2].min())
 sys.exit(0)
from metrics2 import info,bb,world,verts,write
import lanes
jobs={n:lanes.make for n in ('FL_Weir','FL_Rack','FL_Board')}
if (here/'pods.py').exists():
 import pods
 jobs.update(FP_Churn=pods.churn,FP_Jack=pods.jack,FP_Bag=pods.bag)
def upload(o,p):
 n=p.name;folder=out/n;folder.mkdir(exist_ok=True);path=folder/('SM_'+n+'.fbx')
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,mesh_smooth_type='FACE',use_tspace=True,apply_scale_options='FBX_SCALE_ALL',bake_anim=False)
 bpy.ops.object.select_all(action='DESELECT');bpy.ops.import_scene.fbx(filepath=str(path),use_image_search=False)
 q,=bpy.context.selected_objects
 assert q.location.length<.0001 and len(q.data.materials)==1 and q.data.materials[0].name.startswith('M_'+n)
 assert len(q.data.uv_layers)==1 and len(q.data.polygons)==len(o.data.polygons)
 assert np.max(np.abs(np.array(bb(verts(q)))-bb(verts(o))))<.04
 uv=np.empty(2*len(q.data.loops),np.float32);q.data.uv_layers.active.data.foreach_get('uv',uv)
 assert np.isfinite(uv).all() and uv.min()>=-.00001
 if n.endswith('_Surface'):
  uv=uv.reshape(-1,2);co=verts(q)[[a.vertex_index for a in q.data.loops]]
  for s in p.samples:
   mask=np.abs(co[:,2]-s['z'])<.002;a=co[mask]
   if '_Turn_' in n:
    u=np.arctan2(a[:,0],50-a[:,1])*(50-s['offset'])/100
   else:u=(a[:,0]+s['length']*.5)/100
   assert abs(uv[mask,0]-u).max()<.00002 and abs(u.max()-s['length']/100)<.00002
   assert set(uv[mask,1])=={0.,1.}
   info('UV',n,s['z'],round(u.max(),7))
 else:assert uv.max()<=1
 bpy.data.objects.remove(q,do_unlink=True)
def build2(name,fn):
 clear();init(name,0);t.lines=[];t.modules={};t.test={};fn()
 meta={};geo={};total=0;lane=name.startswith('FL')
 for key,p in t.parts.items():
  n=p.name;count=sum(len(f)-2 for f in p.faces)
  total+=count
  geo[n]=np.array([ue(v) for v in p.vertices])
  meta[n]=dict(triangles=[count],bounds=bb(geo[n]),material=n)
  info(n,count)
  if 'build' not in args:continue
  o,layout=p.mesh();assert len(o.data.polygons)==count
  write(here/(n+'.layout'),[p.size,layout])
  upload(o,p);bpy.data.objects.remove(o,do_unlink=True)
 bounds=bb(np.concatenate([world(geo[r['mesh']],r) for r in t.rows]))
 info('SUM',name,total,bounds)
 if lane:
  for key in ['100','Turn','End','Gate']:
   sub=[n for n in meta if n.startswith(name+'_'+key)]
   mod=t.modules.setdefault(key,{})
   mod.update(meshes=sub,bounds=bb(np.concatenate([geo[n] for n in sub])),triangles=sum(meta[n]['triangles'][0] for n in sub))
   info('SEG',name,key,mod['triangles'],mod['bounds'])
  total100=t.modules['100']['triangles']+t.modules['Gate']['triangles']
  info('GATED',name,total100)
  if 'build' in args:assert total100<=1500 and t.modules['Turn']['triangles']<=1178 and t.modules['End']['triangles']<=750
 else:
  if 'build' in args:assert total<=8000
 if 'build' in args:
  fit=dict(space='UE cm, +X ahead, +Y starboard. Solids use half extents. Group indices zero based.',groups=t.groups,solids=t.boxes,motion=t.motion,markers=t.marks,parts=meta,modules=t.modules,runtimeLines=t.lines,bounds=bounds,unique=total,placed=total)
  write(out/(name+'.json'),t.rows);write(out/(name+'_fit.json'),fit)
for name,fn in jobs.items():
 if not (name in args or name[:2] in args or 'batch2' in args):continue
 if 'show' in args:
  from proof2 import show
  show(name)
 elif 'audit' in args:
  from audit2 import audit
  audit(name,fn)
 else:build2(name,fn)
info('END 2')
