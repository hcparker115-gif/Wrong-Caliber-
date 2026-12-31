"""02 / The Very Last Spark. Folded face pressing and split kiln leathers."""
from dock import *
from random import Random
B='head';P='pelvis'
def mask():
 begin()
 # A bias-cut canvas head sock behind the spring-loaded shield.
 def wrap(p,j,a):
  d=gauss(abs(a)-2.54,1.2)
  p+=V((cos(a),sin(a),.16))*(1.8*sin(6*a+j*.35)+d*(6.8*sin(7*a-.6*j)+4.5*sin(3*a+.78*j)))
  p.z+=4*sin(4*a+.3*j)
  p.x-=5*gauss(abs(a)-2.6,.5)*gauss(p.z-1635,95)*sin(12*a+.52*j)
  return p
 loft([(z,x,0,r,w) for z,x,r,w in [(1532,-85,24,47),(1543,-104,35,62),(1556,-103,40,73),(1574,-92,44,81),(1598,-68,63,88),(1618,-40,82,92),(1635,-28,89,93),(1655,-19,96,92),(1680,-13,105,92),(1703,-9,108,90),(1725,-8,102,84),(1744,-9,92,75),(1759,-6,77,57),(1767,-5,54,39),(1771,-9,22,15)]],8,B,44,.92,wrap)
 for s in signs:
  path=[(9,98,1651),(4,99,1694),(2,89,1727),(-5,67,1753),(-8,38,1769),(-9,16,1774),(-8,0,1775)]
  pts=smooth([V((x,y*s,z)) for x,y,z in path],False)
  stripe(pts,25,3,B,X,5)
  for t in signs:tube([p+X*t*11.5 for p in pts],1.37,2,B,5)
  buckle((4,99*s,1698),X*s,Z,B,31,18,2.1)
  line=smooth([V((x,y*s,z)) for x,y,z in [(2,98,1652),(-40,96,1655),(-72,89,1654),(-105,69,1653),(-122,32,1652),(-125,0,1652)]],False)
  stripe(line,25,2,B,Z,4)
  buckle((-68,93*s,1653),Z,X*s,B,28,20,2)
 buckle((-8,0,1776),X,Y,B,31,32,2.4)
 attach('Cowl','Head','Hood')
 begin()
 def facept(t,w):
  # The rear corner is cut back round the cheek. The chin edge flares forward.
  a=w*1.75;side=abs(sin(a))
  lo=1489+115*abs(w)**3.6+7*cos(5*w)
  hi=1754-62*abs(w)**3-6*abs(w)
  z=lo+(hi-lo)*t
  rx=123+51*(1-t)**1.37
  return V((6+rx*sp(cos(a),.66)+7*(1-t)*side,(102+14*(1-t)**2)*sp(sin(a),.8),z))
 grid=[[facept(j/23,q) for q in np.linspace(-1,1,41)] for j in range(24)]
 rim=sheet(grid,lambda p:-V((p.x,p.y,.07*(p.z-1460))).normalized()*6.1,0,B)
 wire(rim,2.15,10,B,6)
 # Pressed return ribs and the geared clamp on each side.
 for s in signs:
  edge=[facept(t,s*.513)+Y*s*.77 for t in np.linspace(.014,.982,22)]
  tube(edge,1.8,14,B,6)
  c=V((12,104*s,1654));n=Y*s
  lathe(c,n,[(-16,28),(-3,37),(0,39),(5,39),(9,34),(11,28)],5,B,46)
  lathe(c,n,[(9,28),(11,29),(18,29),(20,26),(23,20)],6,B,46)
  lathe(c,n,[(21,18),(23,18),(26,15),(27,10),(30,8)],6,B,36)
  for i in range(39):
   a=i*tau/39;v=X*cos(a)+Z*sin(a)
   tube([c+v*28.7+n*11,c+v*28.7+n*18],1.08,13,B,5)
  bolt(c+31*n,n,5.25,B,6)
  for z in (-42,41):bolt(c+n*1.5+Z*z+X*9,n,4.5,B,6)
 # A projecting hooded, double-bezel violet inspection window.
 tilt=Matrix.Rotation(-.228,3,'Y');n=tilt@X;v=tilt@Z
 c=V((137,0,1668))
 box(c-n*8,(33,163,65),5,B,10,tilt)
 box(c+n*7,(16,149,55),4,B,6,tilt)
 box(c+n*16,(5,134,42),7,B,3,tilt)
 frame(c+n*18,Y,v,139,49,4.3,5,B,8,6)
 frame(c+n*17,Y,v,130,40,1.64,11,B,6,5)
 box(c+n*18+v*28,(21,149,6),5,B,2.5,tilt)
 for s in signs:
  for t in signs:bolt(c+n*9+v*24*s+Y*t*75,n,3.48,B,6)
 rng=Random(27)
 for i in range(52):
  t=rng.uniform(.045,.46);w=rng.uniform(-.35,.21)
  if i<28:t=rng.uniform(.082,.27);w=rng.uniform(-.24,-.06)
  p=facept(t,w);r=rng.uniform(.62,2.36)
  oval(p,(r*.85,r,r*1.16),5 if i%4 else 13,B,6,4)
 attach('FlipShield','Head','Respirator')
