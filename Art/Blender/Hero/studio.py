from mesh import *
import rig,sys
sys.path.insert(0,str(HERE.parent))
import match_livery as paint
sc=bpy.context.scene;cache={}
def studio():
 global camera,ground
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=4;sc.cycles.use_denoising=True
 sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=1
 sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
 sc.view_settings.view_transform='AgX'
 world=bpy.data.worlds.new('North light');world.use_nodes=True;sc.world=world
 bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.51,.58,.64,1);bg.inputs[1].default_value=.67
 for p,e,r,col in [((4,-3,5),640,4,(1,.87,.72)),((-3,2,4),720,3,(.84,.92,1)),((2,5,3),310,4,(.84,.89,1))]:
  bpy.ops.object.light_add(type='AREA',location=p);o=bpy.context.object;o.data.energy=e;o.data.shape='DISK';o.data.size=r;o.data.color=col;o.rotation_euler=(V((0,0,1))-V(p)).to_track_quat('-Z','Y').to_euler()
 bpy.ops.object.camera_add();camera=bpy.context.object;camera.data.type='ORTHO';sc.camera=camera
 bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.004));ground=bpy.context.object
 m=bpy.data.materials.new('Studio plaster');m.diffuse_color=(.32,.33,.32,1);ground.data.materials.append(m)
def shot(name,center,angle,elev,w,h,span,samples=4,floor=True):
 ground.hide_render=not floor
 a=radians(angle);e=radians(elev)
 camera.location=V(center)+V((cos(a)*cos(e),sin(a)*cos(e),sin(e)))*9
 camera.rotation_euler=(V(center)-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.ortho_scale=span
 sc.render.resolution_x=w;sc.render.resolution_y=h;sc.cycles.samples=samples
 if name:
  sc.render.filepath=str(PROOF/(name+'.png'));bpy.ops.render.render(write_still=True)
def actor(make,names,loc=(0,0,0),angle=0,clip='Idle',t=0,look=0):
 arm=rig.create();arm.location=loc;arm.rotation_euler.z=radians(angle)
 for n in names:
  if n not in cache:
   o=make(n,arm);cache[n]=o
   # Keep pristine patterns for subsequent costume colours.
   o.hide_render=True;o.hide_set(True)
  o=cache[n].copy();o.data=cache[n].data
  bpy.context.collection.objects.link(o);o.parent=arm;o.modifiers[0].object=arm;o.hide_render=False;o.hide_set(False)
  if look and n not in SLOTS['Face']:
   key=LOOKS[look][0];paint.presets[key]=(key,*LOOKS[look][1].split())
   slot=o.material_slots[0];slot.link='OBJECT';slot.material=o.data.materials[0].copy()
   paint.recoat(slot.material,OUT/n/f'T_{n}_Paint.png',key)
 if clip:rig.pose(arm,clip,t)
 return arm
def clear():
 for o in list(bpy.context.scene.objects):
  if o.type=='MESH' and o!=ground and o not in cache.values():bpy.data.objects.remove(o,do_unlink=True)
  elif o.type=='ARMATURE':
   if any(x.parent==o for x in cache.values()):o.hide_set(True)
   else:bpy.data.objects.remove(o,do_unlink=True)
