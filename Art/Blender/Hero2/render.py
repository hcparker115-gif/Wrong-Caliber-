"""Head-only inspection. No dependency on any previous worker mesh or map."""
from pathlib import Path
import bpy,bmesh,os,sys,json,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
import numpy as np
here=Path(__file__).resolve().parent
art=here.parents[1];out=art/'ExportHero2'/'Ellis';proof=art/'Concepts'/'Hero'
cache=Path(os.environ['TEMP'])/'wc2_ellis'
args=sys.argv[sys.argv.index('--')+1:];stage=int(args[0])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.threads_mode='FIXED';sc.render.threads=5;sc.render.fps=30
sc.render.engine='CYCLES';sc.cycles.samples=4;sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.use_denoising=True
sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
world=bpy.data.worlds.new('Studio');world.use_nodes=True;sc.world=world
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.39,.355,.345,1);bg.inputs[1].default_value=.92
sc.view_settings.view_transform='AgX'
pack=np.load(cache/('sculpt%d.npz'%stage));uv=pack['uv'];pos=pack['points'];faces=json.loads((cache/('faces%d.json'%stage)).read_text())
scale=.000735
def make(name,pts,fs):
 me=bpy.data.meshes.new(name);me.from_pydata((pts*scale).tolist(),[],fs);me.update()
 o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);return o
head=make('Ellis',pos,faces)
me=head.data;lay=me.uv_layers.new(name='UVMap')
coord=[]
for p in me.polygons:
 coords=uv[list(p.vertices)].copy()
 if np.ptp(coords[:,0])>400:coords[coords[:,0]<-390,0]+=800
 if len(coords)>10:
  for j in range(len(coords)):coord.extend((.85+.012*math.cos(j*math.tau/len(coords)),.018+.012*math.sin(j*math.tau/len(coords))))
 else:
  for u,d in coords:coord.extend(((u+400)/800+.5/2048,1-((d-8)/416*1151+.5)/1152))
 p.use_smooth=True
lay.data.foreach_set('uv',coord)
bm=bmesh.new();bm.from_mesh(me);bm.normal_update()
def audit(bm):
 bm.verts.index_update();bm.faces.index_update()
 todo=set(bm.verts);sizes=[]
 while todo:
  q=[todo.pop()];count=0
  while q:
   v=q.pop();count+=1
   for edge in v.link_edges:
    w=edge.other_vert(v)
    if w in todo:todo.remove(w);q.append(w)
  sizes.append(count)
 vol=bm.calc_volume(signed=True)
 tree=BVHTree.FromBMesh(bm)
 bm.faces.ensure_lookup_table()
 intersections=[(i,j) for i,j in tree.overlap(tree) if i<j and set(bm.faces[i].verts).isdisjoint(bm.faces[j].verts)]
 result=dict(components=len(sizes),boundary=sum(e.is_boundary for e in bm.edges),nonmanifold=sum(not e.is_manifold for e in bm.edges),inconsistent_edges=sum(not e.is_contiguous for e in bm.edges),volume_l=vol*1000,degenerate=sum(f.calc_area()<1e-13 for f in bm.faces),self_intersection_pairs=len(intersections),vertices=len(bm.verts),triangles=sum(len(f.verts)-2 for f in bm.faces))
 print('audit',result,flush=True)
 if intersections:print('locations',[[uv[v.index].tolist() for v in bm.faces[i].verts][:2] for i,j in intersections[:8]],flush=True)
 return result
result=audit(bm)
if result['inconsistent_edges'] or result['volume_l']<0:bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.normal_update()
result=audit(bm);initial=[f.normal.copy() for f in bm.faces]
# A coherent shell can be consistently inside-out. Resolve orientation by signed volume.
if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:]);bm.normal_update()
assert bm.calc_volume(signed=True)>0 and result['inconsistent_edges']==0
result['flips']=sum(1 for a,b in zip(initial,bm.faces) if a.dot(b.normal)<0)
bm.to_mesh(me);bm.free();me.update()
(out/('audit_%d.json'%stage)).write_text(json.dumps(result,indent=2))
def material():
 m=bpy.data.materials.new('Ellis • projected skin');m.use_nodes=True
 n=m.node_tree.nodes;link=m.node_tree.links.new
 sh=next(i for i in n if i.type=='BSDF_PRINCIPLED')
 for j,key in enumerate(['BaseColor','Roughness','Normal','AO','Curvature']):
  im=n.new('ShaderNodeTexImage');im.name=key;im.location=(-760,400-j*310)
  texdir=cache/('v%d'%stage)
  im.image=bpy.data.images.load(str((texdir if texdir.exists() else out)/f'T_Ellis_{key}.png'))
  if j:im.image.colorspace_settings.name='Non-Color'
  if j<2:link(im.outputs[0],sh.inputs[['Base Color','Roughness'][j]])
  if j==2:
   norm=n.new('ShaderNodeNormalMap');norm.location=(-340,0);norm.inputs[0].default_value=.74
   link(im.outputs[0],norm.inputs[1]);link(norm.outputs[0],sh.inputs['Normal'])
 sh.inputs['Specular IOR Level'].default_value=.28
 return m
me.materials.append(material())
head.hide_render=True;head.hide_set(True)
bpy.ops.object.camera_add(location=(3,0,0));cam=bpy.context.object;sc.camera=cam
cam.rotation_euler=Vector((-1,0,0)).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO'
def render(name,w,h,span,samples=4):
 sc.render.resolution_x=w;sc.render.resolution_y=h;sc.cycles.samples=samples
 cam.data.ortho_scale=span*scale;sc.render.filepath=str(proof/(name+'.png'))
 bpy.ops.render.render(write_still=True)
