"""Two orthographic views, one 40 metre perspective test, and the three idle loops."""
openscene(scenes/'EX_A_Trader.blend')
tidy()
figures=[];materials={}
for code in names:
 key=labelof(code)
 if code=='A':ob=bpy.data.objects[key]
 else:
  with bpy.data.libraries.load(str(scenes/(key+'.blend'))) as (lib,d):d.objects=[key]
  ob=d.objects[0];sc.collection.objects.link(ob)
  ob.parent=arm
  for md in ob.modifiers:
   if md.type=='ARMATURE':md.object=arm
 for i,m in enumerate(ob.data.materials):
  base=m.name.split('.')[0]
  if base in materials:ob.data.materials[i]=materials[base]
  else:materials[base]=m
 ob.hide_render=True;figures.append(ob)
def snapshot(clip,frame,row,az):
 action(clip,frame);dg=bpy.context.evaluated_depsgraph_get()
 output=[]
 for i,ob in enumerate(figures):
  m=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
  o=bpy.data.objects.new(clip+str(row)+str(i),m);sc.collection.objects.link(o)
  o.location=V((0,1.1*(i-3.5),-2.075*row));o.rotation_euler.z=radians(az)
  output.append(o)
 return output
bpy.ops.outliner.orphans_purge(do_recursive=True)
light(-.9)
for o in sc.objects:
 if o.type=='LIGHT':o.location*=5;o.data.energy*=23;o.data.size*=5;o.data.size_y*=5
one=snapshot('Waiting',18,0,26);two=snapshot('Leaning',36,1,28);three=snapshot('Talking',22,2,31)
shot('EX_Idles',(0,0,-1133),0,0,2860,2015,8860,4)
for o in two+three:bpy.data.objects.remove(o,do_unlink=True)
sc.view_settings.view_transform='Standard';sc.cycles.use_denoising=False
bg=sc.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.92,.884,.812,1);bg.inputs[1].default_value=1
ink=bpy.data.materials.new('India ink');ink.use_nodes=True
node=ink.node_tree.nodes.new('ShaderNodeEmission');node.inputs[0].default_value=(0,0,0,1)
ink.node_tree.links.new(node.outputs[0],ink.node_tree.nodes.get('Material Output').inputs[0])
tidy();second=[]
for o in one:
 o.rotation_euler.z=0;o.data.materials.clear();o.data.materials.append(ink)
 for p in o.data.polygons:p.material_index=0
 k=o.copy();sc.collection.objects.link(k);k.rotation_euler.z=radians(90);k.location.z=-2.06;second.append(k)
shot('EX_Silhouettes',(0,0,-84),0,0,3000,1390,8900,3)
for k in second:k.hide_render=True
cam.data.type='PERSP';cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36;cam.data.lens=18
cam.location=V((40,0,.914));sc.render.resolution_x=3840;sc.render.resolution_y=144
sc.render.filepath=str(proof/'EX_40m.png');bpy.ops.render.render(write_still=True)