def chest():
 undercoat(.80)
 begin()
 # A rolled leather throat guard, fitted inside the shield.
 rings=loft([(z,x,0,w,r) for z,x,w,r in [(1400,2,122,117),(1427,3,123,117),(1450,1,117,116),(1475,3,113,109),(1491,5,108,104),(1505,2,103,101),(1519,1,101,100),(1534,1,98,97),(1539,0,96,95)]],11,trunk,44,.9,lambda p,j,a:p+V((cos(a),sin(a),0))*(3.7*cos(3*a+.87*j)+1.4*sin(7*a-.35*j))+Z*(4*sin(3*a)-13*max(0,cos(a))**2))
 for j in [2,8]:wire(rings[j],2.7,2,trunk,6)
 for i in [0,1,2]:studset(rings[3+2*i][20]+X*1.3,X,4.5,trunk)
 # Sides draw in around the armpit and spread to the belt. Hand-formed high spots.
 def at(z,w):
  t=(z-1023)/400
  span=1.42-.55*sat(t*1.24)+.13*sin(6*t)
  a=w*span
  z+=6*sin(2*w+9*t)+7*cos(w*3)*sat((t-.77)*5)
  bulge=gauss(z-1305,111)*19+gauss(z-1120,64)*11+gauss(z-1097+22*w,14)*13-gauss(z-1122+24*w,16)*7+gauss(z-1204-32*w,28)*9
  r=3.9*sin(5*a+.016*z)+3*cos(8*a-.006*z)+1.91*sin(3*a+.054*z)
  under=sat((1064-z)/40)
  return V((3+(141+bulge+r-under*21)*sp(cos(a),.91),(196+4*sin(t*5)+r-under*22)*sin(a),z))
 grid=[[at(z,w) for w in np.linspace(-1,1,29)] for z in np.linspace(1023,1423,29)]
 rim=sheet(grid,lambda p:-V((p.x,p.y*.68,0)).normalized()*5.2,11,trunk);wire(rim,2.65,2,trunk,5)
 for s in signs:
  side0=[at(z,s*.949) for z in np.linspace(1042,1412,24)]
  tube(side0,1.47,2,trunk,5);sewing([p+X*1.8 for p in side0],.83,9,trunk,12)
  for z in (1094,1238,1335,1410):studset(at(z,s*.889)+X*2,(1,s*.8,0),5.8,trunk)
  q=at(1370,s*.76)
  line=[q+X*5-Z*6,q+X*7+Z*23,at(1421,s*.78)+X*9,V((104,s*124,1453)),V((77,s*131,1458)),V((38,s*135,1468)),V((5,s*135,1474)),V((-38,s*133,1464)),V((-71,s*123,1456)),V((-96,s*112,1432)),V((-115,s*88,1390)),V((-129,s*66,1324)),V((-139,s*34,1220)),V((-144,s*5,1138)),V((-133,-s*68,1052)),V((-128,-s*76,1031))]
  line=smooth(line,False)
  stripe(line,31,2,trunk,Y,6)
  for d in signs:tube([p+Y*d*13 for p in line],1.68,3,trunk,5)
  mid=line[5];direction=(line[7]-line[3]).normalized()
  buckle(mid+V((5,0,2)),Y,direction,trunk,37,23,2.8)
  studset(q+X*9,X,6.4,trunk)
  studset(line[-2]-X*4,-X,5,trunk)
 for k in [6,13,21]:studset(grid[-2][k]+X*1,X,4.6,trunk)
 attach('KilnBib','Torso','Boiler')

