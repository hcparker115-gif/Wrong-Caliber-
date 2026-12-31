def freeze(offset,yaw):
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 for name,o in parts.items():
  m=bpy.data.meshes.new_from_object(o.evaluated_get(dg));obj=bpy.data.objects.new('proof '+name,m);bpy.context.collection.objects.link(obj)
  obj.location=offset;obj.rotation_euler.z=radians(yaw)
if job=='motion':
 frames=json.loads((out/'Contacts.json').read_text())
 for i,name in enumerate(list(CLIPS)+['Idle']):
  f=frames[2+2*i]['frame']-1 if i<19 else 0
  motion.pose(arm,name,f/CLIPS[name][0])
  freeze(V((0,1.36*(i%5-2),1.94*(1-i//5))),37 if i!=19 else 147)
 for o in parts.values():o.hide_render=True
 light(.0)
 for o in sc.objects:
  if o.type=='LIGHT':o.location*=4;o.data.energy*=14;o.data.size*=4
 shot('Motion',(0,0,-38),0,0,2260,2580,7790,3)
elif job=='receiver':
 import viewmodel
 for o in parts.values():o.hide_render=True
 viewmodel.build()
 sys.path.insert(0,str(h.parent));import hand2 as gun
 gun.materials();gun.compact(False);gun.bolt(72);gun.compactmag(False)
 for k in ['FP_Hide','FP_Boiler']:
  ob=parts[k];ob.hide_set(False);ob.hide_render=False
  vg=ob.vertex_groups['hand_r'].index
  for v in ob.data.vertices:
   if any(g.group==vg for g in v.groups):v.co+=V((-.001,0,-.016))
 light(0);shot('FP_Receiver',(26,0,-71),-66,14,1200,737,747,6)
