"""Single-body VAT producer for Wrong Caliber. Both old crowd folders are read only."""
from pathlib import Path
import sys,os,struct,json
sys.dont_write_bytecode=True
home=Path(__file__).resolve().parent
sys.path[:0]=[str(home),str(home.parent/'Hero'),str(home.parent/'Hero3')]
from spec import *
import bpy,bmesh,math
from mesh import *
import hero1_motion as hm
import patterns,motion,numpy as np
job=sys.argv[-1];FPS=15;FRAMES=82;MODE='test';AXES=np.array([1,-1,1],'f')
# Share the original serializers and readback checks. Do not run their build entrypoint.
src=(here.parent/'crowd.py').read_text(encoding='utf8')
exec(src[src.index('def read_attr'):src.index('def sample_rig')])
exec(src[src.index('def export_mesh'):src.index('def bake(v)')])
def fresh():
 global sc
 bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=15;sc.unit_settings.system='METRIC'
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=4;sc.cycles.use_denoising=True
 sc.cycles.max_bounces=3;sc.render.threads_mode='FIXED';sc.render.threads=5;sc.render.use_persistent_data=True
 sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.render.image_settings.file_format='PNG'
 sc.world=bpy.data.worlds.new('December');sc.world.color=(.39,.395,.399)
 bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.246,.214,.188,1);bg.inputs[1].default_value=.95
 bpy.context.preferences.filepaths.save_version=0
def paint(k):
 m=bpy.data.materials.new(name(k));m.use_nodes=True;n=m.node_tree.nodes;link=m.node_tree.links.new
 shader=n['Principled BSDF'];shader.inputs['Specular IOR Level'].default_value=.26
 for i,t in enumerate(['BaseColor','Roughness','Metallic','Normal']):
  if job=='vat_only' and t=='Normal':continue
  q=n.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(texture(k,t)),check_existing=True)
  if i:q.image.colorspace_settings.name='Non-Color'
  q.location=(-760,480-310*i)
  if i<3:link(q.outputs[0],shader.inputs[['Base Color','Roughness','Metallic'][i]])
  else:
   nd=n.new('ShaderNodeNormalMap');nd.location=(-330,-420);link(q.outputs[0],nd.inputs[1]);link(nd.outputs[0],shader.inputs['Normal'])
 return m
def reduce(ob,l,limit=None):
 goal=limit or [13930,3980,894][l];select(ob)
 # Reduce before skinning. Leave the hand-cut loops intact where the count allows.
 for j in range(4):
  n=tris(ob)
  if n<=goal:break
  mod=ob.modifiers.new('Distance','DECIMATE');mod.ratio=(goal-12)/n;mod.use_collapse_triangulate=True
  bpy.ops.object.modifier_move_to_index(modifier=mod.name,index=0);bpy.ops.object.modifier_apply(modifier=mod.name)
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.triangulate(bm,faces=list(bm.faces))
 bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES')
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
 if ob.name.startswith(('Z2_Bloom','Z2_Clerk')) and l==0:
  crown=[v for v in bm.verts if v.co.z>1.714 and abs(v.co.y)<.088 and -.113<v.co.x<.102]
  for _ in range(2):
   bmesh.ops.smooth_vert(bm,verts=crown,factor=.32,use_axis_x=True,use_axis_y=True,use_axis_z=True)
 for f in bm.faces:f.smooth=True
 for e in bm.edges:e.smooth=True
 bm.to_mesh(ob.data);bm.free();ob.data.update()
 for s in signs:
  bottom=[v for v in ob.data.vertices if v.co.z<.099 and v.co.y*s>0]
  zmin=min(v.co.z for v in bottom)
  for v in bottom:v.co.z-=zmin*sat((.1-v.co.z)/.052)
 ob.data.update()
 print('LEVEL',l,n,tris(ob),len(ob.data.vertices),flush=True)
 assert 200<tris(ob)<=goal
def verts(ob):
 return read_attr(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices,'co',3)
def topology(ob):
 me=ob.data;idx=read_attr(me.loops,'vertex_index',1,np.int32).ravel()
 uv=read_attr(me.uv_layers[0].uv,'vector',2)
 trisrc=idx.reshape(-1,3)
 keep=np.sort(np.unique(np.sort(trisrc,axis=1),axis=0,return_index=True)[1])
 idx=trisrc[keep].ravel();uv=uv.reshape(-1,3,2)[keep].reshape(-1,2)
 key=np.column_stack((idx,uv));keys,first,tri=np.unique(key,axis=0,return_index=True,return_inverse=True)
 return keys[:,0].astype(int),tri.reshape(-1,3),uv
