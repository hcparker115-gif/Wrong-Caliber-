"""03. Dust Money. Bias-woven face wrap, low peaked watch cap and single smoked pane."""
from dock import *
B='head';P='pelvis'
def peak():
 begin()
 cut=[(1663,-19,86,88),(1674,-13,99,95),(1685,-12,103,97),(1693,-13,106,99),(1706,-13,107,98),(1710,-12,104,96),(1718,-16,112,99),(1728,-18,113,102),(1739,-21,108,100),(1750,-20,105,95),(1761,-20,93,86),(1769,-19,78,73),(1776,-18,55,51),(1778,-22,29,27),(1779,-26,9,8)]
 def sag(p,j,a):
  s=sat((j-3)/4);v=gauss(j-8,4)
  p.x+=14*max(0,cos(a))**2*sat((8-j)/3)
  p.x-=s*(27+13*sin(a*3))*max(0,-cos(a))
  p.z-=sat((j-6)/3)*(33*max(0,-cos(a))**2+5*sin(4*a+.2*j))
  p.z+=cos(a)*16*sat((5-j)/4)+2.4*sin(5*a+j*.64)
  p+=V((cos(a),sin(a),.06))*(s*(8.1*sin(9*a-.25*j)+v*(5*sin(6*a+j*.36)+4*sin(11*a-j*.51)))+1.9*sin(4*a+1.13*j))
  return p
 rr=loft([(z,x,0,r,w) for z,x,r,w in cut],15,B,48,.98,sag)
 for j in (2,5,6):wire(rr[j],2.3,15,B,6)
 for i in (4,15,23,31,42):tube([r[i]+Z*.36 for r in rr[5:]],1.48,15,B,6)
 for i in (12,36):
  q=rr[8][i];n=V((0,copysign(1,q.y),.25)).normalized()
  lathe(q,n,[(-1,4.3),(.65,5),(2,4.4),(2.2,2.94),(-1.7,2.7)],6,B,16,True)
  lathe(q,n,[(-3,3.4),(1,3.3)],12,B,12)
 # Curled bill. The binding is cut from a rubbed piece of yellow raincoat.
 def pt(w,t):
  a=w*1.27
  return V((82*cos(a)+119*(1-abs(w)**2.9)*t+5,93*sin(a)+19*t*sin(a),1714-29*w*w+5*sin(t*pi)-17*t*t+7*sin(5*w+.5)*t+1.22*sin(34*w)*t**6))
 rows=[[pt(w,t) for w in np.linspace(-1,1,39)] for t in np.linspace(0,1,10)]
 bound_panel(rows,-Z*4.6,15,B,10,2.37)
 for v in (.85,.94):tube([pt(w,v)+.54*Z for w in np.linspace(-.89,.89,36)],.98,3,B,5)
 sewing([pt(w,.88)+Z*.82 for w in np.linspace(-.9,.9,25)],.63,9,B,8)
 for i in range(29):
  w=sin(i*17.7)*.875;q=pt(w,1)
  tube([q-Z*1.1,q+V((3,w*4,-1)),q+V((3.8+2*sin(i*6),w*6,-1.8-i%5))],[.88,.74,.19],9 if i%4 else 10,B,4)
 attach('WatchCap','Head','HardHat')
