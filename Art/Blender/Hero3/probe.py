# Snapshot vertices AFTER armature evaluation. Store only topology once.
targets={'Lamp':'HardHat','HardHat':'Hood','Goggles':'Hood','Respirator':'Hood','Filter_l':'Respirator','Filter_r':'Respirator','Belt':'Drill','Pouch':'Belt','Cup':'Pouch','Sling':'Boiler','Clip':'Belt','Chain':'Clip','Rag':'Chain','Glove_l':'Boiler','Glove_r':'Boiler','Boot_l':'Drill','Boot_r':'Drill','Hood':'Boiler'}
mats={};meta=[];sc.frame_set(1)
for name,(length,speed) in CLIPS.items():
 points=[]
 for i in range(length+1):
  motion.pose(arm,name,i/length);bpy.context.view_layer.update()
  points.append(np.array([p.tail[:] for p in arm.pose.bones if p.name in ('head','pelvis','hand_l','hand_r','foot_l','foot_r','lowerarm_l','lowerarm_r','spine_03','calf_r','calf_l')]).ravel())
 q=np.array(points);dist=((q[:,None,:]-q[None,:,:])**2).sum(axis=2)
 a,b=np.unravel_index(dist.argmax(),dist.shape)
 if a==b:b=length//2
 meta.extend([(name,int(a)),(name,int(b))])
print('extrema',meta,flush=True)
def core():
 # Magenta light probes centred on the head, throat, sleeve tunnels, hip seam and ankle joints.
 begin()
 for p,r,b in [((0,0,1642),(67,60,85),'head'),((0,0,1526),(40,40,65),trunk),((0,0,1038),(81,105,66),trunk),((0,0,1240),(83,132,155),trunk)]:oval(p,r,0,b,16,10)
 for s in signs:
  for p,r,b in [((69,s*350,900),(17,15,29),mesh.arm(s)),((39,s*327,1025),(20,19,41),mesh.arm(s)),((0,s*113,134),(30,29,52),leg(s)),((0,s*196,1413),(30,29,25),'upperarm'+side(s)),((0,s*294,1167),(21,21,32),mesh.arm(s)),((22,s*113,475),(29,28,48),leg(s))]:
   oval(p,r,0,b,12,8)
 close('InternalEmission','root',(0,0,0))
core()
faces=[];nv=0
for key,o in parts.items():
 me=o.data;vv=np.empty(len(me.polygons)*3,'i');me.polygons.foreach_get('vertices',vv)
 if key=='InternalEmission':nouter=sum(len(q) for q in faces)
 faces.append(vv.reshape((-1,3))+nv);nv+=len(me.vertices)
np.concatenate(faces).astype('i').tofile(temp/'tris.dat')
(temp/'parts.json').write_text(json.dumps({k:len(f) for k,f in zip(parts,faces) if k!='InternalEmission'}))
report=[]
for j,(name,frame) in enumerate([('Bind',0)]+meta):
 if j:motion.pose(arm,name,frame/CLIPS[name][0])
 else:
  for p in arm.pose.bones:p.matrix_basis=Matrix.Identity(4)
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 coords=[];tree={};contact={}
 for k,o in parts.items():
  ob=o.evaluated_get(dg);me=ob.data
  arr=np.empty(3*len(me.vertices),'f');me.vertices.foreach_get('co',arr);coords.append(arr.reshape(-1,3)*1000)
  if k!='InternalEmission':tree[k]=BVHTree.FromObject(o,dg)
 for k,g in targets.items():
  # First test crossing, then measure closest vertex-to-triangle clearance when separate.
  touch=bool(tree[k].overlap(tree[g]))
  if not touch:gap=min(tree[g].find_nearest(v.co)[-1] for v in parts[k].evaluated_get(dg).data.vertices)*1000
  contact[k]=0 if touch else round(gap,2)
 pos=np.concatenate(coords);pos.astype('f').tofile(temp/f'p{j}.dat')
 report.append(dict(clip=name,frame=frame+1,gaps_mm=contact))
 if j%5==0:print(j,name,{k:v for k,v in contact.items() if v},flush=True)
(out/'Contacts.json').write_text(json.dumps(report,indent=1))
(temp/'probe.json').write_text(json.dumps([nv,nouter,len(np.concatenate(faces)),len(report)]))
