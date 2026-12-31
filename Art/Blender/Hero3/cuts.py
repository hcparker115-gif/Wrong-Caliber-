"""Wardrobe cutting room. Every secondary group gets its own skinned interchange mesh."""
from dock import *
import dock
def rename(old,key=None):
 ob=parts.pop(old);k=dock.code+'_'+(key or old)
 ob.name=k;ob.data.name=k;parts[k]=ob;anchors[k]=anchors.pop(old)
 for arr in dock.slots.values():
  if old in arr:arr[arr.index(old)]=k
 return ob
def cuff(tag,length,fp=False):
 begin()
 for s in signs:
  if fp:
   b='hand'+side(s);wr=V((221,69,-59) if s>0 else (-73.8,-23,-71));n=(V((-448,225 if s>0 else -190,-267))-wr).normalized()
  else:
   b=mesh.arm(s);wr=V((70,s*350,897));n=V((-.234,-s*.188,1)).normalized()
  u=n.orthogonal().normalized();v=n.cross(u);rings=[]
  for j,(f,r) in enumerate([(-.09,40),(-.045,46),(.03,47),(.09,46),(.18,47),(.23,46),(.29,46),(.37,48),(.42,47),(.54,49),(.7,51),(.89,55),(.96,56),(1,55),(1,50),(.85,48),(.2,38),(-.09,37)]):
   ring=[]
   for a in sampleloop(32):
    rr=r+sin(a*5+.03*j)*1.73+gauss(j-5,3)*2.3*cos(2.3*j-2*a)
    q=wr+n*(f*length+sin(3*a+.13*j)*2)+(u*cos(a)+v*sin(a))*rr
    if not fp and s<0 and q.y>-322:q.y=-322+(q.y+322)*.27
    ring.append(q)
   rings.append(ring)
  connect(rings,tag,b)
  wire(rings[13],1.77,2,b,5);tube([line[6] for line in rings[:14]],1.4,3,b,5)
  sewing(rings[11]+rings[11][:1],.78,9,b,13)
 attach('FP_Gauntlet' if fp else 'Gauntlets','FP' if fp else 'Hands','FP_Hide' if fp else 'Glove_r',project='all')
def elbow_repair(key,tag):
 begin()
 for s in signs:
  tree=surface('Sleeves')
  def q(t,u):
   z=1157+t*42+4*u;v=s*(296-.27*(z-1157)+u*35)
   h=tree.ray_cast(V((-360,v,z)),X,540)[0]
   return h-X*3 if h is not None else V((-61,v,z))
  grid=[[q(t,u) for u in np.linspace(-1,1,8)] for t in np.linspace(-1,1,8)]
  seam=sheet(grid,8*X,tag,mesh.arm(s));sewing(seam+seam[:1],.78,9,mesh.arm(s),11)
 attach(key,'Arms','Boiler',project='all')

def cutcoat(depth,width,fullness):
 ob=undercoat(1.);arm=rename('Sleeves')
 for obj in (ob,arm):
  for v in obj.data.vertices:
   p=v.co*1000
   sx=copysign(1,p.y)
   if obj==arm:
    # Graduate back to stock at the elbow and just inside the armscye.
    t=(sat((p.z-1229)/114) if fullness>0 else sat((p.z-1140)/125))*sat((abs(p.y)-235)/48)
    center=235+.216*(1398-p.z)
    p.x*=1+fullness*t*(sat((abs(p.y)-269)/48) if fullness>0 else 1)
    p.y+=sx*t*((abs(p.y)-center)*fullness+fullness*62)
    p.z+=fullness*t*52*sat((p.z-1390)/65)
   else:
    v0=sat((p.z-1004)/80)*sat((1298-p.z)/100)
    p.x*=1+v0*(depth-1)
    p.y*=1+v0*(width-1)
   v.co=p*.001
  obj.data.update()
 return ob.name
