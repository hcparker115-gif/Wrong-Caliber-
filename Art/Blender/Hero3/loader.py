"""05 / Load Bearing. Pressed boilerplate, ratcheting cheek stays, inspection lamp."""
from dock import *
from math import hypot
B='head';P='pelvis'
def kettle():
 begin()
 # Separate brim pressing, rolled outside and lower leather sweat band.
 def tilt(q,j,a):
  q.z+=((8+22*(1-j/12))*cos(a)-6*(1-cos(a))**2*(1-j/12))*sat(1-j/6)+5*sat(j/5)
  return q
 crown=loft([(z,-6,0,r,w) for z,r,w in [(1665,112,104),(1673,122,109),(1688,123,108),(1702,122,106),(1719,117,101),(1735,107,93),(1750,92,79),(1762,73,63),(1772,49,41),(1778,23,20),(1779,8,6)]],15,B,60,.9,tilt)
 rings=[]
 for j,(z,r,w) in enumerate([(1666,101,92),(1675,123,108),(1670,139,120),(1660,153,132),(1655,157,134),(1652,155,134),(1655,149,130),(1660,123,110)]):
  rings.append([V((-7+r*cos(a),w*sin(a),z+5+34*cos(a)-5*(1-cos(a))**2+max(0,cos(a))**4*13)) for a in sampleloop(68)])
 connect(rings,15,B);wire(rings[4],2.3,5,B,6)
 wire(crown[1],3,2,B,6)
 for s in signs:
  strap=smooth([V((x,s*y,z)) for x,y,z in [(37,106,1683),(35,105,1709),(31,95,1732),(27,80,1757),(22,52,1776),(21,15,1787),(21,0,1788)]],False)
  stripe(strap,21,2,B,X,4)
  for i in signs:tube([q+X*(i*9.6) for q in strap],1.2,3,B,5)
  studset((36,107*s,1709),Y*s,5,B)
  frame((37,107*s,1691),X,Z,25,15,2,6,B,6,4)
  cable=[(41,107,1691),(-9,111,1684),(-68,96,1661),(-105,68,1651),(-125,28,1641),(-128,0,1639)]
  snapcurve([(x,y*s,z) for x,y,z in cable],5,4,B,9)
  for x,y,z in cable[1:4]:
   n=V((x,y*s,0)).normalized()
   stripe([V((x,y*s,z))+n*r+Z*d for r,d in [(0,-10),(6,-6),(6,5),(-1,12)]],10,6,B,n.cross(Z),2.7)
 snapcurve([(-127,0,1639),(-131,0,1691),(-112,0,1738),(-58,0,1777),(23,0,1784),(108,0,1759)],5,4,B,10)
 enamel=attach('Kettle','Head','HardHat','Loader')
 # Polar projection keeps the chips round across the crown and rolled brim.
 uv0=enamel.data.uv_layers[0].data
 for f in enamel.data.polygons:
  a,b=uv0[f.loop_start].uv
  if int(a*4)+4*(3-int(4*b))!=15:continue
  for j in f.loop_indices:
   p=enamel.data.vertices[enamel.data.loops[j].vertex_index].co
   if enamel.data.loops[j].vertex_index<660:
    x=(p.x+.006)*.95;y=p.y*1.08;r=max(.0001,hypot(x,y));d=.25*atan2(r,p.z-1.671)
    uv0[j].uv=uv(15,.5+d*x/r,.5+d*y/r)
   else:uv0[j].uv=uv(15,.5+(p.x+.007)*3.07,.5+p.y*3.55)
 begin()
 # Form the eye aperture between two rolled edges with a dark recessed shield.
 def pt(a,z,extra=0):
  r=127+.092*(z-1550)+extra
  return V((r*sp(cos(a),.69),(103+.03*(z-1560)+extra)*sp(sin(a),.85),z))
 def strip(a,b,n,lo,hi,t,depth=5,extra=0):
  rows=[[pt(a0,lo(a0)+(hi(a0)-lo(a0))*j/5,extra) for a0 in np.linspace(a,b,n)] for j in range(6)]
  sheet(rows,lambda q:-V((q.x,q.y,0)).normalized()*depth,t,B);return rows
 lim=.74
 bot=strip(-1.67,1.67,45,lambda a:1545+47*abs(a/1.67)**2.45,lambda a:1638-3*abs(a),14)
 wire(bot[0]+bot[-1][::-1],1.96,5,B,6)
 slit=strip(-.79,.79,31,lambda a:1632,lambda a:1669,12,4,-6)
 for s in signs:
  r=strip(s*.735,s*1.67,13,lambda a:1637-3*abs(a),lambda a:1676,14)
  tube([q[0] for q in r],1.75,13,B,6)
  n=Y*s;c=V((7,106*s,1628))
  stripe([c+X*21,c-X*24,c-X*59-n*13,c-X*88-n*35,c-X*107-n*65],28,3,B,Z,5)
  lathe(c,n,[(-19,23),(-2,29),(3,29),(6,27),(11,25)],5,B,32)
  lathe(c,n,[(8,26),(13,27),(16,24),(16,21),(9,20)],6,B,32,True)
  stripe([c+n*17-Z*40+X*8,c+n*17-Z*33+X*6,c+n*18-Z*10,c+n*18+Z*9],19,6,B,X,5)
  lathe(c,n,[(14,15),(21,15),(23,12),(24,9)],6,B,24)
  bolt(c+n*24,n,7,B,5)
  for a,z in [(.86*s,1579),(1.14*s,1663)]:
   p=pt(a,z);d=V((cos(a),sin(a),0))
   studset(p,d,7,B,5);bolt(p+d*2.1,d,4.7,B,13)
 top=strip(-1.57,1.57,37,lambda a:1661-8*abs(a),lambda a:1718-22*abs(a),14)
 tube(top[0],1.9,13,B,6)
 # Map the lower pressing in one chart so the tooling marks continue to the corners.
 shield=attach('SlitPlate','Head','Respirator','Loader')
 me=shield.data;uv0=me.uv_layers[0].data
 for f in me.polygons:
  a,b=uv0[f.loop_start].uv
  if int(a*4)+4*(3-int(b*4))!=14:continue
  for i in f.loop_indices:
   q=me.vertices[me.loops[i].vertex_index].co;uv0[i].uv=uv(14,.5+atan2(q.y,q.x)*.285,sat((q.z-1.54)/.31))
 begin()
 brow=[[pt(a,1663-13*abs(a)**2+6*j,14-2.15*j) for a in np.linspace(-1.28,1.28,39)] for j in range(7)]
 rim=sheet(brow,lambda p:-V((p.x,p.y,0)).normalized()*6,10,B);wire(rim,1.85,10,B,6)
 for s in signs:
  n=V((.29,s*.96,0));c=brow[2][2 if s<0 else -3]
  studset(c+n*1.3,n,7.1,B,5);bolt(c+n*3.4,n,5.1,B,13)
 eye=attach('Brow','Head','HardHat')
 me=eye.data;layer=me.uv_layers[0].data
 for f in me.polygons:
  a,b=layer[f.loop_start].uv
  if int(a*4)+4*(3-int(b*4))!=10:continue
  for i in f.loop_indices:
   q=me.vertices[me.loops[i].vertex_index].co;angle=atan2(q.y,q.x)
   layer[i].uv=uv(10,.5+angle*.38,sat((q.z-1.663+.013*angle**2)/.126))
