from fabricate import *
B='head'
def hood():
 begin()
 def draft(p,j,a):
  # Cut on the bias. Keep each ring on the crest or valley of one roll,
  # instead of stepping across a ridge on constant-height horizontal slices.
  z=p.z
  weight=gauss(z-1533,83)
  wrap=(13*sin(a+.51)+8.3*sin(2*a-.025*z)+3.9*cos(3*a+z*.016))*weight
  r=.66*sin(5*a+z*.022)+.57*sin(7*a-z*.013)
  for i,c in enumerate((1487,1515,1544,1571,1596)):
   t=z-c
   r+=(10.6*gauss(t,9.4)-5.4*gauss(t+10.9,6.7))*(.85+.17*sin(2*a+.74*i))
  r+=3.6*weight+2.3*gauss(z-1618,48)*sin(5*a+.023*z)
  return p+V((cos(a),sin(a),0))*r+Z*wrap
 spec=[(1443,-6,76,83),(1463,-3,79,82),(1481,-4,78,78),(1501,-1,74,73),(1516,-3,73,71),(1534,-2,76,74),(1555,4,85,78),(1577,6,92,81),(1600,3,99,84),(1626,0,103,85),(1656,-1,104,86),(1681,-3,103,85),(1706,-3,99,82),(1732,-4,83,69),(1750,-4,54,41),(1758,-4,23,21)]
 def row(z):
  x,r,y=[np.interp(z,[q[0] for q in spec],[q[k] for q in spec]) for k in (1,2,3)]
  return (z,x,0,r,y)
 rows=loft([row(z) for z in [1443,1454,1465,1472]+list(range(1475,1615,4))+[1623,1636,1650,1663,1678,1692,1706,1720,1732,1743,1750,1758]],0,trunk,62,.99,draft)
 # Knitted liner has no projecting side cord.
 close('Hood','neck_01',(0,0,1532))
def hat():
 begin()
 # Deep drawn shell, flared brim with wired rolled lip, separate sprung suspension band.
 spec=[(1694,99,88),(1686,110,96),(1681,132,112),(1682,136,114),(1685,137,114),(1688,134,112),(1693,115,98),(1698,112,96),(1712,110,94),(1725,107,91),(1742,102,87),(1757,94,79),(1771,81,68),(1781,66,54),(1788,48,40),(1792,26,21),(1793,8,7)]
 def crown(p,j,a):
  p.z+=6.7*cos(a)*(1-sat((p.z-1690)/82))
  if j>6:
   d=4.7*gauss(sin(a),.147)+2.1*gauss(abs(sin(a))-.635,.067)
   p.z+=d*sat((p.z-1718)/45);p.x+=d*cos(a)*.45
  return p
 # Inner pressing is separate from the balaclava and meets the outer pressing at the rim.
 ring=loft([(z,-2,0,x,y) for z,x,y in spec],1,B,72,.96,crown)
 wire(ring[3],1.66,15,B,6)
 for s in signs:
  line=[V((x,14*s,1793-.00316*x*x)) for x in range(-78,79,6)]
  tube(line,3.8,1,B,7)
 def strap(z,rx,ry):return [V((-2+rx*sp(cos(a),.957),ry*sp(sin(a),.957),z+5.2*cos(a))) for a in sampleloop(64)]
 band=[strap(*q) for q in [(1699,111,95),(1700,117,101),(1703,117,101),(1722,114,98),(1724,113,97),(1723,107,92)]]
 connect(band,3,B)
 for j in (2,3):wire(band[j],1,3,B,4)
 for a in [-2.18,-1.14,1.14,2.18]:
  d=V((cos(a),sin(a),0));origin=V((-2+116*cos(a),101*sin(a),1711+5*cos(a)))
  rot=Matrix.Rotation(a,3,'Z');box(origin,(6,12,29),5,B,1.7,rot)
  bolt(origin+d*3-Z*8,d,3)
 frame((-121,0,1705),Y,Z,29,27,2.25,6,B,7)
 tube([(-123,-13,1705),(-123,5,1705)],1.75,6,B,6)
 for s in signs:
  box((96,45*s,1732),(14,10,47),5,B,3,Matrix.Rotation(-.2,3,'Y'))
  bolt((107,45*s,1716),X,3.7)
 for p in mesh.vs:p.z+=.077*p.x;p.y*=1.046
 close('HardHat',B,(0,0,1682))
