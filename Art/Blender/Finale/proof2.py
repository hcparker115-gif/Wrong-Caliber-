"""Photograph the reimported FBXs. The crew, ammunition, flexible connections and context are review-only."""
from shop import *
from match_common import clear,load,w,args,old
from proof import worker
from views import dye
def pose(o,r):
 o.location=V(ue(r['position']))*.01;o.rotation_euler=(rot('Z',-r['yaw'])@rot('Y',-r['pitch'])@rot('X',r['roll'])).to_euler();o.scale=r['scale']
def render(name,sc,cam,label,eye,look,lens):
 cam.location=eye;cam.rotation_euler=(V(look)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 sc.render.filepath=str(review/(name+'_'+label+'.png'));print('VIEW',name,label,flush=True)
 bpy.ops.render.render(write_still=True)
def wire(points,r,mat):
 d=bpy.data.curves.new('Runtime guide','CURVE');d.dimensions='3D';d.resolution_u=8;d.bevel_depth=r/100;d.bevel_resolution=2
 s=d.splines.new('BEZIER');s.bezier_points.add(len(points)-1)
 for p,q in zip(s.bezier_points,points):
  p.co=V(ue(q))*.01;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
 ob=bpy.data.objects.new('Runtime guide',d);bpy.context.collection.objects.link(ob);d.materials.append(mat)
 return ob
def roundmesh():
 init('Scale',0);piece('Brass',size=512)
 turned(B,zero,[(0,2.9),(.6,2.9),(.7,2.54),(1,2.54),(1.23,2.78),(6.4,2.6),(7.1,2),(8,2),(8.55,1.92),(10,1.46),(11.3,.63),(11.6,.1)],'Z',24)
 o,_=t.part.mesh();me=o.data;me.materials.clear();me.materials.append(dye('Cartridge',(.51,.28,.072),.79));me.materials.append(dye('Spun nose',(.31,.118,.043),.68))
 for f in me.polygons:
  if f.center.z>.08:f.material_index=1
 bpy.data.objects.remove(o,do_unlink=True)
 return me
def show(name):
 clear();w.EXPORT=str(out);sc=bpy.context.scene
 sc.render.engine='CYCLES';sc.render.threads_mode='FIXED';sc.render.threads=3
 sc.cycles.samples=3 if 'draft' in args else 7;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3;sc.cycles.device='CPU'
 sc.view_settings.look='AgX - Medium High Contrast'
 sc.world=bpy.data.worlds.new('Cloud');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.76,.76,.79,1);bg.inputs[1].default_value=.84
 sc.render.resolution_x=780 if 'draft' in args else 1240;sc.render.resolution_y=632 if 'draft' in args else 1004;sc.render.resolution_percentage=100
 rows=json.loads((out/(name+'.json')).read_text());fit=json.loads((out/(name+'_fit.json')).read_text());obs=[];lane=name.startswith('FL')
 for row in rows:
  n=row['mesh'];o=load(n,out);o.data.transform(o.matrix_world);o.matrix_world=M.Identity(4);io.apply_maps(o,n);obs.append(o);pose(o,row)
  if n.endswith('_Lens'):
   bs=next(x for x in o.data.materials[0].node_tree.nodes if x.type=='BSDF_PRINCIPLED')
   bs.inputs['Emission Color'].default_value=(.44,1,.76,1);bs.inputs['Emission Strength'].default_value=4.1
   if '_Gate_' in n and '_B_Lens' not in n:o.hide_render=True
 bpy.ops.mesh.primitive_plane_add(size=240,location=(0,0,-.004 if lane else -3.4845))
 ground=bpy.context.object;ground.data.materials.append(dye('Test floor',(.32,.263,.207)))
 bpy.ops.object.light_add(type='SUN');sun=bpy.context.object;sun.data.energy=2.35;sun.data.color=(1,.85,.68);sun.data.angle=.22
 sun.rotation_euler=V((.62,-.49,-.91) if lane else (.5,.54,-.81)).to_track_quat('-Z','Y').to_euler()
 bpy.ops.object.camera_add();cam=sc.camera=bpy.context.object;cam.data.clip_end=1000;cam.data.clip_start=.025
 if lane:
  # One more bare cell precedes the gated cell.
  for i in fit['groups']['100']:
   q=obs[i].copy();bpy.context.collection.objects.link(q);q.location.x-=1
  mat=dye('Service line',(.022,.021,.019))
  for l in fit['runtimeLines']:wire([l['start'],*l.get('via',[]),l['end']],l['radius'],mat)
  me=roundmesh();rack='Rack' in name;board='Board' in name
  def case(pos):
   q=bpy.data.objects.new('Transit example',me);bpy.context.collection.objects.link(q);q.location=V(ue(pos))*.01
   if rack:q.rotation_euler.x=pi
  for i,d in enumerate([-22,0,22]):
   z=(44+27*i if board else 44)+(-.3 if rack else 1.2)
   for x in range(-136,50,24 if board else 43):
    if x== -7:continue
    case((x+3*i,d,z))
   for j in range(1,4 if i<2 else 3):
    a=j*pi/8;case((50+(50-d)*sin(a),50-(50-d)*cos(a),z))
   case((100-d,73,z))
  worker((-1.73,-.61,.002),-19)
  render(name,sc,cam,'run',(-3.25,5.1,3.5 if not rack else 2.16),(-.24,-.24,.68 if not board else .79),57)
  if 'single' not in args:
   bpy.context.scene.objects.get('REFERENCE • 180 cm').hide_render=True
   render(name,sc,cam,'pick',(.91,1.86,1.21 if not rack else .69),(-.05,0,.65 if board else .46),52 if board else 58)
 else:
  from podshot import shoot
  shoot(name,sc,cam,rows,fit,obs,ground,render,pose,wire)