def flap(tree,s,y,z,width,height,tile,tall=False):
 # Snap each panel vertex to the deformed chest block. The flap shares its cut line.
 def pos(u,v,r):
  yy=s*(y+u*(width*.5-7*max(0,-v)**8))
  zz=z+v*height*.5+1.8*sin(u*3+s)+3.1*u*s
  q=tree.ray_cast(V((380,yy,zz)),-X,500)[0]
  if q is None:raise ValueError((yy,zz))
  return q+X*(r+2.6*(1-u*u)*(1-v*v))
 g=[[pos(u,v,3.9) for u in np.linspace(-1,1,11)] for v in np.linspace(-1,1,10)]
 rim=sheet(g,-X*6.8,tile,trunk);wire(rim,1.55,15,trunk,5)
 for j in [0,10]:sewing([row[j]+X for row in g],.68,9,trunk,10)
 lid=[[pos(u,v+.103*abs(u)**6,8.6) for u in np.linspace(-1,1,11)] for v in np.linspace(.52,1.03,5)]
 rim=sheet(lid,-X*7,tile,trunk);wire(rim,1.67,15,trunk,5)
 sewing([p+X+Z*4 for p in lid[0]],.76,9,trunk,9)
 studset(lid[2][4]+1.8*X,X,6.1,trunk,6)
def placket(tree,tag):
 rows=[]
 for z in np.linspace(1032,1413,28):
  rows.append([tree.ray_cast(V((380,y,z)),-X,600)[0]+X*4 for y in [-15,0,15]])
 edge=sheet(rows,-X*7,tag,trunk)
 tube([r[0] for r in rows],1.52,tag,trunk,5)
 for j in range(2,len(rows),5):studset(rows[j][1],X,4.74,trunk)
def patchblank():
 ob=rename('Drill')
 bm=bmesh.new();bm.from_mesh(ob.data)
 unseen=set(bm.verts);delete=[]
 while unseen:
  v=unseen.pop();isle=[v]
  for q in isle:
   for e in q.link_edges:
    w=e.other_vert(q)
    if w in unseen:unseen.remove(w);isle.append(w)
  if len(isle)>900:continue
  c=sum((v.co for v in isle),V((0,0,0)))/len(isle)
  if .31<c.z<.651 and c.x>.037 and all(v.co.x>.006 for v in isle):delete+=isle
 bmesh.ops.delete(bm,geom=delete,context='VERTS');bm.to_mesh(ob.data);bm.free();ob.data.update()
 return ob
def kneepad(tree,s,z,w,h,mat,style=0):
 b=leg(s)
 def seam(u,v):
  y=s*(113+u*(w-(8+9*style)*abs(v)**4)+v*(7 if style==0 else -3))
  zz=z+v*(h-8*abs(u)**5)+u*(9*s if style==0 else -2)
  q=tree.ray_cast(V((375,y,zz)),-X,500)[0]
  if q is None:raise ValueError((y,zz))
  n=V((1,(y-s*113)*.012,0)).normalized()
  return q+n*(5.1+2*sin(5*v+3*u)+style*8*(1-u*u)*(1-v*v))
 rows=[[seam(u,v) for u in np.linspace(-1,1,11)] for v in np.linspace(-1,1,13)]
 edge=sheet(rows,lambda p:V((-8,-(p.y-113*s)*.088,0)),mat,b)
 wire(edge,1.42,2,b,5)
 for i,p in enumerate(edge):
  n=V((1,(p.y-s*113)*.011,0)).normalized()
  v=(edge[(i+1)%len(edge)]-p).normalized();d=n.cross(v)*(4.7+.8*cos(i*2.1))+v*1.3
  tube([p+d-10*n,p+d+n,p+2.6*n,p-d+n,p-d-11*n],.86,9,b,4)
 if style:
  for j in (3,6,9):tube(rows[j],2.4,mat,b,6)
def waist(tag,broad=0):
 # Continuous, fitted cloth waistband. A folded keeper supports the bag at the side seam.
 dock.slots['Belt'].remove('Belt')
 begin();b='pelvis'
 q=[(1007,136,181),(1010,141,186),(1014,144,190),(1026,146,191),(1037,145,192),(1042,144,192),(1047,141,189),(1050,135,182)]
 rr=loft([(1029+(z-1029)*(1+broad),2,0,w+6*broad,r+7*broad) for z,w,r in q],tag,b,52,.89,lambda p,j,a:p+V((cos(a),sin(a),1))*2.2*sin(8*a+.12*j))
 for j in (1,6):wire(rr[j],1.82,tag,b,5)
 for i in [-6,-3,0,3,6]:
  n=V((cos(tau*i/52),sin(tau*i/52),0))
  studset(rr[3][26+i],n,5.7,b)
 for s in signs:
  for i in (26+s*8,26+s*19):
   path=[row[i] for row in rr]
   stripe(path,22,tag,b,V((-path[3].y,path[3].x,0)).normalized(),6)
 c=V((95,-153,1033));box(c,(37,49,45),tag,b,5,Matrix.Rotation(-.61,3,'Z'))
 attach('Belt','Belt','Belt',project='all')
