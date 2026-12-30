"""Millimetre pattern cutting and shared trim-space UVs."""
import bpy,bmesh,math
from math import *
from mathutils import Vector as V, Matrix, Quaternion
from catalog import *
X,Y,Z=map(V,[(1,0,0),(0,1,0),(0,0,1)])
signs=(-1,1)
def side(s):return '_l' if s>0 else '_r'
def sat(t):return max(0,min(1,t))
def sp(a,p):return copysign(abs(a)**p,a)
def gauss(x,r):return exp(-(x/r)**2)
def blend(a,b,t):
 t=sat(t);t=t*t*(3-2*t)
 return {a:1-t,b:t}
def trunk(p):
 z=p.z
 for j,h in enumerate((1000,1150,1325,1480,1550)):
  if z<h+65:return blend(('pelvis','spine_01','spine_02','spine_03','neck_01')[j],('spine_01','spine_02','spine_03','neck_01','head')[j],(z-h+65)/130)
 return 'head'
def leg(s):
 a=side(s)
 def bind(q):
  if q.z>700:return blend('thigh'+a,'pelvis',(q.z-820)/155)
  if q.z>280:return blend('calf'+a,'thigh'+a,(q.z-390)/166)
  return blend('foot'+a,'calf'+a,(q.z-85)/115)
 return bind
def arm(s):
 a=side(s)
 def bind(q):
  if q.z>1310:return blend('upperarm'+a,'clavicle'+a,(q.z-1365-(abs(q.y)-200)*.48)/128)
  if q.z>1000:return blend('lowerarm'+a,'upperarm'+a,(q.z-1080)/156)
  return blend('hand'+a,'lowerarm'+a,(q.z-855)/89)
 return bind
def uv(tag,u,v):return ((tag%4+.04+.92*u)/4,1-(tag//4+.96-.92*v)/4)
def select(o):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def tris(o):return sum(len(f.vertices)-2 for f in o.data.polygons)
def new():
 global vs,fs,ws,coords,trans
 vs=[];fs=[];ws=[];coords=[];trans=lambda q:q
def vertex(q,b):
 p=trans(V(q));w=b(p) if callable(b) else b
 vs.append(p*.001);ws.append({w:1} if isinstance(w,str) else w)
 return len(vs)-1
def face(idx,tag,st):
 fs.append(idx);coords.extend(uv(tag,u,v) for u,v in st)
def skin(rows,t,b,caps=True,close=True,vv=None):
 n=len(rows[0]);l=len(rows)
 ix=[[vertex(q,b) for q in row] for row in rows]
 for j in range(l-1):
  a,c=(vv[j],vv[j+1]) if vv else (j/(l-1),(j+1)/(l-1))
  for i in range(n-1+int(close)):
   k=(i+1)%n;u=i/(n-1+int(close));v=(i+1)/(n-1+int(close))
   face([ix[j][i],ix[j][k],ix[j+1][k],ix[j+1][i]],t[j] if type(t)==list else t,[(u,a),(v,a),(v,c),(u,c)])
 if caps:
  for j in [0,-1]:
   order=list(range(n)) if j else list(reversed(range(n)))
   face([ix[j][i] for i in order],t[j] if type(t)==list else t,[(.5+.47*cos(tau*i/n),.5+.47*sin(tau*i/n)) for i in order])
def loft(spec,t,b,n=16,p=.9,warp=None,caps=True):
 rows=[]
 for j,(z,x,y,rx,ry) in enumerate(spec):
  row=[]
  for i in range(n):
   a=tau*i/n-pi;q=V((x+sp(cos(a),p)*rx,y+sp(sin(a),p)*ry,z))
   if warp:q=warp(q,j,a)
   row.append(q)
  rows.append(row)
 skin(rows,t,b,caps)
 return rows
def oval(c,r,t,b,n=12,k=7):
 x,y,z=c;rx,ry,rz=r
 loft([(z+rz*sin(a),x,y,rx*cos(a),ry*cos(a)) for a in [-1.49+2.98*j/k for j in range(k+1)]],t,b,n,1)
def tube(path,r,t,b,n=8,flat=1,guide=None):
 path=list(map(V,path));rows=[]
 for j,q in enumerate(path):
  d=(path[min(j+1,len(path)-1)]-path[max(0,j-1)]).normalized()
  if guide is not None:u=d.cross(guide).normalized()
  elif j:u=(u-d*u.dot(d)).normalized()
  else:u=d.orthogonal().normalized()
  v=d.cross(u);rr=r[j] if type(r)==list else r
  rows.append([q+rr*(cos(i*tau/n)*u+flat*sin(i*tau/n)*v) for i in range(n)])
 skin(rows,t,b)
def stud(c,r,t,b,d=X,n=10):
 tube([V(c)-d*1.6,V(c)+d*1,V(c)+d*2.4],[r,r,r*.76],t,b,n)
def box(c,size,t,b,be=2,rot=None):
 x,y,z=[a*.5 for a in size];e=min(be,x*.55,y*.55,z*.55)
 rows=[]
 for h,o in [(-z,e*.72),(-z+e,0),(z-e,0),(z,e*.72)]:
  ring=[]
  for i,j in ((1,1),(-1,1),(-1,-1),(1,-1)):
   pair=[(i*(x-o),j*(y-e)),(i*(x-e),j*(y-o))]
   if i*j<0:pair.reverse()
   for a,d in pair:
    q=V((a,d,h));ring.append(V(c)+(rot@q if rot else q))
  rows.append(ring)
 skin(rows,t,b)
def label(c,w,h,b,t=15,back=False,angle=0):
 rot=Matrix.Rotation(angle,3,'X')
 pts=[V(c)+rot@V((0,u*w*(-1 if back else 1),v*h)) for u,v in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
 face([vertex(q,b) for q in pts],t,[(0,0),(1,0),(1,1),(0,1)])
def stripe(path,w,t,b,axis=Y,thick=3):
 rows=[]
 for i,q in enumerate(path):
  d=(V(path[min(i+1,len(path)-1)])-V(path[max(i-1,0)])).normalized()
  a=d.cross(axis).normalized();u=a.cross(d).normalized()
  rows.append([V(q)+u*w*.5*x+a*thick*.5*y for x,y in ((1,1),(-1,1),(-1,-1),(1,-1))])
 skin(rows,t,b)
def finish(name,rig):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
 lay=me.uv_layers.new(name='UVMap');lay.data.foreach_set('uv',[k for st in coords for k in st])
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
 for f in bm.faces:f.smooth=len(f.verts)<=4
 for e in bm.edges:
  if e.is_manifold and e.calc_face_angle()>1.0:e.smooth=False
 bmesh.ops.triangulate(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free();me.update()
 o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
 groups={bn:o.vertex_groups.new(name=bn) for bn in rig.data.bones.keys()}
 for i,w in enumerate(ws):
  for bn,a in w.items():
   if a>1.e-6:groups[bn].add([i],a,'REPLACE')
 o.parent=rig;o.modifiers.new('Work clothes','ARMATURE').object=rig
 return o
