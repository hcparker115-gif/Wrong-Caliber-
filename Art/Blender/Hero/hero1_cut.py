"""Workwear cut on the shared millimetre block. Wrinkles are tension lines between seam anchors."""
from mesh import *
from hero1_drape import panel
def radial(a):return V((cos(a),sin(a),0))
def tuck(d,width):
 # A grasped edge, followed by the shadow hollow on its downhill side.
 return gauss(d,width)-.72*gauss(d+1.47*width,width*1.22)
def pleat(a,z,s):
 return 1.8*sin(6*a+s+.012*z)+1.25*sin(9*a-1.12*s-.009*z)+.85*sin(13*a+.018*z)
def arc(ring):return ring+[ring[0]]
def trousers(wide):
 w=int(wide)
 for s in signs:
  b=leg(s);y=113*s
  spec=[(113,80,71),(126,81,73),(144,79,72),(171,74,70),(208,73,68),(238,68,64),(260,65,62),(291,62,58),(350,62,57),(372,62,57),(391,63,58),(413,63,58),(434,62,58),(453,63,59),(474,66,61),(499,68,62),(516,69,62),(532,69,63),(548,70,64),(570,72,65),(607,76,68),(663,85,74),(719,92,78),(760,96,80),(787,98,84),(810,102,89),(835,106,91),(861,107,92),(901,110,94),(947,113,95),(988,116,93),(1035,119,90)]
  rows=[]
  for z,xr,yr in spec:
   f=sat((z-520)/355);x=13*gauss(z-476,156)-4*gauss(z-330,81)-7*f
   rows.append((z,x,s*(113-26*f+1.8*sin(z*.018+s)),xr+8*w*f,yr+9*w*f))
  def tension(q,j,a):
   z=q.z;front=sat(.45+.6*cos(a));back=1-front
   k=sin(a)*s;h=z+22*k+4*s
   boot=gauss(z-176,61);knee=gauss(z-460,76);thigh=gauss(z-794,85)
   dr=pleat(a,z,s)*(.52+boot+.17*knee)
   dr+=boot*(15*tuck(h-170,17)+13*tuck(z-220-26*k,16))
   dr+=back*(4*tuck(h-434,13)+4*tuck(z-476-15*k,16))
   dr+=front*(2.5*tuck(h-408,11)+3*tuck(z-545-18*k,11))
   dr+=front*thigh*(8*tuck(z-787+40*k,14)+6*tuck(z-842+36*k,15))
   dr+=4.6*gauss(z-645,172)*sin(6*a+.005*z+s)
   return q+radial(a)*dr+Z*((boot*16+knee*4+thigh*12)*sin(2*a+s*.64+.017*z)+3*sin(3*a+s))
  # Surface-space UVs use the measured height, not the number of wrinkle loops.
  ring=[]
  for j,(z,x,cy,rx,ry) in enumerate(rows):
   ring.append([tension(V((x+rx*sp(cos(a),.88),cy+ry*sp(sin(a),.88),z)),j,a) for a in [tau*k/20-pi for k in range(20)]])
  # Each leg unfolds into half the waist above the fork. The two inside returns meet at the fly.
  for j,row in enumerate(ring):
   z=spec[j][0]
   if z<787:continue
   q=sat((z-785)/143);q=q*q*(3-2*q)
   for k,p in enumerate(row):
    a=tau*k/20-pi;ca=cos(a);sa=sin(a)
    front=ca>0
    fy=abs(sa) if sa*s>=0 else 0
    r=(126 if front else 134)+(3 if z<955 else -3)
    fold=3.6*sin(10*a+s+.008*z)+3.8*sin(6*a-.016*z+s)+5.6*gauss(z-879-39*sa*s,22)*cos(3*a)
    x=-3+sp(ca,.87)*r+fold*ca
    y=s*(sp(fy,.84)*(173+8*gauss(z-915,67))+fy*fold-1.7)
    if sa*s<-.02:x*=.97
    target=V((x,y,z+4*sin(2*a+.7*s)+3*sin(4*a-.007*z)))
    row[k]=p.lerp(target,q)
  panel('leg'+str(s),ring,0 if s<0 else 2,b,True,True)
  if s<0:
   tube([r[10]+X*1.45 for r in ring[-6:]],2.4,12,'pelvis',5)
  tube([r[10+5*s]+Y*s*.6 for r in ring[1:-2]],1.9,8,b,5)
  def sample(j,k,r):
   j0=int(j);k0=int(k)
   p=ring[j0][k0].lerp(ring[j0][k0+1],k-k0);d=ring[j0+1][k0].lerp(ring[j0+1][k0+1],k-k0)
   return p.lerp(d,j-j0)+r*radial(tau*k/20-pi)
  # A new rectangular repair on the right and a smaller, skewed old patch on the left.
  patch=[]
  for j in range(9):
   row=[]
   for k in range(9):
    u=k/4-1;t=j/8
    a=10+u*((3.36 if s<0 else 2.82)-.4*(j in (0,8)))+(.13 if s<0 else -.38)+.21*sin(j*.51+s)
    h=(10.0 if s<0 else 10.65)+t*(8.55 if s<0 else 7.6)+u*(.54 if s>0 else -.16)
    row.append(sample(h,a,4.2))
   patch.append(row)
  skin(patch,3 if s<0 else 8,b,False,False)
  outline=patch[0]+[r[-1] for r in patch[1:]]+patch[-1][-2::-1]+[r[0] for r in patch[-2::-1]]
  tube(outline,1.8,8 if s<0 else 3,b,4)
  for k,(a,c) in enumerate(zip(outline,outline[1:])):
   if k% (6 if s>0 else 13)==1:continue
   d=(c-a).normalized();m=a.lerp(c,.48)+X*1.1;cross=d.cross(X)
   tube([m-d*2+cross*3.5,m+d*2-cross*4],1.02,7,b,4)
  # Sew the silver return between the two orange margins.
  if True:
   tube(arc(ring[1]),3.6,2,b,6)
   tape_rows=[]
   for t in (7.01,7.365,7.57,7.94):
    tape_rows.append([sample(t,k,2.25) for k in range(19)]+[ring[7][19].lerp(ring[8][19],t-7)+radial(.9*pi)*2.25])
   skin(tape_rows,[1,15,1],b,False)
  # One gusset full of tools. A lightly filled field pocket hangs lower on the other leg.
  cy=(174+w*7)*s;x=8 if s<0 else -5;h=675 if s<0 else 712;thick=16 if s<0 else 37
  R=Matrix.Rotation(.075*s,3,'Y')
  box((x,cy,h),(111,thick,135),12,b,7,R)
  box((x,cy+(thick*.5+2)*s,h+43),(119,13,44),12,b,5,R)
  for u in (-34,34):stud((x+u,cy+(thick*.5+10)*s,h+39),4.7,6,b,Y*s)
  if s>0:
   for k in range(2):
    tube([(x-34+k*17,cy+8,h+55),(x-31+k*18,cy+8,h+98+k*12)],6,[6,8][k],b,7)
   tube([(x+42,cy+19,h-56),(x+47,cy+19,h+19)],1.5,3,b,5)
