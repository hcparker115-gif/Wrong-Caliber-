import hero1_drape as drape,hero1_sculpt as hs
from pathlib import Path
cache=Path(os.environ['TEMP'])
if job=='bake':
 new();pattern.trousers(0);pattern.jacket(0,0)
 grids=drape.panels
 grids['head']=hs.surface(np.arange(96)[None,:]/96,np.linspace(0,1,57)[:,None]).astype('f')
 np.savez_compressed(cache/'wc_worker_grid.npz',**grids)
 print('surfaces',[(n,a.shape) for n,a in grids.items()],flush=True)

import hero1_kit as kit,hero1_glove,hero1_sling
parts=parts[:8]
def make1(n,a):
 new()
 {'Drill':lambda:pattern.trousers(0),'Boiler':lambda:pattern.jacket(0,0),'Ellis':head.worker,'Hide':kit.hand,'Beacon':lambda:gear.Head(0),'Tools':kit.tools,'Mug':kit.mug,'Shift':kit.boots,'FP_Boiler':kit.fp_sleeve,'FP_Hide':hero1_glove.gripping}[n]()
 if n=='Boiler':hero1_sling.measure()
 if n in ('Ellis','Beacon'):
  for p in mesh.vs:
   w=sat((p.z-1.476)/.096);p.z-=.032*w;p.x+=.014*w
   if n=='Ellis':p.y*=1+.04*w
   else:
    pivot=V((.014,0,1.68));p[:]=pivot+Matrix.Rotation(-.118,3,'Y')@(p-pivot)
 o=finish(n,a);o.data.materials.append(material(n))
 if n=='Ellis':reduce(o,.833)
 if n=='FP_Hide' and tris(o)>18000:reduce(o,17500/tris(o))
 print(n,tris(o),flush=True);return o
def worker(clip='Portrait',t=0,angle=0,pos=(0,0,0)):
 return studio.actor(make1,parts,pos,angle,clip,t)
if job.startswith('round'):
 make_studio();a=worker()
 print('whole',sum(tris(o) for o in studio.cache.values()),flush=True)
 shot('Hero1_take'+job[5:],(.005,.011,.884),-42,3.6,536,1280,1.818,10 if job in ("round16","round17") else 5,True)
 if job in ('round16','round17'):shot('Hero1_face_source',(.063,.084,1.595),-38,1.5,900,1024,.411,11,False)

if job=='export':
 make=make1
 build(parts+['FP_Boiler','FP_Hide'],True)
 assert json.loads((OUT/'skeleton.json').read_text())==json.loads((OUT.parent/'skeleton.json').read_text())
 stats=json.loads((OUT/'triangles.json').read_text())
 print('DRESSED',sum(stats[n][0] for n in parts),flush=True)
if job=='verify':
 code=(HERE/'check.py').read_text().split('arm=rig.create()')[0]
 code=code.replace('for n in SIZES.keys():','for n in stats:').replace("p=a.matrix_world@a.pose.bones['foot'+side(s)].head*100","p=planted_toe(a,s)").replace("p.z-9.8","p.z").replace('ankle_offset_cm','toe_offset_cm')
 def planted_toe(a,s):
  # Animation-only FBX has no bind mesh. Recover the roll from two joint centres.
  toe=a.matrix_world@a.pose.bones['ball'+side(s)].head
  ankle=a.matrix_world@a.pose.bones['foot'+side(s)].head;d=toe-ankle
  pitch=atan2(-d.z,hypot(d.x,d.y))-atan2(.06,.12)
  return ankle*100+Quaternion(Y,pitch)@V((17.6,0,-9.8))
 exec(compile(code,'hero_checks','exec'))
 arm=rig.create();objects={n:make1(n,arm) for n in parts}
 report['overlap']={}
 for clip in [*CLIPS,'Portrait']:
  peak={}
  for t in (0,.167,.33,.5,.67,.83,1):
   rig.pose(arm,clip,t);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
   trees={n:BVHTree.FromObject(o,dg) for n,o in objects.items()}
   for x,y in [('Ellis','Beacon'),('Drill','Shift'),('Boiler','Tools'),('Boiler','Hide'),('Hide','Tools'),('Hide','Beacon'),('Hide','Drill'),('Mug','Drill'),('Mug','Tools'),('Hide','Ellis')]:
    key=x+'/'+y;peak[key]=max(peak.get(key,0),len(trees[x].overlap(trees[y])))
   if clip=='Portrait':break
  report['overlap'][clip]=peak;print(clip,peak,flush=True)
 report['dressed']=sum(stats[n][0] for n in parts)
 (OUT/'checks.json').write_text(json.dumps(report,indent=1))
 print(report['contact'],report['dressed'],flush=True)
 assert report['dressed']<=60000
