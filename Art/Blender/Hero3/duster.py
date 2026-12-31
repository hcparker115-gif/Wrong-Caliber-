"""04. Clean Air Extra. Beaded face seal, chrome-glass bowl and supplied-air hose."""
from dock import *
B='head';P='pelvis'
O=V((143,0,1565));D=V((.755,0,-.656)).normalized()
T=V((12,-258,833));A=V((.06,.118,1)).normalized()
def hood():
 begin()
 def pull(p,j,a):
  z=p.z;v=gauss(z-1570,112);k=max(0,-cos(a));d=V((cos(a),sin(a),0))
  p+=d*(3*sin(5*a+j*.28)+1.4*cos(8*a+j*.62)+k*(6*cos(6*a-.55*j)+5*sin(9*a+.13*j))+v*(7.6*sin(j*1.56+3*sin(a))+.97*sin(j*2+a)))
  p.z+=(9*sin(2*a+j*.2)-11*cos(a))*v+3*sin(5*a)
  p.x-=15*max(0,cos(a))**3*gauss(z-1556,42)
  p+=d*max(0,-cos(a))*(7*sin(7*a+.41*j)+3*cos(8*a-.26*j))*gauss(z-1660,78)
  p.z-=35*max(0,cos(a))*sat((1523-z)/40)
  return p
 form=[(1483,-1,96,92),(1491,0,109,96),(1499,0,103,94),(1508,-1,106,97),(1515,0,111,98),(1523,0,110,102),(1532,0,109,100),(1543,0,111,96),(1554,-2,114,100),(1565,-4,119,100),(1579,-6,117,103),(1590,-9,119,104),(1603,-10,122,105),(1620,-12,120,102),(1635,-10,121,101),(1653,-9,119,104),(1669,-12,117,102),(1687,-13,115,102),(1704,-14,114,96),(1721,-14,108,91),(1733,-15,99,86),(1746,-13,89,75),(1759,-12,77,62),(1769,-9,58,45),(1776,-8,32,22),(1778,-5,9,8)]
 rr=[]
 for j,(z,x,r,w) in enumerate(form):
  rr.append([pull(V((x+r*sp(cos(a),.94),w*sp(sin(a),.94),z)),j,a) for a in sampleloop(52)])
 rr=[list(row) for row in zip(*[smooth(col,False) for col in zip(*rr)])]
 rr=[rr[0]]+[[(r[i]*.60+(r[i-1]+r[(i+1)%52])*.10+(rr[j-1][i]+rr[j+1][i])*.10) for i in range(52)] for j,r in enumerate(rr) if 0<j<len(rr)-1]+[rr[-1]]
 skin(rr,15,trunk)
 for i in [6,17,35,46]:
  path=[r[i] for r in rr[1:-1]]
  tube(path,1.72,15,trunk,5)
  sewing([q+V((q.x,q.y,0)).normalized() for q in path[9:]],.68,3,trunk,10)
 wire(rr[38],2,15,trunk,5)
 attach('BellHood','Head','Hood')
