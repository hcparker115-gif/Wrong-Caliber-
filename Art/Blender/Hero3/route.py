"""Collect trunk-space obstacle samples from the evaluated sleeve, glove,
body and belt meshes. Sample across all 39 poses before routing the hose."""
frames=json.loads((out/'Contacts.json').read_text())
samples=[]
for fr in frames:
 if fr['clip']=='Bind':dock.cleanpose(arm)
 else:motion.pose(arm,fr['clip'],(fr['frame']-1)/CLIPS[fr['clip']][0])
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 for k in ['Sleeves','Glove_r','Glove_l','04_Gauntlets','04_DustTies','Yoke','04_Whistle','Chain','Rag','Belt']:
  mesh0=parts[k].evaluated_get(dg).data
  p=np.empty(len(mesh0.vertices)*3,'f');mesh0.vertices.foreach_get('co',p);p=p.reshape(-1,3)*1000
  mats=[np.array(arm.pose.bones[b].matrix@arm.data.bones[b].matrix_local.inverted()) for b in ['pelvis','spine_01','spine_02','spine_03','head']]
  def transform(m):
   return (p-m[:3,3]*1000)@m[:3,:3]
  q=[transform(m) for m in mats]
  z=q[1][:,2];a=q[0]
  for i,(lo,hi) in enumerate([(1051,1142),(1085,1215),(1260,1390),(1420,1498)]):
   if i==0:u=np.clip((z-lo)/(hi-lo),0,1)
   else:u=np.clip((z-lo)/(hi-lo),0,1)
   if i==1:u=np.where(z<1142,0,u)
   u=u*u*(3-2*u);a=a*(1-u[:,None])+q[i+1]*u[:,None]
  samples.append(a[(a[:,2]>937)&(a[:,2]<1500)&(a[:,0]>-12)&(a[:,0]<411)])
np.save(temp/'barriers.npy',np.vstack(samples))
