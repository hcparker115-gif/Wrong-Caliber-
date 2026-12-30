import bpy,sys,json,os,time
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mesh import *
import clothes,faces,rig,gloves
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.fps=30;sc.unit_settings.system='METRIC';sc.render.threads_mode='FIXED';sc.render.threads=5
job=sys.argv[-1]
def material(n):
 m=bpy.data.materials.new('M_'+n);m.use_nodes=True
 tree=m.node_tree;nodes=tree.nodes;link=tree.links.new;shader=next(k for k in nodes if k.type=='BSDF_PRINCIPLED')
 for i,k in enumerate(('BaseColor','Roughness','Metallic','Normal','Paint')):
  node=nodes.new('ShaderNodeTexImage');node.name=k;node.location=(-725,300-i*300)
  node.image=bpy.data.images.load(str(OUT/n/f'T_{n}_{k}.png'),check_existing=True)
  if i:node.image.colorspace_settings.name='Non-Color'
  if i==4:continue
  if i==3:
   normal=nodes.new('ShaderNodeNormalMap');normal.location=(-290,-470);link(node.outputs[0],normal.inputs['Color']);link(normal.outputs[0],shader.inputs['Normal'])
  else:link(node.outputs[0],shader.inputs[['Base Color','Roughness','Metallic'][i]])
 return m
def make(n,arm):
 new()
 k,i=next((k,items.index(n)) for k,items in SLOTS.items() if n in items)
 if k=='Base':clothes.trousers(i)
 elif k=='Face':faces.face_model(i)
 elif k in ('Body','BodyWide'):clothes.jacket(i,k=='BodyWide')
 elif k=='Hands':gloves.gloves(i)
 elif k in ('Sleeve','Grip'):gloves.first_person(i,k=='Sleeve')
 else:
  import gear
  getattr(gear,k)(i)
 o=finish(n,arm);o.data.materials.append(material(n))
 return o
def export(path,arm,o=None):
 select(arm)
 if o:o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'ARMATURE','MESH'},use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,apply_scale_options='FBX_SCALE_ALL',add_leaf_bones=False,use_armature_deform_only=True,axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',bake_anim=o is None,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_step=1,bake_anim_simplify_factor=0)
def reduce(o,f):
 select(o);mod=o.modifiers.new('Distance','DECIMATE');mod.ratio=f;bpy.ops.object.modifier_move_to_index(modifier=mod.name,index=0);bpy.ops.object.modifier_apply(modifier=mod.name)
 bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4);bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL',lock_active=False)
def verify(o):
 assert len(o.data.materials)==1 and len(o.data.uv_layers)==1
 assert all(0<len(v.groups)<=4 and abs(sum(g.weight for g in v.groups)-1)<.0001 for v in o.data.vertices),o.name
def build(names,animations):
 arm=rig.create();stats={}
 for n in names:
  o=make(n,arm);verify(o)
  if n.startswith('FP_') and tris(o)>18000:reduce(o,17500/tris(o))
  verify(o);a=tris(o);export(OUT/n/f'SK_{n}.fbx',arm,o)
  reduce(o,.383 if n in SLOTS['Grip'] else .35);verify(o);stats[n]=[a,tris(o)]
  export(OUT/n/f'SK_{n}_LOD1.fbx',arm,o)
  print('PART',n,stats[n],flush=True);bpy.data.objects.remove(o,do_unlink=True)
 if animations:
  (OUT/'Anim').mkdir(exist_ok=True)
  for name in CLIPS:
   act=rig.animate(arm,name);export(OUT/'Anim'/f'A_{name}.fbx',arm)
   arm.animation_data_clear()
  (OUT/'skeleton.json').write_text(json.dumps({n:[list(p),list(q),b] for n,(p,q,b) in rig.bones.items()},indent=1))
 file=OUT/'triangles.json'
 merged=json.loads(file.read_text()) if file.exists() else {};merged.update(stats);file.write_text(json.dumps(merged,indent=1))
primary=sum([SLOTS[k] for k in ('Base','Face','Body','BodyWide','Sleeve','Hands','Grip')],[])
if job=='core':build(primary,True)
elif job=='build':build(SIZES,True)
elif job=='rest':build([n for n in SIZES if n not in primary],False)
elif job=='motion':build([],True)
elif job.startswith('parts='):build(job.split('=')[1].split(','),False)
else:exec(compile((HERE/(('proof' if job in ('sheets','poses') else job)+'.py')).read_text(),job,'exec'))