def bowl():
 begin()
 c=V((90,0,1643));n=V((.999,0,.048)).normalized();v=n.cross(Y)
 def turn(spec,tag,ns=64):
  rings=[[c+n*x+(Y*cos(a)*1.045+v*sin(a)*.929)*r for a in sampleloop(ns)] for x,r in spec]
  skin(rings,tag,B)
  return rings
 turn([(-42,79),(-29,96),(-20,104),(-4,107),(11,107),(16,101)],4)
 turn([(-8,107),(-5,111),(0,112),(17,112),(20,111),(22,101)],5)
 turn([(18,103),(20,105),(23,104),(25,103),(25,98)],2)
 turn([(22,99),(24,101),(26,101),(28,99),(29,96)],13)
 turn([(26+72*cos(a),97*sin(a)) for a in np.linspace(pi/2,.044,15)],12,72)
 for a in np.linspace(.18,2*pi+.18,12,endpoint=False):
  q=c+n*20+(Y*cos(a)*1.045+v*sin(a)*.929)*107
  bolt(q,n,3.43,B,6 if abs(cos(a))>.8 else 5)
 for s in signs:
  u=s*Y
  lathe((46,s*106,1646),u,[(-14,24),(0,27),(6,27),(9,23),(14,20)],6,B,32)
  lathe((46,s*106,1646),u,[(13,17),(15,17),(17,14)],5,B,28)
  box((81,s*125,1646),(85,12,23),5,B,5)
  for x in (42,111):
   box((x,s*126,1646),(9,15,25),6,B,3)
   bolt((x,s*134,1646),u,4.25,B,6)
  for sign in signs:
   box((42,s*111,1646+23*sign),(16,11,29),6,B,4,Matrix.Rotation(.22*sign*s,3,'X'))
   studset((42,s*116,1646+31*sign),u,4.1,B,5)
  tree=surface(code+'_BellHood')
  strap=[(49,s*111,1643)]
  for a in np.linspace(1.32,pi,21):
   d=V((cos(a),s*sin(a),0));z=1646+6*sin(a)
   pt=tree.ray_cast(d*195+Z*z,-d,175)[0]
   strap.append(pt+d*3)
  stripe(smooth(list(map(V,strap)),False),19,2,B,Z,5)
 strap=[(115,0,1739),(103,0,1755),(58,0,1760),(37,0,1767),(19,0,1777),(-7,0,1780),(-43,0,1775),(-76,0,1760),(-97,0,1741),(-117,0,1708),(-131,0,1650)]
 path=smooth(list(map(V,strap)),False)
 for q in path:
  if -95<q.x<82:
   hit=tree.ray_cast(V((q.x,0,1830)),-Z,240)[0]
   if hit:q.z=max(q.z,hit.z+5)
 stripe(path,29,2,B,Y,6)
 buckle((61,0,1771),Y,-X+.50*Z,B,38,36,2.8)
 box((111,0,1749),(18,35,15),5,B,4)
 bolt((121,0,1749),X,5,B,6)
 dome=attach('SightBowl','Head','Goggles',project='all')
 uv0=dome.data.uv_layers[0].data
 for f in dome.data.polygons:
  a,d=uv0[f.loop_start].uv
  if int(a*4)+4*(3-int(d*4))!=12:continue
  for li in f.loop_indices:
   p=dome.data.vertices[dome.data.loops[li].vertex_index].co
   uv0[li].uv=uv(12,.5+p.y*4.54,.5+(p.z-1.646)*5.)
 begin()
 lathe(O,D,[(-34,35),(-13,40),(1,41),(6,42),(14,39),(17,34)],4,B,50)
 lathe(O,D,[(3,41),(6,44),(10,44),(14,42),(17,37)],5,B,48)
 lathe(O,D,[(15,37),(19,38),(32,37),(35,32),(38,27)],6,B,44)
 lathe(O,D,[(35,28),(38,29),(47,29),(48,31),(51,31),(55,28),(56,21)],5,B,44)
 lathe(O,D,[(54,21),(57,22),(60,20)],4,B,36)
 for j in range(8):
  n=Y*cos(j*pi/4)+D.cross(Y)*sin(j*pi/4)
  bolt(O+D*25+n*37,n,3.42,B,5)
 attach('DemandValve','Head','Respirator',project='all')
def tank():
 slots['Belt']=['Belt']
 begin()
 c=T;axis=A;n=V((.347,-.938,.02));u=axis.cross(n).normalized()
 def at(x,y,z):return c+axis*z+n*x+u*y
 lathe(c,axis,[(-102,43),(-98,50),(-95,54),(-82,55),(68,55),(74,54),(84,47)],0,P,44)
 for z in (-98,70):lathe(c+axis*z,axis,[(-5,53),(-4,57),(-1,58),(3,58),(5,54)],5,P,38,True)
 lathe(c,axis,[(73,54),(77,56),(98,55),(102,51),(106,33),(108,28)],10,P,44)
 for i in range(10):
  q=n*cos(i*tau/10)+u*sin(i*tau/10)
  studset(c+axis*89+q*54,q,4.27,P,5)
 lathe(c,axis,[(104,24),(110,27),(115,25),(122,24),(124,27),(129,27),(132,21)],6,P,32)
 lathe(c,axis,[(131,21),(135,22),(137,21)],4,P,32)
 for j in range(20):
  q=n*cos(j*tau/20)+u*sin(j*tau/20)
  tube([c+axis*125+q*26,c+axis*129+q*26],1.35,5,P,4)
 # Closed saddle, strap wrapped fully around the can and a captive buckle.
 for s in signs:
  path=[V((12+s*33,-184,1037)),V((12+s*35,-193,1042)),V((12+s*39,-208,1036)),V((12+s*47,-221,974)),at(-16,s*53,58),at(-9,s*56,14),at(-2,s*56,-87),at(-4,s*50,-106),at(1,s*15,-109),at(4,0,-108)]
  stripe(smooth(path[:-2],False)+path[-2:],21,2,P,n,6)
  studset(at(-8,s*59,-82),u*s,5,P)
 lathe(c,axis,[(-23,54),(-21,60),(2,60),(5,58),(5,53),(-22,53)],2,P,40,True)
 buckle(at(62,1,-9),u,Z,P,35,32,3)
 for t in (.44,.65,.86):studset(at(60*cos(t),60*sin(t),-8),n*cos(t)+u*sin(t),2.6,P,4)
 tank=attach('AirBank','Belt','Pouch')
 for v in tank.data.vertices:
  p=v.co*1000;w=sat((1025-p.z)/61)
  # Oval section tucked between hand and thigh, with the same working capacity.
  q=p-T
  p+=V((q.x*.291-17,-.272*q.y-8,q.z*.29-25))*w
  p.y-=12*sat((.960-p.z*.001)/.19)*sat((p.y+270)/44)
  v.co=p*.001
 tank.data.update()
 begin()
 # Field case and captive side flap, on the opposite hip.
 c=V((-68,201,1007));n=V((-.5,.866,0));d=V((.866,.5,0));R=Matrix.Rotation(.524,3,'Z')
 box(c,(79,34,85),3,P,10,R)
 box(c+n*16+Z*19,(82,10,35),2,P,8,R)
 for j in signs:
  studset(c+n*21+Z*16+d*j*26,n,5.3,P,6)
  path=[c+n*18-Z*35+d*j*28,c+n*18+Z*9+d*j*28,c+n*16+Z*35+d*j*28,c+Z*46+d*j*28,c-n*24+Z*45+d*j*28,c-n*24+Z*22+d*j*28]
  stripe(path,14,2,P,d,4)
 tube([c+Z*30-n*8,c+Z*36-n*33],7,2,P,9)
 attach('SideCase','Belt','Belt',project='all')
