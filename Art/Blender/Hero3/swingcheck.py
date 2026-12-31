# Use the saved scene, then evaluate its action slots and drivers after reopening.
rig=bpy.data.objects['Armature'];sc=bpy.context.scene
rig.animation_data_create();curves={}
for name,(length,speed) in CLIPS.items():
 act=bpy.data.actions['A_'+name];rig.animation_data.action=act
 if len(act.slots):rig.animation_data.action_slot=act.slots[0]
 entries=[];miss=0;maxerr=0
 for j in range(length+1):
  sc.frame_set(1+j);dg=bpy.context.evaluated_depsgraph_get()
  expected=sway.values(name,j/length)
  original=bpy.data.objects
  for k,offset in [('Cup',0),('Chain',2),('Rag',2)]:
   keys=original[k].data.shape_keys.evaluated_get(dg).key_blocks
   maxerr=max(maxerr,max(abs(keys[label].value-val) for label,val in zip(sway.channels[offset:offset+2],expected[offset:offset+2])))
  for k in ('Cup','Pouch'):
   maxerr=max(maxerr,abs(original[k].data.shape_keys.evaluated_get(dg).key_blocks['Pouch_Lift'].value-expected[4]))
  for key,val in zip(sway.channels[5:],expected[5:]):
   maxerr=max(maxerr,abs(original['Rag'].data.shape_keys.evaluated_get(dg).key_blocks[key].value-val))
  entries.append([rig.evaluated_get(dg)[k] for k in sway.channels])
  if name in CLIPS:
   tree=BVHTree.FromObject(original['Pouch'],dg)
   hit=tree.overlap(BVHTree.FromObject(original['Drill'],dg))
   if hit:
    miss+=1
    me=original['Pouch'].data
    coords=np.array([me.polygons[i].center*1000 for i,_ in hit])
    print('cross',name,j+1,len(hit),np.round(coords.min(0),1),np.round(coords.max(0),1),flush=True)
 curves[name]={'max_driver_error':maxerr,'max_cup':max(max(r[:2]) for r in entries),'max_chain':max(max(r[2:4]) for r in entries),'samples':len(entries),'pouch_trouser_overlap_frames':miss}
 print('driver verification',name,curves[name],flush=True)
(out/'SwingAudit.json').write_text(json.dumps(curves,indent=2))
