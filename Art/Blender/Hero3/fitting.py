portrait();light(1.28)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
hand=parts['Glove_r'].evaluated_get(dg)
inv=(arm.pose.bones['pelvis'].matrix@arm.data.bones['pelvis'].matrix_local.inverted()).inverted()
verts=np.array([list(inv@v.co*1000) for v in hand.data.vertices])
for z in range(820,1110,20):
 arr=verts[np.abs(verts[:,2]-z)<10]
 if len(arr):print(z,np.int32(arr.min(0)),np.int32(arr.mean(0)),np.int32(arr.max(0)),flush=True)
ht=BVHTree.FromObject(parts['Glove_r'],dg)
for k in ['Drill','Pouch','Belt','Chain','Rag','Cup','Clip']:
 hits=ht.overlap(BVHTree.FromObject(parts[k],dg))
 if len(hits):
  loc=np.array([list(inv@hand.data.polygons[i].center*1000) for i,j in hits])
  print('Crossing',k,len(hits),loc.min(0),loc.max(0),flush=True)
shot(job,(25,-143,1034),-44,1.8,865,794,646,5)
motion.pose(arm,'Fall',1)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
m=parts['Rag'].evaluated_get(dg).data
center=sum((v.co for v in m.vertices),V((0,0,0)))/len(m.vertices)
shot(job+'f',center*1000,-70,11,620,640,658,5)
