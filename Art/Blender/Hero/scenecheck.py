bpy.ops.wm.open_mainfile(filepath=str(ART/'Blender'/'Scenes'/'Hero_WorkingParty.blend'))
missing=[im.filepath for im in bpy.data.images if im.source=='FILE' and not Path(bpy.path.abspath(im.filepath)).is_file()]
arms=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
visible=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render and o.find_armature()]
assert not missing,missing
assert len(arms)==4 and len(visible)==35,(len(arms),len(visible))
print('Scene checked',len(arms),len(visible),len(bpy.data.images),'images',flush=True)
