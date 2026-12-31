# Serial edition publishing. Share unmodified assets and use the same identifiers
# as the original skeleton. Every design file also opens independently.
sc.render.use_persistent_data=True
def nolights():
 for o in list(sc.objects):
  if o.type=='LIGHT' or o.name.startswith('Shadow catcher'):bpy.data.objects.remove(o,do_unlink=True)
def save():
 light(1.28);present();floorplane()
 shot(None,(0,-26 if number=='04' else 0,903),-41,2,570,1254,1937 if number=='04' else 1888,6)
 sc['preview']='Design '+number+' | F12 for portrait. Select Armature and assign a saved A_ action for motion.'
 sc['modules']=json.dumps(dock.slots)
 select(arm);bpy.context.preferences.filepaths.save_version=0
 file=scenes/('Hero3_'+number+'.blend')
 bpy.ops.wm.save_as_mainfile(filepath=str(file),relative_remap=True,compress=True)
 nolights();dock.cleanpose(arm)
def renders():
 front();nolights()
 light(1.49)
 if mode not in ('touch','trim'):shot(tag+'Portrait',design.portrait[0],*design.portrait[1:3],772,840,design.portrait[3],6)
 nolights();light(1.28)
 # Crop the posed figure at the matching levels of the concept drawing.
 a=radians(-41);b=radians(2)
 right=V((-sin(a),cos(a),0));up=V((-cos(a)*sin(b),-sin(a)*sin(b),cos(b)))
 for j,(u,v,span,rc) in enumerate(design.folds):
  if mode=='trim':continue
  if mode=='touch' and j not in (0,1,2):continue
  c=V((0,0,903))+(right*(u-285)+up*(627-v))*(1888/1254)
  shot(tag+'Fold'+str(j),c,-41,2,442,320,span,4)
 dock.cleanpose(arm)
 for j,(label,center,a,e,span,hide) in enumerate(design.details):
  if mode=='trim' and j!=11:continue
  if mode=='touch' and j not in (6,8,11):continue
  for k,o in parts.items():o.hide_render=k not in sum(dock.slots.values(),[]) or k in hide or k[3:] in hide
  shot(tag+'Detail'+str(j),center,a,e,446,448,span,4)
 (dst/'Crops.json').write_text(json.dumps({'details':[r[0] for r in design.details],'folds':[r[-1] for r in design.folds]}))
 for k,o in parts.items():o.hide_render=k not in sum(dock.slots.values(),[])
 nolights()
def actionsheet():
 dock.cleanpose(arm);nolights()
 for k in list(parts):
  if parts[k].hide_render:parts.pop(k)
 preview=(h/'review.py').read_text().replace("if job=='motion':","if True:").replace("shot('Motion',","shot(tag+'Motion',").replace('2260,2580','1800,2056')
 exec(compile(preview,'review','exec'))
