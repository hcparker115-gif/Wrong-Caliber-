import sys,os,bpy
from pathlib import Path
sys.dont_write_bytecode=True
h=Path(__file__).resolve().parent;sys.path[:0]=[str(h),str(h.parent/'Hero')]
from fabricate import *
import fabricate as fab,hero1_motion as motion,respirator
from mathutils.bvhtree import BVHTree
job=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.threads_mode='FIXED';sc.render.threads=5;sc.render.fps=30
sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.max_bounces=6;sc.cycles.diffuse_bounces=1;sc.cycles.transmission_bounces=5;sc.cycles.use_denoising=True
sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
world=bpy.data.worlds.new('Dock skylight');world.use_nodes=True;sc.world=world
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.37,.303,.274,1);bg.inputs[1].default_value=.77
sc.view_settings.view_transform='AgX'
bpy.ops.object.camera_add(location=(3,0,0));cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO'
def light(z=1.16):
 for q,e,size,color in [((2.2,-2.6,2.7),276,2,(1,.896,.78)),((1.8,2,1.3),125,1.92,(.82,.9,1)),((-1.7,.53,1.5),105,1.55,(1,.94,.88)),((2,.35,-.13),32,1.36,(1,.85,.73))]:
  bpy.ops.object.light_add(type='AREA',location=V(q)+Z*z);o=bpy.context.object;o.data.energy=e;o.data.shape='RECTANGLE' if e in (125,32) else 'DISK';o.data.size=size if e!=32 else .31;o.data.size_y=size*.30;o.data.color=color;o.rotation_euler=(-V(q)).to_track_quat('-Z','Y').to_euler()
def shot(name,center,angle,el,w,h,span,samples=5):
 center=V(center)*.001;a=radians(angle);b=radians(el);d=V((cos(a)*cos(b),sin(a)*cos(b),sin(b)))
 cam.location=center+4*d;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=span*.001
 sc.render.resolution_x=w;sc.render.resolution_y=h;sc.cycles.samples=samples
 if name:
  sc.render.filepath=str(proof/('Hero3_'+name+'.png'));bpy.ops.render.render(write_still=True)
# Keep the existing skeleton and clip grammar, then clear 01's rigid cup on the relaxed side.
import inspect,linecache
src=inspect.getsource(motion.pose)
src=src.replace("  if name in ('Wave','Point') and s<0:", "  if name in ('Idle','Wave','Point') and s<0:target.y-=77;target.x-=16\n  if name in ('Wave','Point') and s<0:")
src=src.replace('140+180*pulse','140+180*pulse+(62*max(0,1-3*t)**2 if s<0 else 0)')
src=src.replace('  if name in (\'Idle\',\'Wave\',\'Point\') and s<0:',"  if lateral and s<0:target.y-=32\n  if name in ('Idle','Wave','Point') and s<0:")
import sway
motion.sway=sway
import apron
motion.apron=apron
import hose
motion.hose=hose
src+='\n sway.animate(rig,name,t)\n apron.pose(rig,name,t)\n hose.pose(rig,name)\n'
key='<01 hand clearance>';linecache.cache[key]=(len(src),None,src.splitlines(True),key)
exec(compile(src,key,'exec'),vars(motion))
src2=inspect.getsource(motion.animate).replace('  pose(o,name,(frame-1)/(sc.frame_end-1))','  pose(o,name,(frame-1)/(sc.frame_end-1))\n  sway.animate(o,name,(frame-1)/(sc.frame_end-1),True)')
exec(src2,vars(motion))
arm=motion.create();fab.rig=arm
def count():print('total',sum(tris(o) for o in parts.values() if not o.name.startswith('FP_')),flush=True)
if job.startswith(('kit','mixkit')):exec(compile((h/'kiln.py').read_text(encoding='utf8'),'kiln.py','exec'))
elif job in ('elbowtest','armplates'):exec(compile((h/'armproof.py').read_text(),'armproof.py','exec'))
elif job.startswith('head'):
 respirator.build();count();light(1.58)
 shot(job,(32,0,1628),-36,-14,735,920,391,7)
 shot(job+'Front',(27,0,1620),0,0,522,640,420,4)
else:exec(compile((h/'assembly.py').read_text(encoding='utf8'),'assembly.py','exec'))