def flex(option=None):
 begin()
 start=O+D*51;end=V((5,-255,976))
 path=[start,start+D*21]+list(map(V,[(219,8,1470),(211,24,1420),(198,49,1380),(192,73,1340),(192,103,1300),(195,119,1260),(205,120,1220),(208,118,1200),(208,111,1180),(205,105,1150),(202,93,1113),(201,72,1096),(203,36,1091),(205,-24,1090),(202,-73,1090),(194.32,-119,1086.24),(174,-144,1073),(141.08,-169,1045.92),(107,-203,1025.16),(72,-226,1015),(28,-238,1014)]))+[end+A*24,end]
 path=smooth(smooth(list(map(V,path)),False),False)
 L=np.cumsum([0]+[(a-b).length for a,b in zip(path,path[1:])])
 def at(t):
  i=max(1,min(len(path)-1,int(np.searchsorted(L,t))));return path[i-1].lerp(path[i],(t-L[i-1])/(L[i]-L[i-1]))
 pts=[];rr=[];N=round(L[-1]/13)
 for i in range(N):
  for t,r in [(0,19),(.22,21.2),(.49,22),(.72,21.3)]:
   pts.append(at((i+t)/N*L[-1]));rr.append(r-1.0-7.4*gauss(pts[-1].z-1220,125)-4*gauss(pts[-1].z-1050,52)-5.3*gauss(pts[-1].y+162,44))
 pts.append(end);rr.append(19)
 def hosebind(p):
  if p.z>=1498:return B
  if p.z>1420:return blend('spine_03',B,(p.z-1420)/78)
  if p.z<1051:return P
  if p.z<1142:return blend(P,'spine_01',(p.z-1051)/91)
  if p.z<1215:return blend('spine_01','spine_02',(p.z-1142)/73)
  return trunk(p)
 tube(pts,rr,4,hosebind,16)
 for c,n in [(start,D),(end,A)]:
  lathe(c,n,[(1,24),(5,26),(12,27),(17,27),(18,24)],5,hosebind,28)
  lathe(c,n,[(9,26),(10,28),(13,28),(14,26)],6,hosebind,26,True)
 ob=attach('AirLine','Belt','Respirator',project='all')
 import hose
 other=[start,start+D*21]+list(map(V,[(216,-3,1470),(209,-14,1418),(203,-24,1354),(196,-49,1298),(192,-81,1238),(183,-125,1195),(172,-154,1150),(153,-176,1107),(110,-202,1063),(77,-220,1023),(28,-238,1014)]))+[end+A*24,end]
 path=smooth(smooth(other,False),False)
 L=np.cumsum([0]+[(a-b).length for a,b in zip(path,path[1:])])
 begin()
 points=[at(j*L[-1]/(len(pts)-1)) for j in range(len(pts))]
 rad=[r-1.1-3.8*gauss(q.z-1120,157)-5.5*gauss(q.y+162,49) for j,q in enumerate(points) for r in [[19,21.2,22,21.3][j%4]]]
 tube(points,rad,4,hosebind,16)
 hose.shape(ob,True,np.array(mesh.vs,'f'))
 begin()

