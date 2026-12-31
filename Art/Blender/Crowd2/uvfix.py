"""Open subpixel wedges left by cap or decimation collapse without changing VAT indices."""
from pathlib import Path
import numpy as np
def repair(mesh):
 ids=np.empty(len(mesh.loops),'i');mesh.loops.foreach_get('vertex_index',ids)
 layer=mesh.uv_layers[0].uv
 uv=np.empty((len(ids),2),'f');layer.foreach_get('vector',uv.ravel())
 keys,idx=np.unique(np.column_stack((ids,uv)),axis=0,return_inverse=True)
 idx=idx.reshape(-1,3);xy=keys[:,1:].astype('f').copy()
 outside=xy>1
 xy[outside]=.985-.46*(xy[outside]-1)
 assert np.isfinite(xy).all() and xy.min()>=0 and xy.max()<=1,(mesh.name,xy.min(),xy.max())
 rng=np.random.default_rng(415)
 for iteration in range(9):
  a,b,c=xy[idx].transpose((1,0,2));u,v=(b-a).T;x,y=(c-a).T
  small=np.flatnonzero(abs(u*y-v*x)<1.e-10)
  if not iteration:n=len(small)
  if not len(small):break
  sel=np.unique(idx[small])
  xy[sel]+=rng.uniform(-.00024,.00024,(len(sel),2)).astype('f')
 if n or outside.any():layer.foreach_set('vector',xy[idx].ravel());mesh.update()
 return n+int(outside.sum())
def refresh(api):
 import bpy,json
 from spec import cast,scenes,here,name,fbx
 report={}
 for k in cast:
  path=scenes/(name(k)+'.blend')
  bpy.ops.wm.open_mainfile(filepath=str(path));sc=bpy.context.scene
  bpy.context.preferences.filepaths.save_version=0
  arm=bpy.data.objects['Armature'];arm.animation_data.action=bpy.data.actions['A_Z2_Shamble'];arm.animation_data.action_slot=arm.animation_data.action.slots[0];sc.frame_set(1)
  changed=0
  for l in range(3):
   ob=bpy.data.objects[name(k)+'_LOD'+str(l)];ob.hide_set(False)
   orig,t0,uv0=api['topology'](ob)
   fixed=repair(ob.data);changed+=fixed;report[ob.name]=fixed
   ids,tri,uv=api['topology'](ob)
   assert np.array_equal(orig,ids) and np.array_equal(ids[tri],orig[t0])
   if fixed:
    me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    arr=api['read_attr'];co=arr(me.vertices,'co',3)[ids];nr=arr(me.vertices,'normal',3)[ids]
    nr[np.linalg.norm(nr,axis=1)<.5]=[0,0,1]
    api['export_mesh'](fbx(k,l),co,tri,uv,ob.data.materials[0],nr)
   ob.hide_set(l!=0)
  if changed:
   api['select'](arm);bpy.ops.wm.save_as_mainfile(filepath=str(path),relative_remap=True,compress=True)
 (here/'wedge-repairs.json').write_text(json.dumps(report,indent=1))
