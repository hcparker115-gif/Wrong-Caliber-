base(11)
begin()
# Rolled lacquered brim and a low felt crown, kicked up at the front.
def sweep(p,j,a):
 p.z+=p.x*.122-p.y*.048+3.6*sin(3*a)*sat((abs(p.y)+abs(p.x)-107)/102)
 return p
rr=loft([(z,-4,0,r,r*.935) for z,r in [(1694,92),(1692,127),(1686,212),(1687,225),(1690,228),(1695,228),(1697,224),(1702,140),(1706,116),(1712,111),(1741,107),(1764,101),(1768,96),(1769,86),(1764,68),(1762,23)]],15,B,72,1,sweep)
wire(rr[5],3.3,6,B,7);wire(rr[9],3.1,3,B,6);wire(rr[11],1.9,6,B,5)
sewing(rr[6]+rr[6][:1],.95,9,B,13)
for i in (6,18,30,42,54,66):
 tube([rr[j][i] for j in (6,7,8,9,10,11,12)],1.24,11,B,5)
 bolt(rr[10][i],radial(sampleloop(72)[i]),3.4)
# A bun of coiled, silvered cord on the back of the hood.
oval((-104,0,1572),(55,61,51),15,B,18,10)
oval((-79,0,1632),(47,88,79),15,B,23,10)
for s in signs:
 for j in range(8):
  tube([(41,83*s,1697-j*2),(9,92*s,1693-j*4),(-22,97*s,1672-j*5),(-57,92*s,1647-j*6),(-88,72*s,1629-j*5),(-125,42*s,1595-j*4)],[3,4,6,7,6,3],5 if j%3 else 15,B,6)
for j in range(12):
 a=j*.46
 tube([(-49,-74,1691-j*3),(-78,-80,1656-j*5),(-97,-71,1622-j*4),(-123,-51,1598-j*3),(-146,-6,1584+18*sin(a)),(-130,44,1588+14*sin(a)),(-82,73,1621-j*3),(-47,79,1663-j*4)],[4,7,7,6,7,6,6,3],5 if j%4 else 15,B,6)
# Linen concertina mask, each fold has a turned edge, plus the wrapped throat.
for j in range(5):
 grid=[]
 for v in (0,.17,.74,1):
  line=[]
  for a in lin(-1.77,1.77,37):
   R=114+8*v-1*j+17*gauss(a,.35)*(1-.145*j)
   line.append(V((R*cos(a)+2, (96+8*v)*sin(a),1628-j*20-35*v+12*gauss(a,.53)+j*7*abs(sin(a))+.98*sin(a*5+j))))
  grid.append(line)
 sheet(grid,lambda p:V((-.079*p.x,-.09*p.y,0)),4,B)
 tube(grid[-1],1.8,4,B,5)
for j in range(5):
 rr=loft([(1486+j*19+z,1,0,88+r,86+r) for z,r in ((-4,-5),(0,2),(7,5),(20,0),(24,-5))],4,trunk,38,.98,lambda p,i,a:p+Z*(9*sin(2*a+j*.73)+6*cos(a+j)))
for s in signs:
 path=[(-22,102*s,1701),(-11,102*s,1668),(10,111*s,1619),(40,109*s,1575),(52,101*s,1543),(60,78*s,1525),(55,68*s,1494)]
 band(path,18,X,B,3,None);buckle((11,110*s,1618),X,Z, B,24,29,2.1)
glasses(31,1656)
q=V((116,95,1686));tube([(97,74,1664),(104,82,1678),q],3.5,6,B)
lens(q,X,17,B,6,24);bolt((109,79,1679),X,4.5)
end('Assayer',6)
begin()
collar(15,1511,100,6,43,2);placket(11,13)
for s in signs:
 cuff(s,3,135)
 path=[front(s*(109+21*cos(u*pi)),1039+351*u,3) for u in lin(0,1,28)]
 tube(path,2,11,trunk,6);sewing([p+Y*s*4 for p in path],.8,9,trunk,13)
pocket(1,99,1316,84,96,2,False)
for j in range(3):
 grid=[[front(70+u*52+8*j,1354+v*(48-j*5)+15*u+6*sin(u*4),7+j*2+5*sin(u*pi)) for u in lin(0,1,7)] for v in (0,.5,1)]
 panel(grid,4,depth=6,edge=1.3)
