"""Classify buried joins separately from crossings between unrelated pieces.
The tests use evaluated skinned surfaces including all gear curves."""
import shutil,subprocess
frames=json.loads((out/'Contacts.json').read_text())
dock.cleanpose(arm)
def testset(code,live,frames,dst):
 stage=temp/('deck'+code);stage.mkdir(exist_ok=True)
 core=(h/'probe.py').read_text().split('def core():')[1].split('core()')[0]
 ns=dict(globals());exec('def emitters():'+core,ns);ns['emitters']()
 live=list(live);probe=parts.pop('InternalEmission')
 meshes=[parts[k] for k in live]+[probe];ix=[];v=0
 for ob in meshes:
  me=ob.data;f=np.empty(len(me.polygons)*3,'i');me.polygons.foreach_get('vertices',f)
  ix.append(f.reshape((-1,3))+v);v+=len(me.vertices)
 tri=np.concatenate(ix);tri.astype('i').tofile(stage/'tris.dat')
 rows=[]
 for j,fr in enumerate(frames):
  if fr['clip']=='Bind':dock.cleanpose(arm)
  else:motion.pose(arm,fr['clip'],(fr['frame']-1)/CLIPS[fr['clip']][0])
  bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  verts=[];trees={};boxes={}
  for k,o in zip(live+['InternalEmission'],meshes):
   obj=o.evaluated_get(dg);m=obj.data;vv=np.empty(3*len(m.vertices),'f')
   m.vertices.foreach_get('co',vv);vv=vv.reshape((-1,3));verts.append(vv*1000)
   boxes[k]=(vv.min(0),vv.max(0))
  def check(a,b):
   if a not in boxes or b not in boxes:return 0
   if np.any(boxes[a][0]>boxes[b][1]) or np.any(boxes[b][0]>boxes[a][1]):return 0
   for k in (a,b):
    if k not in trees:trees[k]=BVHTree.FromObject(parts[k],dg)
   hits=trees[a].overlap(trees[b])
   if hits and (a,b) in pairsNow:
    co=np.array([parts[a].evaluated_get(dg).data.polygons[i].center[:] for i,k in hits])*1000
    bp=np.array([parts[b].data.polygons[k].center[:] for i,k in hits])*1000
    print('original',a,b,bp.min(0).round(),bp.max(0).round(),flush=True)
    if a=='02_SplitApron':print('flap',fr['clip'],np.array([parts[a].data.polygons[i].center[:] for i,k in hits]).min(0).round(3),np.array([parts[a].data.polygons[i].center[:] for i,k in hits]).max(0).round(3),flush=True)
    print('extent',fr['clip'],a,b,co.min(0).round(),co.max(0).round(),flush=True)
   return len(hits)
  def group(g):return [x for x in live if parts[x].get('kit_slot')==g]
  def basekey(k):return k[3:] if k[2:3]=='_' else k
  def omit(items,blocked):return [k for k in items if basekey(k) not in blocked]
  def baseitems(*names):return [k for k in live if basekey(k) in names]
  # Adjacent garment layers and edge bindings have deliberate contact. Test 
  # separate hard objects and non-adjacent anatomical regions against one another.
  tests=[(['02_SplitApron'],['02_Lining','02_Tucked']),(['04_AirLine'],group('Torso')+baseitems('Chain','Rag','Belt')),(group('Hands'),group('Belt')+group('Head')+group('Legs')),
         (group('Head'),group('Belt')+group('Legs')),
         (group('Arms'),group('Belt')+group('Legs')),
         (group('Feet'),group('Hands')+group('Belt')+group('Head')),
         (omit(group('Belt'),['Clip','Belt']),group('Legs')),
         (['Rag'],['Cup','Pouch']),(baseitems('Glove_l'),baseitems('Glove_r')),(baseitems('Boot_l'),baseitems('Boot_r'))]
  found={};tested=0;pairsNow=set()
  for one,two in tests:
   for a in one:
    for b in two:
     if a not in live or b not in live or (code=='Union' and ((a.endswith('Glove_l') and b.endswith('Glove_r') and a[:-1]!=b[:-1]) or (a.endswith('Boot_l') and b.endswith('Boot_r') and a[:-1]!=b[:-1]))) or (a=='04_DemandValve' and b=='04_AirLine'):continue
     # The line can only be installed on the 04 mask. Off-model heads cannot
     # coexist with a connected valve in any of the seven-slot configurations.
     if code=='Union' and a=='04_AirLine' and b in group('Belt') and b!='Belt':continue
     if b=='04_AirLine' and a in group('Head') and a!='Hood' and not a.startswith('04_'):continue
     pairsNow.add((a,b));count=check(a,b);tested+=1
     if count:found[a+' : '+b]=count
  links={}
  for a,b in [('Sleeves',group('Torso')[0]),('Glove_r','Sleeves'),('Glove_l','Sleeves'),('Boot_r',group('Legs')[0]),('Boot_l',group('Legs')[0]),('Belt',group('Legs')[0]),('Hood',group('Torso')[0]),('Rag','Chain'),('Pouch','Belt'),('Cup','Pouch'),('Chain','Clip')]:
   a=next(iter(baseitems(a)),a);b=next(iter(baseitems(b)),b)
   if a not in live or b not in live:continue
   if check(a,b):links[a]=0
   else:
    tree=BVHTree.FromObject(parts[b],dg)
    links[a]=round(min(tree.find_nearest(q.co)[3] for q in parts[a].evaluated_get(dg).data.vertices)*1000,2)
  if '04_AirLine' in live:
   for partner in ('04_DemandValve','04_AirBank'):
    if partner in live:links['coupling_'+partner]=0 if check('04_AirLine',partner) else 1
  # Also require that every new module touches its mounting surface.
  fasteners={}
  for a in live:
   if len(a)<4 or a[2]!='_' or a.startswith('01_'):continue
   typ=parts[a].get('kit_slot')
   if basekey(a) in ('Undercoat','Lining','Tucked','Drill','Belt','Glove_l','Glove_r','Sleeves','Boot_l','Boot_r'):continue
   accepts={'Head':['Hood'],'Belt':['Belt','Clip','Pouch'],'Arms':['Sleeves'],'Hands':['Glove_l','Glove_r','Sleeves'],'Feet':['Boot_l','Boot_r'],'Legs':['Drill','Tucked',a[:3]+'Lining'],'Torso':['Yoke',a[:3]+'Undercoat','Belt']}[typ]
   if a=='02_SplitApron':accepts+=['Belt','02_KilnBib','Yoke','03_Yoke','04_Yoke','05_Yoke','Undercoat']
   candidates=[q for q in live if q!=a and (q in accepts or basekey(q) in accepts or (q[:3]==a[:3] and parts[q].get('kit_slot')==typ))]
   fasteners[a]=next((q for q in candidates if check(a,q)),None)
  if not job.endswith('fit'):np.concatenate(verts).astype('f').tofile(stage/f'p{j}.dat')
  rows.append(dict(clip=fr['clip'],frame=fr['frame'],contacts=links,mounts=fasteners,pairs=tested,crossings=found))
  if found:print('contact',code,fr['clip'],fr['frame'],found,flush=True)
 bpy.data.objects.remove(probe,do_unlink=True)
 dock.cleanpose(arm)
 if job.endswith('fit'):
  (stage/'fit.json').write_text(json.dumps(rows))
  if code=='Union':
   (dst/'PairSweep.json').write_text(json.dumps(rows,indent=1))
   print('pair sweep',sum(r['pairs'] for r in rows),sum(len(r['crossings']) for r in rows),flush=True)
  return
 args=[str(temp/'probe.exe'),str(v),str(len(tri)-len(ix[-1])),str(len(tri)),str(len(rows))]
 subprocess.run(args,cwd=stage,check=True,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.IDLE_PRIORITY_CLASS)
 for j,row in enumerate(rows):
  buf=np.fromfile(stage/f'view{j}.dat','uint8').reshape(24,704,608)
  row['interior']=(buf>1).sum((1,2)).tolist()
  if j>0:(stage/f'view{j}.dat').unlink()
  (stage/f'p{j}.dat').unlink()
 report=dict(unmounted=sum(sum(not q for q in r['mounts'].values()) for r in rows),views=len(rows)*24,interior=sum(sum(row['interior']) for row in rows),pairs=sum(r['pairs'] for r in rows),contacts=sum(len(r['contacts']) for r in rows),gaps=sum(sum(v>0 for v in r['contacts'].values()) for r in rows),crossing_poses=sum(bool(r['crossings']) for r in rows),frames=rows)
 (dst/('Checks_'+code+'.json')).write_text(json.dumps(report,indent=1))
 print('test',code,{k:v for k,v in report.items() if k!='frames'},flush=True)
if not job.startswith('mixkit'):testset(number,sum(dock.slots.values(),[]),frames,dst)