def goggles():
 begin()
 def lens(v,t,r=0):
  a=v*1.13
  c=cos(a);s=sin(a)
  h=34-11*abs(v)**6-10*gauss(v,.15)
  return V(((126+r)*c+5,(105+r)*s,1644+h*t+8*gauss(v,.126)-4*v**2+2*cos(6*v)))
 def window(scale,rad,depth,t):
  grid=[[lens(v*scale,u*scale,rad+2.6*(1-u*u)) for v in np.linspace(-1,1,33)] for u in np.linspace(-1,1,9)]
  return sheet(grid,lambda p:V((-p.x,-p.y,0)).normalized()*depth,t,B)
 lip=window(1.06,-1,23,4);wire(lip,4.24,2,B,6)
 rim=window(.976,2,7,2);wire(rim,4.22,2,B,6)
 pane=window(.88,4,4.98,12);wire(pane,1.58,3,B,5)
 sewing([lens(v,.963,6) for v in np.linspace(-.92,.92,27)],.66,9,B,8)
 for s in signs:
  a=[(70,88,1648),(48,94,1646),(19,96,1643),(-24,92,1643),(-65,79,1640),(-98,56,1640),(-111,30,1642),(-114,0,1642)]
  pts=smooth([V((x,y*s,z)) for x,y,z in a],False)
  stripe(pts,28,3,B,Z,5)
  for d in signs:tube([p+Z*12*d for p in pts],1.32,2,B,5)
  buckle((25,s*99,1643),Z,X*s,B,33,20,2.25)
  tab=V((60,99*s,1647))
  box(tab,(28,12,36),2,B,4,Matrix.Rotation(-s*.39,3,'Z'))
  bolt(tab+s*Y*7,Y*s,4.8,B,6)
 attach('DustGlass','Head','Goggles',project='all')
def scarf():
 begin()
 # The length of the drape increases under the chin. Linen pulls tight at
 # the ear knot and drifts down on a bias over the two points of the lapel.
 def wrap(p,j,a):
  f=max(0,cos(a))**2;back=max(0,-cos(a))
  t=j/56;d=sin(t*pi)
  p.z+=(35*back+43*sin(a)**2)*(1-t)+8*sin(a*2+4*t)*d-41*f*(1-t)**2+12*gauss(a,.21)*t**7
  p.z+=3*sin(a*3+t*7)*d-7*sin(a)**2*t**4
  p.x+=f*9*d+f*7*t**8+f*5*(1-t)**6
  q=10.8*sin(7.6*t*pi+2.7*sin(a+.53)-.7)+2.3*sin(t*10*pi-2.6*a)+2.6*sin(3*a+8*t)+2.9*sin(a*7+10*t)
  p+=V((cos(a),sin(a),-.13))*(q*min(1,d*3+.16)+2.5*sin(6*a+4*t))
  p.y+=4*d*cos(5*t)
  radial=V((p.x,p.y,0));r=radial.length
  hold=103+24*sat((1541-p.z)/53)+6*cos(a)-6*back
  if r<hold:p+=radial.normalized()*(hold-r)*.96
  return p
 def row(t):
  x=9+3*cos(5*t)
  return (1479+135*t,x,0,116+19*cos(t*pi*.95)+6*t,118-10*t+4*cos(2*t*pi))
 rr=[]
 for j,t in enumerate(np.linspace(0,1,57)):
  z,x,y,w,h=row(t)
  rr.append([wrap(V((x+w*sp(cos(a),.94),h*sp(sin(a),.94),z)),j,a) for a in sampleloop(64)])
 for _ in range(3):
  rr=[rr[0]]+[[(r[i]*.39+(r[i-1]+r[(i+1)%64])*.095+(rr[j-1][i]+rr[j+1][i])*.21) for i in range(64)] for j,r in enumerate(rr) if 0<j<len(rr)-1]+[rr[-1]]
 skin(rr,1,trunk)
 for j in (1,55):wire(rr[j],2.43,1,trunk,5)
 # Tied selvage with two folded, scalloped corners.
 c=V((-77,-97,1580))
 oval(c,(25,22,21),1,B,16,9)
 for i in range(3):
  lathe(c+X*(i-1)*7,X,[(-4,17),(-2,22),(2,23),(5,20)],1,B,18)
 for long in (0,1):
  def tail(t,v):
   p=c+V((-t*(99+19*long),-9-11*t+9*sin(4*t),(-16-60*long)*t*t+10*sin(t*pi)))
   p+=V((5*v,-7*cos(4*v+t*5),v*(13+13*sin(pi*t))*(1-t**3)+4*sin(7*v)*t**5))
   p.x+=7*v*abs(v)+sin(v*13)*t**6*4
   return p
  rows=[[tail(t,v) for v in np.linspace(-1,1,10)] for t in np.linspace(0,1,13)]
  bound_panel(rows,Y*3.5,1,B,1,1.32)
  for i in (0,2,4,6,8):
   q=rows[-1][i];tube([q,q-X*(3+i%5)-Z*(4+long*3)],[1.12,.38],1,B,4)
 attach('TeaTowel','Head','Hood','Watch')