def pitlamp():
 begin();c=V((125,0,1759))
 box((104,0,1719),(43,64,10),5,B,4)
 for s in signs:
  box((112,s*35,1730),(31,8,39),6,B,4,Matrix.Rotation(.27,3,'Y'))
  bolt((110,s*39,1724),Y*s,5)
 lathe(c,X,[(-36,18),(-32,32),(-20,39),(8,41),(10,38),(6,32),(-6,17),(-9,6)],5,B,44)
 lathe(c,X,[(4,40),(7,42),(17,42),(21,40),(22,34),(15,33),(4,35)],6,B,48,True)
 lathe(c,X,[(-8,4),(-3,15),(3,23),(14,32),(17,34),(11,35),(-7,21),(-12,5)],13,B,24,True)
 lathe(c,X,[(-10,5),(0,7),(6,8),(11,6),(13,3)],13,B,18,False,'LampGlow')
 lathe(c,X,[(17,33),(21,34),(24,31),(26,24),(28,13),(28.4,3)],7,B,44,False,'LampGlass')
 for j in range(-5,6):
  y=5.7*j;z=sqrt(32**2-y*y)
  path=[c+V((28-.005*(k*k+y*y),y,k)) for k in np.linspace(-z,z,7)]
  first=len(mesh.fs);tube(path,1.14,7,B,5)
  for k in range(first,len(mesh.fs)):indexes[k]='LampGlass'
 for j in range(4):
  d=Y if j<2 else Z;e=Z if j<2 else Y;u=e*(-16 if j%2 else 16)
  path=[c+u+d*y+X*x for y,x in [(-38,0),(-43,5),(-42,25),(-30,34),(0,38),(30,34),(42,25),(43,5),(38,0)]]
  tube(smooth(path,False),2.2,6,B,7)
  for s in signs:studset(c+u+d*s*38+X*4,d*s,4.7,B)
 attach('PitLamp','Head','Lamp')
