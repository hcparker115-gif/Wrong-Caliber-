base(scale=1.12)
for ob in gloves:pieces.remove(ob)
begin()
# Cast copper shell, viewport seats and dogs.
c=V((8,0,1641))
rr=loft([(z,4,0,r,r*.971) for z,r in [(1515,111),(1524,123),(1557,133),(1597,143),(1641,148),(1689,140),(1729,119),(1756,93),(1774,63),(1787,37),(1792,13)]],6,B,48,1)
for i in (1,8):wire(rr[i],5,5,B,7)
lathe((0,0,1781),Z,[(-10,64),(0,62),(7,57),(9,49),(15,43)],5,B,28)
for a in sampleloop(7):bolt(V((0,0,1796))+radial(a)*38,Z,5)
for s in (-1,0,1):
 n=V((.17,s,0)).normalized() if s else X
 q=c+n*166+Z*(13 if s else 2);r=43 if s else 98
 lathe(q,n,[(-57,r+2),(-28,r+7),(-21,r+8),(-17,r+3),(-10,r+3),(-8,r-3)],5,B,40)
 lens(q,n,r,B,6,42)
 u=Z.cross(n);v=Z
 if not s:u,v=(u*.865+Z*.5),(Z*.865-u*.5)
 for a in sampleloop(9 if s else 15):
  pt=q+(cos(a)*u+sin(a)*v)*(r+1);bolt(pt,n,3.4 if s else 5,B)
 for j in (-1,0,1):
  d=r*.46*j;w=(r*r-d*d)**.5
  for a,b in [(u,v)]+([(v,u)] if s else []):
   tube([q+a*x*w+b*d+n*(1+6*(1-x*x)) for x in lin(-1,1,7)],2.6 if s else 3.8,6,B,7)
 if not s:
  for a in (-1.26,1.26,pi):
   p=q+97*(cos(a)*u+sin(a)*v)
   lathe(p,X,[(-14,12),(7,12),(9,8),(19,8)],6,B,15)
   t=u*sin(a)-v*cos(a)
   tube([p+X*22+t*k for k in (-24,-18,0,18,24)],[5,8,4,8,5],6,B,8)
d=V((-.63,-.19,.765)).normalized()
q=c+d*195
lathe(q,d,[(-73,34),(-44,39),(-38,23),(-32,20),(-28,11),(4,9),(11,12)],6,B,20)
ring(q,d,39,7,5,B,28)
for a in sampleloop(7):
 t=Y.cross(d).normalized();v=d.cross(t);h=cos(a)*t+sin(a)*v
 tube([q,q+h*39],4.2,6,B,6);oval(q+h*39,(9,9,9),6,B,9,6)
end('Pressure vessel',6)
begin()
from seams import smooth
# Two feed lines with lead ferrules and a served jacket.
def hosebone(q):return blend(S,B,(q.z-1440)/149)
for s in signs:
 q=V((-114,94*s,1657-44*s));n=V((-.86,.52*s,0)).normalized()
 lathe(q,n,[(-38,38),(-9,43),(-5,41),(0,36),(21,33),(27,35),(35,32)],5,B,26)
 for h in (-4,26):ring(q+h*n,n,37 if h<0 else 34,3,6,B,23)
 path=smooth([q+26*n,q+68*n,V((-250,166*s,1668-34*s)),V((-309,175*s,1587)),V((-346,172*s,1496)),V((-348,159*s,1372)),V((-310,131*s,1256)),V((-224,69*s,1271))],False)
 path=smooth(path,False)
 tube(path,28,3,hosebone,20)
 for k in range(5):
  pts=[]
  for i in range(len(path)-1):
   d=(path[i+1]-path[i]).normalized();u=d.cross(Y).normalized();v=d.cross(u)
   for j in range(3):
    a=k*1.25664+(i+j/3)*1.16
    pts.append(path[i].lerp(path[i+1],j/3)+27*(u*cos(a)+v*sin(a)))
  tube(pts,2.4,3 if k%2 else 11,hosebone,4)
 q=min(path,key=lambda p:abs(p.z-1450));lathe(q,-Z,[(-19,33),(-15,36),(14,36),(19,34)],3,S,20)
 buckle(q+s*Y*35,X,Z,S,40,38,3)
 lathe((-204,69*s,1240),Z,[(-190,39),(-180,60),(-149,65),(108,65),(149,57),(165,26),(197,25)],5,S,22)
 for z in (1130,1327):ring((-204,69*s,z),Z,65,7,3,S,20)
# Ragged storm cape with a brass bib bearing the helmet load.
rr=[]
for t in lin(0,1,10):
 rr.append([V(((116+62*t)*cos(a),(124+212*t)*sin(a),1502-178*t+62*sin(a)**2*sin(pi*t)-20*cos(a)+t**5*(8*sin(a*21)+9*cos(25*a)))) for a in sampleloop(80)])
skin(rr,1,S);fringe(rr[-1],15,S,8)
for i in range(3):
 loft([(1495+i*18+h,0,0,r,r*.97) for h,r in ((-19,104),(-4,125),(8,124),(18,107))],12,S,32,1,lambda p,j,a:p+Z*(8*cos(3*a+i)))
rr=[]
for t in lin(0,1,14):
 rr.append([V(((125+67*t)*cos(a),(127+99*t)*sin(a),1500-104*t+(26+76*t)*sin(a)**2-14*cos(a))) for a in sampleloop(44)])
