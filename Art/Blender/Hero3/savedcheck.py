"""Reopen the delivered scenes, assign their saved actions and read actual driven values."""
results={}
for code in ('02','03','04','05'):
 load_scene(scenes/('Hero3_'+code+'.blend'))
 actions=[a for a in bpy.data.actions if a.name.startswith('A_')]
 missing=[m.name for m in bpy.data.images if m.users and m.source=='FILE' and not m.packed_file and not Path(bpy.path.abspath(m.filepath)).is_file()]
 row=results[code]=dict(actions=len(actions),missing_images=missing)
 assert len(actions)==19 and not missing,(code,row)
 if code=='05':
  ob=bpy.data.objects['05_CrashWings']
  influences=set()
  for vert in ob.data.vertices:
   b=[(ob.vertex_groups[g.group].name,g.weight) for g in vert.groups if g.weight>0]
   assert len(b)==1 and b[0][1]==1.,b
   influences.add(b[0][0])
  row.update(rigid_vertices=len(ob.data.vertices),bones=sorted(influences))
  assert influences=={'upperarm_l','upperarm_r'}
 if code in ('02','04'):
  kind,mesh=('Apron','02_SplitApron') if code=='02' else ('Hose','04_AirLine')
  curves=json.loads((modules/code/(kind+'Curves.json')).read_text())
  keys=bpy.data.objects[mesh].data.shape_keys.key_blocks
  errors=[];frames_read=0
  for name,samples in curves['clips'].items():
   arm.animation_data_create().action=bpy.data.actions['A_'+name]
   for j,values in enumerate(samples,1):
    sc.frame_set(j);frames_read+=1
    for channel,expected in zip(curves['channels'],values):
     actual=keys[channel].value
     if max(abs(arm[channel]-expected),abs(actual-expected))>1.e-6:errors.append((name,j,channel,expected,actual,arm[channel],abs(actual-expected)))
  row.update(frames=frames_read,values=frames_read*len(curves['channels']),errors=len(errors))
  if errors:print('peak',sorted(errors,key=lambda e:-e[-1])[:8],flush=True)
 print('CHECKED',code,row,flush=True)
assert not sum(r.get('errors',0) for r in results.values())
(modules/'SceneReadback.json').write_text(json.dumps(results,indent=1))
