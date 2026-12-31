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

if job=='kitbindscan':exec(compile((h/'savedcheck.py').read_text(),'savedcheck','exec'))
elif job.startswith('mixkit'):exec(compile((h/'mixtures.py').read_text(),'mixtures','exec'))
elif job!='kit02first' and job!='kitbase':
 import importlib
 number=job[3:5];mode=job[5:];tag=number+'_';dst=modules/number;dst.mkdir(exist_ok=True)
 dock.base(number)
 if number=='02':
  stock=parts['Yoke'].copy();stock.data=parts['Yoke'].data.copy()

 design=importlib.import_module({'02':'welder','03':'lookout','04':'duster','05':'loader'}[number])
 design.build();dock.finish()
 if number=='04':hose.setup(arm,mode in ('all','model','proof','poster','rear'))
 if number=='02':apron.setup(arm,mode in ('model','all','proof','rear','poster','tracks'))
 exec(compile((h/'stage.py').read_text(),'stage.py','exec'))
 def present():
  motion.pose(arm,'Idle',.25)
  if number=='03':
   f=inspect.getsource(motion.pose).replace('Q(Z,-21)@Q(Y,-12)@Q(X,-13)','Q(Z,-3)@Q(Y,-6)@Q(X,-3)').replace('s*198-32','s*152-16').replace('-.42*s if name','0.14*s if name').replace('90+s*3,s*176+56,988+s*14','(86,-202,986) if s<0 else (75,240,1019)').replace('-.38,-s*.65,-.88','-.07,-s*.68,-.85')
   f=f.replace('-.07,-s*.68,-.85','(.0 if s<0 else -.14),(.95 if s<0 else -.78),-.58').replace("rot['hand'+a]=hand","hand=hand@Q(Z,39 if s<0 else -54);rot['hand'+a]=hand")
   ns=dict(vars(motion));exec(f,ns);ns['pose'](arm,'Portrait',0)
  if number=='05':
   f=inspect.getsource(motion.pose).replace("  chain('upperarm'+a","  if s<0:target=V((247,-64,1082));direction=V((.06,1,-.52));pole=V((-.56,-1.2,-.54));curl=13\n  else:target=V((189,80,1016));direction=V((.0,-.51,-.91));pole=V((-.4,1.1,-.52));curl=12\n  chain('upperarm'+a")
   if number=='05':f=f.replace('Q(Y,-3+1.4*sin(phase-.36))','Q(Y,4+1.4*sin(phase-.36))').replace("rot['hand'+a]=hand","hand=hand@Q(Z,112 if s<0 else -71);rot['hand'+a]=hand")
   ns=dict(vars(motion));exec(f,ns);ns['pose'](arm,'Idle',.21)
  if number in ('02','04'):
   f=inspect.getsource(motion.pose).replace("  chain('upperarm'+a", "  if s<0:target=V((97,-224,1106));direction=V((.65,.83,-.32));pole=V((-.85,-1.1,-.45));curl=12\n  chain('upperarm'+a")
   if number=='04':f=f.replace('97,-224,1106','8,-271,1097').replace('.65,.83,-.32','.4,.65,-.97')
   ns=dict(vars(motion));exec(f,ns);ns['pose'](arm,'Idle',.21)
  bpy.context.view_layer.update()
 def front():
  light(1.28);present();floorplane()
  shot(tag+'Figure',(0,-26 if number=='04' else 0,903),-41,2,570,1254,1937 if number=='04' else 1888,5)
 if mode=='draft':front()
 else:exec(compile((h/'ship.py').read_text(encoding='utf8'),'ship.py','exec'))
