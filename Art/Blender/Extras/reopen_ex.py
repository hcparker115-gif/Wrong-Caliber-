"""Clean FBX import against the original skeleton signature and build ledger."""
def clear():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.scene.render.fps=30
def loadfile(path,anim):
 clear()
 bpy.ops.import_scene.fbx(filepath=str(path),use_anim=anim,anim_offset=1,use_custom_normals=True,ignore_leaf_bones=False,use_image_search=False)
 a,=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
 assert {b.name:b.parent.name if b.parent else None for b in a.data.bones}==reference
 return a
reference=json.loads((out/'Skeleton.json').read_text())
for code in job[6:]:
 name=labelof(code);folder=out/name
 meta=json.loads((folder/'Mesh.json').read_text());results=[]
 openscene(scenes/(name+'.blend'))
 assert len([o for o in sc.objects if o.type=='MESH'])==1
 assert len([a for a in bpy.data.actions if a.name.startswith('A_')])==22
 assert not [m.name for m in bpy.data.images if m.users and m.source=='FILE' and not Path(bpy.path.abspath(m.filepath)).is_file()]
 for k,expected in enumerate(meta['lods']):
  path=folder/('SK_'+name+('_LOD'+str(k) if k else '')+'.fbx')
  arm=loadfile(path,False)
  ob,=[o for o in bpy.context.scene.objects if o.type=='MESH']
  row=audit(ob);row.update(uv=len(ob.data.uv_layers),materials=[m.name for m in ob.data.materials],bones=len(arm.data.bones),empty=sum(not len(v.groups) for v in ob.data.vertices))
  row['ok']=row['tris']==expected['tris'] and row['uv']==1 and row['weights']<=4 and row['materials']==meta['materials'] and not any(row[i] for i in ['empty','boundary','nonmanifold','badverts','flipped','inconsistent','zero','unnormalized'])
  if not row['ok']:print('BAD',name,k,row,flush=True)
  results.append(row)
 persist('Reopen.json',results)
 print('READ',name,len(results),sum(not r['ok'] for r in results),flush=True)
clips={}
for key,(n,_) in extra.items():
 a=loadfile(out/'Anim'/('A_'+key+'.fbx'),True)
 start,end=a.animation_data.action.frame_range[:]
 clips[key]=dict(samples=round(end-start)+1,bones=len(a.data.bones),fps=bpy.context.scene.render.fps)
 assert round(end-start)==n and clips[key]['fps']==30
(out/'IdleReadback.json').write_text(json.dumps(clips,indent=1))
print('MOTION',clips,flush=True)
