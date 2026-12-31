"""Second lighting check of the elbow valleys using the saved pose."""
bpy.ops.wm.open_mainfile(filepath=str(root/'Blender/Scenes/Hero3.blend'))
sc=bpy.context.scene;cam=sc.camera
sc.render.threads_mode='FIXED';sc.render.threads=5
arm=bpy.data.objects['Armature'];fab.rig=arm
for k in json.loads((out/'Sockets.json').read_text()):
 if not k.startswith('FP_'):parts[k]=bpy.data.objects[k]
for im in bpy.data.images:
 if im.name in ('T_Drill_BaseColor.png','T_Drill_Normal.png') and job=='elbowtest':
  im.filepath=str(temp/'elbow'/im.name);im.reload()
a=radians(-44);b=radians(1.8)
right=V((-sin(a),cos(a),0));up=V((-cos(a)*sin(b),-sin(a)*sin(b),cos(b)))
def crop(label,x,y,span):
 c=V((0,8,901))+(right*(x-322)+up*(780-y))*(1847/1560)
 shot(label,c,-44,1.8,550,410,span,8)
sc.objects['Shadow catcher for proof only'].hide_render=True
crop('ElbowTest' if job=='elbowtest' else 'FoldElbow',132,551,381)
if job=='armplates':
 crop('FoldWaist',345,669,445)
 sc.objects['Shadow catcher for proof only'].hide_render=False
 shot('body24',(0,8,901),-44,1.8,644,1560,1847,8)
 sc.objects['Shadow catcher for proof only'].hide_render=True
 for p in arm.pose.bones:p.matrix_basis=Matrix.Identity(4)
 for o in sc.objects:
  if o.type=='LIGHT':o.location.z-=.03
 shot('Cuff',(37,-322,1040),-55,-22,602,620,208,7)
 for o in list(sc.objects):
  if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
 job='motion'
 exec(compile((h/'review.py').read_text(),'review.py','exec'))