def lamp():
 begin()
 c=V((116,0,1752))
 lathe(c,X,[(-32,23),(-27,32),(-10,38),(9,39),(13,38),(15,36),(15,34),(5,32),(-6,21),(-9,6)],5,ns=56)
 lathe(c,X,[(7,40),(9,41),(20,41),(22,39),(22,35),(20,34),(7,35)],6,ns=64,ring=True)
 lathe(c,X,[(18,35),(21,35.8),(22,35.5),(22,33.8),(18,33.2)],13,ns=64,ring=True)
 # A recessed spun reflector, luminous filament capsule and convex cover glass.
 lathe(c,X,[(-5,5),(-3,11),(.3,18),(5,23),(11,28),(18.5,33),(16,34),(8,30),(3,25),(-2,19),(-5,12),(-7,5)],13,ns=24,ring=True)
 lathe(c,X,[(-9,3.5),(3,3.6),(5,5.3),(9,5.5),(12,4.4),(13,2)],13,ns=32,slot='LampGlow')
 lathe(c,X,[(20,32),(20.5,34),(22,34),(23,31),(24.8,24),(25.9,14),(26.5,5)],7,ns=64,slot='LampGlass')
 for s in signs:
  box((95,s*40,1731),(32,8,53),3,B,3,Matrix.Rotation(-.21,3,'Y'))
  lathe(c+Y*s*40,Y*s,[(-6,9),(2,9),(4,7.6)],5,ns=16)
  bolt(c+Y*s*44,Y*s,4.8)
  bolt((100,s*45,1715),Y*s,3.2)
 box((108,0,1713),(28,55,10),5,B,2.8)
 for j in range(4):bolt(c+X*22+V((0,37.5*cos(j*pi/2+.4),37.5*sin(j*pi/2+.4))),X,1.75)
 for p in mesh.vs:p.z+=.077*p.x
 c.z+=.077*c.x
 close('Lamp',B,c)
def goggles():
 begin()
 for s in signs:
  n=V((1,s*.32,.035)).normalized();c=V((103,s*39,1651))
  lathe(c,n,[(-31,31),(-16,35),(-10,36),(-4,35),(2,34),(4,32)],3,ns=48)
  lathe(c,n,[(1,35.8),(4,36.4),(10,36.4),(12,35.5),(12,31.6),(9,30.7),(1,31.4)],6,ns=56,ring=True)
  lathe(c,n,[(2,30),(5,31.8),(8,31),(10.7,24),(12.2,14),(12.6,4)],12,ns=48)
  lathe(c,n,[(7.5,31),(10,32),(12.3,31),(14.5,26),(15.8,20),(16.9,12),(17.4,4)],7,ns=56,slot='SmokeGlass')
  # Hinged temples on the outer rim.
  q=c+V((-7,34*s,0));box(q,(18,9,16),6,B,2,Matrix.Rotation(.48*s,3,'Z'))
  bolt(q+Y*s*5,Y*s,2.3)
  frame((73,80*s,1651),X,Z,20,21,2.05,6,B,6)
  for x in (37,59,67):bolt((x,s*86,1650),Y*s,2,tag=5)
  box((60,s*85,1650),(8,7,22),6,B,1.1)
  frame((47,87*s,1650),X,Z,16,21,1.72,6,B,6)
  tube([(47,87*s,1641),(47,87*s,1660)],1.8,6,B,6)
  for x in (40,56):bolt((x,87*s,1650),Y*s,1.9)
  p=[(89,74,1651),(79,79,1651),(73,82,1651),(69,79,1651),(61,84,1650),(51,87,1650),(47,83,1650),(44,87,1650),(25,89,1649),(0,87,1646),(-30,87,1643),(-58,76,1638),(-85,58,1635),(-99,36,1632),(-103,15,1632),(-104,0,1632)]
  stripe([(x,y*s,z) for x,y,z in p],16.7,3,B,Z,4)
  for v in (-6,6):tube([(x,y*s,z+v) for x,y,z in p],.92,3,B,4)
 path=[(111,y,1654+4.5*cos(y*.118)) for y in range(-14,15,2)]
 stripe(path,9,6,B,Z,3)
 tube([(119,-14,1659),(120,-8,1663),(120,0,1665),(120,8,1663),(119,14,1659)],3.8,6,B,10)
 for s in signs:bolt((113,10*s,1656),X,2)
 close('Goggles',B,(98,0,1651))
