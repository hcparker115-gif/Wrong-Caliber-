"""Blender batch for the eight travellers. Hero scenes and source maps are read only."""
import os,sys,inspect,subprocess,json,bpy,bmesh
from pathlib import Path
sys.dont_write_bytecode=True
home=Path(__file__).resolve().parent;h=home.parent/'Hero3';sys.path[:0]=[str(home),str(h),str(home.parent/'Hero')]
from fabricate import *
import fabricate as fab,hero1_motion as motion
from dock import studset,buckle,weltband,captoe
from mathutils.bvhtree import BVHTree
art=home.parents[1];scenes=art/'Blender/Scenes';out=art/'ExportExtras';proof=art/'Concepts/Extras'
temp=Path(os.environ['TEMP'])/'wc_extras';job=sys.argv[-1]
names=dict(zip('ABCDEFGH','Trader Loader Toll Gunner Pilot Keeper Diver Hermit'.split()))
def labelof(c):return 'EX_'+c+'_'+names[c]
def include(f):exec(compile((home/f).read_text(encoding='utf8'),f,'exec'),globals())
def borrow(f,beg,end,h=h):
 s=(h/f).read_text(encoding='utf8');return s[s.index(beg):s.index(end,s.index(beg))]
exec(borrow('export.py','def send','refresh=job'))
exec(borrow('worker.py','def light','# Keep the existing').replace("'Hero3_'+name","name"))
exec((h/'stage.py').read_text().split('def floorplane():')[1].join(['def floorplane():','']))
def openscene(f):
 global sc,arm,cam
 bpy.ops.wm.open_mainfile(filepath=str(f))
 sc=bpy.context.scene;arm=bpy.data.objects['Armature'];cam=sc.camera;fab.rig=arm
 sc.render.threads_mode='FIXED';sc.render.threads=5;sc.render.fps=30;sc.cycles.use_denoising=True
 sc.cycles.max_bounces=4;sc.render.use_persistent_data=True;sc.cycles.device='CPU'
 bpy.context.preferences.filepaths.save_version=0
def reset():
 arm.animation_data_clear()
 for p in arm.pose.bones:p.matrix_basis=Matrix.Identity(4)
 bpy.context.view_layer.update()
def action(name,frame):
 arm.animation_data_create().action=bpy.data.actions['A_'+name]
 sc.frame_set(int(frame));bpy.context.view_layer.update()
def save(f):
 select(arm);bpy.ops.wm.save_as_mainfile(filepath=str(f),relative_remap=True,compress=True)
def tidy():
 for obj in list(sc.objects):
  if obj.type=='LIGHT' or obj.name.startswith('Shadow catcher'):bpy.data.objects.remove(obj,do_unlink=True)
def persist(name,data):(folder/name).write_text(json.dumps(data,indent=1),encoding='utf8')
include('movement.py')
if job=='library':
 openscene(scenes/'Hero3_03.blend');reset();tidy()
 seed=motion.create();bpy.data.objects.remove(seed,do_unlink=True)
 for n in extra:
  motion.animate(arm,n);send(None,out/'Anim'/('A_'+n+'.fbx'));reset()
 (out/'Clips.json').write_text(json.dumps(CLIPS,indent=1))
 (out/'Skeleton.json').write_text(json.dumps({b.name:b.parent.name if b.parent else None for b in arm.data.bones},indent=1))
 save(temp/'block.blend')
elif job.startswith('reopen'):include('reopen_ex.py')
elif job.startswith('line'):include('lineup.py')
else:
 code,mode=job[0],job[1:];name=labelof(code);folder=out/name;folder.mkdir(exist_ok=True)
 scene_file=scenes/(name+'.blend')
 if mode.startswith('check'):
  openscene(scene_file);person=bpy.data.objects[name];include('quality.py')
 else:
  openscene(temp/'block.blend');reset()
  include('tailoring.py')
  include(code+'.py')
  include('publish.py')
