from mesh import *
def fold(q,j,a,amt,phase=0):
 z=q.z;wave=sin(5*a+z*.022+phase)+.68*cos(8*a-z*.014)+.38*cos(11*a+z*.026)
 ripple=sin(z*.088+2.6*sin(a*2+phase)+.023*q.y)+.6*cos(z*.146+3*sin(a+phase))
 d=amt*(.56*wave+ripple)
 return q+V((cos(a)*d,sin(a)*d,amt*(.83*sin(3*a+phase+z*.015)+.75*cos(2*a-z*.03))))
def trousers(wide):
 w=int(wide)
 loft([(834,-5,0,86,128+12*w),(874,-9,0,116,163+10*w),(930,-8,0,130,182+10*w),(993,0,0,122,168),(1060,0,0,113,154)],2,'pelvis',24,.81)
 for s in signs:
  b=leg(s);y=113*s
  rows=[]
  for z,rx,ry in [(202,60,53),(222,67,61),(239,74,69),(255,64,67),(270,78,70),(293,73,68),(323,76,71),(370,72,69),(407,76,72),(428,79,76),(449,73,74),(475,84,77),(503,79,76),(529,83,74),(557,75,78),(575,84,78),(610,83,81),(675,91,85),(735,97,89),(790,105,94),(848,111,96),(897,114,98),(938,103,90),(978,83,75)]:
   f=sat((z-444)/400);x=19*gauss(z-470,162)-8*f
   rows.append((z,x,s*(113-24*f),rx+9*w*f,ry+9*w*f))
  def warp(q,j,a):return fold(q,j,a,2.2+3.4*gauss(q.z-480,90)+3.5*gauss(q.z-260,44),s*.6)
  cloth=loft(rows,2,b,20,.86,warp)
  for i in [5,15]:tube([q[i] for q in cloth[1:-2]],2.2,8,b,5)
  # Darned kneepieces with a turned border following the bent front.
  for layer,tag in [(0,8),(1,3)]:
   patch=[]
   for j in range(9):
    ring=[]
    for k in range(9):
     a=(k/4-1)*(.91-.05*layer-.12*(j in (0,8)))
     z=404+layer*5+j*(17-1.25*layer)+3*sin(3*a+s)
     ring.append((20+(93+2*layer)*cos(a),y+83*sin(a),z))
    patch.append(ring)
   skin(patch,tag,b,False,False)
  for k in [0,8]:tube([r[k] for r in patch],1.6,7,b,4)
  # Waxed, uneven repair stitches cross the border at both ends.
  for row,u in [(patch[0],1),(patch[-1],-1)]:
   for k in range(8):
    a=V(row[k]);c=V(row[k+1]);m=(a+c)*.5+X*1.3
    tube([m-(c-a)*.10-Z*4*u,m+(c-a)*.13+Z*5*u],1.4,7,b,4)
  for k in (0,8):stud(V(patch[1][k])+X*2,3,6,b,X,6)
  for z in (324,354):
   loft([(z-7,8,y,82,76),(z+7,9,y,82,76)],1,b,18,.87,caps=False)
  x=2;cy=(188+w*7)*s
  box((x,cy,720),(130,36,158),2,b,11)
  box((x,cy+16*s,778),(137,19,48),0,b,8)
  for u in [-41,41]:stud((u,cy+26*s,773),5,6,b,Y*s)
  tube([(65,cy+16*s,644),(65,cy+16*s,758)],1.8,8,b,5)
def sleeves(i,wide=False):
 for s in signs:
  b=arm(s);w=11*wide;d=[0,8,2,5][i]
  spec=[(912,69,350,42),(925,67,347,48),(941,66,345,49),(953,62,342,57),(969,56,338,52),(985,52,335,60),(1015,44,329,63),(1050,34,323,65),(1082,24,317,64),(1106,19,311,72),(1122,14,308,65),(1144,9,303,74),(1162,4,298,68),(1177,-1,292,77),(1197,-2,286,70),(1220,-3,279,75),(1262,-4,267,76),(1310,-3,250,80),(1355,0,237,85),(1396,1,219,88),(1430,0,206,82),(1463,0,192,72),(1484,-3,175,50),(1490,-2,160,26)]
  rows=[(z,x,s*(y+w*sat((z-1210)/200)),r+d+w*.24,r+d+w*.24) for z,x,y,r in spec]
  def warp(q,j,a):return fold(q,j,a,2.0+2.3*gauss(q.z-1140,74)+2*gauss(q.z-979,33),s*.83)
  bands=loft(rows,0,b,18,.93,warp)
  tube([row[9+s*4] for row in bands[1:-2]],2,2,b,5)
  for j in ([16,17] if i in (0,3) else [16]):
   band=[]
   for k in (j,j+1):
    z,x,y,rx,ry=rows[k]
    band.append([(x+(q.x-x)*1.044,y+(q.y-y)*1.044,q.z+(-4 if k==j+1 else 4)) for q in bands[k]])
   skin(band,1 if i!=2 else 2,b,False)
  loft([(905,70,s*350,46+d,46+d),(911,70,s*350,50+d,50+d),(939,65,s*345,54+d,54+d),(947,64,s*344,51+d,51+d)],2,b,18)
  stud((67,s*(397+d),923),6,6,b,s*Y)
  if i==1:
   for j in (9,15):tube(bands[j]+[bands[j][0]],1.85,10,b,4)
  if i==2:
   for j in range(3):box((0,s*(325-j*10),1270+38*j),(108,15,39),5,b,6)