if job=='feet':
 a=motion.create()
 for n in ('Walk','Run'):
  frames,speed=CLIPS[n]
  for j in range(frames):
   f=(j/frames+.25)%1
   if f>=(.335 if n=='Run' else .5):continue
   motion.pose(a,n,j/frames);bpy.context.view_layer.update()
   b=a.pose.bones['foot_l'];m=b.matrix@b.bone.matrix_local.inverted()
   p=m@V((.176,.113,0))*100
   print(n,j,round(f,3),[round(v,2) for v in (p.x+speed*f*frames/30,p.y,p.z)],flush=True)
if job=='motionproof' or job=='poses':
 make_studio()
 for clip in (['Idle','Walk','Run'] if job=='motionproof' else ['Carry','Drive','Ladder','LongGun','Pistol','Reload','Crouch','Push','Drone','Sit','Bitten','Fall','Wave','Point','StrafeL','StrafeR']):
  for j,t in enumerate((.0,.125,.25,.375,.5) if job=='motionproof' else (.1,.45,.73)):
   step=1.09 if job=='motionproof' else 1.28
   worker(clip,t,[53,78,75,40,-26][j],(0,step*(j-(2 if job=='motionproof' else 1)),0))
  if job=='motionproof':
   shot('Hero1_'+clip,(0,0,.91),0,4,2050,794,5.41,4)
  else:
   shot('Hero1_Check_'+clip,(0,0,.88),0,3,1000,484,4.28,2)
  clear()
if job in ('proof','gallery'):
 make_studio()
 a=worker()
 shot('Hero1_Head',(.064,.084,1.595),-31,-1,1152,1240,.49,12,False)
 shot('Hero1_Waist',(.044,-.045,1.038),-40,3,950,1240,.965,8,False)
 clear()
 a=worker('Idle',.19)
 if job=='proof':shot('Hero1_Hands',(.063,-.275,.865),-73,8,866,1024,.387,8,False)
 shot('Hero1_Boots',(.017,0,.196),-32,11,1120,805,.653,9)
 clear()
 for j,angle in enumerate((0,38,176)):worker('Idle',.19,angle,(0,.81*(j-1),0))
 shot('Hero1_Turnaround',(0,0,.914),0,2,1840,1550,2.39,7)
 clear()
 for j,angle in enumerate((0,46,89)):studio.actor(make1,['Boiler','Ellis'],(0,.33*(j-1),0),angle,None)
 shot('Hero1_Jaw',(0,0,1.621),0,2,1880,812,1.05,8,False)
 clear()
if job=='scene':
 make_studio()
 a=motion.create()
 for n in parts:make1(n,a)
 for name in ['Idle','Walk','Run']:
  act=motion.animate(a,name);a.animation_data_clear()
 motion.pose(a,'Portrait',0);bpy.context.view_layer.update()
 shot(None,(.005,.011,.884),-42,3.6,804,1920,1.818,12,True)
 sc.render.filepath='//Hero1_Beauty.png';sc.frame_end=91
 bpy.context.preferences.filepaths.save_version=0
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active;space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False
   space.shading.type='SOLID';space.shading.color_type='TEXTURE'
 for im in bpy.data.images:
  if im.source=='FILE':im.filepath=bpy.path.relpath(im.filepath,start=str(PROOF))
 bpy.ops.wm.save_as_mainfile(filepath=str(PROOF/'Hero1.blend'),relative_remap=False)
 bpy.ops.wm.open_mainfile(filepath=str(PROOF/'Hero1.blend'),load_ui=False)
 missing=[i.filepath for i in bpy.data.images if i.source=='FILE' and i.filepath and not Path(bpy.path.abspath(i.filepath)).is_file()]
 assert not missing,missing
 assert len(bpy.data.actions)==3
 print('SCENE VALID',len(bpy.data.actions),flush=True)