def kit():
 slots['Belt']=['Belt','Pouch']
 begin()
 # The stamped small change tin hangs on a captive bail on the side of the pouch.
 c=V((176,-282,745));axis=V((-.16,.12,.978)).normalized()
 lathe(c,axis,[(-46,32),(-43,38),(-37,39),(33,39),(37,40),(42,39)],0,P,44)
 for j in (-41,37,43):lathe(c+axis*j,axis,[(-2,38),(-1,41),(2,41),(3,38)],5,P,40,True)
 lathe(c,axis,[(40,37),(44,39),(46,35),(45,23)],5,P,42)
 d=V((.91,.42,.1)).normalized()
 bail=[c+axis*(23+61*sin(a))+d*42*cos(a) for a in np.linspace(0,pi,23)]
 tube(bail,2.5,6,P,7)
 for s in signs:studset(c+axis*23+d*39*s,d*s,6,P)
 p=bail[11]
 frame(p+Z*7,X,Z,15,22,2.6,6,P,7,5)
 snapcurve([p+Z*19,p+Z*28,V((142,-296,875)),V((111,-283,887))],3.5,6,P,7)
 attach('SmallChange','Belt','Pouch',project='all')
 begin()
 # A pencil and brass point in the pocket, held by a folded leather keeper.
 box((139,-81,1351),(15,23,56),2,trunk,4,Matrix.Rotation(-.43,3,'Z'))
 tube([(141,-82,1354),(81,-72,1354)],4,6,trunk,8)
 q=V((139,-82,1342))
 lathe(q,Z,[(0,5.2),(47,5.2),(51,4),(60,1)],10,trunk,7)
 lathe(q,Z,[(57,2),(62,.85)],12,trunk,7)
 studset((147,-83,1352),X,3.3,trunk)
 attach('Stub','Torso','Boiler',project='all')
 begin()
 # Narrow elastic garter in the roll, stitched under a bone-coloured button.
 for s in signs:
  c=V((33,s*324,1047));b=mesh.arm(s)
  d=V((-.23,-s*.19,1)).normalized()
  rr=weltband(c,d,[-10,-6,6,10],[61,71,71,60],b,15,28)
  studset(c+d*2+X*71,X,5,b,6)
 attach('Garters','Arms','Boiler')
 begin()
 for s in signs:
  b=mesh.arm(s)
  c=V((64,s*349,912));d=V((-.22,-s*.19,1)).normalized()
  rings=weltband(c,d,[-12,-9,-5,1,6,10,14],[37,46,47,45,44,45,40],b,3,24)
  studset(c+X*47,X,4.7,b,6)
 o=attach('Bindings','Hands','Glove_r',project='all')
 for v in o.data.vertices:
  if -.321<v.co.y<0:v.co.y=-.321+(v.co.y+.321)*.56
 begin()
 # Twin boot heel-irons, rolled onto the two outside edges.
 for s in signs:
  b='foot'+side(s);c=V((-47,s*113,63))
  tree=surface('Boot'+side(s))
  dirs=[V((-cos(a),sin(a),0)) for a in np.linspace(-1.86,1.86,29)]
  rows=[[tree.ray_cast(c+v*115+Z*z,-v,125)[0]+v*3.2 for v in dirs] for z in (-10,-3,3,10)]
  sheet(rows,lambda p:V((c.x-p.x,c.y-p.y,0)).normalized()*6,5,b)
  for k in (0,-1):tube(rows[k],1.18,13,b,5)
  for j in (2,8,14,20,26):studset(rows[1][j],dirs[j],4.25,b,6)
 attach('HeelIron','Feet','Boot_r',project='all')
 begin()
 # An external watch pocket for the chalk spool, cut against the leg surface.
 tree=surface('Drill');b=leg(1)
 def mark(t,u,dx):
  x=8+u*47-5*t;z=672+t*63-8*u
  q=tree.ray_cast(V((x,400,z)),-Y,450)[0];return q+Y*dx
 rows=[[mark(t,u,2+4*(1-u*u)*(1-t*t)) for u in np.linspace(-1,1,11)] for t in np.linspace(-1,1,10)]
 bound_panel(rows,-6*Y,15,b,2,1.84)
 flap=[[mark(t,u,8+4*(1-u*u)) for u in np.linspace(-1,1,11)] for t in np.linspace(.48,1.04,5)]
 bound_panel(flap,-7*Y,15,b,2,1.8);studset(flap[1][5],Y,5,b)
 attach('ChalkPocket','Legs','Drill')