def sleeves(i,wide=False):
 for s in signs:
  b=arm(s);w=wide*6;d=[0,6,1,4][i];seed=s*.72+i*.37
  spec=[(902,38),(920,41),(939,44),(949,48),(960,51),(972,47),(986,50),(1009,51),(1040,54),(1073,57),(1098,61),(1113,64),(1126,61),(1140,61),(1152,60),(1164,60),(1178,59),(1190,60),(1206,59),(1225,58),(1250,58),(1277,57),(1313,58),(1357,58),(1390,57),(1407,54),(1422,51),(1438,44),(1447,30),(1451,11)]
  rows=[]
  for z,r in spec:
   h=sat((z-1160)/282);low=sat((1160-z)/260)
   y=295+low*55-101*h-15*h*h+w*h-5*gauss(z-1360,92)
   x=70*low-5*gauss(z-1156,63)
   k=d*sat((z-930)/90)+w*.62*h
   rows.append((z,x,y*s,r+k+(2 if z>1313 else 0),r*.97+k))
  def warp(q,j,a):
   z=q.z;el=gauss(z-1150,73);wr=gauss(z-975,44);bias=sin(a+seed);oil=1 if i!=3 else 1.35
   d=pleat(a,z,seed)*(.91+wr*.6+el*.67)
   d+=wr*(5*tuck(z-965-13*bias,8)+4*tuck(z-994+15*bias,10))
   d+=el*((4.7+3*cos(a))*tuck(z-1123-17*bias,10)+6*tuck(z-1162+14*bias,10)+4*tuck(z-1198-22*bias,11))
   d+=(3.65*sin(4*a+seed+z*.009)+1.54*sin(7*a+.019*z))*gauss(z-1280,108)
   d+=gauss(z-1142,88)*(6.4*tuck(z-1164+34*sin(a+.37*s),14)+5.2*tuck(z-1122-21*sin(a),10))
   dz=(3+5*wr+5*el)*sin(2*a+seed+z*.019)-13*gauss(z-1410,56)*sin(a)*s-7*el*cos(a)
   return q+radial(a)*d*oil+Z*dz
  # A rolled, double-backed cuff over the lighter forearm.
  fore=[(879,73,351,32,27),(902,69,349,35,31),(931,63,344,36,32),(975,52,335,38,34),(1010,41,328,42,37),(1040,32,320,39,35),(1062,23,313,28,26)]
  loft([(z,x,y*s,r,h) for z,x,y,r,h in fore],14,b,22,.97,lambda q,j,a:q+radial(a)*(1.55*sin(3*a+.007*q.z+s)+gauss(a-.7*s,.33)*2.5))
  bands=[]
  for j,(z,x,y,rx,ry) in enumerate(rows):
   row=[]
   for k in range(22):
    a=tau*k/22-pi
    q=warp(V((x+rx*cos(a),y+ry*sin(a),z)),j,a)
    e=gauss(z-1115,69)
    q+=radial(a)*e*(4.3*sin(4*a+z*.061)+8*tuck(z-1115+28*sin(a+s),15))
    if j>=8:row.append(q)
   bands.append(row)
  panel('arm'+str(s),bands[8:],12 if s<0 else 13,b,True,True)
  def turn(q,j,a):
   return q+radial(a)*(3.5*sin(a*5+s)+3.2*sin(a*3-j*.46)+1.3*sin(8*a+j))+Z*(5*sin(2*a+s)+3*cos(3*a)+7*sin(a)*s)
  roll=loft([(1022,38,324*s,46,43),(1028,38,324*s,61,58),(1038,35,322*s,66,63),(1067,27,317*s,66,64),(1076,24,315*s,69,66),(1083,22,314*s,68,66),(1086,21,313*s,58,57)],8,b,22,.92,turn)
  for j in (1,4):tube(arc(roll[j]),2.2,3,b,5)
  seam=[q.lerp(r,.53)+V((q.x,q.y-s*199,0)).normalized()*1.8 for q,r in zip(bands[23],bands[24])]
  tube(arc(seam),1.72,2,b,5)
  tube([row[11+s*5] for row in bands[10:-2]],1.65,2,b,5)
  def tape(j,v):
   z,x,y,rx,ry=rows[j]
   return [V((q.x-x,q.y-y,0)).normalized()*1.75+q.lerp(r,v) for q,r in zip(bands[j],bands[j+1])]
  skin([tape(20,.05),tape(20,.74),tape(20,1.),tape(21,.12),tape(21,.73)],[1,15,15,1],b,False)

  if i==1:
   for j in (8,18):tube(arc(bands[j]),1.36,2,b,4)
  if i==2:
   for k in range(3):box((0,s*(319-11*k),1270+35*k),(75,12,33),5,b,4)