end('Tanks and issued cape')
begin()
sheet([row+row[:1] for row in rr],-Z*10,6,S)
plate=end('Hammered neck ring',5,False)
from math import atan2
for poly in plate.data.polygons:
 ang=atan2(poly.center.y,poly.center.x)
 segment=int((ang+pi)*8/tau)
 for j in poly.loop_indices:
  p=plate.data.vertices[plate.data.loops[j].vertex_index].co*1000
  a=atan2(p.y,p.x)
  if abs(a-ang)>pi:a+=tau if a<ang else -tau
  u=.5+.91*((a+pi)*8/tau-segment-.5)
  v=.5+(p.z-1453)/250
  plate.data.uv_layers[0].data[j].uv=uv(6,sat(u),sat(v))
begin()
for row in [rr[0],rr[-1]]:
 wire(row,4,5,S)
 for q in row[::3]:stud(q+Z*2,7,6,S,Z)
for s in signs:
 path=[(-183,125*s,1388),(-119,166*s,1453),(-62,183*s,1486),(30,180*s,1493),(112,179*s,1434),(166,147*s,1331),(164,124*s,1235),(137,129*s,1144),(102,148*s,1034)]
 band(path,36,Y,trunk,3,9)
 buckle((164,147*s,1331),Y,Z,S,45,43,3)
 ring((164,102*s,1390),X,16,4,6,S)
q=front(0,1225,8)
rim=[front(58*cos(a),1225+58*sin(a),10) for a in sampleloop(30)]
skin([rim,[p-X*14 for p in rim]],15,trunk);wire(rim,2.5,3,trunk)
for a in sampleloop(18):tube([front(cos(a)*r,1225+sin(a)*r,h) for r,h in [(51,9),(53,14),(62,13),(64,3)]],1.2,9,trunk,4)
end('Air and gorget')
begin()
for s in signs:
 b='hand'+side(s);f='lowerarm'+side(s)
 cuff(s,5,125,1.18,False)
 q=V((67,s*350,898));d=V((-.21,-s*.19,1)).normalized()
 lathe(q,d,[(-38,44),(30,53),(38,67),(44,68),(91,70),(96,67)],5,f,29)
 for j in (44,91):ring(q+j*d,d,69,3,6,f,24)
 oval(q,(47,45,51),12,b,17,10)
 # Drain pans have through holes, with a continuous rolled side flange.
 def pan(u,t,x=0):return V((37+89*t**3+17*u*u+x,s*(350+10*t)+u*(57+14*t),844-175*t+8*u*u))
 loft([(813,56,350*s,44,65),(845,62,350*s,57,64),(868,64,350*s,51,58),(906,66,350*s,43,48)],5,b,22)
 for i in range(5):
  for j in range(7):
   def row(r,x):return [pan((i+.5+r*cos(a))/2.5-1,(j+.5+r*sin(a))/7,x) for a in sampleloop(12)]
   def outer(x):return [pan((i+.5+.5*cos(a)/max(abs(sin(a)),abs(cos(a))))/2.5-1,(j+.5+.5*sin(a)/max(abs(sin(a)),abs(cos(a))))/7,x) for a in sampleloop(12)]
   connect([outer(0),row(.274,0),row(.274,-8),outer(-8)],5,b)
 for u in signs:
  g=[[pan(u,t,v*(91*(1-t**1.5)+4)-9) for v in lin(0,1,4)] for t in lin(0,1,17)]
  sheet(g,-u*Y*6,5,b);tube([r[-1] for r in g],3.8,13,b,7)
 tube([pan(u,1) for u in lin(-1,1,16)],4,13,b,8)
 if s<0:
  q=pan(-1,.34,43);tube([q-Z*62,q+Z*42],4,6,b,6);oval(q+Z*54,(12,4,23),6,b)
  for j in (-1,0,1):tube([q-Z*57,q+X*j*7-Z*65,q+X*j*8-Z*88],2.3,6,b,5)
  for z in (-6,5):tube([q+V((x,y,z)) for x,y in [(-42,6),(-36,-6),(22,-6),(37,3)]],3.2,9,b,6)
end('Sieve gauntlets',4)
begin()
toe(5)
for s in signs:
 b=lambda p:blend('foot'+side(s),'ball'+side(s),(p.x-69)/95)
 rr=loft([(z,56,s*111,r,w) for z,r,w in [(2,146,71),(9,149,72),(34,148,71),(40,143,69)]],6,b,32,.54)
 wire(rr[1],3,5,b)
 for p in rr[2][::3]:bolt(p,V((p.x-56,p.y-s*111,0)).normalized(),4,b)
end('Weighted soles',3)
begin()
for i in range(4):
 y=(i-1.5)*78;q=V((213-abs(y)*.19,y,883+abs(y)*.22))
 box(q,(64,74,124),5,P,13,Quaternion(X,.001*y))
 ring(q+Z*70,Y,16,5,6,P,14)
 tube([q+Z*80,(130,y,1027)],7,3,P)
q=V((148,-218,885))
oval(q,(37,36,69),9,P,20,13)
lathe(q,Z,[(-19,36),(-16,38),(15,38),(18,36)],0,P,22)
tube([(87,-183,1032),(130,-216,1003),q+Z*60],6,6,P)
end('Sinkers and float',9)
headview=((-12,0,1590),-47,4,568)
risk=((-192,-36,1473),-129,12,778)
