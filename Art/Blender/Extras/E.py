base(scale=.93)
begin()
# Flying helmet has a gusseted central panel and hinges under the tape.
rr=loft([(z,-9,0,rx,ry) for z,rx,ry in [(1638,103,99),(1662,115,102),(1694,122,105),(1728,109,95),(1752,89,72),(1767,65,53),(1774,32,23),(1774,8,7)]],3,B,46,1,lambda p,i,a:p+Z*(48*max(0,cos(a))**2*sat((3-i)/3)+2*sin(a*5)))
wire(rr[0],4.2,11,B,6)
for s in signs:
 for j in (7,16):
  path=[row[23+s*j] for row in rr]
  tube(path,2.4,11,B,6)
  for a,b in zip(path,path[1:]):
   for t in (.27,.77):
    q=a.lerp(b,t);n=V((q.x,q.y,q.z-1640)).normalized();d=n.cross((b-a).normalized())
    tube([q-d*6,q-d*5+n*4,q+d*5+n*4,q+d*6],1.13,9,B,4)
 c=V((-7,103*s,1631));n=s*Y
 lathe(c,n,[(-22,46),(-8,52),(5,51),(11,46),(20,43),(24,37)],5,B,32)
 for j in (4,16):ring(c+n*j,n,48-j*.23,2.3,6,B)
 for a in sampleloop(8):bolt(c+n*18+(X*cos(a)+Z*sin(a))*41,n,3.4,B)
 for t in signs:
  axis=(X+t*.86*Z).normalized()
  stripe([c+n*22+axis*k for k in (-42,0,42)],14,9,B,n.cross(axis),5)
 band([(9,124*s,1666),(36,108*s,1685),(65,89*s,1663),(85,72*s,1656)],15,X,B,3,None)
 band([(8,112*s,1594),(33,101*s,1570),(67,90*s,1560),(109,51*s,1556)],18,Z,B,3,None)
 buckle((45,101*s,1570),X,Z,B,28,21,2)
glasses(40,1653)
for s in signs:
 ring((108,44*s,1653),V((.93,.36*s,0)),44,4,3,B)
# Folded paper dart badge and respirator shell.
for j in signs:
 sheet([[V((17,-105,1692)),V((32,-102,1693+j*21))],[V((72,-86,1717)),V((75,-85,1717+j*2))]],Y*2,9,B)
shell=loft([(z,x,0,r,w) for z,x,r,w in [(1513,101,23,31),(1524,99,41,55),(1551,93,57,73),(1586,87,51,74),(1611,86,40,47),(1631,99,18,19)]],5,B,35,.92)
wire(shell[2],2.1,11,B,6)
for s in signs:bolt((114,62*s,1541),Y*s,8,B)
lathe((128,0,1547),X,[(0,34),(11,38),(22,36),(28,29)],6,B,28)
end('Ear cans and paper dart',6)
begin()
from seams import smooth
def hosebind(q):return blend(S,B,(q.z-1403)/132)
path=smooth([V(q) for q in [(149,0,1546),(177,0,1543),(195,3,1512),(200,19,1470),(192,54,1427),(184,77,1397),(184,77,1361)]],False)
tube(path,22,12,hosebind,18)
for i in range(len(path)-1):
 d=path[i+1]-path[i]
 for f in (.0,.5):ring(path[i]+f*d,d,23,4.6,5,hosebind,18,5)
q=V((184,77,1297))
lathe(q,Z,[(-78,23),(-72,34),(-66,36),(44,36),(55,29),(66,22),(80,22),(84,28)],13,S,28)
for z in (-49,32):
 ring(q+Z*z,Z,36,7,3,S,20)
 buckle(q+X*40+Z*z,Y,Z,S,22,18,2)
 box(q-X*49+Z*z,(67,45,18),3,S,4)
