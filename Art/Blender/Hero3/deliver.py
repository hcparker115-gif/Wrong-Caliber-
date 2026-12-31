import viewmodel
if job=='folds':exec(compile((h/'foldproof.py').read_text(),'foldproof.py','exec'))
elif job in ('joint','fit'):
 exec(compile((h/'fitproof.py').read_text(encoding='utf8'),'fitproof.py','exec'))
elif job in ('detail','trim','gear','inspect'):
 light(1.25)
 for label,c,az,el,span in [
 ('Buckle',(148,3,1039),-10,7,114),('Filter',(114,-92,1560),-60,-9,129),('Goggles',(97,-35,1655),-39,2,150),('Lamp',(115,0,1757),-36,8,150),
 ('Cuff',(37,-322,1040),-55,-22,208),('Glove',(71,-350,842),-77,-9,240),('Patch',(77,-114,473),-25,6,254),('Pouch',(74,-237,873),-57,12,251),
 ('Cup',(96,-313,710),-58,17,202),('Chain',(163,-181,989),-48,8,229),('Boot',(68,-113,93),-54,20,336),('Collar',(56,-21,1435),-38,5,234)]:
  if job=='inspect' and label not in ('Buckle','Lamp','Filter','Goggles','Glove','Pouch','Cup','Chain','Collar','Patch'):continue
  if job=='gear' and label not in ('Pouch','Cup','Chain','Glove'):continue
  if job=='trim' and label not in ('Buckle','Cuff','Glove','Pouch','Cup','Chain','Boot','Collar'):continue
  for k in ('Glove_r','Boiler'):parts[k].hide_render=label in ('Pouch','Cup','Chain')
  shot(label,c,az,el,602,620,span,7)
elif job in ['motion','receiver']:
 exec(compile((h/'review.py').read_text(encoding='utf8'),'review.py','exec'))
elif job=='probe':
 exec(compile((h/'probe.py').read_text(encoding='utf8'),'probe.py','exec'))
else:
 viewmodel.build()
 (out/'Sockets.json').write_text(json.dumps(anchors,indent=2))
 if job=='scene':
  exec(compile((h/'density.py').read_text(encoding='utf8'),'density.py','exec'))
  for name in CLIPS:motion.animate(arm,name);arm.animation_data_clear()
  for name,data in anchors.items():
   obj=bpy.data.objects.new(data['socket'],None);bpy.context.collection.objects.link(obj)
   obj.parent=arm;obj.parent_type='BONE';obj.parent_bone=data['bone'];obj.empty_display_type='ARROWS';obj.empty_display_size=.025
   bone=arm.data.bones[data['bone']];obj.matrix_basis=(bone.matrix_local@Matrix.Translation(Y*bone.length)).inverted()@Matrix.Translation(V(data['position_mm'])*.001)
   obj.hide_set(True)
  light(1.28);floorplane();portrait();shot(None,(0,8,902),-44,1.8,770,1650,1870,14)
  bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  trees={k:BVHTree.FromObject(parts[k],dg) for k in ('Glove_l','Glove_r','Drill','Belt','Pouch','Clip','Chain','Rag','Cup','Sling')}
  overlap={a+' vs '+b:len(trees[a].overlap(trees[b])) for a in ('Glove_r','Glove_l') for b in list(trees)[2:]}
  (out/'CoverPose.json').write_text(json.dumps(overlap,indent=2));print('cover pose overlaps',sum(overlap.values()),flush=True)
  sc.frame_end=91;sc['preview']='Review pose. Assign an A_ action to the armature for animation. FP parts hidden at gun origin.'
  for screen in bpy.data.screens:
   for a in screen.areas:
    if a.type=='VIEW_3D':
     space=a.spaces.active;space.overlay.show_overlays=False;space.shading.color_type='TEXTURE';space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=6
  select(arm);bpy.context.preferences.filepaths.save_version=0
  dest=root/'Blender'/'Scenes'/'Hero3.blend';dest.parent.mkdir(parents=True,exist_ok=True)
  bpy.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=True,compress=True)
  bpy.ops.wm.open_mainfile(filepath=str(dest))
  print('scene verify',len(bpy.data.actions),len(bpy.data.objects['Armature'].data.bones),[im.name for im in bpy.data.images if im.source=='FILE' and not os.path.isfile(bpy.path.abspath(im.filepath))],flush=True)
  exec(compile((h/'swingcheck.py').read_text(),'swingcheck.py','exec'))
 elif job in ('fp','refresh'):
  if job=='refresh':exec(compile((h/'export.py').read_text(encoding='utf8'),'export.py','exec'))
  for k,o in parts.items():o.hide_render=not k.startswith('FP_');o.hide_set(False)
  light(0);shot('FP',(0,0,-83),149,36,1080,740,824,7)
 elif job in ('export','fall'):exec(compile((h/'export.py').read_text(encoding='utf8'),'export.py','exec'))
