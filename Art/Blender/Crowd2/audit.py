"""Separate Blender pass, starting from the saved actions and the published FBX and EXRs."""
report={};sig=None;uv_stats={}
for k in cast:
 bpy.ops.wm.open_mainfile(filepath=str(scenes/(name(k)+'.blend')))
 sc=bpy.context.scene;arm=bpy.data.objects['Armature']
 assert len(arm.data.bones)==53 and sc.render.fps==15
 parents={b.name:b.parent.name if b.parent else None for b in arm.data.bones}
 if sig is None:sig=parents
 assert parents==sig
 assert not [im.name for im in bpy.data.images if im.users and im.source=='FILE' and not Path(bpy.path.abspath(im.filepath)).is_file()]
 meta=json.loads((here/(name(k)+'.json')).read_text())
 obs=[bpy.data.objects[name(k)+'_LOD'+str(l)] for l in range(3)]
 for ob in obs:ob.hide_set(False)
 for l,ob in enumerate(obs):
  ids,tri,uv=topology(ob);xyz=[];norm=[];seams=[]
  p1,p2,p3=uv.reshape(-1,3,2).transpose((1,0,2))
  assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
  du,dv=(p2-p1).T;eu,ev=(p3-p1).T
  flat=np.abs(du*ev-dv*eu)<1e-11
  ijk=ids[tri]
  ref=read_attr(ob.data.vertices,'co',3)[ijk]
  area=np.linalg.norm(np.cross(ref[:,0]-ref[:,1],ref[:,2]-ref[:,1]),axis=1)
  uv_stats[ob.name]=dict(degenerate_uv_faces=int(flat.sum()),percentage_area=float(100*area[flat].sum()/area.sum()),triangles=len(p1))

  for clip,count,loop in clips:
   act=bpy.data.actions['A_Z2_'+clip];arm.animation_data.action=act;arm.animation_data.action_slot=act.slots[0]
   assert tuple(act.frame_range)==(1,count+int(loop))
   start=len(xyz)
   for f in range(count):
    sc.frame_set(f+1);me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    xyz.append(read_attr(me.vertices,'co',3)[ids])
    nr=read_attr(me.vertices,'normal',3)[ids];nr[np.linalg.norm(nr,axis=1)<.5]=[0,0,1];norm.append(nr)
   if loop:
    sc.frame_set(count+1);seams.append(float(np.max(np.linalg.norm(verts(ob)[ids]-xyz[start],axis=1))*100))
  assert max(seams)<.002,seams
  qa=verify(fbx(k,l),tex(k,l,'Pos'),tex(k,l,'Nrm'),np.array(xyz),np.array(norm),tri,uv,ob.data.materials[0],k,l)
  assert qa['checked_vertex_frames']==meta['meshes'][l]['width']*82
  report[fbx(k,l).name]=dict(**qa,loop_error_cm=seams)
  print('READ',k,l,qa,max(seams),flush=True)
(here/'readback.json').write_text(json.dumps(report,indent=1))

(here/'charts.json').write_text(json.dumps(uv_stats,indent=1))
