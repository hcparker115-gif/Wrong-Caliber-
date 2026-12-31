"""Append only new modules onto the common 01 rig, then exercise real kit swaps."""
import exchange
geometry,models=exchange.pool()
mixes=exchange.pick()
dst=modules/'Mix';dst.mkdir(exist_ok=True)
(dst/'Combinations.json').write_text(json.dumps(mixes,indent=1))
for c in exchange.labels[1:]:
 with bpy.data.libraries.load(str(scenes/('Hero3_'+c+'.blend'))) as (db,store):
  store.objects=[k for k in db.objects if k.startswith(c+'_') and '_FP_' not in k]
 for ob in store.objects:
  if not ob or ob.type!='MESH':continue
  sc.collection.objects.link(ob);ob.parent=arm
  for md in ob.modifiers:
   if md.type=='ARMATURE':md.object=arm
  for j,m in enumerate(ob.data.materials):
   key=m.name.rsplit('.',1)[0]
   if key in bpy.data.materials:ob.data.materials[j]=bpy.data.materials[key]
  parts[ob.name]=ob
for model in models.values():
 for slot,keys in model.items():
  for k in keys:parts[k]['kit_slot']=slot
for obj in parts.values():obj.hide_render=True
bpy.context.view_layer.update()
exec(compile((h/'checks.py').read_text(),'checks','exec'))
if job in ('mixkit','mixkittest','mixkitfit'):
 for row in mixes:
  print('assembling',row['id'],row['choices'],flush=True)
  testset(row['id'],row['pieces'],frames,dst)
if job=='mixkitpairsfit':
 # Every possible disallowed pair is contained in the union. Ignore test
 # results for pairs belonging to different options of the very same slot.
 union=list(dict.fromkeys(k for m in models.values() for v in m.values() for k in v))
 testset('Union',union,frames,dst)
if job in ('mixkit','mixkitplates'):
 motion.pose(arm,'Idle',.225);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 frozen={k:bpy.data.meshes.new_from_object(parts[k].evaluated_get(dg)) for k in set(k for row in mixes for k in row['pieces'])}
 for i,row in enumerate(mixes):
  for n,rot in enumerate([20,200]):
   c=V((0,1.714*(i%5-2)+.779*(n-.5),-1.97*(i//5)))
   for k in row['pieces']:
    o=bpy.data.objects.new('try '+k,frozen[k]);sc.collection.objects.link(o);o.location=c;o.rotation_euler.z=radians(rot)
 light(.0)
 for o in sc.objects:
  if o.type=='LIGHT':o.location*=5;o.data.energy*=24;o.data.size*=5;o.data.size_y*=5
 shot('MixGrid',(0,0,-75),0,0,3800,1770,8560,4)