def neck():
 begin()
 # Gathered bump collar. Two nested rolls with real quilt channels.
 for i in range(2):
  def bead(a,t):
   m=cos(20*a+.22*i);f=1-(.125*(.5+.5*m)**4)
   r=(109-7*i)+23*f*cos(t)-3*(1-f)*7+3*sin(3*a+.6*i)
   return V((r*cos(a)+7,.939*r*sin(a),1499+39*i+23*f*sin(t)-12*cos(a)+4*sin(4*a+.4*i)))
  rings=[[bead(a,t) for a in sampleloop(100)] for t in sampleloop(9)]
  connect(rings,11,trunk)
  wire([bead(a,.34) for a in sampleloop(100)],1.13,3,trunk,4)
  for j in range(20):
   a=(j*tau-.22*i)/20
   tube([bead(a,t) for t in np.linspace(-1.31,1.31,7)],1.19,2,trunk,4)
 attach('BumpRoll','Head','Hood',project='all')

portrait=((35,0,1603),-44,-6,485)
folds=[(193,457,347,[53,315,212,153]),(292,562,390,[120,453,243,176]),(285,903,349,[73,817,193,140]),(247,1103,348,[27,998,218,158]),(313,247,301,[674,446,352,255])]

def pauldrons():
 begin()
 for s in signs:
  def bind(q):
   return {'upperarm'+side(s):1.}
  # Mould the two ends round the deltoid before flaring the dipped edge.
  def plate(u,t):
   a=u*1.35
   return V((121*sin(a)-4,s*(158+176*sin(1.50*t)-24*u*u*t),1378+104*cos(a)*cos(1.49*t)-67*t*t+24*u*u*t*t+8*(1-t)-4*u))
  rows=[[plate(u,t) for u in np.linspace(-1,1,23)] for t in np.linspace(0,1,13)]
  rim=sheet(rows,lambda p:V((-.037*p.x,-s*4,-4.6)),0,bind)
  wire(rim,4.22,5,bind,8)
  tube([plate(u,.96)+Y*2*s for u in np.linspace(-.97,.97,21)],1.89,13,bind,5)
  for side0 in signs:
   a=side0*.79;top=plate(a,.125)
   pts=[top+Z,top+Z*4-Y*s*13,top-Y*s*27-Z*9,top-Y*s*37-Z*31]
   stripe(pts,20,2,bind,X,6)
   studset(top+Z*4,Z,6,bind,6)
  # Riveted saddle under the pressing stays on the sleeve when torso is swapped.
  for u in (-.326,.326):
   pad=[[plate(a,t)-Z*3.8-Y*s*2.3 for a in np.linspace(u-.11,u+.11,5)] for t in np.linspace(.16,.71,10)]
   sheet(pad,lambda p:-Z*29-Y*s*18-X*p.x*.082,11,bind)
  for u in (-.82,0,.82):
   n=V((sin(u*1.35),s*.14,cos(u*1.35)))
   p=plate(u,.14)
   studset(p,n,6.3,bind,6);bolt(p+n*2,n,3.7,bind,5)
 attach('CrashWings','Arms','Boiler','Loader')
 begin()
 for s in signs:
  # Webbing runs over the crest and doubles back round the keeper.
  def bind(q):
   return blend('spine_03','clavicle'+side(s),sat((q.z-1376)/94)*sat((abs(q.y)-92)/38))
  c=V((115,126*s,1385));u=Y*s
  a=[(90,118,1297),(109,119,1335),(122,122,1363),(119,125,1375),(111,125,1373),(109,123,1359),(94,123,1348)]
  d=[(85,126,1420),(108,126,1397),(117,126,1395),(120,129,1410),(116,133,1434),(94,143,1459),(60,151,1483),(21,154,1498),(-30,154,1496),(-73,153,1481),(-108,146,1444),(-116,139,1400),(-100,122,1348),(-76,110,1322)]
  for path in (a,d):
   pts=smooth([V((x,y*s,z)) for x,y,z in path],False)
   stripe(pts,26,2,bind,Y,5)
   for h in signs:tube([q+Y*h*11.9 for q in pts],1.1,3,bind,4)
  # Turned hide pad below the shoulder strap, ending under its copper rivets.
  facing=[V((x,s*y,z)) for x,y,z in d[4:11]]
  stripe([p-Z*5 for p in smooth(facing,False)],24,11,bind,Y,8)
  # A second quilted pad fills the gap left when the outer crash wing is off.
  paths=smooth(facing,False)
  pad=[[p+Y*j-Z*9-X*(p.x*.041) for j in (-12,0,12)] for p in paths]
  sheet(pad,lambda p:V((-p.x*.19,-s*3,-32)),11,bind)
  frame(c,Y,Z,38,25,3.4,6,bind,7,4)
  for p,n in [(V((118,132*s,1423)),X),(V((62,151*s,1482)),V((.48,0,.85))),(V((-115,139*s,1400)),-X),(V((121,122*s,1351)),X)]:
   tube([p-n*7,p+n*4],[4.5,5.6],6,bind,10);studset(p+n*4,n,6.2,bind,6)
 attach('LiftingEyes','Torso','Boiler',project='all')
