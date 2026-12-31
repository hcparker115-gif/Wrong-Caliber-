from spec import *
from fabricate import *
from mathutils import Quaternion
import hero1_motion as hm
B='head';P='pelvis';S='spine_03'
def line(start,end,n):return np.linspace(start,end,n).tolist()
def loops(n):return [tau*j/n-pi for j in range(n)]
def brass(q,r=5,b=S,t=7):tube([V(q)-X*2,V(q)+X*2],r,t,b,7)
def plate(c,size,t,b,rot=None):
 x,y,z=V(size)*.5
 skin([[V(c)+(rot@V((i*x,j*y,w*z)) if rot else V((i*x,j*y,w*z))) for i,j in [(1,1),(-1,1),(-1,-1),(1,-1)]] for w in signs],t,b)
def patch(q,w,h,t,b,angle=0,thick=6):
 plate(q,(thick,w,h),t,b,Quaternion(X,angle))
def buckle2(q,w,h,b=P):
 for s in signs:
  plate(V(q)+Y*s*w*.5,(7,6,h+4),7,b);plate(V(q)+Z*s*h*.5,(7,w,6),7,b)
def dome(c,r,t,b,n=12,steps=5):
 oval(c,r,t,b,n,steps)
def cord(path,r,t,b,n=6):tube(path,r,t,b,n)
def boots(s):
 b='foot'+side(s);slip=k=='Gown'
 def part(spec,tag):
  skin([[V((x,s*113+w*sp(sin(a),.67),z+t*sp(cos(a),.6))) for a in loops([12,8,6][lod])] for x,w,z,t in spec],tag,b)
 part([(-84,36,56,44),(-56,55,66,61),(24,60,75,65),(79,58,53,43),(143,61,42,34),(186,51,37,27),(199,25,36,20)] if lod<2 else [(-83,49,62,58),(20,63,68,68),(183,58,39,39)],2 if slip else 6 if k not in ('Guard','Hazmat','Soldier','Ground') else 8)
 if lod<2:
  loft([(z,55,s*113,r,w) for z,r,w in [(0,142,62),(6,147,66),(23,146,65),(29,140,63)]],12,b,16 if not lod else 10,.54)
 if not lod:
  for x,z in [(49,118),(62,107),(76,97),(89,88)]:
   cord([(x-2,113*s-38,z-7),(x,113*s,z+4),(x+7,113*s+38,z-9)],3,3 if slip else 6,b,4)
  if slip:
   dome((147,s*112,92),(26,30,27),10,b,9,5)
   for h in signs:dome((143,113*s+19*h,125),(8,7,33),10,b,6,4)
def trunkshape(z):
 rr=[(866,106,151),(914,129,179),(970,127,173),(1032,116,162),(1063,131,172),(1090,129,167),(1158,120,157),(1247,125,173),(1326,133,190),(1390,124,206),(1430,104,219),(1453,83,184),(1471,58,96)]
 return tuple(float(np.interp(z,[q[0] for q in rr],[q[i] for q in rr]))*f for i,f in [(1,bulk),(2,1+.38*(bulk-1))])
def fit(y,z,off=0):
 r,w=trunkshape(z);return V((r*max(0,1-abs(y/w)**2.28)**.44+off,y,z))
def peak(t=2):
 loft([(z,x,0,r,w) for z,x,r,w in [(1684,0,110,93),(1693,0,119,97),(1747,-7,104,89),(1771,-12,80,68),(1776,-16,47,40)]],t,B,[31,18,10][lod])
 loft([(z,85,0,r,w) for z,r,w in [(1681,79,82),(1686,83,84),(1690,82,83)]],8,B,[28,17,10][lod],1,lambda p,j,a:p-Z*13*cos(a))
def strap(s,tag=6):
 stripe([(-91,s*114,1242),(-118,s*132,1374),(-60,s*140,1465),(10,s*145,1477),fit(s*132,1409,17),fit(s*109,1329,18),fit(s*116,1190,15),fit(s*139,1056,22),fit(s*125,992,14)],36,tag,trunk,Y,6)