def mask():
 begin()
 spec=[(1529,84,31,22),(1534,87,37,39),(1542,91,41,53),(1552,96,44,63),(1567,97,47,69),(1584,97,49,71),(1599,98,49,66),(1612,99,44,51),(1622,101,37,36),(1635,104,29,23),(1643,102,25,16),(1648,101,18,9)]
 def warp(p,j,a):
  p.z+=4*cos(a)*gauss(p.z-1602,33)
  p.x+=3.75*gauss(a,.23)*gauss(p.z-1628,31)-2.5*gauss(abs(a)-.56,.18)*gauss(p.z-1604,23)
  return p
 rows=loft([(z,x,0,r,w) for z,x,r,w in spec],11,B,48,.87,warp)
 for s in signs:
  seal=[V((87,s*18,1640)),V((90,32*s,1621)),V((87,53*s,1608)),V((79,68*s,1592)),V((76,71*s,1573)),V((72,65*s,1552)),V((73,47*s,1538)),V((80,26*s,1533))]
  tube(seal,3.3,4,B,8)
  # Pressed peripheral return on the face cup.
  edge=[rows[j][24+s*k]+X*1.65+Y*s*1 for j,k in [(11,2),(10,3),(9,4),(8,6),(7,7),(6,7),(5,7),(4,7),(3,7),(2,6),(1,5),(0,1)]]
  tube(edge,2.1,4,B,7)
  # Sample the actual hood for the elastic under the ear and across the nape.
  from mathutils.bvhtree import BVHTree
  hood=parts['Hood'].data;tree=BVHTree.FromPolygons([v.co*1000 for v in hood.vertices],[f.vertices[:] for f in hood.polygons])
  p=[(86,64,1588)]
  for a in np.linspace(.87,pi,19):
   d=V((cos(a),sin(a)*s,0));z=1588+32*(a-.87)/(pi-.87)
   loc=tree.ray_cast(d*157+Z*z,-d)[0]+d*4
   p.append((loc.x,abs(loc.y),z))
  stripe([(x,y*s,z) for x,y,z in p],13,3,B,Z,4)
  # Continuous cloth-covered mask web. No detached metal tabs at the filter.
  tube([(x,(y+.65)*s,z-4) for x,y,z in p],.88,3,B,4)
 c=V((145,0,1567));n=V((1,0,-.1)).normalized()
 for s in signs:
  tube([(101,16*s,1640),(121,18*s,1624),(125,37*s,1609),(122,55*s,1596),(122,59*s,1582),(117,57*s,1551),(109,38*s,1539),(93,23*s,1533)],2.22,4,B,7)
 lathe(c,n,[(-9,19),(-3,21),(1,21),(4,18)],5,ns=40)
 lathe(c,n,[(2,19),(4,19.3),(6,18.6),(6,16.8),(3,16.8)],6,ns=40,ring=True)
 for j in (-2,-1,0,1,2):
  w=11.5-1.54*j*j;p=c+n*4.2+Z*(j*4.3);tube([p-Y*w,p+Y*w],1.65,12,B,8)
 for j in range(4):
  a=pi/4+j*pi/2;bolt(c+n*5+Y*cos(a)*14+Z*sin(a)*14,n,1.62)
 close('Respirator',B,(92,0,1581))
def filterpiece(s):
 begin()
 n=V((.43,.90*s,-.205)).normalized();c=V((101,63*s,1568));u=n.orthogonal().normalized();v=n.cross(u)
 lathe(c,n,[(-17,27),(-11,40),(-7,41),(-3,41),(0,39),(5,37)],4,ns=48)
 lathe(c,n,[(1,37),(3,38),(7,38),(10,36),(26,36),(28,35)],2,ns=52)
 lathe(c,n,[(22,35.7),(23,37.2),(32,37.2),(34,36.3),(35,34),(35,31),(31,30),(28,33)],8,ns=56,ring=True)
 lathe(c,n,[(27,30),(28,32),(34,32),(35,31.4),(35,27.6),(32,27.3),(31,29)],10,ns=56,ring=True)
 lathe(c,n,[(26,27),(28.7,28.1)],9,ns=40)
 data=np.load(temp/'perforated.npz');pts=data['points'];l=len(pts)
 def put(p,h):return vertex(c+u*float(p[0])+v*float(p[1])+n*h,B)
 top=[put(p,34) for p in pts];bottom=[put(p,31.3) for p in pts]
 for layer in (top,bottom):
  for tri in data['faces']:face([layer[i] for i in tri],10,[(.5+pts[i][0]/57,.5+pts[i][1]/57) for i in tri])
 def wall(a,b,t):
  for k in range(len(a)):face([a[k-1],a[k],b[k],b[k-1]],t,[(.1,.1),(.27,.1),(.27,.33),(.1,.33)])
 wall(top[:64],bottom[:64],10)
 for j,cc in enumerate(data['centers']):
  k=64+j*10;inside=[put(cc+(p-cc)*.83,33.43) for p in pts[k:k+10]]
  wall(top[k:k+10],inside,10);wall(inside,bottom[k:k+10],5)
 for a in (0,2.094,4.188):bolt(c+n*35+u*29.6*cos(a)+v*29.6*sin(a),n,1.6,tag=5)
 for pt in mesh.vs:
  rr=pt-c*.001;pt+=rr*.125+n*.004
 close('Filter'+side(s),B,c)
def build():
 hood();hat();lamp();goggles();mask()
 for s in signs:filterpiece(s)
