def send(o,path):
 path.parent.mkdir(parents=True,exist_ok=True)
 select(arm)
 if o:o.hide_set(False);o.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'ARMATURE','MESH'},use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,apply_scale_options='FBX_SCALE_ALL',add_leaf_bones=False,use_armature_deform_only=True,axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',bake_anim=o is None,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_step=1,bake_anim_simplify_factor=0)
def audit(ob,repair=False):
 bm=bmesh.new();bm.from_mesh(ob.data)
 removed=0
 if repair:
  # Degenerate islands after simplification can be tiny buckstitch threads, eyelets and studs.
  # Never leave an open shard behind. Keep intact connected shells.
  bmesh.ops.triangulate(bm,faces=list(bm.faces))
  bad={v for v in bm.verts if not v.is_manifold}
  for e in bm.edges:
   if not e.is_manifold:bad.update(e.verts)
  for f in bm.faces:
   if f.calc_area()<1e-16:bad.update(f.verts)
  if bad:
   stack=list(bad)
   while stack:
    v=stack.pop()
    for e in v.link_edges:
     q=e.other_vert(v)
     if q not in bad:stack.append(q);bad.add(q)
   removed=len(bad);bmesh.ops.delete(bm,geom=list(bad),context='VERTS')
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));signed(bm,True,True);bm.to_mesh(ob.data);ob.data.update()
  bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4);bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL',lock_active=False)
 pieces,flips=signed(bm)
 row=dict(tris=len(bm.faces),components=pieces,removed=removed,boundary=sum(e.is_boundary for e in bm.edges),nonmanifold=sum(not e.is_manifold for e in bm.edges),badverts=sum(not v.is_manifold for v in bm.verts),flipped=flips,inconsistent=sum(not e.is_contiguous for e in bm.edges),zero=sum(f.calc_area()<1.e-16 for f in bm.faces),weights=max([len(v.groups) for v in ob.data.vertices]+[0]),unnormalized=sum(abs(sum(g.weight for g in v.groups)-1)>.0001 for v in ob.data.vertices))
 bm.free();return row
def simplify(ob,level):
 clone=ob.copy();clone.data=ob.data.copy();sc.collection.objects.link(clone);clone.hide_set(False);select(clone)
 if ob.name in ('02_SplitApron','04_AirLine'):clone.shape_key_clear()
 # Spend triangles on the big drift of the cloth before sub-pixel stitches.
 target=level*len(ob.data.polygons)
 bm=bmesh.new();bm.from_mesh(clone.data);unseen=set(bm.verts);remove=[]
 threshold=7.8 if level>.36 else 14 if level>.10 else 24
 while unseen:
  first=unseen.pop();q=[first];island=[]
  while q:
   v=q.pop();island.append(v)
   for e in v.link_edges:
    other=e.other_vert(v)
    if other in unseen:unseen.remove(other);q.append(other)
  xyz=[v.co[:] for v in island]
  size=1000*max(max(p)-min(p) for p in zip(*xyz))
  if size<threshold:remove.extend(island)
 if remove and len(remove)<len(bm.verts)*.86:
  bmesh.ops.delete(bm,geom=remove,context='VERTS');bm.to_mesh(clone.data);clone.data.update()
 bm.free()
 mod=clone.modifiers.new('Reduce','DECIMATE');mod.ratio=min(1,target/max(1,len(clone.data.polygons)));mod.use_collapse_triangulate=True
 bpy.ops.object.modifier_move_to_index(modifier=mod.name,index=0);bpy.ops.object.modifier_apply(modifier=mod.name)
 return clone
refresh=job in ('refresh','fall')
report=json.loads((out/'Geometry.json').read_text()) if refresh else {}
for name,ob in parts.items():
 if job=='fall':continue
 if refresh and name not in ('FP_Hide','Boiler'):continue
 ob.hide_set(False);report[name]=[]
 for i,factor in enumerate([1,.50,.20,.07]):
  clone=simplify(ob,factor) if i else ob
  row=audit(clone,bool(i));row['lod']=i
  if i and row['tris']<.66*factor*report[name][0]['tris']:
   bpy.data.objects.remove(clone,do_unlink=True);clone=simplify(ob,min(.96,factor*1.28));row=audit(clone,True);row['lod']=i
  report[name].append(row)
  if any(row[k] for k in ['boundary','nonmanifold','badverts','flipped','inconsistent','unnormalized','zero']) or row['weights']>4 or not row['tris']:print('ISSUE',name,row,flush=True)
  sway.morph(clone,name,arm,False)
  send(clone,out/name/('SK_'+name+('_LOD'+str(i) if i else '')+'.fbx'))
  if i:bpy.data.objects.remove(clone,do_unlink=True)
  elif clone.data.shape_keys:clone.shape_key_clear()
 print('RESULT',name,[q['tris'] for q in report[name]],flush=True)
 (out/'Geometry.json').write_text(json.dumps(report,indent=1))
for name in (['Fall'] if job=='fall' else [] if refresh else CLIPS):
 act=motion.animate(arm,name);send(None,out/'Anim'/('A_'+name+'.fbx'));arm.animation_data_clear()
sway.curves()
(out/'Clips.json').write_text(json.dumps(CLIPS,indent=1))

if not refresh:
 import morphnames
 morphnames.preserve(out)