placket(3)
for s in signs:
 path=[(-68,122*s,1346),(-86,s*142,1435),(-41,s*151,1466),(14,s*155,1469),(81,s*148,1431),(129,s*137,1341),(142,s*115,1262),(124,s*93,1227)]
 tube(path,[22,35,44,47,52,47,41,25],10,trunk,17,.8,Y)
 strap=[(-43,150*s,1511),(14,156*s,1511),(112,150*s,1461),(167,137*s,1372),(182,118*s,1272),(156,91*s,1217)]
 band(smooth(list(map(V,strap)),False),29,Y,trunk,3,9)
 grid=[[V((132+10*cos(1.5*u)+7*v,s*(169+u*21),1342+v*22-12*u)) for u in lin(-1,1,8)] for v in lin(-1,1,6)]
 panel(grid,3,depth=14,thread=9)
 buckle((188,s*121,1298),Y,Z,S,39,33,3)
 band([(179,s*118,1269),(151,143*s,1169),(112,165*s,1100),(72,s*179,1039),(53,163*s,1023)],32,Y,trunk,3,9)
 buckle((152,143*s,1169),Y,Z,trunk,37,28,2.4)
 cuff(s,3,129,.94)
 handpatch(s)
# Two separate torn scarf tails curl clear of the map tube.
for j in range(4):
 rr=loft([(1457+j*16+v,0,0,114+r,111+r) for v,r in [(-19,0),(0,12),(13,8),(28,-10)]],8,trunk,44,1,lambda p,i,a:p+Z*(-30*cos(a)+9*sin(3*a+j)+8*sin(a*5+i*.3)))
for j in range(2):
 grid=[]
 for u in lin(0,1,27):
  row=[]
  for v in lin(-1,1,11):
   row.append(V((-68-(416+40*j)*u-19*v*cos(8*u)-15*u**5*sin(17*v),-62-109*u+53*sin(5*u+j)+13*cos(6*v+5*u),1491-(97+161*j)*u*u+35*sin(11*u+j)+v*(47+11*sin(14*u))+14*u**6*cos(11*v))))
  grid.append(row)
 rim=sheet(grid,Y*4,8,S)
 for i in (0,-1):tube([r[i] for r in grid],1.9,8,S,5)
 fringe(grid[-1],8,S,26)
end('Oxygen and silk')
begin()
# Rigid back case for dispatches, a parcel tied with string and a tiny tin mug.
rot=Quaternion(Y,.237)
c=V((-235,-148,857))
def pos(x,y,z):return c+rot@V((x,y,z))
box(c,(110,82,475),3,P,8,rot)
for z in (-151,126):
 q=pos(0,0,z)
 box(q,(119,95,30),11,P,6,rot);buckle(q-Y*49,X,Z,P,38,35,3)
for j in range(5):
 a=rot@Quaternion(Y,j*.08)
 p=pos(j*13-29,-26+j*14,236+14*(j%3))
 box(p,(46+j*5,5,92),9,P,2,a)
 for t in range(3):
  tube([p+a@V((-18,-3,-12+18*t)),p+a@V((2,-3,-6+18*t)),p+a@V((19,-3,-9+18*t))],.91,3,P,4)
for y in (-42,42):
 for x in (-51,51):
  path=[pos(x,y,z) for z in lin(-229,231,22)]
  tube(path,2.6,11,P,5);sewing(path,.9,9,P,11)
band([(-45,-186,1033),(-106,-184,1036),(-176,-175,1023),(-233,-166,983)],33,Z,P,3,None)
q=V((215,-103,876));box(q,(67,104,74),9,P,7,Quaternion(X,.29))
for u in (Y,Z):frame(q,u,X,111 if u==Y else 81,72,2.51,3,P)
mug((216,129,877),13)
for s in signs:
 ring((149,95*s,1008),X,21,4.6,6,P)
 tube([(110,s*98,1024),(164,s*107,988),(207,s*106,967),(215,s*106,904 if s<0 else 966)],5,5,P,7)
end('Mail run',9)
headview=((0,0,1595),-52,-6,450)
risk=((-205,-149,1013),-112,12,432)