# Curved cartridge sample strap. Six different sample lengths, collars and stoppered tubes.
n=V((0,.712,-.702)).normalized();w=V((0,.702,.712)).normalized()
path=[front(-151+u*279,1439-u*285,11) for u in lin(0,1,38)]
from seams import smooth
route=smooth(list(map(V,[path[2],path[0],(65,-151,1450),(25,-155,1466),(-10,-158,1467),(-44,-152,1455),(-83,-139,1427),(-97,-115,1375),(-112,-81,1279),(-118,-16,1176),(-113,55,1108),(-94,108,1020)])),False)
band(route,57,Y,trunk,3,None)
for p in (path[1],path[3]):button(p+X*5,4.6)
band(path,73,w,trunk,3,9)
buckle(path[5]+X*5,w,n,trunk,73,39,3.3)
for i in range(6):
 q=path[10+5*i]+X*17
 axis=V((.018,-.39,1)).normalized();L=30+i*2.6
 lathe(q,axis,[(-L,14),(-L+3,17),(L-12,17),(L-6,14),(L-4,11),(L,11)],7,trunk,20)
 lathe(q,axis,[(L-3,16),(L+4,16),(L+6,13)],6,trunk,20)
 lathe(q,axis,[(-L-3,18),(-L+9,18),(-L+11,16)],3,trunk,20)
 for d in (-L+9,L+2):ring(q+axis*d,axis,16.5,1.25,6,trunk,18,5)
 lathe(q+X*15,axis,[(-L+10,5+i*.67),(L-22,5+i*.67),(L-14,2.8),(L-12,1)],6,trunk,12)
 for a in sampleloop(12):tube([q+axis*(L-2)+radial(a)*16,q+axis*(L+4)+radial(a)*16],.87,6,trunk,4)
toe(6)
end('Guild samples')
begin()
# Balance pivot mounted to a rigid counting bracket. Shallow dished brass pans.
q=V((236,-216,961))
stripe([(94,-142,1024),(132,-180,1020),(215,-211,1014),(236,-216,967)],18,3,P,Y,6)
lathe(q,Z,[(-13,6),(44,7),(46,13),(53,12),(62,5)],6,P,20)
box(q,(15,236,14),6,P,3);bolt(q+X*9,X,7,P)
for s in signs:
 a=q+Y*(s*107);c=a-Z*166
 ring(a,X,10,2.1,6,P,16,5)
 lathe(c,Z,[(-19,9),(-18,28),(-10,44),(-1,53),(4,54),(4,49),(-4,44),(-13,27),(-14,10)],6,P,34)
 ring(c+Z*3,Z,52,2.6,6,P,32,6)
 for j in range(3):
  u=c+radial(j*tau/3+.33)*51
  start=a-Z*8;d=(u-start).normalized();across=d.cross(Y).normalized();other=d.cross(across)
  for i in range(16):
   center=start.lerp(u,(i+.5)/16)
   axis=across if i%2 else other
   wire([center+axis*3.5*cos(ang)+d*6.9*sin(ang) for ang in sampleloop(10)],1.16,6,P,4)
 if s<0:
  ring(c-Z*25,X,9,2,6,P,16)
  lathe(c,Z,[(-77,15),(-74,17),(-45,16),(-42,9),(-31,6)],6,P,16)
for j in range(4):
 p=V((193-4*j,42+j*30,980))
 stripe([p+Z*42-X*68,p+Z*34-X*28,p+Z*21-X*6,p],11,3,P,Y,5);ring(p,X,9,2,6,P,15)
 k=17-2*j;lathe(p,Z,[(-67+j*7,k),(-62+j*7,k+2),(-29,k),(-24,k*.66),(-22,4),(-8,4)],6,P,16)
# Striped wiping cloth tied off to the left keeper.
def kerchief(u,v):
 return V((132+36*v+11*sin(7*u+2*v)+5*cos(15*u),152+69*v+u*(12+46*v),1011-204*v+v**3*(18*cos(6*u)+12*u)))
grid=[[kerchief(u,v) for u in lin(-1,1,18)] for v in lin(0,1,17)]
panel(grid,4,depth=4,edge=1)
for v in (.787,.828):
 tube([kerchief(u,v)+3*X for u in lin(-1,1,21)],2.1,8,P,5)
fringe(grid[-1],4,P,8)
end('Balance and certified weights',9)
headview=((0,0,1614),-33,-10,561)
risk=((226,-213,855),-11,9,449)
