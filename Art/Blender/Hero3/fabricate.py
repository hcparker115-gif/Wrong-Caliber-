"""Closed manufacturing primitives on the 53-bone millimetre block."""
import os,json,sys
from pathlib import Path
import mesh,numpy as np,fibre
from mesh import *
here=Path(__file__).resolve().parent
root=here.parents[1];out=root/'ExportHero3';proof=root/'Concepts/Hero';temp=Path(os.environ['TEMP'])/'wc3'
parts={};anchors={};mats={};indexes={}
def begin():
 mesh.new();indexes.clear()
def mat(group,slot='Surface'):
 key=group+'_'+slot
 if key in mats:return mats[key]
 m=bpy.data.materials.new(key);mats[key]=m;m.use_nodes=True
 n=m.node_tree.nodes;link=m.node_tree.links.new;sh=next(i for i in n if i.type=='BSDF_PRINCIPLED')
 for k,tag in enumerate(['BaseColor','Roughness','Metallic','Normal','Paint']):
  node=n.new('ShaderNodeTexImage');node.location=(-840,370-292*k);node.label=tag
  node.image=bpy.data.images.load(str(out/'Maps'/group/f'T_{group}_{tag}.png'),check_existing=True)
  if k:node.image.colorspace_settings.name='Non-Color'
  if k<3:link(node.outputs[0],sh.inputs[['Base Color','Roughness','Metallic'][k]])
  if k==3:
   nn=n.new('ShaderNodeNormalMap');nn.location=(-340,-160);nn.inputs[0].default_value=.84;link(node.outputs[0],nn.inputs[1]);link(nn.outputs[0],sh.inputs['Normal'])
 if slot=='Surface':fibre.nodes(m,sh,nn,out)
 if group in ('Yard','Loader','Forge','Watch','Oxide'):sh.inputs['Specular IOR Level'].default_value=.146
 if group=='Drill':sh.inputs['Specular IOR Level'].default_value=.145
 if group=='Leather':sh.inputs['Specular IOR Level'].default_value=.213
 if group=='Head' and slot=='Surface':sh.inputs['Specular IOR Level'].default_value=.24
 if slot in ('LampGlass','SmokeGlass'):
  sh.inputs['Transmission Weight'].default_value=.80 if slot=='LampGlass' else .045;sh.inputs['IOR'].default_value=1.46
  sh.inputs['Coat Weight'].default_value=.022
  if slot=='SmokeGlass':
   dim=n.new('ShaderNodeVectorMath');dim.operation='SCALE';dim.inputs['Scale'].default_value=.168;link(sh.inputs['Base Color'].links[0].from_socket,dim.inputs[0]);link(dim.outputs[0],sh.inputs['Base Color']);sh.inputs['Specular IOR Level'].default_value=.052;sh.inputs['Coat Weight'].default_value=.006
  else:
   m.node_tree.links.remove(sh.inputs['Base Color'].links[0]);sh.inputs['Base Color'].default_value=(.94,.83,.62,1)
   sh.inputs['Emission Color'].default_value=(1,.61,.26,1);sh.inputs['Emission Strength'].default_value=.07
 if slot=='LampGlass':
  for key0 in ('Roughness','Normal','Metallic'):
   for lk in list(sh.inputs[key0].links):m.node_tree.links.remove(lk)
  sh.inputs['Emission Strength'].default_value=0
  sh.inputs['Transmission Weight'].default_value=1
  sh.inputs['Roughness'].default_value=.036
  sh.inputs['Base Color'].default_value=(.985,.972,.94,1)
  sh.inputs['IOR'].default_value=1.47
  # Thin clear window. Most rays reach the reflector, the rest see the curved cover.
  thin=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.235
  link(thin.outputs[0],mix.inputs[1]);link(sh.outputs[0],mix.inputs[2]);link(mix.outputs[0],next(a for a in n if a.type=='OUTPUT_MATERIAL').inputs[0])
 if slot=='SmokeGlass':
  sh.inputs['Specular IOR Level'].default_value=.135;sh.inputs['Coat Weight'].default_value=.11;sh.inputs['Coat Roughness'].default_value=.07
 if slot=='LampGlow':
  sh.inputs['Emission Color'].default_value=(1,.63,.24,1);sh.inputs['Emission Strength'].default_value=2.65
 return m
def determinant(f,origin):
 (a,b,c),(d,e,g),(h,i,j)=[tuple(v.co[k]-origin[k] for k in range(3)) for v in f.verts]
 return a*(e*j-g*i)+b*(g*h-d*j)+c*(d*i-e*h)
def signed(bm,fix=False,drop=False):
 bm.normal_update();bm.faces.index_update();todo=set(bm.faces);neg=0;total=0
 while todo:
  f=todo.pop();q=[f];island=[]
  while q:
   a=q.pop();island.append(a)
   for e in a.edges:
    for g in e.link_faces:
     if g in todo:todo.remove(g);q.append(g)
  total+=1;origin=island[0].verts[0].co
  volume=fsum(determinant(f,origin) for f in island)
  if drop and abs(volume)<1e-16:
   bmesh.ops.delete(bm,geom=list({v for face0 in island for v in face0.verts}),context='VERTS')
   continue
  if volume<0:
   neg+=1
   if fix:bmesh.ops.reverse_faces(bm,faces=island)
 bm.normal_update()
 return total,neg