def rail():
 # The last train. Sweat band, two pressed ribs, skewed brim, brass check and flag pocket.
 loft([(z,x,0,r,w) for z,x,r,w in [(1668,-4,115,103),(1685,-6,121,108),(1727,-11,119,105),(1767,-10,101,93),(1792,-7,64,59),(1798,-7,29,32)]],2,B,[34,20,11][lod],.91)
 loft([(z,14,0,r,w) for z,r,w in [(1685,141,124),(1695,143,125)]],2,B,[40,22,12][lod],.9,lambda p,j,a:p+Z*(7*sin(a)-3*cos(a)))
 if lod<2:
  for s in signs:
   cord([(-115,36*s,1710),(-88,37*s,1769),(-30,37*s,1796),(34,37*s,1795),(80,36*s,1773),(104,36*s,1729)],8,2,B)
  plate((111,0,1724),(12,62,48),8,B);label((118,0,1725),56,42,B,14)
 if lod<2:
  for s in signs:
   path=[fit(s*y,z,12) for y,z in ((23,1008),(20,1090),(20,1180),(22,1300),(52,1388),(91,1439))]
   tube(path,3.6,8,trunk,5)
  for j in range(5):
   q=fit(0,1045+j*63,9);brass(q,6,trunk,7)
 if not lod:
  q=fit(-74,1179,16);patch(q,91,93,2,trunk,.1,16)
  for i in range(3):tube([q+V((1,-28+18*i,31)),q+V((4,-27+19*i,89+8*i))],5,7 if i==1 else 8,trunk,6)
  patch(fit(67,1341,14),68,38,8,S,.08,12)
  label(fit(67,1341,21),62,34,S,14,angle=.08)
 # Rolled signal flag hanging folded from the flank.
 if lod<2:
  q=V((-60,-196,1004))
  tube([q+Z*76,q-Z*269-X*42],11,6,P,7)
  stripe([q-Z*17,q-X*24-Z*85,q-X*12-Z*161,q-X*47-Z*249],70,13,P,X,26)
  stripe([q+X*26+Y*19,q-Y*15,q-X*53+Y*27],28,6,P,Z,7)
def docker():
 loft([(z,x,0,r,w) for z,x,r,w in [(1658,-9,114,91),(1690,-12,114,95),(1724,-16,112,94),(1743,-24,106,91),(1763,-32,99,84),(1779,-41,88,73),(1789,-56,69,58),(1798,-66,49,41),(1801,-81,29,25),(1803,-83,8,7)]],8,B,[36,22,11][lod],.95,lambda p,j,a:p+Z*(17*cos(a)*sat(1-j/9)+3*sin(a*4+j)))
 loft([(z,-12,0,r,r*.826) for z,r in [(1653,114),(1655,121),(1661,124),(1689,124),(1695,121),(1697,115)]],2,B,[36,22,11][lod],.95,lambda p,j,a:p+Z*(22*cos(a)+6*sin(a*2)))
 if lod<2:
  for s in signs:
   path=[(-136,s*96,1020),(-142,s*100,1160),(-152,s*108,1355),(-108,s*106,1441),(-44,s*105,1477),(22,s*111,1479),(104,s*108,1451)]+[fit(s*y,z,21) for y,z in [(103,1400),(111,1326),(103,1247),(99,1160),(108,1090),(109,1063),(111,1021)]]
   stripe(path,36,6,trunk,Y,7)
   q=fit(s*109,1307,23);frame(q,Y,Z,44,43,3.5,7,S,5,3);tube([q-Y*21,q+Y*21],3,7,S,5)
  if not lod:
   for s in signs:
    for z in (1090,1130,1170,1210):brass(fit(105*s,z,21),4,trunk,7)
 # Laid rope over shoulder and a heavy cargo hook with a closed eye.
 for j in range([4,3,2][lod]):
  wire([V((-13+182*sp(cos(a),.636)+8*sin(a),111+j*17+13*sin(a),1282+207*sp(sin(a),.73)+4*sin(2*a))) for a in loops([31,17,10][lod])],11.5,13,S,6)
 if lod<2:
  for j in (-1,0,1):
   wire([V((154+17*cos(a),144+42*sin(a),1216+j*8+5*cos(a))) for a in loops(13)],4.8,6,S,4)
 q=V((35,-246,949));stripe([(42,-148,1009),(46,-232,1015),q],38,6,P,X,9)
 wire([q+X*23*cos(a)+Z*24*sin(a) for a in loops(12)],7,7,P,5)
 tube([q+V((x,0,z)) for x,z in [(0,-18),(-8,-69),(-26,-122),(-20,-160),(8,-179),(43,-176),(68,-149),(71,-117),(59,-95)]],[13,14,17,18,18,16,11,7,1.5],9,P,9)
 if not lod:
  for j in range(3):
   y=-28+j*22
   tube([(120,y,1023),(158,y,995),(118,y,972)],4,6,P,4)