def coat_weight(q):
 if q.z>=963:return trunk(q)
 t=sat((950-q.z)/169)*sat((abs(q.y)+12)/112)*.94
 return {'pelvis':1-t,'thigh'+side(q.y):t}
def jacket(i,wide):
 w=int(wide);d=[0,13,4,7][i];oil=i==3
 body=[(1015,-2,115,158),(1020,-2,121,166),(1024,-3,123,169),(1031,-1,126,170),(1041,0,126,171),(1053,0,127,170),(1061,-1,132,174),(1073,1,135,178),(1089,3,134,178),(1105,4,131,176),(1123,3,130,177),(1151,1,131,174),(1186,1,130,174),(1225,-1,128,174),(1272,-2,126,174),(1323,-1,125,175),(1363,0,121,181),(1392,-1,114,185),(1424,-3,104,194),(1440,-4,95,191),(1457,-6,86,169),(1477,0,76,131),(1496,5,68,94),(1505,7,61,63)]
 if i in (1,3):body=[(820 if not oil else 783,-3,150,205),(837 if not oil else 800,-5,151,206),(859,-6,146,198),(899,-4,143,188)]+body
 rows=[]
 for z,x,rx,ry in body:
  f=sat((z-1035)/116)*sat((1492-z)/105);k=(w*19+d)*f
  rows.append((z,x+k*.26,0,rx+k+9*w*gauss(z-926,63),ry+k*.74+10*w*gauss(z-900,81)))
 def warp(q,j,a):
  z=q.z;h=gauss(z-rows[0][0],72);waist=gauss(z-1085,73);oilgain=1.42 if oil else 1
  d=pleat(a,z,.4)*(1+.7*h+.6*waist)+waist*(8*tuck(z-1093+34*sin(a+.33),13)+6*tuck(z-1131-38*sin(a),15))
  d+=(4.35+3.5*h)*sin(9*a+.59*sin(z*.023))*(.5+.5*gauss(z-1170,95))
  d+=4.7*gauss(z-1392,58)*sin(11*a+z*.013)
  hem=(3*sin(4*a+.43)+3*sin(7*a))*h
  if oil:hem+=h*(32*gauss(a,.3)+11*sin(5*a))
  return q+radial(a)*(d*oilgain)+Z*(hem+(3+7*waist)*sin(3*a+.013*z))
 cloth=[]
 for j,(z,x,y,rx,ry) in enumerate(rows):
  row=[]
  for k in range(40):
   a=tau*k/40-pi
   p=warp(V((x+rx*sp(cos(a),.86),ry*sp(sin(a),.86),z)),j,a)
   p.z-=87*sat((z-1378)/110)*gauss(a,.50)
   row.append(p)
  cloth.append(row)
 panel('torso',cloth,0,coat_weight,True,False)
 for idx in (10,30):tube([row[idx] for row in cloth],1.7,2,coat_weight,4)
 front=[r[20]+X*3.6 for r in cloth]
 stripe(front,34 if oil else 21,2,coat_weight,Y,5)
 tube([q+X*3+Y*7 for q in front],1.75,6,coat_weight,5)
 for q in front[1::2]:
  if 1065<q.z<1450:stud(q+X*5-Y*4,5.6,6,trunk)
 for j in (6,):tube(arc(cloth[j]),1.8,2,coat_weight,5)
 if i==1:
  for r in cloth[7:-2:5]:tube(arc(r[::2]),1.6,2,trunk,4)
 # Open the collar in front. Back, inner edge and outer edge are separate folds.
 loft([(1379,1,0,97,105),(1428,3,0,94,94),(1470,5,0,84,81),(1492,6,0,74,71)],8,'neck_01',24)
 collar=[]
 for z,x,y in [(1472,92,102),(1514,83,87),(1533,76,81),(1529,70,75)]:
  collar.append([(7+x*cos(a),y*sin(a),z-24*max(0,cos(a))**2) for a in [.46+j*(tau-.92)/24 for j in range(25)]])
 # Turn the stand back down on the inside. Wrap the neck with a ribbed undershirt binding.
 for z,x,y in [(1513,63,68),(1486,55,59),(1471,48,52)]:
  collar.append([(7+x*cos(a),y*sin(a),z-23*max(0,cos(a))**2) for a in [.46+j*(tau-.92)/24 for j in range(25)]])
 skin(collar,2,trunk,False,False)
 edging=[]
 for z,rx,ry in [(1484,74,71),(1493,76,73),(1498,73,70),(1499,64,61),(1494,43,40)]:
  edging.append([V((6+rx*cos(a),ry*sin(a),z-6*cos(a)+1.4*sin(a*4))) for a in [tau*k/24-pi for k in range(24)]])
 skin(edging,8,'neck_01',False)
 for s in signs:
  flap=[]
  for x,y,z,dx,dy,dz in [(0,79,1531,0,18,-23),(39,68,1530,7,26,-25),(71,46,1512,7,30,-29),(91,26,1487,13,49,-28),(100,21,1441,10,40,-19),(120,5,1391,2,6,-2)]:
   flap.append([V((x+dx*t+4*sin(pi*t),s*(y+dy*t),z+dz*t+5*sin(pi*t))) for t in (0,.33,.67,1)])
  skin(flap,0,trunk,False,False)
  for k in (0,-1):tube([row[k] for row in flap],2.7,2,trunk,5)
  stud(flap[3][2]+X*2,4,6,trunk)
  import hero1_kit
  hero1_kit.patch_pocket(s)
 sleeves(i,wide)
