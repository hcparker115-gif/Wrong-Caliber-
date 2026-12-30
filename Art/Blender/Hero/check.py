"""Read back the FBX interchange files and measure contact in game centimetres."""
from mathutils.bvhtree import BVHTree
import numpy as np
report={'meshes':{},'clips':{},'contact':{}}
bones=json.loads((OUT/'skeleton.json').read_text())
stats=json.loads((OUT/'triangles.json').read_text())
for n in SIZES.keys():
 for lod in (0,1):
  key='SK_'+n+('_LOD1' if lod else '')
  bpy.ops.wm.read_factory_settings(use_empty=True)
  bpy.ops.import_scene.fbx(filepath=str(OUT/n/(key+'.fbx')),use_anim=False,use_image_search=False)
  a=next(o for o in bpy.context.scene.objects if o.type=='MESH')
  owner=a.find_armature()
  assert owner and set(owner.data.bones.keys())==set(bones)
  assert {b.name:b.parent.name if b.parent else None for b in owner.data.bones}=={k:v[2] for k,v in bones.items()}
  assert len(a.data.materials)==len(a.data.uv_layers)==1
  weights=[sum(g.weight for g in v.groups) for v in a.data.vertices]
  assert min(weights)>.999 and max(weights)<1.001 and max(len(v.groups) for v in a.data.vertices)<=4
  assert tris(a)>=(.84 if n in SLOTS["Grip"] else .97)*stats[n][lod],(key,tris(a),stats[n][lod])
  uv=np.empty(len(a.data.loops)*2,'f');a.data.uv_layers.active.data.foreach_get('uv',uv)
  p=uv.reshape(-1,3,2);d=p[:,1]-p[:,0];e=p[:,2]-p[:,0]
  zero=int(np.sum(abs(d[:,0]*e[:,1]-d[:,1]*e[:,0])<1e-12))
  report['meshes'][key]=dict(triangles=tris(a),importDelta=tris(a)-stats[n][lod],weights=max(len(v.groups) for v in a.data.vertices),weightError=max(abs(1-min(weights)),abs(max(weights)-1)),collapsedUV=zero,metres=list(a.dimensions))
  print('Read',key,flush=True)
for n,(frames,speed) in CLIPS.items():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(OUT/'Anim'/('A_'+n+'.fbx')),use_anim=True,anim_offset=0.)
 a=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
 assert set(a.data.bones.keys())==set(bones)
 start,end=map(round,a.animation_data.action.frame_range)
 assert end-start==frames,(n,start,end)
 def sample(f):
  bpy.context.scene.frame_set(f)
  return np.array([list(row) for b in a.pose.bones for row in b.matrix])
 init=sample(start);loop=float(abs(sample(end)-init).max());move=float(abs(sample(start+frames//3)-init).max())
 report['clips'][n]=dict(frames=frames,speed=speed,loopError=loop,excursion=move)
 if n in ('Walk','Run','StrafeL','StrafeR','Push','Carry'):
  slide=[];clearance=[]
  for s in signs:
   last=None
   for j in range(frames+1):
    phase=(j/frames+(.5 if s<0 else 0)+.25)%1
    if phase>=(.335 if n=='Run' else .50):last=None;continue
    sample(start+j);p=a.matrix_world@a.pose.bones['foot'+side(s)].head*100
    p+=({'StrafeL':Y,'StrafeR':-Y}.get(n,X))*speed*j/30
    if last is None:last=p.copy()
    slide.append((p-last).length);clearance.append(p.z-9.8)
  report['contact'][n]=dict(peak_cm=max(slide),ankle_offset_cm=[min(clearance),max(clearance)])
 print('Motion',n,report['clips'][n],flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
arm=rig.create()
objects={n:make(n,arm) for k in ('Face','Head','Base','Body','BodyWide','Boots','Belt','Back','Hands') for n in SLOTS[k]}
# Pairwise intersecting triangle counts include hems, inner faces and deliberate attachment overlaps.
report['overlap']={}
for clip,t in [('Bind',0),('Drive',.25),('Run',.13),('Carry',.33),('Crouch',.4),('Ladder',.25),('Wave',.43),('Fall',1)]:
 if clip!='Bind':rig.pose(arm,clip,t)
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 trees={n:BVHTree.FromObject(o,dg) for n,o in objects.items()}
 hits={}
 for a,b in [('Face','Head'),('Base','Boots'),('Body','Belt'),('Body','Back'),('Body','Hands'),('BodyWide','Belt'),('BodyWide','Back'),('BodyWide','Hands'),('Hands','Belt'),('Hands','Head'),('Hands','Back'),('Hands','Base'),('Head','Back')]:
  for x in SLOTS[a]:
   for y in SLOTS[b]:
    if y=='Filter' and a=='Face':continue
    hits[x+'/'+y]=len(trees[x].overlap(trees[y]))
 report['overlap'][clip]=hits
 print('Fit',clip,flush=True)
maxima={k:max((stats[n][0],n) for n in SLOTS[k]) for k in ('Base','Body','Face','Hands','Head','Back','Boots','Belt','Trim')}
report['maxima']=maxima;report['maxTriangles']=sum(x[0] for x in maxima.values())
(OUT/'checks.json').write_text(json.dumps(report,indent=1))
assert report['maxTriangles']<=45000
print(report['contact'],report['maxTriangles'],flush=True)
