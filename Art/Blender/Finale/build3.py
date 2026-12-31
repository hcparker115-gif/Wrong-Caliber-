import sys,os
sys.dont_write_bytecode=True
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]
from shop import *
from match_common import clear,args,load,old
import bpy
from metrics2 import *
if 'probe' in args:
 clear()
 for n in 'BW3_Rails BW3_Nose BW3_SidePlough_R BW_Tub BW3_Flank_R BW2_Crane_Bridge2 BW3_Crane_Stop BW_PadArm BW2_Pad BW3_Crawler BW2_Crane_Rail BW3_Crane_Sleeve BW3_Crane_Boom_Tip BW2_Crane_Head BW2_Crane_Hook BW3_Crane_Rod'.split():
  o=load(n,old);v=verts(o);info(n,bb(v))
  if n=='BW3_Rails':
   for x in range(1750,2300,50):
    a=v[(abs(v[:,0]-x)<26)&(v[:,1]>1450)]
    if len(a):info(x,bb(a))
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
 assert uv.max()<=1 and np.isfinite(verts(q)).all()
 tri=verts(q)[np.array([f.vertices[:] for f in q.data.polygons])]
 ab=tri[:,1]-tri[:,0];ac=tri[:,2]-tri[:,0]
 assert np.min(np.linalg.norm(np.cross(ab,ac),axis=1))>1e-5,n
 bpy.data.objects.remove(q,do_unlink=True)
from collections import Counter
import spines3 as sp,motion3 as m
jobs=dict(FG_Viaduct=sp.viaduct,FG_Concertina=sp.concertina,FG_Needle=sp.needle)
if any(v.startswith("FW") or v=="batch3" for v in args):
 import walls3 as wa
 jobs.update(FW_Shutters=wa.shutters,FW_Bandstand=wa.bandstand,FW_Harbour=wa.harbour)
def build(name,fn):
 clear();init(name,0);t.local={};t.spans=[];t.lines=[];fn()
 meta={};geo={};total=0;counts=Counter(r['mesh'] for r in t.rows)
 for key,p in t.parts.items():
  n=p.name;count=sum(len(f)-2 for f in p.faces);total+=count
  geo[n]=np.array([ue(v) for v in p.vertices])
  bounds=bb(geo[n]);local=t.local[key]
  if not local and not n.endswith('_Lens'):
   local=[dict(center=np.mean(bounds,axis=0).round(4).tolist(),half=(np.ptp(bounds,axis=0)/2).round(4).tolist(),yaw=0,pitch=0,roll=0,label='skin')]
  meta[n]=dict(triangles=[count],bounds=bounds,material=n,solidLocal=local,instances=counts[n])
  assert counts[n]>0
  info(n,count,counts[n])
  if 'build' not in args:continue
  o,layout=p.mesh();assert len(o.data.polygons)==count,(n,len(o.data.polygons),count)
  write(here/(n+'.layout'),[p.size,layout]);upload(o,p);bpy.data.objects.remove(o,do_unlink=True)
 fit=dict(space='UE cm, +X bow, +Y starboard, ship origin. Group and row indices start at 0. Solids use half extents. Angles in Unreal degrees.',groups=t.groups,solids=[],motion=t.motion,markers=t.marks,parts=meta,runtimeLines=t.lines,spans=t.spans,instanceCounts=counts,unique=total,placed=sum(counts[n]*v['triangles'][0] for n,v in meta.items()))
 for u,k in [(0,'rest'),(1,'deployed')]:
  rows=m.advance(t.rows,fit,u)
  if u==0:t.rows=rows
  else:fit[k]=rows
  m.anchors(fit,rows,k)
  v=np.concatenate([world(geo[r['mesh']],r) for r in rows])
  fit['bounds' if u==0 else 'deployedBounds']=bb(v)
  info('SUM',name,k,total,bb(v))
 for i,r in enumerate(t.rows):
  for b in meta[r['mesh']]['solidLocal']:
   fit['solids'].append(dict(row=i,center=m.point(r,b['center']),half=(np.array(b['half'])*r['scale']).tolist(),yaw=r['yaw']+b['yaw'],pitch=r['pitch']+b['pitch'],roll=r['roll']+b['roll'],label=b['label']))
 if 'build' in args:
  assert total<=(45000 if name.startswith('FG') else 60000)
  write(out/(name+'.json'),t.rows);write(out/(name+'_fit.json'),fit)
for name,fn in jobs.items():
 if not (name in args or name[:2] in args or 'batch3' in args):continue
 if 'show' in args:
  from proof3 import show
  show(name)
 else:build(name,fn)
info('END 3')