if job=='before':
 studio.studio()
 worker('Idle',0,-18)
 shot('Hero1_Neutral',(0,0,.92),0,5,480,1060,3.86*1060/1920,5)
if job=='fp':
 code=(HERE/'gripproof.py').read_text().replace('from studio import *','from studio import actor').replace('studio()','make_studio()').replace('range(4)','range(2)').replace('actor(make,[SLOTS[\'Sleeve\'][i],SLOTS[\'Grip\'][i]]',"actor(make1,['FP_Boiler','FP_Hide']").replace("shot('FirstPerson',(0,0,.24),0,23,1650,1030,2.08,4,False)","shot('Hero1_FP',(0,0,.485),0,23,1680,660,2.0,6,False)")
 exec(compile(code,'hero1_grip','exec'))

if job=='fit':
 make_studio()
 a=worker('Idle',.31)
 shot('Hero1_fit',(0,0,.91),-9,1,542,1260,1.93,4,False)
 shot('Hero1_back',(0,0,1.17),161,8,580,745,.996,4,False)
 clear()
 for j,t in enumerate((.0,.125,.25,.375)):
  worker('Run',t,65,(0,1.1*(j-1.5),0))
 shot('Hero1_stride',(0,0,.88),0,4,1380,610,4.52,3)
if job=='ground':
 a=motion.create();boot=make1('Shift',a)
 result={}
 for n in ('Idle','Walk','Run'):
  frames,speed=CLIPS[n]
  contact=[];heights=[]
  for j in range(frames):
   motion.pose(a,n,j/frames);bpy.context.view_layer.update()
   me=boot.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
   pts=np.array([list(v.co) for v in me.vertices])*100
   heights.append(float(pts[:,2].min()))
   for k,s in enumerate(signs):
    f=(j/frames+(.5 if s<0 else 0)+.25)%1
    if n=='Idle' or f<(.335 if n=='Run' else .5):
     contact.append(float(pts[k*len(pts)//2:(k+1)*len(pts)//2,2].min()))
  result[n]={'stance_cm':[min(contact),max(contact)],'floor_cm':[min(heights),max(heights)]}
 (OUT/'floor.json').write_text(json.dumps(result,indent=1))
 print(result,flush=True)

if job=='glove':
 make_studio()
 a=worker('Idle',.19)
 print('DRESSED',sum(tris(o) for o in studio.cache.values()),flush=True)
 shot('Hero1_handtest',(.063,-.26,.875),-78,8,660,760,.389,5,False)
 clear()
 for j,angle in enumerate((88,-85)):
  p=Matrix.Rotation(radians(angle),3,'Z')@V((.07,-.35,.835))
  actor=studio.actor(make1,['Hide'],V((0,(j-.5)*.245,.835))-p,angle,None)
 shot('Hero1_glovetest',(0,0,.835),0,0,874,516,.488,4,False)

if job=='hands':
 make_studio()
 a=worker('Idle',.19)
 shot('Hero1_Hands',(.063,-.275,.865),-73,8,866,1024,.387,8,False)
 clear()
 for j,(angle,clip,t) in enumerate(((90,'Idle',.2),(-90,'Idle',.2),(35,'Run',.18),(132,'Point',.48))):
  a=studio.actor(make1,['Hide'],(0,0,0),0,clip,t)
  o=next(k for k in a.children if not k.hide_render)
  o.data=o.data.copy();bm=bmesh.new();bm.from_mesh(o.data)
  bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.y>0],context='VERTS');bm.to_mesh(o.data);bm.free()
  bpy.context.view_layer.update();bone=a.pose.bones['hand_r'];align=(bone.matrix@bone.bone.matrix_local.inverted()).to_quaternion().inverted()
  rot=Quaternion(Z,radians(angle))@align
  a.rotation_mode='QUATERNION';a.rotation_quaternion=rot;a.location=V((0,(j-1.5)*.196,.087))-rot@bone.head
 shot('Hero1_HandStudy',(0,0,.017),0,6,1820,621,.79,8,False)

if job=='sweep':
 from mathutils.bvhtree import BVHTree
 a=motion.create();items={n:make1(n,a) for n in ('Drill','Boiler','Hide','Tools','Mug','Shift')}
 audit={}
 for clip in [*CLIPS,'Portrait']:
  total=CLIPS.get(clip,(1,0))[0];result={}
  # All looping end frames duplicate their starts. Fall has a unique terminal pose.
  for frame in range(total+int(clip=='Fall')):
   motion.pose(a,clip,frame/total);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
   trees={n:BVHTree.FromObject(obj,dg) for n,obj in items.items() if n not in ('Shift','Boiler')}
   for x,y in [('Hide','Tools'),('Hide','Drill'),('Mug','Drill')]:
    hits=len(trees[x].overlap(trees[y]))
    if hits:result.setdefault(x+'/'+y,{})[frame]=hits
   if clip=='Portrait':
    me=items['Shift'].evaluated_get(dg).data;sole=np.array([v.co[:] for v in me.vertices])
    print('Portrait sole heights cm',[100*float(v[:,2].min()) for v in np.array_split(sole,2)],flush=True)
  print(clip,[(k,len(v),max(v.values())) for k,v in result.items()],flush=True)
  audit[clip]=result
 (OUT/'gear-contact.json').write_text(json.dumps(audit,indent=1))

if job in ('hair','hairdraft','crop'):
 make_studio();draft=job=='hairdraft'
 for j,angle in enumerate([0,42,91,153]):
  studio.actor(make1,['Boiler','Ellis'],(0,.305*(j-1.5),0),angle,None)
 shot('Hero1_HairDraft' if draft else 'Hero1_Hair',(0,0,1.643),0,4,1470 if draft else 2340,443 if draft else 730,1.25,4 if draft else 9,False)
 clear()
 if job=='crop':
  # Check wrists and shoulder deformation in the compact, extended and overhead poses.
  for j,(clip,t,ang) in enumerate([('LongGun',.2,51),('Reload',.5,35),('Carry',.19,50),('Drive',.23,70),('Ladder',.28,47)]):
   worker(clip,t,ang,(0,(j-2)*.95,0))
  shot('Hero1_Reach',(0,.1,.94),0,4,2020,842,4.79,3)
  clear()
 if job=='hair':
  for j,angle in enumerate([0,46,89]):studio.actor(make1,['Boiler','Ellis'],(0,.33*(j-1),0),angle,None)
  shot('Hero1_Jaw',(0,0,1.621),0,2,1880,812,1.05,8,False)
  clear()
  worker()
  shot('Hero1_Head',(.064,.084,1.595),-31,-1,1152,1240,.49,11,False)

if job=='angles':
 make_studio();worker()
 shot('Hero1_Waist',(.044,-.045,1.038),-40,3,950,1240,.965,6,False)
 clear()
 for j,angle in enumerate((0,38,176)):worker('Idle',.19,angle,(0,.81*(j-1),0))
 shot('Hero1_Turnaround',(0,0,.914),0,2,1840,1550,2.39,5)

if job.startswith('pass'):
 make_studio();worker()
 shot('Hero1_take'+job[4:],(.005,.011,.884),-42,3.6,375,896,1.818,3,True)
 if job in ('pass8','pass9'):
  shot('Hero1_face_'+job[4:],(.063,.084,1.595),-38,1.5,530,603,.411,5,False)