def build():
 peak();goggles();scarf()
 import cuts
 yoke=cuts.cutcoat(.90,.862,-.174);tree=surface(yoke)
 begin()
 cuts.placket(tree,15)
 for s in signs:
  cuts.flap(tree,s,83,1297+s*4,103,134,15)
  # Open point collar in two rolled folds, with a pressed lapel.
  grid=[]
  for t in np.linspace(0,1,10):
   line=[]
   for u in np.linspace(0,1,9):
    y=s*(22+85*t+u*(39+14*t))
    z=1367+111*t+u*(46-96*t)+9*sin(t*pi)
    hit=tree.ray_cast(V((380,y,z)),-X,500)[0]
    x=(hit.x if hit else 72)+8+10*sin(pi*u)+4*t
    line.append(V((x,y,z)))
   grid.append(line)
  rim=sheet(grid,-X*11,15,trunk);wire(rim,2.1,15,trunk,5)
  studset(grid[3][3]+X*3,X,4.58,trunk)
 collar=loft([(1395,0,0,100,97),(1434,3,0,111,107),(1462,1,0,110,103),(1470,0,0,99,97)],8,trunk,42)
 wire(collar[-1],2.5,15,trunk,6)
 attach('Foreman','Torso','Boiler')
 for s in signs:
  gl=cuts.rename('Glove'+side(s))
  for v in gl.data.vertices:
   p=v.co
   if p.z>.877:p.z=.877+(p.z-.877)*.61
  gl.data.update()
 kit();cuts.waist(15)
 ob=cuts.patchblank();tree=surface(ob.name)
 begin()
 cuts.kneepad(tree,-1,493,55,84,8)
 cuts.kneepad(tree,1,456,51,64,11)
 attach('Offcuts','Legs','Drill')
 for cuff in [True,False]:
  begin()
  for s in signs:
   b='hand'+side(s);w=V((221,69,-59) if s>0 else (-73.8,-23,-71));d=(V((-448,225 if s>0 else -190,-267))-w).normalized()
   if cuff:weltband(w,d,[9,12,18,22,27,31],[39,46,47,46,46,39],b,3,22)
   else:weltband(w,d,[137,139,150,156],[56,70,71,57],b,15,24)
  attach('FP_Wrist' if cuff else 'FP_Garter','FP','FP_Hide' if cuff else 'FP_Boiler',project='all')
portrait=((12,0,1587),-36,-5,438)
folds=[(128,464,346,[35,338,163,118]),(286,562,392,[126,395,243,176]),(239,856,341,[71,746,184,133]),(215,1113,341,[21,950,189,137]),(322,255,287,[606,500,362,262])]
details=[('SUN PEAK',(126,-39,1704),-51,23,213,[]),('SMOKED GLASS',(116,0,1642),-17,2,192,[]),('SLIDER',(27,-93,1642),-77,7,126,[]),('CUT ENDS',(-122,-109,1553),-104,-2,182,[]),
 ('BIAS STRIPE',(124,0,1542),-24,-7,204,[]),('PENCIL',(136,-84,1351),-30,6,141,[]),('SLEEVE TIE',(30,-319,1042),-60,12,188,[]),('WRIST BINDING',(59,-346,911),-68,5,158,[]),
 ('SMALL CHANGE',(159,-282,772),-42,12,191,['Glove_r','Sleeves','03_Bindings']),('CHALK POCKET',(12,204,684),73,5,190,['Glove_l','03_Bindings']),('HEEL IRON',(-60,-111,57),-144,11,166,[]),('CAP SEAMS',(-69,-50,1730),-132,21,196,[])]
