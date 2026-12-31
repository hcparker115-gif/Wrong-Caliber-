"""F3. d is the signed offset to starboard. u is a path fraction, never a time."""
from shop import *
tags=('A','B','C')
offsets=(-22,0,22)
class Ribbon:
 def __init__(self,key,size=512):
  self.name=t.root+'_'+key;self.key=key;self.vertices=[];self.faces=[];self.uv=[];self.size=size;self.samples=[]
 def band(self,d,z,width,down=False):
  q=len(self.vertices)
  for j in range(t.n+1):
   f=j/t.n
   for i in (-1,1):self.vertices.append(pt(f,d+i*width/2,z))
   if j:
    a=q+2*j
    for ids in [(a-2,a-1,a+1),(a-2,a+1,a)]:
     if down:ids=ids[::-1]
     self.faces.append(ids)
     self.uv.extend([(((k-q)//2)/t.n*dist(d)/100,1-(k-q)%2) for k in ids])
  self.samples.append(dict(offset=d,z=z,width=width,length=dist(d),down=down))
 def mesh(self):
  o=io.mesh(self.name,[q*.01 for q in self.vertices],self.faces,self.uv,36)
  o.data.uv_layers[0].name='UV0';o.data.materials.append(bpy.data.materials.new('M_'+self.name))
  return o,[]
def dist(d):return pi*.5*(50-d) if t.turn else t.length
def pt(u,d,z):
 if not t.turn:return V(((u-.5)*t.length,-d,z))
 a=u*pi/2;return V(((50-d)*sin(a),(50-d)*cos(a)-50,z))
def profile(k,poly,start=0,end=1,n=None):
 n=n or t.n
 base=len(t.part.maps)
 loft(k[0] if isinstance(k,list) else k,[[pt(start+(end-start)*i/n,d,z) for d,z in poly] for i in range(n+1)])
 if isinstance(k,list):
  for j in range(n*len(poly)):
   key,uv=t.part.maps[base+j]
   q=(k[j%len(poly)],*key[1:]);t.part.charts[q]=t.part.charts[key]
   t.part.maps[base+j]=(q,uv)
def stock(k,d,w,z,h,*span):
 profile(k,[(d-w/2,z),(d+w/2,z),(d+w/2,z+h),(d-w/2,z+h)],*span)
def fill(k,faces):
 # Narrow emitter only on the exposed plane, no duplicate undersides.
 for d,z,w,down in faces:
  a=len(t.part.vertices)
  for i in range(t.n+1):
   for s in (-1,1):t.part.vertices.append(pt(i/t.n,d+s*w/2,z))
   if i:
    j=a+2*i;ids=[j-2,j-1,j+1,j]
    t.part.face(k,ids[::-1] if down else ids,('plane',dist(d)/t.n,w,[(0,0),(0,1),(1,1),(1,0)]))
def add(key,size=1024,group=None):
 piece(t.seg+('_'+key if key else ''),size=size,place=False)
 put(t.part.key,t.pos,group or t.seg,yaw=t.yaw)
def surface(d,tag):
 key=t.seg+'_'+tag+'_Surface'
 a=t.parts[key]=Ribbon(key)
 put(key,t.pos,t.seg,yaw=t.yaw)
 a.band(d,44,12 if t.rack else 18,t.rack)
 if t.board and d>-22:a.band(d,71 if d==0 else 98,18)
def support(u,d,w,z):
 m=rot('Z',-90*u if t.turn else 0);p=pt(u,d,0)
 box(F,p+Z*2,(16,w+4,4),0,m)
 box(A,p+Z*5,(15,w+3,2),0,m)
 box(S,p+Z*((z+6)/2),(9,w,z-6),0,m)
 if not t.turn:
  for j in sides:nut(p+Y*j*(w/2+.5)+Z*(z-5),'Y',1.72,P)
def bolt(u,d,z,r=1.28):
 nut(pt(u,d,z),'Z',r,P)
def weir():
 # Single bent channel section, crowned edges and a pale vitreous lining.
 profile([G,G,B,B,IV,B,B,G,G,G],[(-36,25),(-36,46),(-35,48),(-31,48),(-31,43.65),(31,43.65),(31,48),(35,48),(36,46),(36,25)])
 for s in sides:
  stock(B,11*s,2,43.5,1.6)
  support(.5 if t.turn else .26,27*s,10,26)
  if not t.turn:
   support(.78,s*27,10,26)
   stock(D,s*35,3,25,3)
   for x in ([.09,.91] if t.end else [.055,.29,.71,.945]):bolt(x,s*33,48)
   if not t.end:
    for u in (.14,.86):
     box(G,pt(u,36*s,32),(8,3,14),1)
     nut(pt(u,37.6*s,34),'Y',1.64,H)
  else:
   for u in (.065,.31,.55,.79,.94):bolt(u,s*33,48)
 if t.end:
  box(G,(23,0,35),(4,71,16))
  for d in offsets:box(O,(24.5,-d,37),(1,17,10))
def rack():
 # A clear open drop. The underside of each iron shoe is the contact plane.
 for d in offsets:
  profile(D,[(d-6,44.32),(d-6,49),(d-4,53),(d+4,53),(d+6,49),(d+6,44.32)])
  if not t.turn:stock(P,d,3.3,52.9,1)
  else:stock(B,d,2,52.9,1,0,1,8)
 for u in ([.48] if t.turn or t.end else [.092,.908]):
  m=rot('Z',-90*u if t.turn else 0)
  def at(k,d,z,w,l,height,c=0):box(k,pt(u,d,z),(w,l,height),c,m)
  at(D,0,56,12,69,6,1)
  at(G,0,59,12,67,3)
  for j in sides:
   at(F,j*33,3,16,15,6)
   at(G,j*33,8,13,13,6)
   at(IV,j*33,32,8,8,44)
   if not t.turn:
    at(B,j*33,11,10,10,3)
    at(RED,j*33,53,11,11,11,1)
    for z in (20,47):nut(pt(u,37*j,z),'Y',1.9,P)
    bolt(u,j*30,61,2)
  if not t.turn and not t.end:
   for d in offsets:
    at(F,d,53,9,15,4);bolt(u,d,61,1.5)
 if t.end:
  for d in offsets:
   cyl(B,(23,-d,49),5,2,'X',10);nut((23.8,-d,49),'X',2,D)
def board():
 # Outer walkway looks into three open shelves. A common three-line trunk occupies the bottom deck.
 profile([F,A,G,G,G,G,G,G], [(-34,0),(-34,5),(34,5),(34,113),(-34,113),(-34,120),(39,120),(39,0)])
 stock(G,0,68,5,38.7)
 for z in (71,98):
  profile([IV,IV,IV,G],[(-31,z-3),(-31,z-.35),(34,z-.35),(34,z-3)])
 if t.turn:
  for u in (.19,.5,.81):
   for d in (-29,33):
    m=rot('Z',-90*u)
    box(RED,pt(u,d,116),(6,10,8.4),0,m)
    bolt(u,d,120.5,1.7)
 if not t.turn:
  for z in (44,71,98):stock(B,-30,3,z-3.55,1)
  if not t.end:
   for j in sides:
    for z in (44,71,98):
     box(B,(j*45,30,z-2),(9,6,5))
     nut((j*45,33.5,z-2),'Y',1.4,H)
    box(G,(j*46,35.5,21),(5,5,40))
    box(A,(j*44,34,4),(11,9,3))
  else:
   for z in (44,71,98):
    box(G,(18,33,z-8),(11,6,14),1)
    nut((18,36,z-8),'Y',1.4,H)
   for j in sides:
    for z in (8,30):nut((24.1,j*24,z),'X',1.5,H)
  for u in ([.12] if t.end else [.05,.95]):
   for d in (-33,34):
    box(G,pt(u,d,19.8),(7,9,39.6))
    box(F,pt(u,d,3),(9,10,6))
    bolt(u,d,6.7,1.5)
   box(RED,pt(u,34,79),(6,10,81))
   box(G,pt(u,-29,116),(8,11,9),1)
   nut(pt(u,-35,116),'Y',1.8,P)
   if not t.end:
    rim(F,pt(u,-25,124),5,2.85,4,'Y',10)
  if not t.end:
   box(S,(20,34.6,21),(35,2,19),2)
   for j in sides:
    for z in (15,27):nut((20+13*j,36,z),'Y',1.3)
  if t.end:
   for j in (44,71,98):box(P,(23,0,j-7),(4,66,5))
def picker():
 t.seg='Gate';t.yaw=0;t.pos=zero;t.turn=False
 add('')
 if t.rack:
  box(G,(0,-33,31),(17,12,62),2);box(G,(0,0,67),(20,77,16),2)
  for d in offsets:
   box(B,(0,-d,56),(18,17,8),2)
   nut((0,-d,76),'Z',2,F)
  box(S,(0,-34,6),(24,18,12))
  box(G,(0,0,4),(22,61,8))
  box(B,(0,0,8.5),(18,58,2))
  for j in sides:
   cyl(B,(j*6,-33,78),3,8,'Z',8)
   cyl(F,(j*6,-39,22),3,7,'Y',8)
  for j in sides:
   box(B,(0,j*37.4,67),(17,4,13),1)
   for x in (-5,5):nut((x,j*39.5,67),'Y',1.68,P)
  t.lines=[dict(kind='power cable',radius=1.65,start=[j*6,33,82],via=[[j*6,33,88],[j*6,44,88],[j*6,44,22]],end=[j*6,42,22]) for j in sides]
 elif t.board:
  # Inboard receiver beyond the back wall. Each shelf has its own discharge indicator.
  box(RED,(0,-41,73),(21,4,87),1)
  box(G,(0,-44,40),(23,11,5),1)
  box(IV,(0,-44,43),(19,11,2))
  box(G,(-18,37,26),(16,5,23),2)
  box(B,(0,37,41),(21,9,4),1)
  box(IV,(0,37,43),(19,8,1))
  for z in (44,71,98):
   box(B,(0,-40,z),(19,4,4),1)
  box(G,(0,-43,111),(23,6,9),1)
  for s in sides:
   nut((s*8,-46,111),'Y',1.5,H)
  for i in (-1,1):
   cyl(B,(-18+i*4,37,39),2.1,5,'Z',8)
   cyl(B,(-18+i*4,31,122),2.1,5,'Z',8)
  t.lines=[dict(kind='power cable',radius=1.43,start=[-18+j*4,-37,41],via=[[-18+j*4,-39,45],[-18+j*4,-39,126],[-18+j*4,-31,128]],end=[-18+j*4,-31,124]) for j in sides]
 else:
  box(RED,(0,0,64),(18,84,9),3)
  for j in sides:
   if j>0:box(RED,(0,38.8*j,47),(18,6,32),1)
   else:
    for v in sides:box(RED,(v*7,39*j,47),(4.5,6,32),1)
   box(F,(0,j*39,35),(21,9,8),1)
   rim(F,(0,j*27,72),5.5,3.1,4,'X',10)
   nut((9.3,36*j,64),'X',2,B)
   nut((0,43*j,35),'Y',1.9,P)
  box(B,(0,42.2,53),(12,2.8,10),1)
  for j in sides:nut((j*5.4,0,68.5),'Z',1.5,P)
  box(B,(0,-44,41),(19,11,5),1)
  box(IV,(0,-44,43.5),(16,11,1))
 for i,d in enumerate(offsets):
  add(tags[i]+'_Lens',256,'select'+tags[i])
  if t.rack:
   box(L,(0,-d,26.7),(1.1,5,34))
   box(L,(0,-d,9.65),(12,14,.6))
  elif t.board:
   z=44+27*i
   box(L,(0,32.7,(z+43)/2),(1.3,1.3,z-41));box(L,(0,-43,(z+44)/2+1),(1.3,1.3,z-42))
   box(L,(0,-46,44.2),(12,7,.45));box(L,(0,37,43.7),(11,7,.5))
  else:
   box(L,(0,44,53),(8,1,6))
   box(L,(0,-d,51.9),(1.1,11,15))
   box(L,(0,-(d+42)/2,48.9),(2,42-d,.55))
   box(L,(0,-44,44.15),(15,10,.5))
def make():
 t.board=t.root=='FL_Board';t.rack=t.root=='FL_Rack';t.lines=[];t.modules={}
 for seg,pos,yaw in [('100',zero,0),('Turn',(50,0,0),0),('End',(100,-75,0),90)]:
  t.seg=seg;t.turn=seg=='Turn';t.end=seg=='End';t.length=50 if t.end else 100;t.n=(15 if t.board else 16) if t.turn else 1;t.pos=pos;t.yaw=yaw
  add('')
  (board if t.board else rack if t.rack else weir)()
  for tag,d in zip(tags,offsets):surface(d,tag)
  add('Lens',256)
  if t.board:
   for z in (44,71,98):
    a=len(t.part.vertices)
    for i in range(t.n+1):
     for e in (0,1):t.part.vertices.append(pt(i/t.n,-34.1 if z==44 else -31.6,z-2.6+1.6*e))
     if i:
      v=a+2*i;t.part.face(L,[v-2,v-1,v+1,v],('plane',t.length/t.n,1.6,[(0,0),(0,1),(1,1),(1,0)]))
  else:fill(L,[(d,43.91 if t.rack else 44.08,1.1,t.rack) for d in offsets])
  lanes=[]
  for d,tag in zip(offsets,tags):
   def path(z):return [ue(pt(i/t.n,d,z)) for i in range(t.n+1)]
   line=dict(lane=tag,offset=d,radius=50-d if t.turn else None,length=dist(d),travel=path(44),uEnd=dist(d)/100)
   if t.board:line['shelf']=path(44+(d+22)*27/22)
   lanes.append(line)
  t.modules[seg]=dict(lanes=lanes)
 picker()