def publish():
 dock.cleanpose(arm)
 report={};files={}
 if number=='02':
  bpy.context.collection.objects.link(stock);stock.name='Yoke';parts['Yoke']=stock
 for name,ob in parts.items():
  if name in dock.sockets:
   files[name]=name+'/SK_'+name+'.fbx'
   continue
  where=modules/'01' if name in ['Yoke','Sleeves'] else dst
  files[name]=where.relative_to(out).as_posix()+'/SK_'+name+'.fbx'
  if name in ['Yoke','Sleeves'] and number!='02':continue
  if mode=='rear' and name not in ('05_LiftingEyes','02_KilnBib'):
   report[name]=json.loads((where/'Geometry.json').read_text())[name]
   continue
  report[name]=[]
  for level,factor in enumerate([1,.50,.20,.07]):
   clone=simplify(ob,factor) if level else ob
   row=audit(clone,level>0)
   if level and row['tris']<.69*factor*report[name][0]['tris']:
    bpy.data.objects.remove(clone,do_unlink=True);clone=simplify(ob,min(.93,factor*1.34));row=audit(clone,True)
   if any(row[k] for k in ('flipped','nonmanifold','zero','badverts','inconsistent','unnormalized','boundary')) or not row['tris'] or row['weights']>4:print('ISSUE',name,level,row,flush=True)
   report[name].append(row)
   if name=='04_AirLine' and level:hose.shape(clone,False)
   if name=='02_SplitApron' and level:apron.setkeys(clone,arm,False)
   send(clone,where/('SK_'+name+('_LOD'+str(level) if level else '')+'.fbx'))
   if level:bpy.data.objects.remove(clone,do_unlink=True)
  print('SENT',name,[i['tris'] for i in report[name]],flush=True)
 if number=='02':
  bpy.data.objects.remove(parts.pop('Yoke'),do_unlink=True)
 base=json.loads((out/'Geometry.json').read_text())
 if number=='02':
  (modules/'01/Geometry.json').write_text(json.dumps({k:report[k] for k in ['Yoke','Sleeves']},indent=1))
  refs={k:v+'/SK_'+v+'.fbx' for k,v in [(q,q) for q in sum(dock.core.values(),[])]}
  for key in ['Yoke','Sleeves']:refs[key]=files[key]
  (modules/'01/Kit.json').write_text(json.dumps(dict(slots=dock.core,files=refs),indent=1))
 if number=='02':files.pop('Yoke')
 base.update(json.loads((modules/'01/Geometry.json').read_text()))
 base.update(report)
 lods=[sum(base[n][j]['tris'] for n in sum(dock.slots.values(),[])) for j in range(4)]
 (dst/'Geometry.json').write_text(json.dumps({k:v for k,v in report.items() if k not in ('Yoke','Sleeves')},indent=1))
 (dst/'Kit.json').write_text(json.dumps(dict(slots=dock.slots,requires=({"04_AirLine":["04_DemandValve","04_AirBank"]} if number=="04" else {}),files=files,sockets=anchors,first_person=[k for k in files if 'FP_' in k],lods=lods),indent=1))
 print('LOD',lods,flush=True)
if mode in ('rear','poster','trim','touch','all','model','proof','tracks'):save()
if mode=='poster':
 front();nolights();dock.cleanpose(arm);light(1.28)
 for j in [2,8]:
  label,center,a,e,span,hide=design.details[j]
  shot(tag+'Detail'+str(j),center,a,e,446,448,span,4)
 nolights();publish()
 exec(compile((h/'checks.py').read_text(),'checks','exec'))
if mode in ('trim','touch','all','proof','plates'):renders()
if mode in ('rear','trim','touch','all','model','fbx'):publish()
if mode in ('rear','trim','touch','all','model','test','fit'):exec(compile((h/'checks.py').read_text(),'checks','exec'))
if mode in ('rear','trim','touch','all','proof','plates','motion'):actionsheet()

if mode=='quick':
 src=(h/'checks.py').read_text()
 exec(compile(src[:src.index("if not job.startswith('mixkit')")],'quick','exec'))
 testset(number,sum(dock.slots.values(),[]),[frames[i] for i in (0,1,3,5,7,9,13,16,19,21,27,30,32)],temp)
if mode=='trace':
 checks=[]
 for clip,(num,_) in CLIPS.items():
  for j in range(num+1):
   motion.pose(arm,clip,j/num);bpy.context.view_layer.update()
   dg=bpy.context.evaluated_depsgraph_get()
   leaf=BVHTree.FromObject(parts['02_SplitApron'],dg);fail={}
   for name in ['02_Lining','Pouch','Glove_l','Glove_r','02_Gauntlets']:
    hit=leaf.overlap(BVHTree.FromObject(parts[name],dg))
    if hit:
     grid=np.array([parts['02_SplitApron'].data.polygons[i].center[:] for i,k in hit])*1000
     fail[name]=[len(hit),grid.min(0).round().tolist(),grid.max(0).round().tolist()]
   if fail:print('APRON',clip,j+1,fail,flush=True)
   checks.append(dict(clip=clip,frame=j+1,contacts=fail))
  print('traced',clip,len(checks),flush=True)
 (dst/'ApronSweep.json').write_text(json.dumps(checks,indent=1))
if mode=='route':
 exec(compile((h/'route.py').read_text(),'route','exec'))

if mode=='chart':exec(compile((h/'angles.py').read_text(),'angles','exec'))