def close(name,bone,socket,group='Head'):
 me=bpy.data.meshes.new(name);me.from_pydata(mesh.vs,[],mesh.fs);me.update()
 mslots=['Surface']+list(dict.fromkeys(indexes.values()))
 for k in mslots:me.materials.append(mat(group,k))
 for j,k in indexes.items():me.polygons[j].material_index=mslots.index(k)
 lay=me.uv_layers.new(name='UVMap');lay.data.foreach_set('uv',[x for pair in mesh.coords for x in pair])
 if name in ('Belt','Cup','Pouch','Glove_r','Glove_l','Boot_l','Boot_r','Sling','FP_Hide','Boiler'):
  bounds=[(min(v.co[i] for v in me.vertices),max(v.co[i] for v in me.vertices)) for i in range(3)]
  # Orthogonal hide and tin cuts, measured in metres, so long thin parts keep uniform grain.
  for f in me.polygons:
   idx=f.loop_start;u,v=lay.data[idx].uv;tile=int(u*4)+4*(3-int(v*4))
   if name=='Boiler':
    if tile not in (15,2):continue
   elif tile not in (0,1,2,3,4,5,8,10,12,13):continue
   axis=max(range(3),key=lambda k:abs(f.normal[k]));a,b=[k for k in range(3) if k!=axis]
   span=.188 if name in ('Pouch','Cup') else .142 if tile else .109
   # A mirrored repeat can flatten a whole triangle across the fold line.
   # Select one chart per face and keep the two local slopes nonzero.
   if tile==2 and group=='Drill':span=.207
   def chart(axis):
    if name in ('Pouch','Glove_r','Glove_l'):
     lo,hi=bounds[axis]
     return lambda x:.04+.92*(x-lo)/(hi-lo)
    points=[me.vertices[me.loops[i].vertex_index].co[axis] for i in f.loop_indices]
    lo,hi=min(points),max(points);mid=(lo+hi)*.5
    scale=min(.90/span,.93/max(hi-lo,1e-7))
    anchor=.50+.78*((mid/span+.173)%1-.5)
    offset=max(.032-lo*scale,min(.968-hi*scale,anchor-mid*scale))
    return lambda x:offset+scale*x
   ua=chart(a);vb=chart(b)
   for i in f.loop_indices:
    p=me.vertices[me.loops[i].vertex_index].co;lay.data[i].uv=uv(tile,ua(p[a]),vb(p[b]))
 if group=='Head':
  # Stamp the return lips at a constant scale. Meridional UVs elongate
  # tiny enamel chips along long, narrow turned edges.
  for f in me.polygons:
   u,v=lay.data[f.loop_start].uv;tile=int(4*u)+4*(3-int(4*v))
   if tile not in (1,2,5,6,8,10,13,15) or (name=='HardHat' and f.center.z>1.694 and tile==1) or (name.startswith('Filter') and tile==10 and len(f.vertices)==3):continue
   a=max(range(3),key=lambda k:abs(f.normal[k]));j0,j1=[k for k in range(3) if k!=a]
   span=.105 if tile in (1,2,8,15) else .089
   def tap(t):return .06+.88*abs((t/span+1.48)%2-1)
   for li in f.loop_indices:
    p=me.vertices[me.loops[li].vertex_index].co
    lay.data[li].uv=uv(tile,tap(p[j0]),tap(p[j1]))
 for j,slot in indexes.items():
  if slot not in ('LampGlass','SmokeGlass'):continue
  for i in me.polygons[j].loop_indices:
   p=me.vertices[me.loops[i].vertex_index].co*1000
   u,v=((p.y/71,(p.z-1761)/71) if slot=='LampGlass' else ((p.y-copysign(42,p.y))/66,(p.z-1651)/66))
   lay.data[i].uv=uv(7,.5+u,.5+v)
 if name.startswith('Boot'):
  for f in me.polygons:
   x,y=lay.data[f.loop_start].uv;tile=int(x*4)+4*(3-int(y*4))
   if tile in (1,3,4,8):
    for i in f.loop_indices:
     p=me.vertices[me.loops[i].vertex_index].co*1000
     lay.data[i].uv=uv(10,sat((p.x+100)/307),sat(p.z/184))
 # Brass on routed rods and rings uses a constant physical scratch length.
 for f in me.polygons:
  u,v=lay.data[f.loop_start].uv
  if int(4*u)+4*(3-int(4*v))!=6:continue
  axis=max(range(3),key=lambda k:abs(f.normal[k]))
  x,y=[k for k in range(3) if k!=axis]
  for li in f.loop_indices:
   t=me.vertices[me.loops[li].vertex_index].co
   def mirror(x):return .02+.96*abs((x/.048+1.17)%2-1)
   lay.data[li].uv=uv(6,mirror(t[x]),mirror(t[y]))
 fibre.assign(me,name,group)
 ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
 gs={b:ob.vertex_groups.new(name=b) for b in set(k for w in mesh.ws for k in w)}
 for i,w in enumerate(mesh.ws):
  for k,v in w.items():
   if v>.000001:gs[k].add([i],v,'REPLACE')
 bm=bmesh.new();bm.from_mesh(me)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 for f in bm.faces:
  f.smooth=len(f.verts)<7
  if name=='Lamp' and f.material_index==0 and .111<f.calc_center_median().x<.135 and abs(f.normal.x)>.23:f.smooth=False
  if name.startswith('Filter') and len(f.verts)==3:f.smooth=False
 for e in bm.edges:
  if name=='Boiler' and e.verts[0].co.y<-.202 and 1.076<e.verts[0].co.z<1.241:continue
  if name!='Hood' and e.is_manifold and e.calc_face_angle()>1.06:e.smooth=False
 bmesh.ops.triangulate(bm,faces=list(bm.faces));signed(bm,True)
 bm.to_mesh(me);bm.free();me.update()
 ob.parent=rig;ob.modifiers.new('Working Party','ARMATURE').object=rig
 parts[name]=ob;anchors[name]={'bone':bone,'position_mm':list(socket),'atlas':group,'socket':'S_'+name}
 ob['socket']='S_'+name;ob['anchor_bone']=bone
 print(name,tris(ob),flush=True);return ob