def chaps():
 # The lining is fitted under the two front leaves. The outer seat is unchanged.
 import dock
 o=parts.pop('Drill');o.name='02_Lining';o.data.name=o.name
 for v in o.data.vertices:
  p=v.co;t=sat((p.z-.589)/.16)*sat((1.025-p.z)/.043)*sat((.202-abs(p.y))/.059)
  if p.x>0:p.x*=1-.58*t-.18*sat((.971-p.z)/.027)*sat((p.z-.838)/.05)*sat((-p.y-.042)/.049)
  p.y*=1-.125*t
 o.data.update();parts[o.name]=o;anchors[o.name]=anchors.pop('Drill');dock.slots['Legs'][0]=o.name
 begin()
 for s in signs:
  b=leg(s)
  def pattern(v,t,lift=0):
   w=(v+1)*.5
   z=425+26*(s>0)+19*sin(3*w+s)+10*sin(5*w)+9*gauss(w-.81,.11)
   z+=(1016-z)*t
   k=sat((z-781)/190)
   a=-1.31+2.77*w
   r=104+15*t
   x=8+(.085*t+1)*r*cos(a)+6*sin(7*a+1.3*t)+4*sin(4*a-9*t)+5*sin(z*.032+2*a)+lift
   y=109+101*sin(a)
   x=x*(1-k)+k*(148*cos(w*1.24)+3*cos(w*12)+lift)
   y=(1-k)*y+k*(5+183*sin(w*1.19))
   x+=sat((870-z)/90)*sat((z-540)/152)*(74*(1-w)**2+6)
   x+=gauss(z-860,82)*32*(1-w)**2
   x-=sat((z-982)/31)*21*cos(w*1.27)
   y-=sat((z-661)/142)*(1-w)**2*8
   x+=gauss(z-853+29*w,24)*9+gauss(z-759-39*w,24)*6
   z+=5.6*cos(8*w+6*t)*sin(pi*t)
   if s<0:
    t0=sat((z-658)/83)*sat((1012-z)/72)*sat((y-9)/66)
    x-=t0*(57-20*sat((z-849)/53))
    y*=1-.112*t0
   return V((x,s*y,z))
  rows=[[pattern(w,t) for w in np.linspace(-1,1,20)] for t in np.linspace(0,1,25)]
  rim=sheet(rows,lambda p:-V((1,.005*p.y,0)).normalized()*4.75,11,b)
  wire(rim,2.35,2,b,5)
  for v in (-.92,.92):studset(pattern(v,.024,1),X,5.2,b)
  for j in (.68,.70):
   path=[pattern(v,j,1.9) for v in np.linspace(-1,1,18)]
   tube(path,1.76,2,b,5)
  for v in (-.87,-.38,.18,.76):studset(pattern(v,.72,2.3),X,5.1,b)
  # A split hem can follow the two thighs when climbing.
  u=.14 if s<0 else .38;t=.195 if s<0 else .37
  patch=[[pattern(u+v*.385+.061*t0,t+.097*t0-.024*v*s,6.) for v in np.linspace(-1,1,8)] for t0 in np.linspace(-1,1,6)]
  lip=sheet(patch,-X*5,3 if s<0 else 11,b)
  for i,q in enumerate(lip):
   tangent=(lip[(i+1)%len(lip)]-q).normalized()
   n=X.cross(tangent)*4.7
   tube([q+n-X*8,q+n+X,q+2*X,q-n+X,q-n-X*8],.9,9,b,4)
  for j in (1,4,8,13,18):studset(rows[21][j]+X*2,X,4.2,b)
 attach('SplitApron','Legs','Drill')
def build():
 mask();chest();chaps();mitts(11);fpmitten(11);shoeguard('HotToes',3)
 begin()
 # Sleeves carry a narrow rolled split-hide guard and two rivets per cuff.
 for s in signs:
  b=mesh.arm(s)
  c=V((32,s*323,1038));d=V((-.23,-.204*s,1)).normalized()
  rr=weltband(c,d,[-21,-17,-12,-3,6,11,18],[59,69,71,72,71,69,60],b,3,24)
  for a in [6,8]:studset(rr[3][a],Y*s,3.7,b)
 attach('SpatterCuffs','Arms','Boiler',project='all')
 begin()
 # A three-rod holder on the free hip. The bent retaining flap returns behind the belt.
 c=V((-61,201,1018));n=V((-.38,.924,0));d=V((.924,.38,0));rot=Matrix.Rotation(.39,3,'Z')
 box(c,(73,36,91),2,P,7,rot)
 for j in (-1,0,1):
  q=c+d*j*17
  lathe(q,Z,[(0,5.9),(55+6*j,6.2),(81+6*j,4.5)],5,P,12)
  lathe(q+Z*(71+j*6),Z,[(-8,5.6),(1,6),(11,5.6)],6,P,12)
 for k in signs:studset(c+n*18+d*k*26,n,4.2,P)
 stripe([c+n*20-Z*27,c+n*21+Z*32,c+n*12+Z*52,c-n*21+Z*40,c-n*22+Z*5],19,3,P,d,5)
 attach('Electrodes','Belt','Belt',project='all')

portrait=((18,0,1581),-43,-6,465)
folds=[(119,462,340,[22,321,236,171]),(294,575,402,[114,401,303,219]),(306,872,398,[112,755,279,202]),(199,1114,360,[26,962,250,181]),(318,270,287,[687,579,365,264])]
details=[
 ('VIOLET SHADE',(153,0,1665),-21,5,222,[]),('KNURLED PIVOT',(12,-116,1654),-72,6,149,[]),('ARC SPATTER',(164,-25,1543),-33,-12,158,[]),('CROWN HARNESS',(-42,-52,1722),-121,23,240,[]),
 ('BIB ADJUSTER',(99,-118,1437),-41,19,186,[]),('THROAT GUARD',(93,-35,1472),-36,-20,180,[]),('GAUNTLET',(63,-356,951),-64,3,181,[]),('SPLIT HEM',(112,3,566),-7,3,364,[]),
 ('ELECTRODE TIN',(-52,193,1026),112,13,214,['Sleeves','Glove_l','02_Gauntlets','02_SpatterCuffs']),('REPAIR',(95,125,661),34,-6,235,[]),('BURN CAP',(149,-118,67),-34,22,218,[]),('APRON TURN',(93,-124,1168),-39,6,255,[])]
