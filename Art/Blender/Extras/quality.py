"""Evaluate the actual joined LOD0 skin. Keep seams and free-hanging panels separate."""
import shutil
from mathutils.bvhtree import BVHTree
reset()
core=borrow('probe.py','def core():','core()\nfaces=')
exec(core[:core.index(" close('InternalEmission'")]+" return mesh.finish('InternalEmission',arm)")
emitter=core();bpy.context.view_layer.update()
def tri(o):
 f=np.empty(3*len(o.data.polygons),'i');o.data.polygons.foreach_get('vertices',f);return f.reshape(-1,3)
def deformed(o):
 m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 xyz=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',xyz);return xyz.reshape(-1,3)
f=tri(person);inside=tri(emitter);nv=len(person.data.vertices)
ids=np.empty(nv,'i');person.data.attributes['construction'].data.foreach_get('value',ids)
stage=temp/name;stage.mkdir(exist_ok=True)
np.vstack([f,inside+nv]).astype('i').tofile(stage/'tris.dat')
poses=[(i['clip'],i['frame']) for i in json.loads((art/'ExportHero3/Contacts.json').read_text())]
samples={};bounds={}
for k in extra:
 pts=[]
 for j in range(CLIPS[k][0]+1):
  action(k,j+1);pts.append([tuple(arm.pose.bones[s].tail) for s in ('head','hand_l','hand_r','pelvis')])
 p=np.array(pts);dist=np.sum((p[:,None]-p[None,:])**2,axis=(2,3))
 lo,hi=np.unravel_index(dist.argmax(),dist.shape);poses.extend([(k,int(lo)+1),(k,int(hi)+1)])
 bounds[k]=round(float(np.linalg.norm(p[0]-p[-1]))*1000,6)
def exportprobe():
 for i,(clip,fr) in enumerate(poses):
  if clip=='Bind':reset()
  else:action(clip,fr)
  (1000*np.vstack([deformed(person),deformed(emitter)])).astype('f').tofile(stage/('p%d.dat'%i))
 args=[str(temp.parent/'wc3/probe.exe'),str(nv+len(emitter.data.vertices)),str(len(f)),str(len(f)+len(inside)),str(len(poses))]
 subprocess.run(args,cwd=stage,check=True,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.IDLE_PRIORITY_CLASS)
 for i,(clip,fr) in enumerate(poses):
  data=stage/('view%d.dat'%i)
  count=(np.fromfile(data,'uint8').reshape(24,704,608)>1).sum((1,2))
  samples[clip+'_'+str(fr)]=count.tolist()
  if count.sum():print('LEAK',clip,fr,count.tolist(),flush=True)
  else:data.unlink()
  (stage/('p%d.dat'%i)).unlink()
if mode!='checkfit':exportprobe()
# Lower liner / body is group 2, free hanging hems 8 and separate weights or tools 9.
# Ignore the internal turned seam under the belt. Test the lower edges down to the boots.
tids=ids[f[:,0]]
reset();v0=deformed(person)
def subset(q):
 idx,ix=np.unique(q,return_inverse=True)
 return idx,ix.reshape(-1,3).tolist()
def treepart(v,q):return BVHTree.FromPolygons(v[q[0]].tolist(),q[1],all_triangles=True)
legset=subset(f[((tids==2)|(tids==3))&(v0[f,2].min(1)<.951)])
targets={k:subset(f[(tids==k)&(v0[f,2].max(1)<(.952 if k==8 else 1.66))]) for k in (4,8,9) if (tids==k).any()}
targets={k:q for k,q in targets.items() if len(q[0])}
checks=[];worst={}
for clip,(n,_) in extra.items():
 for frame in range(1,n+2):
  action(clip,frame);v=deformed(person);lower=None;fail={}
  for t,q in targets.items():
   a=v[q[0]];b=v[legset[0]]
   if np.any(a.max(0)<b.min(0)) or np.any(a.min(0)>b.max(0)):continue
   if lower==None:lower=treepart(v,legset)
   intersections=lower.overlap(treepart(v,q))
   if intersections:
    fail[str(t)]=len(intersections)
    if len(intersections)>worst.get(t,0):
     pts=np.array([v0[q[0][q[1][j][0]]] for i,j in intersections])*1000
     print('CROSS',clip,frame,t,len(pts),pts.min(0).round(),pts.max(0).round(),flush=True)
     worst[t]=len(intersections)
  if fail:checks.append([clip,frame,fail])
 print('swept',clip,len(checks),flush=True)
report=dict(views=24*len(samples),internal_pixels=sum(sum(q) for q in samples.values()),poses=samples,loop_delta_mm=bounds,idle_frames=sum(n+1 for n,_ in extra.values()),tested=list(targets),crossings=checks)
print('PROOF',name,report['views'],report['internal_pixels'],len(checks),bounds,flush=True)
persist('Checks.json' if mode!='checkfit' else 'Fit.json',report)
