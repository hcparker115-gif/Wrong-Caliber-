# Join the pattern pieces once. Keep construction IDs for independent collision tests.
for ob in list(sc.objects):
 if ob not in pieces and ob not in (cam,arm):bpy.data.objects.remove(ob,do_unlink=True)
select(legs)
for ob in pieces:ob.select_set(True)
bpy.ops.object.join()
person=legs;person.name=name;person.data.name=name
assert len(person.data.materials)==2
n=tris(person);print('High',n,flush=True)
def reduce(obj,goal):
 for i in range(3):
  clone=simplify(obj,min(goal/len(obj.data.polygons),.9999))
  result=audit(clone,True)
  if result['tris']>.93*goal or i==2:return clone,result
  goal*=min(1.23,goal/max(result['tris'],1));bpy.data.objects.remove(clone,do_unlink=True)
if n>89400:
 old=person;person,r=reduce(old,88600)
 bpy.data.objects.remove(old,do_unlink=True);person.name=name;person.data.name=name
else:
 select(person);r=audit(person,True)
print('Body',r,flush=True)
assert r['tris']<=90000
def portrait():
 action('Waiting',18)
def resetlights(z):
 tidy();light(z)
def comparisons():
 portrait();resetlights(1.26);floorplane()
 shot(name+'_Figure',(0,-23,963 if code in 'DFGH' else 904),-37,2,585,1272,2050 if code in 'DFGH' else 1956,5)
 resetlights(1.49)
 loc,a,b,w=headview;shot(name+'_Head',loc,a,b,738,734,w,6)
 resetlights(1.1)
 action('Talking',47 if code=='A' else 22)
 hand=arm.pose.bones['hand_l' if code=='C' else 'hand_r'];mid=hand.tail*1000
 if code=='G':mid+=70*(hand.tail-hand.head).normalized()
 shot(name+'_Hands',mid,33 if code=='C' else -20,24,535,454,390 if code=='G' else 290,5)
 action('Waiting',18)
 c,a,b,w=risk;shot(name+'_Fit',c,a,b,535,454,w,5)
 resetlights(1.26)
if mode in ('test','all','render'):comparisons()
if mode in ('all','save'):
 reset();resetlights(1.23)
 sc['job']=name;sc['render_note']='Select Armature and switch actions. Waiting, Leaning and Talking loop at 30 fps.'
 shot(None,(0,-23,904),-37,2,585,1272,1956,6)
 report=[]
 for k,goal in enumerate([0,44500,17950,6250]):
  if k:obj,row=reduce(person,5500 if k==3 and code=='H' else goal)
  else:obj,row=person,r
  assert all(row[i]==0 for i in ('boundary','nonmanifold','badverts','flipped','inconsistent','zero','unnormalized')) and row['weights']<=4,row
  send(obj,folder/('SK_'+name+('_LOD'+str(k) if k else '')+'.fbx'));report.append(row)
  if k:bpy.data.objects.remove(obj,do_unlink=True)
 print('LODS',[v['tris'] for v in report],flush=True)
 dims=[round(p*100,2) for p in person.dimensions]
 persist('Mesh.json',dict(name=name,bind_dimensions_cm=dims,lods=report,materials=[m.name for m in person.data.materials],dye=dye))
 portrait();sc.frame_end=151
 bpy.ops.outliner.orphans_purge(do_recursive=True)
 save(scene_file)
 if mode=='all':include('quality.py')
