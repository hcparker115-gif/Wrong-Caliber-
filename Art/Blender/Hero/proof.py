from studio import *
import studio
studio.studio()
sc.render.image_settings.color_mode='RGB'
# Proofs use the same rig and pattern functions as the exporter.
def lineup():
 for i in range(4):actor(make,outfit(LOOKS[i][2]),(0,(i-1.5)*.94,0),[-18,13,-12,17][i],'Idle',.19*i,i)
 shot(None,(0,0,.92),0,5,1920,1060,3.86,5)
 sc.frame_end=91
 bpy.context.preferences.filepaths.save_version=0
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False
   area.spaces.active.shading.type='SOLID';area.spaces.active.shading.color_type='TEXTURE'
 for arm in [o for o in sc.objects if o.type=='ARMATURE']:
  arm.hide_set(True)
 for k in studio.cache.values():
  k.hide_viewport=True
 for im in bpy.data.images:
  if im.source=='FILE':im.filepath=bpy.path.relpath(im.filepath,start=str(ART/'Blender'/'Scenes'))
 bpy.ops.wm.save_as_mainfile(filepath=str(ART/'Blender'/'Scenes'/'Hero_WorkingParty.blend'),relative_remap=False)
 for k in studio.cache.values():k.hide_viewport=False
 shot('Lineup',(0,0,.92),0,5,1920,1060,3.86,5);clear()
def portraits():
 for i,n in enumerate(SLOTS['Face']):actor(make,[n,'Boiler'],(0,(i-1.5)*.34,0),[-20,13,-12,26][i],None)
 shot('Faces',(0,0,1.655),0,2,1680,480,1.36,6,False);clear()
def slots():
 for k,span,z,angles,h in [('Head',1.56,1.664,[-23,25,-25,19],510),('Body',3.92,1.153,[-16,15,-9,18],390),('Back',2.55,1.32,[195,156,198,156],505),('Belt',2.14,1.02,[-16,12,14,-21],315),('Boots',2.20,.217,[-33,-21,-30,-33],410),('Hands',1.20,.89,[-66,-71,-66,-66],530)]:
  for j,n in enumerate(SLOTS[k]):
   names=[n]
   if k=='Head' and j!=3:names+=[SLOTS['Face'][j]]
   angle=angles[j];root=V((0,(j-1.5)*span*.25,0))
   if k=='Hands':
    # Show one of the pair on the inspection bench.
    root-=Matrix.Rotation(radians(angle),3,'Z')@V((.07,.35,0))
   if k=='Back':root-=Matrix.Rotation(radians(angle),3,'Z')@V((-.25,0,0))
   a=actor(make,names,root,angle,None)
   if k=='Hands':
    o=next(x for x in a.children if not x.hide_render)
    o.data=o.data.copy();bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.y<0],context='VERTS');bm.to_mesh(o.data);bm.free()
  shot(k,(0,0,z),0,9 if k in ('Boots','Back','Belt') else 3,1600,h,span,3,k=='Boots');clear()
def looks():
 for i,(title,palette,code) in enumerate(LOOKS):
  actor(make,outfit(code),(0,(i%4-1.5)*.97,(1-i//4)*2.03),-21 if i%2==0 else 12,'Idle',.13*i,i)
 shot('Outfits',(0,0,1.93),0,0,1560,1600,4.05,3,False);clear()
def caption(text,y,z):
 bpy.ops.object.text_add(location=(.64,y,z))
 o=bpy.context.object;o.data.body=text;o.data.size=.102;o.data.align_x='CENTER'
 o.rotation_euler=X.to_track_quat('Z','Y').to_euler()
 m=bpy.data.materials.get('Ink') or bpy.data.materials.new('Ink');m.use_nodes=True;nt=m.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(.014,.018,.02,1);bs.inputs['Roughness'].default_value=1;o.data.materials.append(m)
def display_weapon(a,kind):
 # Derive the prop from the same receiver functions as the first-person mesh.
 import hand2 as h
 h.materials();start=set(bpy.data.objects)
 if kind=='Pistol':
  h.pistol(False);h.pistol_slide(False);h.pistol_mag(False)
 else:
  h.compact(False);h.bolt(72);h.compactmag(False)
 bpy.context.view_layer.update()
 p=a.pose.bones['hand_r'].head+V((.093,.05,.067 if kind=='Pistol' else .082))
 for o in set(bpy.data.objects)-start:
  if o.type=='MESH' and not o.get('cutter'):
   o.parent=a;o.location+=p
def motion():
 for j in range(5):
  keys=list(CLIPS)[4*j:4*j+4]
  for i,name in enumerate(keys):
   times={'Fall':(.07,.52,1),'Wave':(.13,.4,.74),'Point':(0,.24,.72),'Bitten':(0,.46,.82),'Reload':(0,.47,.75)}.get(name,(0,.25,.65))
   for k,t in enumerate(times):
    ang=[-33,-68,24][k] if name not in ('StrafeL','StrafeR','Fall') else ([8,26,-13][k] if name!='Fall' else [-42,-43,-39][k])
    loc=(0,(i-(len(keys)-1)*.5)*1.52,(2-k)*2.17)
    names=outfit('000000010')
    if name=='Drone':names+=['Controller']
    if name=='Carry':names+=['Parcel']
    a=actor(make,names,loc,ang,name,t)
    if name in ('Pistol','LongGun','Reload'):display_weapon(a,name)
    caption(name+'   /   '+str(round(t*CLIPS[name][0])+1).zfill(2),loc[1],loc[2]-.13)
  shot('Poses_'+str(j+1),(0,0,3.045),0,0,1320,1330,6.61,2,False);clear()
  for o in list(sc.objects):
   if o.type=='FONT':bpy.data.objects.remove(o,do_unlink=True)
if job=='proof':lineup();portraits();slots();looks();motion()
elif job=='sheets':lineup();portraits();slots();looks()
elif job=='poses':motion()