def jacket(i,wide):
 w=int(wide);d=[0,16,5,8][i]
 body=[(932,0,135,180),(950,0,140,185),(985,0,133,177),(1020,0,123,166),(1060,0,124,164),(1078,0,132,169),(1095,-1,127,167),(1122,-2,134,172),(1150,0,130,171),(1185,0,130,173),(1240,1,134,184),(1300,3,142,198),(1365,2,141,207),(1408,0,131,211),(1440,-2,117,208),(1465,0,93,195),(1484,1,81,158),(1496,3,72,108),(1503,6,65,72)]
 if i in (1,3):body=[(844 if i==1 else 798,-2,160,204),(878,0,157,200),(905,0,150,196)]+body
 rows=[]
 for z,x,r,y in body:
  f=sat((z-1050)/120);k=(w*21+d)*f
  rows.append((z,x+k*.27,0,r+k,y+k*.81))
 def warp(q,j,a):return fold(q,j,a,2.3+3*gauss(q.z-1099,77),.43)
 cloth=loft(rows,0,trunk,32,.82,warp)
 for idx in [8,24]:tube([row[idx] for row in cloth],2.1,2,trunk,5)
 front=[r[16]+X*4 for r in cloth]
 stripe(front,34 if i==3 else 23,2,trunk,Y,7)
 tube([q+X*4+Y*8 for q in front],2,6,trunk,5)
 for j,q in enumerate(front[::2]):
  if q.z>1060:stud(q+X*5-Y*4,5.5,6,trunk)
 for j in (0,1):
  path=cloth[j]+[cloth[j][0]];tube(path,3.5,2,trunk,5)
 if i==1:
  for r in cloth[6:-2:4]:tube(r[::2]+[r[0]],1.85,2,trunk,4)
 # Collar surrounds the ribbed throat.
 loft([(1472,8,0,85,93),(1515,12,0,78,83),(1538,15,0,73,78)],10,'neck_01',24)
 loft([(1471,5,0,108,111),(1508,3,0,88,93),(1523 if i!=3 else 1540,5,0,80,87)],2,trunk,24,.8)
 for s in signs:
  stripe([(2,s*86,1521),(63,s*72,1517),(103,s*57,1484),(134+21*w,s*33,1422)],54,0,trunk,Y,11)
  # Chest pockets sit tangent to the shaped chest.
  k=w*19+d;cx=135+k*1.21;cy=s*(89+k*.2)
  R=Matrix.Rotation(.25*s,3,'Z')@Matrix.Rotation(.12*s,3,'X')
  if i!=2:
   box((cx,cy,1297),(30,117,144),0,trunk,9,R)
   box((cx+17,cy,1341),(14,123,43),2,trunk,5,R)
   tube([V((cx+17,cy,1341))+R@V((8,y,-15)) for y in (-54,0,54)],1.35,3,trunk,5)
   stud((cx+25,cy,1334),6,6,trunk)
   if s==1:label((cx+24,cy,1285),77,34,trunk)
   if i in (1,3):
    box((130,s*113,949),(33,128,117),0,'pelvis',10,R)
    box((146,s*113,988),(14,132,37),2,'pelvis',6,R)
    stud((154,s*113,985),6,6,'pelvis')
  if i==2:
   stripe([(-110,s*120,1390),(-62,s*140,1487),(0,s*144,1500),(85,s*135,1460),(163+25*w,s*124,1364)],53,8,trunk,Y,9)
 if i==2:
  c=182+24*w
  for j in (0,1):
   z=1192+137*j
   box((c+7*j,0,z),(19,306-16*j,162),5,trunk,8,Matrix.Rotation(.07*(-1)**j,3,'X'))
   box((c+11+7*j,0,z),(6,298-16*j,154),9,trunk,2,Matrix.Rotation(.07*(-1)**j,3,'X'))
   for s in signs:
    for u in (-1,1):stud((c+16+7*j,124*s,z+55*u),7,6,trunk)
  label((c+24,0,1330),225,102,trunk,15,False,-.07)
  stripe([(c+17,-136,1124),(c+20,-15,1211),(c+27,106,1280),(c+22,141,1399)],36,8,trunk,Y,6)
 sleeves(i,wide)