def trim():
 import cuts,hemfit
 begin()
 for s in signs:
  b=leg(s)
  boot=cuts.rename('Boot'+side(s))
  for v in boot.data.vertices:
   q=v.co*1000;t=sat((q.z-42)/55)
   q.x*=1-.29*t;q.y=s*113+(q.y-113*s)*(1-.27*t);v.co=q*.001
  boot.data.update()
  cut=[(39,54,142,65),(44,53,146,67),(52,54,146,67),(63,53,145,68),(75,47,137,67),(86,37,124,65),(94,25,109,63),(105,13,94,62),(121,2,78,60),(134,-2,74,57),(148,-3,69,57),(158,-4,71,59),(170,-5,66,57),(180,-4,68,58),(197,-4,69,60),(218,-4,71,62),(248,-5,75,65),(278,-6,78,67),(305,-4,81,69),(326,-1,82,71),(345,2,83,74),(350,2,85,75),(367,4,85,75),(371,4,82,73),(371,4,76,68),(358,4,74,67)]
  def last(q,j,a):
   q.z+=sat((q.x-118)/80)**2*12+3*sat((-q.x-60)/42)
   q.y+=s*3*sin(a)**2-5*s*sat((q.x-93)/103)
   q+=V((cos(a),sin(a),.26))*(gauss(j-11,4)*(2.3*sin(4*a+j*.7)+2.95*sin(1.9*j+2*cos(a)))+1.68*sin(4*a+.37*j))
   return q
  foot=lambda p:blend('foot'+side(s),'ball'+side(s),(p.x-68)/97) if p.z<100 else b(p)
  rr=loft([(z,x,113*s,r,w) for z,x,r,w in cut],4,foot,36,.832,last)
  for j in (1,21,23):wire(rr[j],2.01,3 if j<10 else 4,foot,6)
  tube([row[9*s+18] for row in rr],1.76,4,foot,5)
  sewing(rr[22]+rr[22][:1],.71,3,foot,11)
 attach('Bellows','Feet','Boot_l',project='all')
 cuts.elbow_repair('DustTies',4)
 ob=cuts.patchblank();hemfit.tuck(ob);tree=surface(ob.name)
 begin()
 for s in signs:cuts.kneepad(tree,s,491+s*8,60,76,4 if s<0 else 2,1)
 attach('SealBands','Legs','Drill')
 tree=surface(undercoat(.98).name)
 begin()
 cuts.flap(tree,1,88,1281,106,154,15)
 cuts.flap(tree,-1,102,1323,84,81,8)
 cuts.placket(tree,15)
 rr=loft([(1396,0,0,110,114),(1417,0,0,125,124),(1450,2,0,129,117),(1464,1,0,137,127),(1473,2,0,120,111),(1479,3,0,108,103)],15,trunk,44,.89,lambda p,j,a:p-Z*(23*max(0,cos(a))**2+6*sin(5*a+.56*j)))
 wire(rr[3],2.34,2,trunk,6)
 for s in signs:studset(rr[3][22+4*s]+X*2,X,5.2,trunk)
 attach('StormFlap','Torso','Boiler')
 begin()
 # Dock safety whistle pinned to the left breast.
 c=V((137,72,1332));n=V((.94,.33,0));u=Z.cross(n)
 tube([c-n*45,c+n*3],3.8,5,trunk,8)
 frame(c,u,Z,18,21,2.1,6,trunk,6,5)
 lathe(c-Z*29,Z,[(-21,5),(-16,7),(-8,9),(12,9),(17,6),(22,5)],6,trunk,18)
 box(c-Z*26+n*8,(3,10,6),4,trunk,1)
 attach('Whistle','Torso','Boiler',project='all')
 cuts.cuff(3,117);cuts.cuff(3,108,True)
def build():
 hood();bowl();tank();flex();trim()

portrait=((31,0,1597),-40,-5,449)
folds=[(113,464,351,[41,308,199,144]),(293,568,392,[121,385,223,161]),(247,860,344,[79,735,208,151]),(203,995,349,[44,924,181,131]),(326,265,315,[646,523,345,250])]
details=[('BOWL',(124,-20,1649),-29,-3,238,[]),('EAR CLAMP',(54,-119,1640),-76,8,138,[]),('CROWN DOG',(59,-7,1752),-42,23,149,[]),('DEMAND VALVE',(145,0,1541),-39,-12,161,[]),
 ('HOSE RIBS',(192,-56,1293),-42,0,179,[]),('AIR BANK',(15,-276,816),-43,7,309,['Sleeves','Glove_r','04_Gauntlets']),('STRAP TONGUE',(35,-339,807),-70,6,151,['Sleeves','Glove_r','04_Gauntlets']),('COUPLING',(24,-258,967),-46,19,161,['Glove_r','Sleeves','04_Gauntlets']),
 ('CUFF',(38,331,1010),43,0,213,[]),('WHISTLE',(137,73,1317),39,7,147,['04_AirLine']),('ANKLE SEAL',(0,-115,305),-72,7,219,[]),('BELLOWS',(9,-113,133),-56,12,253,[])]
