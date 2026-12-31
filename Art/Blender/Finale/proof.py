from shop import *
from match_common import clear,load,w,args
import random
def worker(loc,angle):
 path=art/'ExportExtras'/'EX_A_Trader'/'SK_EX_A_Trader_LOD1.fbx'
 bpy.ops.object.select_all(action='DESELECT');bpy.ops.import_scene.fbx(filepath=str(path),use_image_search=False,use_anim=False)
 o=next(q for q in bpy.context.selected_objects if q.type=='MESH')
 me=o.data.copy();me.transform(o.matrix_world)
 for q in list(bpy.context.selected_objects):bpy.data.objects.remove(q,do_unlink=True)
 o=bpy.data.objects.new('REFERENCE • 180 cm',me);bpy.context.collection.objects.link(o)
 v=[q.co.z for q in me.vertices];s=1.8/(max(v)-min(v));o.scale=(s,s,s);o.location=V(loc)-Z*min(v)*s;o.rotation_euler.z=radians(angle)
 mat=bpy.data.materials.new('Work suit reference');mat.use_nodes=True;mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.077,.063,.043,1);me.materials.clear();me.materials.append(mat)
 for f in me.polygons:f.material_index=0
def show(name):
 clear();src=name.startswith('FS');w.EXPORT=str(out)
 sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU'
 sc.render.threads_mode='FIXED';sc.render.threads=3
 sc.cycles.samples=4 if 'draft' in args else 6;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
 sc.world=bpy.data.worlds.new('Estuary');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.77,.75,.72,1);bg.inputs[1].default_value=.85
 sc.render.resolution_x=900 if 'draft' in args else 1280
 sc.render.resolution_y=740 if 'draft' in args else 1052
 sc.render.resolution_percentage=100
 data=json.loads((out/(name+'.json')).read_text());objects={}
 for r in data:
  n=r['mesh']
  if n not in objects:
   o=load(n,out)
   o.data.transform(o.matrix_world);o.matrix_world=M.Identity(4);io.apply_maps(o,n);objects[n]=o
   nt=o.data.materials[0].node_tree;bs=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
   if n.endswith('_Lens'):
    bs.inputs['Emission Color'].default_value=(.46,1,.76,1);bs.inputs['Emission Strength'].default_value=3.6
   if src:
    # Only the warm lamp tile has this saturated pale amber value.
    tex=next(x for x in nt.nodes if x.type=='TEX_IMAGE' and 'BaseColor' in x.image.name)
    node=nt.nodes.new('ShaderNodeVectorMath');node.operation='DISTANCE';nt.links.new(tex.outputs[0],node.inputs[0]);node.inputs[1].default_value=(1,.646,.23)
    q=nt.nodes.new('ShaderNodeMath');q.operation='LESS_THAN';q.inputs[1].default_value=.08;nt.links.new(node.outputs['Value'],q.inputs[0]);nt.links.new(q.outputs[0],bs.inputs['Emission Strength']);bs.inputs['Emission Color'].default_value=(3,1.74,.55,1)
  else:
   o=objects[n].copy();bpy.context.collection.objects.link(o)
  o.location=V(ue(r['position']))*.01;o.rotation_euler=(rot('Z',-r['yaw'])@rot('Y',-r['pitch'])@rot('X',r['roll'])).to_euler();o.scale=r['scale']
 bpy.ops.mesh.primitive_plane_add(size=12000 if src else 120,location=(0,0,-.006));g=bpy.context.object
 m=bpy.data.materials.new('Stage');g.data.materials.append(m);m.diffuse_color=(.245,.201,.151,1) if src else (.37,.301,.236,1)
 bpy.ops.object.light_add(type='SUN');sun=bpy.context.object;sun.data.energy=2.42;sun.data.color=(1,.85,.69);sun.data.angle=.24
 sun.rotation_euler=V((.62,-.43,-.87) if src else (.44,.51,-.94)).to_track_quat('-Z','Y').to_euler()
 bpy.ops.object.camera_add();cam=sc.camera=bpy.context.object;cam.data.clip_end=13000;cam.data.clip_start=.05
 def render(label,pos,aim,lens):
  cam.location=pos;cam.rotation_euler=(V(aim)-V(pos)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
  sc.render.filepath=str(review/(name+'_'+label+'.png'))
  print('FIN view',name,label,flush=True);bpy.ops.render.render(write_still=True)
 if not src:
  pos,aim,lens,man={'FN_TideClock':((2.85,-13.85,4.12),(0,0,2.61),55,(-3.04,-1.12,.052)),'FN_LongDraw':((-7.9,-12,4.3),(0,0,1.42),53,(-3.22,-1.48,.052)),'FN_DeadWeight':((-7.7,-14.25,4.35),(0,0,2.65),55,(-1.05,-.77,.052))}[name]
  worker(man,49);render('deck',pos,aim,lens)
 else:
  from views import sourceproof
  sourceproof(name,render,worker,sc)