def bake(k,l,ob,arm,acts,mat):
 kind=cast[k][1];sp=speed[kind];ids,tri,uv=topology(ob)
 print('VAT width',len(ids),flush=True)
 assert len(ids)<8192
 xyz=[];norm=[];an=[];support={};foot={}
 for s in signs:
  index=ob.vertex_groups['foot'+side(s)].index
  tag=np.array([any(g.group==index and g.weight>.999 for g in v.groups) and v.co.z<.073 for v in ob.data.vertices])
  foot[s]=np.flatnonzero(tag[ids]);assert len(foot[s])
 for clip,n,loop in clips:
  arm.animation_data.action=acts[clip];arm.animation_data.action_slot=acts[clip].slots[0]
  entry=dict(name=clip,first_frame=len(xyz),frame_count=n,fps=15,loop=loop)
  if not an:entry.update(ground_speed_cm_s=sp,distance_cm=[round(sp*j/15,5) for j in range(25)])
  an.append(entry)
  for i in range(n):
   sc.frame_set(i+1);me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
   xyz.append(read_attr(me.vertices,'co',3)[ids])
   normals=read_attr(me.vertices,'normal',3)[ids]
   bad=np.linalg.norm(normals,axis=1)<.5
   if np.any(bad):normals[bad]=[0,0,1]
   norm.append(normals)
 xyz=np.array(xyz);norm=np.array(norm)
 offsets=(xyz-xyz[0])*100*AXES
 path=fbx(k,l);pos=tex(k,l,'Pos');nrm=tex(k,l,'Nrm')
 export_mesh(path,xyz[0],tri,uv,mat,norm[0])
 save_exr(pos,offsets);save_exr(nrm,norm*AXES)
 qa=verify(path,pos,nrm,xyz,norm,tri,uv,mat,k,l)
 recon=xyz[0]*100+load_exr(pos,len(ids))*AXES
 shift=[];full=[]
 for s in signs:
  for i in range(24):
   if motion.step(kind,s,i)[1] and motion.step(kind,s,i+1)[1]:
    step=[sp/15,0,0];j=(i+1)%24;sel=foot[s]
    shift.append(np.linalg.norm(recon[j,sel]-recon[i,sel]+step,axis=1).max())
    full.append(np.linalg.norm(100*(xyz[j,sel]-xyz[i,sel])+step,axis=1).max())
 assert len(shift)==24 and max(shift)<.08,(len(shift),max(shift))
 diagnostics.append(dict(role=k,level=l,walk=kind,speed=sp,source_max_drift_cm=max(full),vat_max_drift_cm=max(shift),support_intervals=len(shift),boot_samples=sum(len(v) for v in foot.values()),walk_min_z_cm=float(recon[:24,:,2].min()),walk_max_floor_cm=float(recon[:24,:,2].min(axis=1).max()),fall_height_cm=float(recon[-1,:,2].max()),last_motion_cm=float(np.abs(recon[-1]-recon[-3]).max())))
 print('VERIFY',path.name,qa,diagnostics[-1],flush=True)
 return dict(mesh=path.name,position=pos.name,normal=nrm.name,width=len(ids),height=82,rows_per_frame=1,animations=an,qa=qa,bounds_min_cm=(xyz*AXES*100).min(axis=(0,1)).tolist(),bounds_max_cm=(xyz*AXES*100).max(axis=(0,1)).tolist(),max_offset_cm=float(np.linalg.norm(offsets,axis=2).max()))
def play(k,l,frames):
 # Playback uses each corner's imported VAT address, never source coordinates or actions.
 path=fbx(k,l);bpy.ops.import_scene.fbx(filepath=str(path),use_anim=False,use_image_search=False)
 ob,=bpy.context.selected_objects;me=ob.data
 ids=read_attr(me.loops,'vertex_index',1,np.int32).ravel()
 u=read_attr(me.uv_layers[1].uv,'vector',2)[:,0];w=len(me.vertices)
 lookup=np.full(w,-1,int);lookup[ids]=np.floor(u*w).astype(int);assert np.unique(lookup).size==w and lookup.min()==0
 xyz=read_attr(me.vertices,'co',3);pos=load_exr(tex(k,l,'Pos'),w);nrm=load_exr(tex(k,l,'Nrm'),w)
 mat=paint(k);res=[]
 for frame in frames:
  m=me.copy();m.materials.clear();m.materials.append(mat)
  m.vertices.foreach_set('co',(xyz+.01*pos[frame,lookup]*AXES).ravel());m.update()
  m.normals_split_custom_set_from_vertices((nrm[frame,lookup]*AXES).tolist())
  res.append(m)
 bpy.data.objects.remove(ob,do_unlink=True);return res
