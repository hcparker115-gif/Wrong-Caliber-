import sys,os
sys.dont_write_bytecode=True
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]
from shop import *
from match_common import clear,args
import power
from mathutils import Matrix
import bpy
jobs=dict(FN_TideClock=power.tide,FN_LongDraw=power.draw,FN_DeadWeight=power.weight)
if (here/'source.py').exists():
 import source
 jobs.update(FS_Wheel=source.wheel,FS_Hall=source.hall,FS_Plumb=source.plumb)
def info(*a):print('FIN',*a,flush=True)
def verts(o):return np.array([ue((o.matrix_world@v.co)*100) for v in o.data.vertices])
def bb(v):return [[round(float(x),3) for x in f(v,axis=0)] for f in (np.min,np.max)]
def world(v,r):
 m=rot('Z',-r['yaw'])@rot('Y',-r['pitch'])@rot('X',r['roll'])
 return ((v*[1,-1,1]*r['scale'])@np.array(m).T)*[1,-1,1]+r['position']
def export(o,path,n):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,mesh_smooth_type='FACE',use_tspace=True,apply_scale_options='FBX_SCALE_ALL',bake_anim=False)
 bpy.ops.object.select_all(action='DESELECT');bpy.ops.import_scene.fbx(filepath=str(path),use_image_search=False)
 q,=bpy.context.selected_objects
 assert q.location.length<.0001 and len(q.data.materials)==1 and q.data.materials[0].name.startswith('M_'+n)
 assert len(q.data.uv_layers)==1 and len(q.data.polygons)==len(o.data.polygons)
 assert np.max(np.abs(np.array(bb(verts(q)))-bb(verts(o))))<.04
 uv=np.empty(2*len(q.data.loops),np.float32);q.data.uv_layers.active.data.foreach_get('uv',uv)
 assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
 bpy.data.objects.remove(q,do_unlink=True)
def write(path,obj):path.write_text(json.dumps(obj,indent=2)+'\n',encoding='utf8')
def build(name,fn):
 clear();src=name.startswith('FS');records={};settings={};geo={}
 raw=h.turned
 def lturn(k,p,profile,ax='Z',n=20,loop=False):raw(k,p,profile,ax,min(n,max(5,round(n*[1,.64,.35][t.lod]))),loop)
 import shop
 h.turned=shop.turned=lturn
 fn.__globals__['turned']=lturn
 if src:
  for l in (2,1):
   init(name,l);fn()
   for p in t.parts.values():settings.setdefault(p.name,{}).update(p.charts)
 for lod in range(3 if src else 1):
  init(name,lod);fn()
  if not lod:
   fit=dict(space='UE cm. Solids in root space at rest, half extents. Group indices zero based.',groups=t.groups,solids=t.boxes,motion=t.motion,drops=t.drops,markers=t.marks,parts=records)
   rows=t.rows
  else:assert rows==t.rows
  for p in t.parts.values():
   n=p.name;count=sum(len(f)-2 for f in p.faces)
   if not lod:
    geo[n]=np.array([ue(v) for v in p.vertices])
    records[n]=dict(triangles=[],bounds=bb(geo[n]),material=n)
    settings.setdefault(n,{}).update(p.charts)
   data=records[n]
   if lod and data['triangles'][0]<=120 and count>=data['triangles'][-1]:continue
   data['triangles'].append(count)
   info(n,lod,count)
   if 'build' not in args:continue
   p.charts=settings[n];o,layout=p.mesh()
   assert len(o.data.polygons)==count
   folder=out/n;folder.mkdir(exist_ok=True)
   if not lod:write(here/(n+'.layout'),[p.size,layout])
   export(o,folder/('SM_'+n+('_LOD'+str(lod) if lod else '')+'.fbx'),n)
   bpy.data.objects.remove(o,do_unlink=True)
  if lod:continue
  fit['bounds']=bb(np.concatenate([world(geo[r['mesh']],r) for r in rows]))
  fit['unique']=sum(v['triangles'][0] for v in records.values())
  fit['placed']=sum(records[r['mesh']]['triangles'][0] for r in rows)
  info(name,fit['unique'],fit['placed'],fit['bounds'])
  if 'build' in args:
   lo,hi=fit['bounds']
   assert lo[2]>=-.002 and hi[2]<=dict(FS_Wheel=11200.1,FS_Hall=4600.1,FS_Plumb=13800.1).get(name,560)
   if not src:assert max(-lo[0],hi[0])<=430 and max(-lo[1],hi[1])<=190
   if name=='FS_Hall':assert hi[1]-lo[1]==18400
  if 'build' in args:assert (fit['unique']<=120000 if src else fit['placed']<=25000)
 h.turned=shop.turned=fn.__globals__['turned']=raw
 if 'build' in args:
  write(out/(name+'.json'),rows);write(out/(name+'_fit.json'),fit)
for name,fn in jobs.items():
 if name in args or name[:2] in args or 'all' in args:
  if 'trial' in args:
   from trial import trial
   trial(name,fn)
  elif 'show' in args:
   from proof import show
   show(name)
  else:build(name,fn)
info('END')