def fittings():
 # A numbered shift counter rides in a riveted clip on the unused hip.
 begin();c,n,u,R=carrier();c-=n*17+Z*27+u*5
 beltloop(c+Z*26+n*15,n,u,3,26)
 box(c+n*15,(72,32,72),2,P,9,R)
 box(c+n*30,(62,8,59),5,P,6,R)
 for k in range(-1,2):
  a=c+n*36+u*(k*15)+Z*3
  lathe(a,u,[(-7,11),(-6,13),(6,13),(7,11)],4,P,12)
  for j in (-1,1):
   tube([a+n*9-u*3+Z*(j*9),a+n*9+u*3+Z*(j*9)],.72,9,P,4)
  glyph=[((-1,1),(1,1)),((-1,0),(1,0)),((-1,-1),(1,-1)),((-1,-1),(-1,0)),((-1,0),(-1,1)),((1,-1),(1,0)),((1,0),(1,1))]
  for seg in ((0,2,3,4,5,6),(0,5,6),(0,1,2,3,6))[k+1]:
   tube([a+n*12.8-u*(2.8*x)+Z*(4.8*y) for x,y in glyph[seg]],.68,9,P,4)
 for s in signs:
  for i in signs:bolt(c+n*34+Z*(i*22)+u*(s*23),n,2.6,P)
 lathe(c+u*35+n*17,u,[(-3,8),(4,8),(7,11),(12,11),(14,8)],6,P,16)
 obj=attach('Clicker','Belt','Belt',project='all')
 me=obj.data;lay=me.uv_layers[0].data
 for f in me.polygons:
  x,y=lay[f.loop_start].uv
  if int(x*4)+4*(3-int(y*4))!=5:continue
  for i in f.loop_indices:
   q=me.vertices[me.loops[i].vertex_index].co*1000-c
   lay[i].uv=uv(5,.5+q.dot(u)/85,.5+q.z/85)
 begin()
 for s in signs:
  b=mesh.arm(s);n=V((-.22,-.19*s,1)).normalized();c=V((61,345*s,950))
  weltband(c,n,[-15,-12,0,14,17],[44,48,49,48,43],b,3,18)
  snapbelt(c+47*s*Y,s*Y,8,6,b)
 ob=attach('KnuckleStay','Hands','Glove_r',project='all')
 for v in ob.data.vertices:
  if -.324<v.co.y<0:v.co.y=-.324+(v.co.y+.324)*.38
 ob.data.update()
 begin()
 for s in signs:
  b='hand'+side(s);wr=V((221,69,-59) if s>0 else (-73.8,-23,-71))
  d=(V((-448,225 if s>0 else -190,-267))-wr).normalized()
  weltband(wr,d,[33,35,46,59,62],[42,46,47,46,42],b,3,18)
 attach('FP_KnuckleStay','FP','FP_Hide',project='all')
 begin()
 tree=surface('05_Drill')
 for s in signs:
  b=leg(s)
  for j in (-1,1):
   origin=V((300,113*s+j*36,484+s*7));q=tree.ray_cast(origin,-X)[0]+X*17
   if q:tube([q-21*X,q],4.2,5,b,8);studset(q,X,5.8,b,6);bolt(q+X*2,X,3.1,b,5)
 attach('KneePins','Legs','Drill')
 shoeguard('IronToes',5)
