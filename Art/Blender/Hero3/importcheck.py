# Re-open the delivered interchange files in Blender's FBX importer, in a clean scene.
import sys,os,bpy,json,math,bmesh
from pathlib import Path
h=Path(__file__).resolve().parent;sys.path[:0]=[str(h),str(h.parent/'Hero')];sys.dont_write_bytecode=True
from fabricate import *
bpy.ops.wm.read_factory_settings(use_empty=True)
only_fp=sys.argv[-1]=='importfp'
check=json.loads((out/'RoundTrip.json').read_text()) if only_fp else {};expected=json.loads((out/'Geometry.json').read_text())
for k,lods in expected.items():
 if only_fp and k not in ('FP_Hide','Boiler'):continue
 for i,r in enumerate(lods):
  file=out/k/('SK_'+k+('_LOD'+str(i) if i else '')+'.fbx')
  bpy.ops.import_scene.fbx(filepath=str(file),use_anim=False,use_custom_normals=True,ignore_leaf_bones=False,use_image_search=False)
  arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
  ob=next(o for o in bpy.context.scene.objects if o.type=='MESH')
  bm=bmesh.new();bm.from_mesh(ob.data);islands,negative=signed(bm)
  j=dict(triangles=tris(ob),bones=len(arm.data.bones),flipped=negative,nonmanifold=sum(not e.is_manifold for e in bm.edges),inconsistent=sum(not e.is_contiguous for e in bm.edges),weights=max(len(v.groups) for v in ob.data.vertices),materials=[m.name for m in ob.data.materials],uv=len(ob.data.uv_layers))
  if k in ('Chain','Cup','Rag','Pouch'):
   j['morphs']=[q.name for q in ob.data.shape_keys.key_blocks][1:] if ob.data.shape_keys else []
   if len(j['morphs'])!={'Pouch':1,'Cup':3,'Chain':2,'Rag':5}[k]:print('MISSING MORPH',file.stem,j,flush=True)
  check[file.stem]=j
  if j['triangles']!=r['tris'] or j['bones']!=53 or j['weights']>4 or j['flipped'] or j['nonmanifold'] or j['inconsistent']:print('CHECK',file.stem,j,flush=True)
  bm.free()
  for o in list(bpy.context.scene.objects):bpy.data.objects.remove(o,do_unlink=True)
  bpy.ops.outliner.orphans_purge(do_recursive=True)
(out/'RoundTrip.json').write_text(json.dumps(check,indent=1))
print('PARTS CHECKED',len(check),flush=True)

expected=json.loads((out/'Clips.json').read_text()) if not only_fp else {}
clips=json.loads((out/'MotionRoundTrip.json').read_text()) if only_fp else {}
for label,(length,speed) in expected.items():
 file=out/'Anim'/('A_'+label+'.fbx')
 bpy.context.scene.render.fps=30
 bpy.ops.import_scene.fbx(filepath=str(file),use_anim=True,anim_offset=1,ignore_leaf_bones=False,use_image_search=False)
 arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
 act=arm.animation_data.action
 start,end=act.frame_range[:]
 clips[label]={'bones':len(arm.data.bones),'samples':round(end-start)+1,'expected_samples':length+1,'fps':bpy.context.scene.render.fps}
 for o in list(bpy.context.scene.objects):bpy.data.objects.remove(o,do_unlink=True)
 bpy.ops.outliner.orphans_purge(do_recursive=True)
(out/'MotionRoundTrip.json').write_text(json.dumps(clips,indent=1))
print('MOTION CHECKED',len(clips),[k for k,v in clips.items() if v['samples']!=v['expected_samples'] or v['bones']!=53],flush=True)