def link(what,m,xyz=(0,0,0),yaw=0):
 ob=bpy.data.objects.new(what,m);sc.collection.objects.link(ob);ob.location=xyz;ob.rotation_euler.z=radians(yaw);return ob
def light(center,scale=1):
 for p,energy,size,rgb in [((2.1,-2.7,2.54),302,2.23,(1,.86,.72)),((1.64,2.33,1.15),147,1.98,(.72,.87,1)),((-2.3,.97,2.06),251,2.1,(.92,.98,1)),((2.1,.1,-.32),45,1.96,(.98,.93,.8))]:
  d=bpy.data.lights.new('Window','AREA');d.energy=energy*scale**2;d.size=size*scale;d.color=rgb
  o=link('Window',d,V(center)+V(p)*scale);o.rotation_euler=(-V(p)).to_track_quat('-Z','Y').to_euler()
def shot(tag,target,az,el,w,h,span,ns=4,dist=6,persp=False):
 d=V((cos(radians(az))*cos(radians(el)),sin(radians(az))*cos(radians(el)),sin(radians(el))))
 cam=sc.camera=link('Camera',bpy.data.cameras.new('Camera'),V(target)+d*dist);cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
 cam.data.type='PERSP' if persp else 'ORTHO';cam.data.ortho_scale=span;cam.data.lens=36*dist/span
 sc.render.resolution_x=w;sc.render.resolution_y=h;sc.cycles.samples=ns;sc.render.filepath=str(renders/(tag+'.png'))
 bpy.ops.render.render(write_still=True)
def proof(k,mid):
 fresh();light((0,0,1),1.53)
 m=play(k,0,[0])[0]
 for j,deg in enumerate([0,90,180]):link(k,m,(0,(j-1)*1.19,0),deg)
 shot(name(k)+'_Views',(0,0,.924),0,1,1740,966,3.59,5)
 fresh();light(mid,.64);m=play(k,0,[0])[0];link(k,m)
 span=.52 if k in ('Baker','Guard','Shop','Bloom','Ground') else .412
 shot(name(k)+'_Head',V(mid)+Z*(.048 if span>.5 else 0),-24,-12 if k=='Postman' else 1,810,810,span,8)
 if k=='Docker':
  shot('Z2_Docker_40cm',V(mid)+X*.074-Z*.012,-19,-2,920,920,.384,10,.4,True)
  fresh();light((0,0,1),1.53);link(k,play(k,0,[0])[0]);shot('Z2_Docker_2m',(.06,0,.815),-14,3,720,1296,2.14,7,2,True)
def build(k):
 global diagnostics
 fresh();diagnostics=[];arm=hm.create();mat=paint(k)
 obs=[]
 for l in range(3):
  ob=patterns.model(k,l,arm);ob.data.materials.append(mat);reduce(ob,l)
  for iteration in range(5):
   width=len(topology(ob)[0]);print('WIDTH',width,flush=True)
   if width<8192:break
   reduce(ob,l,int(tris(ob)*min(.972,8030/width)))
  import uvfix
  uvfix.repair(ob.data)
  obs.append(ob)
 acts=motion.animate_set(arm,cast[k][1],obs[0])
 data=[bake(k,l,o,arm,acts,mat) for l,o in enumerate(obs)]
 arm.animation_data.action=acts['Shamble'];arm.animation_data.action_slot=acts['Shamble'].slots[0];sc.frame_start=1;sc.frame_end=24;sc.frame_set(1)
 mid=tuple(arm.pose.bones['head'].head.lerp(arm.pose.bones['head'].tail,.39))
 for ob in obs[1:]:ob.hide_set(True);ob.hide_render=True
 select(arm);bpy.data.orphans_purge(do_recursive=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(scenes/(name(k)+'.blend')),relative_remap=True,compress=True)
 (here/(name(k)+'.json')).write_text(json.dumps(dict(meshes=data,checks=diagnostics,mid=mid),indent=2))
 proof(k,mid)
if job=='audit':exec((here/'audit.py').read_text())
elif job=='repair_uv':
 import uvfix
 uvfix.refresh(globals())
elif job in cast:build(job)
elif job.startswith('cut_'):build(job.split('_')[-1])
elif job.startswith('proof_'):
 key=job.split('_')[1];proof(key,json.loads((here/(name(key)+'.json')).read_text())['mid'])
else:exec((here/'line.py').read_text())
