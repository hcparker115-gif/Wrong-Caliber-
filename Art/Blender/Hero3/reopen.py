# Re-open the delivered interchange files in Blender's FBX importer, in a clean scene.
import sys,os,bpy,json,math,bmesh
from pathlib import Path
h=Path(__file__).resolve().parent;sys.path[:0]=[str(h),str(h.parent/'Hero')];sys.dont_write_bytecode=True
from fabricate import *
bpy.ops.wm.read_factory_settings(use_empty=True)
check={};expected={};source={};bones0=None
for src in sorted((out/'Modules').glob('0?/Geometry.json')):
 for k,lods in json.loads(src.read_text()).items():
  expected[k]=lods
  source[k]=src.parent
if sys.argv[-1]=='moduleupdate':
 check=json.loads((out/'Modules/RoundTrip.json').read_text())
 assert len(check)==4*len(expected) and all(v['ok'] for v in check.values())
for k,lods in expected.items():
 if sys.argv[-1]=='moduleupdate' and k not in ('05_LiftingEyes','02_KilnBib','Yoke'):continue
 for i,r in enumerate(lods):
  file=source[k]/('SK_'+k+('_LOD'+str(i) if i else '')+'.fbx')
  bpy.ops.import_scene.fbx(filepath=str(file),use_anim=False,use_custom_normals=True,ignore_leaf_bones=False,use_image_search=False)
  arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
  ob=next(o for o in bpy.context.scene.objects if o.type=='MESH')
  bm=bmesh.new();bm.from_mesh(ob.data);islands,negative=signed(bm)
  j=dict(triangles=tris(ob),bones=len(arm.data.bones),flipped=negative,nonmanifold=sum(not e.is_manifold for e in bm.edges),inconsistent=sum(not e.is_contiguous for e in bm.edges),weights=max(len(v.groups) for v in ob.data.vertices),materials=[m.name for m in ob.data.materials],uv=len(ob.data.uv_layers))
  bones=sorted((b.name,b.parent.name if b.parent else None) for b in arm.data.bones)
  if bones0 is None:bones0=bones
  j['hierarchy_matches']=bones==bones0
  j['empty_weights']=sum(not len(v.groups) for v in ob.data.vertices)
  j['ok']=j['triangles']==r['tris'] and j['bones']==53 and j['weights']<=4 and not any(j[x] for x in ['empty_weights','flipped','nonmanifold','inconsistent']) and j['hierarchy_matches'] and bool(j['uv']) and len(j['materials'])==(3 if k=='05_PitLamp' else 1)
  if k in ('02_SplitApron','04_AirLine'):
   j['targets']=[q.name for q in ob.data.shape_keys.key_blocks][1:] if ob.data.shape_keys else []
   j['ok'] &= j['targets']==json.loads((source[k]/('ApronCurves.json' if k=='02_SplitApron' else 'HoseCurves.json')).read_text())['channels']
  check[file.stem]=j
  if not j['ok']:print('CHECK',file.stem,j,flush=True)
  bm.free()
  for o in list(bpy.context.scene.objects):bpy.data.objects.remove(o,do_unlink=True)
  bpy.ops.outliner.orphans_purge(do_recursive=True)
(out/'Modules/RoundTrip.json').write_text(json.dumps(check,indent=1))
print('MODULES CHECKED',len(check),'FAILED',sum(not x['ok'] for x in check.values()),flush=True)