def lathe(c,n,spec,t,b='head',ns=40,ring=False,slot=None):
 n=V(n).normalized();c=V(c);a=n.orthogonal().normalized();d=n.cross(a)
 rows=[[c+n*z+r*(a*cos(i*tau/ns)+d*sin(i*tau/ns)) for i in range(ns)] for z,r in spec]
 first=len(mesh.fs)
 if not ring:skin(rows,t,b)
 else:connect(rows,t,b)
 if slot:
  for j in range(first,len(mesh.fs)):indexes[j]=slot
 return rows
def connect(rows,t,b):
 # Closed toroidal section. Both seams share indices.
 ix=[[vertex(p,b) for p in row] for row in rows];l=len(rows);n=len(rows[0])
 for j in range(l):
  h=(j+1)%l
  for i in range(n):
   k=(i+1)%n;u=i/n;v=(i+1)/n
   face([ix[j][i],ix[j][k],ix[h][k],ix[h][i]],t if type(t)!=list else t[j],[(u,j/l),(v,j/l),(v,(j+1)/l),(u,(j+1)/l)])
def wire(path,r,t,b,n=6):
 path=list(map(V,path));rows=[]
 for j,p in enumerate(path):
  axis=(path[(j+1)%len(path)]-path[j-1]).normalized()
  u=axis.orthogonal().normalized() if not j else (u-axis*u.dot(axis)).normalized()
  v=axis.cross(u);rows.append([p+r*(u*cos(k*tau/n)+v*sin(k*tau/n)) for k in range(n)])
 connect(rows,t,b)
def frame(c,u,v,w,h,r,t,b,n=5,steps=4):
 row=[];rr=min(w,h)*.23
 for k,(i,j) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
  for q in range(steps):
   a=(k+q/(steps-1))*pi/2;row.append(V(c)+u*(i*(w/2-rr)+rr*cos(a))+v*(j*(h/2-rr)+rr*sin(a)))
 wire(row,r,t,b,n)
def sheet(rows,offset,t,b):
 # A pattern with its own turned returns. Identical winding except inner surface.
 ix=[];l=len(rows);n=len(rows[0])
 for side0 in (0,1):
  layer=[[vertex(V(q)+side0*(offset(q) if callable(offset) else offset),b) for q in row] for row in rows];ix.append(layer)
  for j in range(l-1):
   for i in range(n-1):
    st=[(i/(n-1),j/(l-1)),((i+1)/(n-1),j/(l-1)),((i+1)/(n-1),(j+1)/(l-1)),(i/(n-1),(j+1)/(l-1))]
    face([layer[j][i],layer[j][i+1],layer[j+1][i+1],layer[j+1][i]],t,st)
 def edge(a):return a[0]+[r[-1] for r in a[1:]]+a[-1][-2::-1]+[r[0] for r in a[-2:0:-1]]
 a,k=map(edge,ix)
 for i in range(len(a)):face([a[i-1],a[i],k[i],k[i-1]],t,[(0,0),(.21,0),(.21,.09),(0,.09)])
 return edge(rows)
def sewing(path,r,t,b,step=8):
 for p,q in zip(path,path[1:]):
  p=V(p);q=V(q);n=max(1,round((p-q).length/step))
  for i in range(n):tube([p.lerp(q,(i+.09)/n),p.lerp(q,(i+.79)/n)],r,t,b,3)
def sampleloop(n):return [i*tau/n-pi for i in range(n)]
def bolt(c,n,r=2.4,b='head',tag=6):
 c=V(c);n=V(n).normalized();lathe(c,n,[(-1,r),(.68,r),(1.05,r*.73)],tag,b,10)
 u=n.orthogonal().normalized()
 tube([c+n*1.03-u*r*.57,c+n*1.03+u*r*.57],r*.108,12,b,4)
