"""Pack the stage-gate sculpt, retopology and groom in a standalone inspection scene."""
light()
f=art/'ExportHero'/'skeleton.json'
bones=json.loads(f.read_text())
arm_data=bpy.data.armatures.new('Working party • 53')
arm=bpy.data.objects.new('Rig',arm_data);sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for name,(a,b,parent) in bones.items():
 bone=arm_data.edit_bones.new(name);bone.head=Vector(a)*.001;bone.tail=Vector(b)*.001
 if parent:bone.parent=arm_data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT');arm_data.display_type='STICK'
origin=Vector((-.011,0,1.796))
def select(obj):
 bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
for obj in draw:
 obj.hide_set(False);obj.hide_render=False;obj.parent=arm
 groups=[obj.vertex_groups.new(name=name) for name in ('spine_03','neck_01','head')]
 for v in obj.data.vertices:
  v.co+=origin
  # All skin above the mandibular angle remains rigidly on the skull.
  z=v.co.z+.078*max(0.,v.co.x)
  def ease(t):
   t=min(1.,max(0.,t));return t*t*(3-2*t)
  a=ease((z-1.477)/.052);b=ease((z-1.520)/.051)
  for j,val in enumerate([1-a,a-b,b]):
   if val>1e-7:groups[j].add([v.index],val,'REPLACE')
 obj.modifiers.new('Rig','ARMATURE').object=arm
 def send(o,lod):
  select(o);arm.select_set(True);directory=out if obj==head else out.parent/'Groom'
  f=directory/('SK_'+directory.name+lod+'.fbx')
  bpy.ops.export_scene.fbx(filepath=str(f),use_selection=True,object_types={'ARMATURE','MESH'},use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,apply_scale_options='FBX_SCALE_ALL',add_leaf_bones=False,use_armature_deform_only=True,axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',bake_anim=False,use_triangles=True)
 send(obj,'')
 low=obj.copy();low.data=obj.data.copy();sc.collection.objects.link(low);select(low)
 if obj==head:
  mod=low.modifiers.new('Distance','DECIMATE');mod.ratio=.35
  bpy.ops.object.modifier_move_to_index(modifier=mod.name,index=0);bpy.ops.object.modifier_apply(modifier=mod.name)
  bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL',lock_active=False)
 else:
  bm=bmesh.new();bm.from_mesh(low.data)
  remove=[face for face in bm.faces if (face.index*73)%100>=35]
  bmesh.ops.delete(bm,geom=remove,context='FACES');bm.to_mesh(low.data);bm.free()
 send(low,'_LOD1')
 print(obj.name,'LOD1',sum(len(p.vertices)-2 for p in low.data.polygons),flush=True)
 bpy.data.objects.remove(low,do_unlink=True)
arm.hide_set(True)
# Store the dense, fused sculpt with closed poles. Face studies use the game cage only.
hi=pack['hi'];h,w,_=hi.shape
idx=np.arange(w*(h-1),dtype=np.int32);other=idx+1-(idx%w==w-1)*w
quads=np.stack((idx,idx+w,other+w,other),axis=1).tolist()
quads+=[list(range(w)),list(range(h*w-1,(h-1)*w-1,-1))]
dense=make('High • closed sculpt',hi.reshape((-1,3)),quads);dense.location=origin
dense.hide_set(True);dense.hide_render=True
for face in dense.data.polygons:face.use_smooth=True
print('dense faces',len(dense.data.polygons),flush=True)
cam.location.z=1.64;cam.data.ortho_scale=.336;sc.render.resolution_x=sc.render.resolution_y=1024
sc.cycles.samples=12;sc.render.filepath='//Hero2_portrait.png'
for light_obj in sc.objects:
 if light_obj.type=='LIGHT':light_obj.location.z+=1.64
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='TEXTURE';sp.region_3d.view_perspective='CAMERA'
for im in bpy.data.images:
 if im.source=='FILE':im.pack()
bpy.context.preferences.filepaths.save_version=0
select(head)
bpy.ops.wm.save_as_mainfile(filepath=str(proof/'Hero2.blend'))
bpy.ops.wm.open_mainfile(filepath=str(proof/'Hero2.blend'),load_ui=False)
print('reopened',len(bpy.data.objects),len(bpy.data.objects['Rig'].data.bones),flush=True)
# Reimport to run the same audit on triangulated game geometry.
report={}
for part in ('Ellis','Groom'):
 for suffix in ('','_LOD1'):
  bpy.ops.wm.read_factory_settings(use_empty=True)
  key='SK_'+part+suffix
  bpy.ops.import_scene.fbx(filepath=str(out.parent/part/(key+'.fbx')),use_anim=False,use_image_search=False)
  obj=next(o for o in bpy.context.scene.objects if o.type=='MESH')
  own=obj.find_armature()
  assert {b.name:b.parent.name if b.parent else None for b in own.data.bones}=={k:v[2] for k,v in bones.items()}
  assert len(obj.data.uv_layers)==1 and len(obj.data.materials)==1
  vertices=obj.data.vertices
  report[key]={'max_influences':max(len(v.groups) for v in vertices),'weight_error':max(abs(sum(g.weight for g in v.groups)-1) for v in vertices),'triangles':len(obj.data.polygons)}
  if part=='Ellis':
   bm=bmesh.new();bm.from_mesh(obj.data);bm.normal_update()
   report[key].update(audit(bm))
   normals=[f.normal.copy() for f in bm.faces]
   if report[key]['inconsistent_edges']:bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.normal_update()
   if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:]);bm.normal_update()
   report[key]['flips']=sum(1 for a,b in zip(normals,bm.faces) if a.dot(b.normal)<0)
   bm.free()
  print(key,report[key],flush=True)
(out.parent/'readback.json').write_text(json.dumps(report,indent=2))