def build():
 import cuts
 slots['Belt']=['Belt','Pouch']
 kettle();pitlamp();neck()
 coat=cuts.cutcoat(1.116,1.206,.231)
 # Hollow the front edge under a diagonally slung feed and leave the padding on the sides.
 for v in parts[coat].data.vertices:
  q=v.co*1000;t=sat((q.z-989)/68)*sat((1265-q.z)/78)*sat((-q.y-45)/58)*sat(q.x/69)
  q.x*=1-.21*t-.11*sat(q.x/142)*gauss(q.z-1080,49)*gauss(q.y-48,110);q.y*=1-.128*t;v.co=q*.001
 parts[coat].data.update()
 tree=surface(coat)
 begin()
 # Padded chest yoke, broad bellows pockets and low double collar.
 cuts.placket(tree,8)
 for s in signs:
  cuts.flap(tree,s,91,1266,115,148,15)
  for z in [1114,1151]:
   line=[]
   for y in np.linspace(27,167,16):
    p=tree.ray_cast(V((310,y*s,z+.11*y)),-X,500)[0]
    if p:line.append(p+X*2.3)
   tube(line,2.5,15,trunk,5)
 rr=loft([(1392,0,0,121,121),(1421,0,0,123,138),(1438,1,0,133,138),(1455,4,0,126,132),(1460,0,0,111,113),(1481,1,0,111,109)],15,trunk,48,.85,lambda p,j,a:p-Z*(26*max(0,cos(a))**2+4*sin(5*a+.5*j)))
 wire(rr[2],3,8,trunk,6)
 for s in signs:studset(rr[2][24+5*s],X,6,trunk)
 attach('Quilt','Torso','Boiler')
 ob=cuts.patchblank()
 for v in ob.data.vertices:
  q=v.co*1000;s=copysign(1,q.y)
  t=sat((q.z-137)/185)*sat((634-q.z)/83)
  q.y+=s*.207*t*(abs(q.y)-100)*sat(abs(q.y)/70)*(.56+.44*sat((746-q.z)/120))
  q.x*=1+t*.19
  v.co=q*.001
 ob.data.update()
 tree=surface(ob.name)
 begin()
 for s in signs:
  cuts.kneepad(tree,s,484+s*7,60,94,8,1)
 attach('KneeSlings','Legs','Drill')
 cuts.waist(2,.79)
 begin()
 buckle((161,0,1060),Z,Y,P,44,68,4)
 box((150,-7,1055),(13,88,35),3,P,5)
 for u in (-33,33):studset((152,u,1066),X,5,P,6)
 attach('Lock','Belt','Belt',project='all')
 pauldrons();fittings()
details=[('PIT LAMP',(129,0,1756),-34,8,154,[]),('SIGHT SLIT',(115,-28,1640),-31,-7,182,[]),('RATCHET',(14,-115,1626),-77,-9,132,[]),('POWER LEAD',(-66,-88,1693),-114,12,182,[]),
 ('BUMP ROLL',(52,-80,1510),-53,-10,209,[]),('PRESSING',(0,-231,1430),-51,16,294,[]),('KEEPER',(119,-124,1393),-27,4,164,[]),('KNUCKLE STAY',(63,-349,953),-66,3,159,[]),
 ('TALLY',( -72,211,1016),105,7,139,['Sleeves','Glove_l','05_KnuckleStay']),('KNEE PIN',(87,-115,474),-18,4,191,[]),('TOE CAP',(145,-115,83),-44,15,216,[]),('CROWN',(22,-58,1745),-72,37,217,[])]
