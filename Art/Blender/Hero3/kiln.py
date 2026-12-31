import dock
scenes=root/'Blender/Scenes'
modules=out/'Modules';modules.mkdir(exist_ok=True)
def load_scene(path):
 global sc,arm,cam
 bpy.ops.wm.open_mainfile(filepath=str(path));sc=bpy.context.scene;cam=sc.camera;arm=bpy.data.objects['Armature'];fab.rig=arm
 sc.render.threads_mode='FIXED';sc.render.threads=5;sc.cycles.samples=5
load_scene(scenes/'Hero3.blend')
dock.setup(arm)
exec(compile((h/'export.py').read_text().split('refresh=job')[0],'export','exec'))
for k in ('Yoke','Sleeves'):print(k,audit(parts[k]),flush=True)
if job=='kit02first':
 import welder
 dock.base('02');welder.mask();welder.chest();dock.finish();light(1.36)
 motion.pose(arm,'Idle',.25);bpy.context.view_layer.update()
 shot('02_First',(40,0,1633),-44,-8,715,719,403,4)
 shot('02_FirstBib',(50,0,1279),-35,3,700,716,630,4)

if job.startswith('mixkit'):exec(compile((h/'mixtures.py').read_text(),'mixtures','exec'))
elif job!='kit02first' and job!='kitbase':
 import importlib
 number=job[3:5];mode=job[5:];tag=number+'_';dst=modules/number;dst.mkdir(exist_ok=True)
 dock.base(number)
 if number=='02':
  stock=parts['Yoke'].copy();stock.data=parts['Yoke'].data.copy()

 design=importlib.import_module({'02':'welder','03':'lookout','04':'duster','05':'loader'}[number])
 design.build();dock.finish()
 exec(compile((h/'stage.py').read_text(),'stage.py','exec'))
 def present():
  motion.pose(arm,'Idle',.25)
  if number=='02':
   f=inspect.getsource(motion.pose).replace("  chain('upperarm'+a", "  if s<0:target=V((97,-224,1106));direction=V((.65,.83,-.32));pole=V((-.85,-1.1,-.45));curl=12\n  chain('upperarm'+a")
   ns=dict(vars(motion));exec(f,ns);ns['pose'](arm,'Idle',.21)
  bpy.context.view_layer.update()
 def front():
  light(1.28);present();floorplane()
  shot(tag+'Figure',(0,0,903),-41,2,570,1254,1888,5)
 if mode=='draft':front()
 else:exec(compile((h/'ship.py').read_text(encoding='utf8'),'ship.py','exec'))
