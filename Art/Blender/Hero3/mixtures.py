"""Append only new modules onto the common 01 rig, then exercise real kit swaps."""
import exchange
geometry,models=exchange.pool()
mixes=[] if job=='mixkittuck' else exchange.pick()
dst=modules/'Mix';dst.mkdir(exist_ok=True)
if mixes:(dst/'Combinations.json').write_text(json.dumps(mixes,indent=1))
if job=='mixkitdevfit':
 # In-memory trial block. Rebuild the adjustable panels, leaving delivery files unchanged.
 dock.base('05')
 import loader,skirts
 original=parts.copy();origkeys=anchors.copy()
 for name in ['Yoke','Sleeves','Drill']:
  dup=parts[name].copy();dup.data=parts[name].data.copy()
  bpy.context.collection.objects.link(dup);parts[name]=dup
 loader.build()
 parts.update(original);anchors.update(origkeys)
 dock.base('02')
 dup=parts['Drill'].copy();dup.data=parts['Drill'].data.copy()
 bpy.context.collection.objects.link(dup);parts['Drill']=dup
 skirts.hide()
 parts.update(original);anchors.update(origkeys)
for c in exchange.labels[1:]:
 if job=='mixkitdevfit' and c=='05':continue
 with bpy.data.libraries.load(str(scenes/('Hero3_'+c+'.blend'))) as (db,store):
  store.objects=[k for k in db.objects if k.startswith(c+'_') and '_FP_' not in k and k not in parts]
 for ob in store.objects:
  if not ob or ob.type!='MESH':continue
  sc.collection.objects.link(ob);ob.parent=arm
  for md in ob.modifiers:
   if md.type=='ARMATURE':md.object=arm
  for j,m in enumerate(ob.data.materials):
   key=m.name.rsplit('.',1)[0]
   if key in bpy.data.materials:ob.data.materials[j]=bpy.data.materials[key]
  parts[ob.name]=ob
if job=='mixkitroutefit':
 import duster
 dock.base('04');bpy.data.objects.remove(parts.pop('04_AirLine'),do_unlink=True);duster.flex()
apron.setup(arm)
hose.setup(arm,False)
import hemfit
fitted=hemfit.add(models,geometry,arm)
if job=='mixkittuck':exec(compile((h/'tuckexport.py').read_text(),'tuckexport','exec'))
for model in models.values():
 for slot,keys in model.items():
  for k in keys:parts[k]['kit_slot']=slot
for obj in parts.values():obj.hide_render=True
bpy.context.view_layer.update()
exec(compile((h/'checks.py').read_text(),'checks','exec'))
if job=='mixkitpaths':exec(compile((h/'channel.py').read_text(),'channel','exec'))
if job in ('mixkit','mixkittest','mixkitbase'):
 testset('01',sum(models['01'].values(),[]),frames,modules/'01')
if job in ('mixkit','mixkittest','mixkitfit','mixkitrear'):
 for row in mixes:
  changed=row['choices']['Torso'] in ('02','05')
  if job=='mixkitrear' and not changed:continue
  print('assembling',row['id'],row['choices'],flush=True)
  testset(row['id'],row['pieces'],frames,dst)
if job in ('mixkitpairsfit','mixkitroutefit','mixkitdevfit'):
 # Every possible disallowed pair is contained in the union. Ignore test
 # results for pairs belonging to different options of the very same slot.
 union=list(dict.fromkeys(k for m in models.values() for v in m.values() for k in v))
 testset('Union',union+list(fitted),frames,dst)
if job in ('mixkit','mixkitplates'):
 motion.pose(arm,'Idle',.225);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 frozen={k:bpy.data.meshes.new_from_object(parts[k].evaluated_get(dg)) for k in set(k for row in mixes for k in row['pieces'])}
 for i,row in enumerate(mixes):
  for n,rot in enumerate([20,200]):
   c=V((0,1.908*(i%5-2)+.915*(n-.5),-1.97*(i//5)))
   for k in row['pieces']:
    o=bpy.data.objects.new('try '+k,frozen[k]);sc.collection.objects.link(o);o.location=c;o.rotation_euler.z=radians(rot)
 light(.0)
 for o in sc.objects:
  if o.type=='LIGHT':o.location*=5;o.data.energy*=24;o.data.size*=5;o.data.size_y*=5
 shot('MixGrid',(0,0,-75),0,0,3800,1570,9520,4)

if job=='mixkitsilhouette':
 # Each head faces forward in the same sampled stance. No perspective, lighting or shadows.
 motion.pose(arm,'Idle',.225);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 sc.view_settings.view_transform='Standard';sc.cycles.use_denoising=False
 sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.92,.884,.812,1)
 sc.world.node_tree.nodes.get('Background').inputs[1].default_value=1
 ink=bpy.data.materials.new('India ink');ink.use_nodes=True
 node=ink.node_tree.nodes.new('ShaderNodeEmission');node.inputs[0].default_value=(0,0,0,1)
 ink.node_tree.links.new(node.outputs[0],ink.node_tree.nodes.get('Material Output').inputs[0])
 frozen={}
 for i,c in enumerate(exchange.labels):
  for k in exchange.assemble([c]*7,models):
   if k not in frozen:
    m=bpy.data.meshes.new_from_object(parts[k].evaluated_get(dg));m.materials.clear();m.materials.append(ink)
    for p in m.polygons:p.material_index=0
    frozen[k]=m
   for j,a in enumerate((0,90)):
    o=bpy.data.objects.new('outline '+k,frozen[k]);sc.collection.objects.link(o)
    o.location=V((0,1.74*(i-2),-1.97*j));o.rotation_euler.z=radians(a)
 shot('SilhouetteGrid',(0,0,-74),0,0,3000,1340,8720,3)