def light():
 for l,power,size,col in [((1.5,-1.5,1.72),91,1.32,(1,.945,.90)),((1,1.3,.32),39,1.44,(.84,.91,1)),((-.98,.75,.91),83,1.1,(1,.94,.88))]:
  bpy.ops.object.light_add(type='AREA',location=l);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=col
  o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
objects=[]
draw=[head]
if stage==3:
 data=np.load(cache/'groom.npz')
 groom=make('Ellis_Groom',data['points'],data['faces'].tolist())
 mesh=groom.data;lay=mesh.uv_layers.new(name='UVMap')
 lay.data.foreach_set('uv',data['coords'].astype('f').flatten())
 m=bpy.data.materials.new('Ellis • curls and stubble');m.use_nodes=True
 n=m.node_tree.nodes;link=m.node_tree.links.new;sh=next(i for i in n if i.type=='BSDF_PRINCIPLED')
 img=n.new('ShaderNodeTexImage');img.image=bpy.data.images.load(str(out.parent/'Groom'/'T_Groom_Fibres.png'));img.location=(-550,90)
 link(img.outputs[0],sh.inputs['Base Color']);link(img.outputs[1],sh.inputs['Alpha'])
 sh.inputs['Roughness'].default_value=.84;sh.inputs['Specular IOR Level'].default_value=.16
 mesh.materials.append(m);groom.hide_render=True;groom.hide_set(True);draw.append(groom)
 sc.cycles.transparent_max_bounces=24
def clear():
 for obj in objects:bpy.data.objects.remove(obj,do_unlink=True)
 objects.clear()
def view(yaw,pitch,cy,cz,span=430,center=(0,0,-215),source=None):
 r=Matrix.Rotation(math.radians(pitch),3,'Y')@Matrix.Rotation(math.radians(yaw),3,'Z')
 q=430/span
 m=Matrix.Translation(Vector((0,cy,cz))*scale)@r.to_4x4()@Matrix.Scale(q,4)@Matrix.Translation(Vector(center)*(-scale))
 for src in source or draw:
  o=src.copy();sc.collection.objects.link(o);o.hide_render=False;o.hide_set(False);o.matrix_world=m;objects.append(o)
if 'review' in args:
 light()
 views=[(0,0,430,(0,0,-215)),(42,0,430,(7,0,-215)),(90,0,430,(22,0,-215)),(0,-34,174,(160,0,-209)),(98,0,139,(-6,-108,-209)),(-98,0,139,(-6,108,-209))]
 for i,(yaw,pitch,span,centre) in enumerate(views):
  view(yaw,pitch,0,0,span,centre)
  render('Hero2_view%d_%d'%(stage,i),640 if stage==3 else 560,640 if stage==3 else 560,430,7 if stage==3 else 4)
  clear()

if 'leak' in args:
 clear()
 for ob in list(sc.objects):
  if ob.type=='LIGHT':bpy.data.objects.remove(ob,do_unlink=True)
 sc.view_settings.view_transform='Standard';sc.cycles.use_denoising=False;sc.cycles.max_bounces=0;sc.cycles.transparent_max_bounces=16
 bg.inputs[0].default_value=(1,0,1,1);bg.inputs[1].default_value=1
 def black_or_light(emit=False):
  m=bpy.data.materials.new('Magenta emission' if emit else 'Opaque outside only')
  m.use_nodes=True;t=m.node_tree;n=t.nodes;link=t.links.new;n.clear()
  output=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission')
  e.inputs[0].default_value=(1,0,1,1) if emit else (0,0,0,1)
  if emit:link(e.outputs[0],output.inputs[0])
  else:
   mix=n.new('ShaderNodeMixShader');geo=n.new('ShaderNodeNewGeometry');trans=n.new('ShaderNodeBsdfTransparent')
   link(geo.outputs['Backfacing'],mix.inputs[0]);link(e.outputs[0],mix.inputs[1]);link(trans.outputs[0],mix.inputs[2]);link(mix.outputs[0],output.inputs[0])
   m.use_backface_culling=True
  return m
 me.materials[0]=black_or_light()
 glow=black_or_light(True)
 sources=[head]
 for cx,cy,cz,rx,ry,rz in [(5,0,-160,85,66,102),(55,0,-251,65,54,53),(143,0,-204,21,20,13),(-2,0,-358,37,36,42),(0,-89,-204,12,12,18),(0,89,-204,12,12,18)]:
  bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10)
  obj=bpy.context.object
  for v in obj.data.vertices:v.co=Vector((cx+v.co.x*rx,cy+v.co.y*ry,cz+v.co.z*rz))*scale
  obj.data.materials.append(glow);obj.hide_render=True;obj.hide_set(True);sources.append(obj)
 views=[(y,p) for p in (0,-39,37) for y in (0,45,90,135,180,225,270,315)]
 for j,(yaw,pitch) in enumerate(views):view(yaw,pitch,(j%8-3.5)*536,(1-j//8)*536,430,(15,0,-215),sources)
 sc.cycles.samples=1;sc.cycles.filter_width=.05
 render('Hero2_daylight',2560,960,536*8,1)
 print('daylight',views,flush=True)

if 'save' in args:exec(compile((here/'save.py').read_text(encoding='utf8'),'save.py','exec'))
