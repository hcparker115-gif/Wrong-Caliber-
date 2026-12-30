"""Pinned bind-pose cloth relaxation. Preserve the seam allowances and hardware datums."""
from mesh import *
import numpy as np,os
cache=Path(os.environ['TEMP'])/'wc_hero1_panels.npz'
read=dict(np.load(cache)) if cache.exists() else {}
source={};panels={};meshes={}
def panel(name,rows,tag,bind,closed=True,caps=False):
 source[name]=xyz=np.array([[list(p) for p in r] for r in rows],dtype='f')
 if name in read and read[name].shape==xyz.shape:
  for j,row in enumerate(rows):
   for i,q in enumerate(row):row[i]=V(q)+V(read[name][j,i])
 panels[name]=np.array([[list(p) for p in r] for r in rows],dtype='f')
 skin(rows,tag,bind,caps,closed)
 return rows
def run():
 global read
 import hero1_cut as cut
 read={};new();cut.trousers(0);cut.jacket(0,0)
 sc=bpy.context.scene
 sc.gravity=(0,0,-9.81);sc.frame_start=1;sc.frame_end=11
 for k,a in source.items():
  l,n,_=a.shape
  p=(a.reshape(-1,3)*.001).tolist();fs=[]
  for j in range(l-1):
   for i in range(n):
    q=j*n+i;r=j*n+(i+1)%n
    fs.append((q,r,r+n,q+n))
  me=bpy.data.meshes.new(k);me.from_pydata(p,[],fs);me.update()
  obj=bpy.data.objects.new(k,me);sc.collection.objects.link(obj);meshes[k]=obj
  group=obj.vertex_groups.new(name='Baste')
  for j in range(l):
   z=float(a[j,:,2].mean())
   for i in range(n):
    w=.075
    if j in (0,1,l-1,l-2) or k=='torso' and (993<z<1062 or z>1420) or k.startswith('leg') and z>847:w=1
    elif i in (0,n//4,n*3//4) or k=='torso' and abs(i-n//2)<=1:w=.54
    elif k.startswith('leg') and abs(z-465)<75:w=.45
    elif k.startswith('arm') and z>1360:w=.75
    group.add([j*n+i],w,'REPLACE')
  mod=obj.modifiers.new('Cotton drill','CLOTH');settings=mod.settings
  settings.quality=6;settings.mass=.24;settings.air_damping=3;settings.vertex_group_mass=group.name
  settings.tension_stiffness=25;settings.compression_stiffness=14;settings.shear_stiffness=11;settings.bending_stiffness=.36
  settings.effector_weights.gravity=.48;mod.collision_settings.use_collision=False
  mod.point_cache.frame_start=1;mod.point_cache.frame_end=11
 for f in range(1,12):
  sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();dg.update()
  for o in meshes.values():o.evaluated_get(dg).data.vertices[0].co.copy()
 for k,obj in meshes.items():
  a=source[k];data=obj.evaluated_get(dg).data
  pos=np.array([p.co[:] for p in data.vertices]).reshape(a.shape)*1000
  delta=pos-a;length=np.linalg.norm(delta,axis=2)
  assert np.isfinite(delta).all()
  read[k]=delta*np.minimum(1,10/np.maximum(.01,length))[:,:,None]
  print(k,'11 frames, max mm before limit',float(length.max()),'mean',float(length.mean()),flush=True)
 np.savez_compressed(cache,**read)