def model(key,level,rig):
 global k,lod,bulk
 k=key;lod=level;bulk=cast[k][2]
 begin();base()
 if k=='Rail':rail()
 elif k=='Docker':docker()
 else:others()
 # Reuse cylindrical rim coordinates on tiny end caps. Preserve face and main panel charts.
 offset=0;known={}
 for face0 in mesh.fs:
  n=len(face0)
  if n<=4:
   for j,vid in enumerate(face0):known[vid]=mesh.coords[offset+j]
  elif n<=14 and all(vid in known for vid in face0) and max(mesh.vs[vid].z for vid in face0)>.16:
   for j,vid in enumerate(face0):
    if j not in (0,n//2):mesh.coords[offset+j]=known[vid]
  offset+=n
 return mesh.finish(name(k)+'_LOD'+str(lod),rig)

def coat(s,tag,hem,flare,torn=False):
 # Independently weighted left and right skirts make room for the advancing leg.
 def w(p):
  a=sat((1001-p.z)/199);r=sat((557-p.z)/239)
  return {P:1-a,'thigh'+side(s):a*(1-r),'calf'+side(s):a*r}
 rows=[]
 for i in line(0,1,[11,7,4][lod]):
  z=hem+i*(1046-hem);row=[]
  for u in line(0,1,[16,11,6][lod]):
   a=u*pi+(1-i)**2*(.42-.58*u)
   v=sin(a*10+i*4)*9+cos(a*6-i*3)*5
   r=132*bulk+(1-i)*39+v+12;wid=192+flare*(1-i)+v
   rag=(1-i)**7*((24*sin(13*a+s)+18*cos(37*a+3)+41*sin(8*a+s)) if torn else 11*sin(10*a+s))
   row.append(V((r*sp(cos(a),.83),s*wid*sp(sin(a),.82),z+rag)))
  rows.append(row)
 sheet(rows,lambda p:V((-p.x,-p.y,0)).normalized()*7,tag,w)
 if not lod:
  cord([row[0] for row in rows],6,2 if not torn else 8,w)
  if torn:
   for j in (2,6,7,11):
    p=rows[0][j];cord([p+Z*13,p,p-Z*(55+5*j)+Y*7],[12,9,1],tag,w,4)
def pocket(s,tag,top=1327):
 q=fit(89*s,top-50,7)
 rot=Quaternion(Z,.33*s)
 plate(q,(26,99,116),tag,trunk,rot);plate(q+V((7,0,38)),(26,109,41),tag,trunk,rot)
 if not lod:brass(q+V((20,0,31)),6,trunk)
def badge(q,w,h,b=S):
 plate(q,(14,w+9,h+8),8,b);label(V(q)+X*8,w,h,b,14)
def fasten(t=0):
 if lod==2:return
 path=[fit(0,z,9) for z in (988,1032,1062,1090,1160,1247,1326,1390,1426)]
 stripe(path,25,t,trunk,Y,7)
 if not lod:
  for z in range(1060,1428,63):brass(fit(0,z,14),6,trunk,7)
def apron(t=2):
 # Bib and turned lower panels.
 grid=[]
 for z in [1030,1090,1230,1320,1377]:
  grid.append([fit(u*(102+64*sat((1260-z)/179)),z,38 if lod==2 else 22) for u in line(-1,1,[11,7,4][lod])])
 sheet(grid,-X*10,t,trunk)
 for s in signs:
  if lod<2:stripe([fit(s*84,1359,22),fit(s*98,1390,30),fit(s*101,1427,35),(67,s*121,1467),(0,s*118,1484),(-91,s*116,1436),(-114*bulk,s*106,1388),(-120*bulk,s*101,1290),(-108*bulk,s*107,1110),(-98*bulk,s*123,1024)],24,t,trunk,Y,5)
  def weighted(p):return blend(P,'thigh'+side(s),sat((1001-p.z)/184) if k=='Shop' else .73*sat((1001-p.z)/223))
  g=[]
  for v in line(0,1,[8,5,3][lod]):
   row=[]
   for u in line(0,1,[9,6,4][lod]):
    top=fit(156*s*u,1036,16)
    low=V(((179 if k=='Shop' else 145)*bulk-43*u*u+8*cos(11*u),s*(20+181*u),616+9*sin(14*u+s)+17*s))
    row.append(top.lerp(low,v)+X*((42 if k=='Shop' else 23)*sin(pi*v)))
   g.append(row)
  sheet(g,-X*8,t,weighted)
  if not lod:cord(g[-1],3.6,6,weighted,4)
 if lod<2:loft([(z,0,0,154*bulk,194) for z in [997,1041]],6,P,16,.91)
def postman():
 peak(11)
 loft([(z,-7,0,r,w) for z,r,w in [(1706,124,110),(1752,129,119),(1794,106,96)]],11,B,[29,18,10][lod],.88,lambda p,j,a:p+Z*13*cos(a))
 if lod<2:
  loft([(z,0,0,118,101) for z in (1683,1712)],2,B,[30,17,10][lod])
  badge((115,0,1715),49,37,B)
  pocket(-1,0);pocket(1,0);fasten()
 # Mail remains in a heavy oiled satchel. A registered bundle pushes up one corner.
 q=V((-15,247,895));rot=Quaternion(Y,-.27)
 box(q,(264,116,255),6,P,13,rot)
 box(q+V((-3,44,42)),(273,61,156),2,P,11,rot)
 path=[(-53,245,994),(-103,176,1104),(-123,20,1271),(-113,-80,1387),(-83,-121,1430),(-45,-133,1454),(-7,-134,1464),(46,-131,1452),(81,-126,1435)]
 path+=[fit(y,z,36) for y,z in [(-103,1380),(-74,1330),(3,1230),(68,1152),(129,1084)]]
 stripe(path+[(69,197,1010),(46,232,959)],47,6,trunk,Y,9)
 if lod<2:
  for j in range(4):
   plate(q+V((-70+j*46,-17+j*10,142+19*(j%3))),(88,9,90),10,P,Quaternion(Y,.15*j-.3))
  for s in signs:
   stripe([q+V((64*s,80,z)) for z in (93,-65)],28,6,P,X,8)
   frame(q+V((64*s,84,-19)),X,Z,34,36,3,7,P,4,2)
  badge(fit(83,1323,22),64,29)
  # Letter caught in the right hand.
  b='hand_r';p=V((78,-346,776));plate(p,(133,6,86),10,b,Quaternion(Y,.28))
  if not lod:
   for s in signs:cord([p+V((57*s,-4,34)),p+V((0,-5,-4))],1.4,6,b,4)
def baker():
 loft([(z,x,0,r,w) for z,x,r,w in [(1671,-1,110,92),(1721,1,115,102),(1752,-8,126,111),(1796,-31,152,137),(1867,-36,154,141),(1899,-37,118,106),(1908,-38,69,69)]],2,B,[46,25,13][lod],.9,lambda p,j,a:p+V((cos(a),sin(a),.9))*((6*sin(10*a)+4*cos(4*a))*sat(j*.41))+Z*12*sin(a))
 if lod<2:loft([(z,0,0,121,105) for z in [1671,1726]],10,B,32,.9)
 apron(2)
 if lod<2:
  patch(fit(-22,1177,23),131,92,0,trunk,.06,19)
  stripe([(-73,0,1481),(0,-106,1496),(96,-57,1465),(115,0,1422),(97,75,1450),(-10,90,1499),(-73,0,1481)],38,13,S,Z,8)
 # Worn beech rolling pins, turned handles and tarnished ferrules.
 q=V((-191,-22,1192))
 box(q,(156,379,286),6,S,18)
 for j in range(3):
  c=q+V((0,(j-1)*125,39));d=V((-.12,.25*(j-1),1)).normalized()
  h=[478,570,406][j]
  tube([c+d*t for t in (0,92,h-70,h-58,h-54,h-52,h-45,h-12,h-6,h)],[45,52,51,46,25,16,17,21,18,6],13,S,[16,10,6][lod])
  if not lod:
   tube([c+d*(h-55),c+d*(h-46)],21,7,S,12)
 if lod<2:
  for z in (-89,8,112):plate(q+Z*z,(162,385,30),2,S)
  for s in signs:stripe([(-209,s*144,1329),(-69,134*s,1462),(8,134*s,1476),fit(129*s,1402,22),fit(166*s,1222,19)],28,6,S,Y,6)
def gown():
 for s in signs:
  coat(s,0,369,128)
  stripe([(-19,100*s,1481),(46,102*s,1469),fit(101*s,1408,16),fit(49*s,1270,20),fit(12*s,1141,21),fit(-34*s,1004,13)],56,2,trunk,Y,11)
  if lod<2:
   q=V((1,92*s,1681));d=Y*s
   for j in (-1,0,1):
    p=q+X*j*53+Z*(37-16*j)
    tube([p-d*22,p+d*21],24,2,B,9);tube([p+d*19,p+d*24],13,8,B,8)
 loft([(z,0,0,163*bulk,211) for z in (991,1051)],2,P,15,.83)
 q=V((126,-97,1011));dome(q,(39,44,31),2,P,9,4)
 for s in signs:stripe([q,q+V((31,s*26,-44)),q+V((63,s*42,-191)),q+V((49,58*s,-246+59*s))],43,2,P,Y,9)
 # One curl still in its roller above the forehead and a knotted scarf.
 loft([(z,-82,0,r,r*1.04) for z,r in [(1632,28),(1660,79),(1694,99),(1734,107),(1770,98),(1803,81),(1824,60),(1837,36),(1841,9)]],3,B,[29,17,9][lod],1,lambda p,j,a:p+V((cos(a),sin(a),.51))*(4*sin(9*a+j*.71)+4*cos(4*a)))
 if not lod:
  for j in range(9):
   a=j*tau/9
   cord([(-82+r*cos(a+w),r*sin(a+w),z) for r,z,w in [(83,1670,-.77),(106,1736,-.38),(90,1791,.03),(49,1831,.37),(15,1842,.54)]],[6,12,14,10,3],3,B,6)
 if lod<2:
  for i in range(-1,2):
   q=V((85,53*i,1721-11*i*i));tube([q-Y*24,q+Y*24],24,2,B,9)
def others():
 globals()[k.lower()]()

def shop():
 # Shift visor, loose hair tie, apron with docket book and long till receipt.
 loft([(z,-11,0,123,102) for z in (1674,1718)],2,B,[30,17,10][lod])
 loft([(z,98,0,r,103) for z,r in [(1676,87),(1679,91),(1685,88)]],2,B,[28,16,10][lod],.81,lambda p,j,a:p+Z*9*cos(a))
 dome((-109,-10,1752),(63,69,63),3,B,[23,14,9][lod],8)
 mane=[(-120,-22,1752),(-178,-39,1774),(-206,-61,1769),(-225,-70,1743),(-245,-83,1703),(-252,-93,1657),(-255,-102,1621),(-267,-114,1584),(-290,-128,1555),(-315,-144,1531)]
 rad=[30,36,48,50,48,39,33,27,16,2]
 tube(mane,rad,3,B,[15,10,6][lod])
 if not lod:
  for j in range(8):
   path=[]
   for i,(p,r) in enumerate(zip(mane,rad)):
    a=j*tau/8+i*.18
    path.append(V(p)+V((sin(a),cos(a),.24*cos(a)))*(.66*r+3)+V((-j*3,-1.7*j,-7*j))*sat((i-5)/4))
   tube(path,[6,9,11,13,18,15,13,10,6,1],3,B,5)
  for j in range(10):
   a=(j-4.5)*.292
   path=[]
   for u in line(0,1,9):
    z=1703+77*sin(1.79*u)+3.7*cos(a*7+u*3)
    path.append((89*cos(a)*(1-u)-101*u+20*sin(5*u),81*sin(a)*(1-.66*u)+6*sin(5*u+a),z))
   tube(path,[4,6,7,7.4,8,8,8,7,5],3,B,5)
 tube([(-141,-33,1758),(-169,-45,1767)],46,2,B,9)
 apron(2)
 if lod<2:
  badge(fit(-38,1335,28),91,52)
  q=fit(14,1140,28);patch(q,164,90,2,trunk,0,17)
  for j in range(3):plate(q+V((2,-55+51*j,41)),(6,42,75+23*j),10,trunk,Quaternion(X,.17*j))
  # Ink marks on a continuous strip of thermal paper.
  path=[V(p) for p in [(15,-160,1032),(-48,-216,994),(-126,-220,902),(-117,-255,820),(-197,-237,713),(-283,-246,697)]]
  stripe(path,58,10,P,Y,3)
  if not lod:
   for a,b in zip(path,path[1:]):
    for i in (.25,.4,.5,.9):
     c=a.lerp(b,i);cord([c+Y*22+X*2,c-Y*(12+8*i)+X*2],1.3,15,P,4)
  tube([(34,-157,1033),(-54,-212,1003)],28,8,P,7)
def guard():
 peak(11)
 loft([(z,x,0,r,w) for z,x,r,w in [(1713,-4,122,104),(1740,12,135,111),(1760,24,141,118),(1781,26,141,117),(1788,24,137,110),(1796,16,104,97)]],11,B,[33,20,10][lod],.81,lambda p,j,a:p+Z*(22*cos(a)-9*sin(a)))
 if lod<2:
  loft([(z,-7,0,125,103) for z in (1687,1706)],8,B,29 if not lod else 17)
  dome((157,0,1758),(22,31,31),7,B,18,8);brass((179,0,1758),17,B,0)
  for s in signs:
   q=V((94,36*s,1643));dome(q,(13,34,21),12,B,11,5)
   wire([q+V((12,34*cos(a),21*sin(a))) for a in loops(22)],2.6,7,B,4)
   cord([q+V((2,34*s,4)),(14,s*90,1654)],3,8,B,4)
  tube([(96,-15,1647),(96,15,1647)],4,7,B,5)
  for s in signs:pocket(s,0)
  fasten(8);badge(fit(81,1340,23),89,39)
 # Radio on the shoulder, hand mic on the breast and lost property keys.
 q=V((-58,-218,1478));box(q,(93,92,159),8,S,8)
 tube([q+Z*68,q+V((-55,-25,303))],[9,4],8,S,6)
 if lod<2:
  plate(q-Y*47,(70,7,61),2,S)
  p=fit(-108,1321,36);box(p,(42,63,88),8,S,5)
  cord([q+Z*51,(2,-249,1517),(119,-196,1416),(171,-156,1227),(178,-117,1217),p],6,8,S,6)
  for i in range(5):plate(p+X*23+Z*(i*9-10),(6,36,3),9,S)
  q=V((81,197,961));wire([q+X*31*cos(a)+Z*33*sin(a) for a in loops(12)],4,7,P,5)
  for j in range(6):
   a=q+V((-22+j*9,0,-20));b=a+V((-32+j*14,j*4,-88+35*sin(j*3.3)))
   tube([a,b],5,7 if j%2 else 9,P,5);plate(b,(19,7,20),7,P)
  box((12,-220,964),(143,83,148),8,P,11)
def ground():
 loft([(z,-6,0,r,w) for z,r,w in [(1656,109,91),(1663,115,96),(1674,115,96),(1681,112,94),(1714,113,96),(1742,99,91),(1755,85,82),(1770,66,62),(1778,44,42),(1781,17,19)]],11,B,[30,17,10][lod])
 for s in signs:
  c=V((-12,99*s,1638))
  lathe(c,s*Y,[(-24,64),(3,71),(24,70),(30,58)],8,B,[23,15,9][lod])
  lathe(c,s*Y,[(27,56),(50,56),(66,43)],2,B,[23,15,9][lod])
  if not lod:
   for u in signs:tube([c+s*Y*60+Z*45*u,c+s*Y*52+Z*87*u],5,9,B,5)
 cord([(-19*cos(a),140*sin(a),1645+146*cos(a)) for a in line(-pi/2,pi/2,[22,13,7][lod])],11,8,B,7)
 if not lod:
  for s in signs:
   c=V((-12,99*s,1638))
   lathe(c,s*Y,[(64,26),(68,26),(69,20)],8,B,17)
   lathe(c,s*Y,[(68,18),(72,16)],9,B,15)
   for j in range(3):
    p=c+Y*s*65+X*(32*cos(j*tau/3))+Z*32*sin(j*tau/3)
    tube([p,p+Y*s*5],4,9,B,6)
 if lod<2:
  tube([(-7,-148,1620),(64,-138,1561),(130,-71,1566),(138,-14,1571)],5,8,B,6)
  dome((138,-14,1571),(14,24,11),8,B,8,4)
  fasten();pocket(-1,0);pocket(1,0);badge(fit(-82,1335,24),69,36)
 # Parking wands still tucked into the webbing behind the shoulder.
 for s in signs:
  a=V((-118,71*s,1121));n=V((-.21,s*.48,1)).normalized();b=S
  tube([a,a+n*287],24,8,b,8)
  tube([a+n*247,a+n*448,a+n*557],[31,37,31],13,b,9)
  if lod<2:
   for j in (277,426,523):tube([a+n*j,a+n*(j+21)],40,10,b,14)
   stripe([(-169,s*130,1268),(-103,s*132,1435),(-48,s*138,1476),(0,s*141,1486),(55,s*135,1478),(103,s*127,1435),fit(s*105,1381,29),fit(s*97,1323,34),fit(s*92,1265,36),fit(s*77,1119,29),fit(s*69,1005,23)],49,2,trunk,Y,7)
   buckle2(fit(92*s,1265,36),52,37,S)
 box((-146,0,1279),(65,307,223),0,S,12)
def clerk():
 # Green eyeshade, pencil, skewed specs and trouser braces.
 loft([(z,-7,0,114,96) for z in (1676,1707)],6,B,[30,17,10][lod])
 loft([(z,82,0,86,104) for z in (1675,1684)],11,B,[31,18,10][lod],.8,lambda p,j,a:p+Z*9*cos(a))
 if lod<2:
  for s in signs:
   q=V((103,35*s,1646+s*6))
   wire([q+Y*29*cos(a)+Z*24*sin(a) for a in loops(27 if not lod else 15)],3,7,B,5)
   cord([q+Y*s*27,(48,82*s,1655),(0,87*s,1644)],3,6,B,5)
  cord([(103,-9,1642),(103,8,1650)],3,7,B)
  tube([(-75,-93,1611),(69,-90,1686)],5,7,B,6)
  pocket(1,0);fasten();badge(fit(81,1322,24),67,33)
  for s in signs:stripe([(-98,92*s,1033),(-115,100*s,1322),(-85,s*120,1445),(-24,s*130,1476),(32,s*130,1480),(82,s*119,1442),fit(108*s,1392,24),fit(s*111,1321,24),fit(s*112,1100,18),fit(s*123,1008,21)],31,6,trunk,Y,8)
 dome((121,0,1420),(34,31,35),2,S,7,4)
 stripe([(126,0,1422),(165,-9,1331),(176,21,1243),(196,49,1151),(238,117,1103),(241,159,1011)],48,2,trunk,Y,8)
 # Accordion filing wallet on the belt.
 q=V((-87,-223,921));box(q,(248,118,293),6,P,11,Quaternion(Y,-.16))
 if lod<2:
  for i in range(6):plate(q+V((-13+6*i,i*13-32,130)),(215,6,123+30*sin(4*i)),10 if i%2 else 2,P,Quaternion(Y,.07*i))
  stripe([q+Z*176,q+Z*179-Y*62,q-Y*66-Z*59],28,6,P,X,8)

def soldier():
 # Kettle helmet over a broken rain hood. Bedroll, empty harness, split tails.
 loft([(z,x,0,r,w) for z,x,r,w in [(1653,-16,128,114),(1673,-11,130,113),(1703,-12,129,111),(1720,-13,125,107),(1743,-14,115,99),(1760,-15,97,86),(1772,-15,79,70),(1782,-18,52,38),(1785,-17,24,19)]],11,B,[37,21,11][lod],.93)
 loft([(z,-13,0,r,w) for z,r,w in [(1645,166,150),(1647,170,154),(1651,171,155),(1655,168,152),(1672,115,101)]],11,B,[43,24,13][lod],.96,lambda p,j,a:p+Z*(34*cos(a)-14*sin(a)))
 if lod<2:
  loft([(z,-11,0,133,118) for z in (1689,1710)],6,B,29 if not lod else 16,.96)
  cord([(-31,-110,1650),(-9,-104,1614),(15,-96,1578),(45,-80,1544),(72,-53,1524),(84,-26,1515),(89,6,1512),(83,37,1516),(66,65,1530),(40,91,1574),(-8,116,1666)],7,6,B,5)
  fasten(0)
 for s in signs:
  coat(s,0,441,99,True)
  if lod<2:
   pocket(s,0,1254)
   p=V((121,s*125,1014));box(p,(83,135,90),6,P,9)
   plate(p+V((43,0,24)),(5,126,32),6,P);brass(p+X*46+Z*22,7,P)
 # Ragged shoulder mantle with offset damage.
 rows=[]
 for v in line(0,1,[7,5,3][lod]):
  row=[]
  for a in loops([38,24,14][lod]):
   row.append(V(((98+74*v+6*cos(a*8))*cos(a),(117+211*v)*sin(a),1492-v*190+sin(a)**2*85*sin(pi*v)+v**5*(13*sin(17*a)+12*sin(11*a)+18*cos(6*a)))))
  rows.append(row)
 skin(rows,0,S)
 if not lod:
  for i in (1,2,5,14,24,25,26):
   p=rows[-1][i];tube([p+Z*15,p,p-Z*(26+40*cos(i)**2)],[12,9,.6],0,S,4)
 # Compressed groundsheet and pack straps.
 loft([(z,0,0,169,211) for z in (988,1042)],6,P,15,.84)
 q=V((-208,-5,1418));tube([q+Y*i for i in (-254,-224,222,253)],[68,81,81,63],1,S,[13,9,6][lod])
 box((-166,0,1234),(122,295,278),0,S,15)
 for s in signs:
  tube([q+Y*s*i for i in (146,178)],86,6,S,9)
  if lod<2:stripe([q+Y*s*163,(-128,129*s,1501),(-52,126*s,1510),(33,135*s,1515),(107,128*s,1475),(147,116*s,1413),(161,108*s,1340),fit(s*129,1218,35),fit(s*125,1044,26)],31,6,S,Y,8)
def hazmat():
 # Boot covers, taped joins, bulbous hood and fractured smoke shield.
 loft([(z,x,0,r,w) for z,x,r,w in [(1480,-14,125,113),(1527,-11,139,128),(1614,-9,149,138),(1709,-17,148,141),(1764,-26,125,119),(1809,-28,77,78),(1827,-33,39,38)]],11,B,[38,22,12][lod],.91,lambda p,j,a:p+Z*5*sin(a*5+j))
 for z in (1450,1484):
  loft([(z+t,0,0,r,r*.89) for t,r in ((-28,108),(-13,152),(8,143),(23,129))],0,trunk,[16,10,7][lod],.91,lambda p,j,a:p+Z*(10*sin(a*4+j)-9*cos(a)))
 def window(u,v):
  return V((172-88*u*u-18*v*v,122*u,1647+v*(107-27*u**4)))
 g=[[window(u,v) for u in line(-1,1,[21,13,7][lod])] for v in line(-1,1,[9,5,3][lod])]
 rim=sheet(g,-X*36,5,B);wire(rim,11,8,B,6 if not lod else 4)
 if lod<2:
  wire([q+X*12 for q in rim],2.2,9,B,5)
  badge(fit(81,1311,23),80,52)
  fasten(8)
 for s in signs:
  q=V((-204,78*s,1278));lathe(q,Z,[(-238,41),(-207,70),(159,69),(202,39),(224,32)],9,S,[24,15,9][lod])
  for z in (-146,103):lathe(q+Z*z,Z,[(-19,77),(12,77)],8,S,9)
  if lod<2:
   stripe([(-220,103*s,1342),(-112,s*141,1439),(-45,141*s,1491),(28,s*146,1496),(100,s*135,1445),fit(s*128,1384,37),fit(110*s,1322,33),fit(105*s,1276,37),fit(s*124,1100,25),fit(s*127,1012,22)],43,8,trunk,Y,7)
   buckle2(fit(s*111,1262,29),46,42,S)
   loft([(z,0,s*113,r,r) for z,r in [(121,94),(155,100),(199,102)]],8,leg(s),20)
 q=V((97,-87,1545));n=V((.68,-.71,-.19)).normalized();lathe(q,n,[(0,36),(27,46),(45,46),(50,30) ],8,B,[22,15,9][lod])
 def hoseweight(p):return blend(S,B,sat((p.x+20)/130)*sat((p.y+316)/149))
 path=[q+n*39,(182,-162,1515),(170,-244,1495),(124,-325,1511),(25,-378,1510),(-80,-375,1511),(-184,-321,1534),(-232,-224,1540),(-219,-139,1521),(-202,-84,1488)]
 loft([(z,0,0,162,197) for z in (990,1042)],8,P,14,.91)
 tube(path,26,8,hoseweight,[11,8,5][lod])
 if not lod:
  for a,b in zip(path,path[1:]):
   for u in (.25,.5,.75):lathe(V(a).lerp(V(b),u),V(b)-V(a),[(-3,28),(3,28)],15,hoseweight,9)
def bloom():
 # Hollow trumpets breaking through the seams like seed heads. Rolled brass mouths and dark interiors.
 def seed(p,n,h,r,b,large=False):
  p=V(p);n=V(n).normalized();c=p+n*h
  if lod==2:
   tube([p,c],[r*1.22,r],7,b,5);return
  ns=(9 if large else 7) if not lod else 6
  lathe(p,n,[(-11,r*1.21),(h*.14,r*1.42),(h*.29,r*1.05),(h*.83,r*.79),(h*.93,r),(h,r)],7,b,ns)
  lathe(c,n,[(-1,r*.71),(1,r*.73)],12,b,ns)
  if not lod:
   lathe(p,n,[(0,r*1.5),(6,r*1.64),(11,r*1.43)],8,b,ns)
   lathe(c,n,[(-9,r*1.1),(-4,r*1.12),(2,r*1.06),(2,r*.78),(-7,r*.78)],7,b,ns,True)
 for j in range([13,9,5][lod]):
  a=j*2.4;f=1 if j%3 else -1
  p=(-21+66*cos(a),-165+62*sin(a),1394+24*sin(3*a))
  seed(p,(-.5+.69*cos(a),-.85+.55*sin(a),.9+.7*sin(3*a)),[389,294,216,340,240][j%5],21+5*sin(a),S,True)
 for j in range([8,6,4][lod]):
  a=j*2.41
  seed((-64+42*cos(a),38+27*sin(a),1698),(-.4+cos(a)*.62,.67+.54*sin(a),.91),108+113*(.5+.5*cos(a)),13+4*sin(a),B)
 for j in range([9,5,2][lod]):
  z=1207+77*sin(j*4.7);y=52+47*cos(j*2.6)
  seed(fit(y,z,-28),(1,y/71,.2+.71*sin(j)),76+61*(1+cos(j)),14,S)
 if lod<2:
  for j in range(5):
   seed((13,277,1247+29*j),(-.78,1,.26*j),80+41*cos(j),12,'upperarm_l')
  for j in range(3):
   seed((64,46+j*6,1618-11*j),(1,.73+j*.24,.4-j*.31),26+11*j,6,B)
  fasten(15)
  pocket(-1,0,1206)
  for s in signs:
   a='thigh'+side(s)
   for i in (0,1):seed((0,s*181,702+51*i),(.02,s,.44),65+35*i,17,a)

exec((Path(__file__).parent/'cut.py').read_text(encoding='utf8'))
