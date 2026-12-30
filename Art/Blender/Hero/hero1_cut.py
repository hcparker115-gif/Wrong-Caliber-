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
 # Seat, double fly and rising fork. Outer seams stay high on the hip.
 def seat(q,j,a):
  f=gauss(q.z-850,80)
  return q+radial(a)*(1.35*pleat(a,q.z,1)+f*5*sin(9*a))+Z*(f*(32*sin(a)**2+6*cos(a)))
 loft([(802,-9,0,77,94),(833,-10,0,97,137+7*w),(871,-15,0,111,161+10*w),(909,-15,0,120,172+9*w),(966,-3,0,117,169+7*w),(1038,0,0,110,153)],12,'pelvis',24,.84,seat)
 stripe([(83,-5,833),(99,-4,879),(112,-4,920),(119,-3,960),(115,-3,1016)],22,12,'pelvis',Y,5)
 for s in signs:
  b=leg(s);y=113*s
  spec=[(118,78,70),(133,81,73),(147,77,73),(178,74,73),(218,77,71),(264,69,67),(290,70,64),(318,67,60),(365,66,60),(385,64,59),(401,67,63),(418,65,62),(436,61,59),(453,65,62),(474,68,62),(499,69,64),(516,66,63),(532,66,63),(548,70,65),(570,71,66),(607,76,68),(663,85,74),(719,92,78),(760,96,80),(787,98,84),(810,102,89),(835,106,91),(861,107,92),(899,105,90),(935,94,82),(962,76,71)]
  rows=[]
  for z,xr,yr in spec:
   f=sat((z-520)/355);x=22*gauss(z-476,119)-14*gauss(z-330,81)-7*f
   rows.append((z,x,s*(113-26*f+1.8*sin(z*.018+s)),xr+8*w*f,yr+9*w*f))
  def tension(q,j,a):
   z=q.z;front=sat(.45+.6*cos(a));back=1-front
   k=sin(a)*s;h=z+22*k+4*s
   boot=gauss(z-218,80);knee=gauss(z-460,93);thigh=gauss(z-794,85)
   dr=pleat(a,z,s)*(.77+boot+.36*knee)
   dr+=boot*(14*tuck(h-195,21)+14*tuck(z-258-29*k,16))
   dr+=back*(9*tuck(h-434,13)+8*tuck(z-476-15*k,16))
   dr+=front*(5*tuck(h-408,11)+6*tuck(z-545-18*k,11))
   dr+=front*thigh*(8*tuck(z-787+40*k,14)+6*tuck(z-842+36*k,15))
   dr+=4.6*gauss(z-645,172)*sin(6*a+.005*z+s)
   return q+radial(a)*dr+Z*((boot*14+knee*8+thigh*12)*sin(2*a+s*.64+.017*z)+3*sin(3*a+s))
  # Surface-space UVs use the measured height, not the number of wrinkle loops.
  ring=[]
  for j,(z,x,cy,rx,ry) in enumerate(rows):
   ring.append([tension(V((x+rx*sp(cos(a),.88),cy+ry*sp(sin(a),.88),z)),j,a) for a in [tau*k/20-pi for k in range(20)]])
  panel('leg'+str(s),ring,0 if s<0 else 2,b,True,True)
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
  # Double band is sewn onto the right shin only.
  if True:
   tube(arc(ring[1]),3.6,2,b,6)
   for j in (7.02,7.6):
    skin([[sample(t,k,1.9) for k in range(19)]+[ring[7][19].lerp(ring[8][19],t-7)+radial(.9*pi)*2] for t in (j,j+.31)],1,b,False)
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
  spec=[(902,38),(920,41),(939,44),(949,48),(960,51),(972,47),(986,50),(1009,51),(1040,54),(1073,57),(1098,58),(1113,59),(1126,60),(1140,56),(1152,53),(1164,55),(1178,58),(1190,56),(1206,54),(1225,56),(1250,59),(1277,60),(1313,62),(1357,64),(1398,65),(1413,61),(1432,56),(1446,41),(1458,30),(1466,12)]
  rows=[]
  for z,r in spec:
   h=sat((z-1160)/282);low=sat((1160-z)/260)
   y=295+low*55-104*h-17*h*h+w*h
   x=70*low-5*gauss(z-1156,63)
   k=d*sat((z-930)/90)+w*.62*h
   rows.append((z,x,y*s,r+k+(4 if z>1313 else 0),r*.93+k))
  def warp(q,j,a):
   z=q.z;el=gauss(z-1150,73);wr=gauss(z-975,44);bias=sin(a+seed);oil=1 if i!=3 else 1.35
   d=pleat(a,z,seed)*(.91+wr*.6+el*.67)
   d+=wr*(5*tuck(z-965-13*bias,8)+4*tuck(z-994+15*bias,10))
   d+=el*((4.7+3*cos(a))*tuck(z-1123-17*bias,10)+6*tuck(z-1162+14*bias,10)+4*tuck(z-1198-22*bias,11))
   d+=2*sin(4*a+seed+z*.014)*gauss(z-1290,126)
   dz=(3+5*wr+5*el)*sin(2*a+seed+z*.019)-7*gauss(z-1420,59)*sin(a)*s
   return q+radial(a)*d*oil+Z*dz
  # A rolled, double-backed cuff over the lighter forearm.
  fore=[(888,73,351,31,26),(907,69,349,33,29),(938,62,343,34,31),(975,52,335,37,33),(1010,41,328,42,37),(1040,32,320,39,35),(1062,23,313,28,26)]
  loft([(z,x,y*s,r,h) for z,x,y,r,h in fore],14,b,22,.97,lambda q,j,a:q+radial(a)*(1.55*sin(3*a+.007*q.z+s)+gauss(a-.7*s,.33)*2.5))
  bands=[]
  for j,(z,x,y,rx,ry) in enumerate(rows):
   row=[]
   for k in range(22):
    a=tau*k/22-pi
    q=warp(V((x+rx*cos(a),y+ry*sin(a),z)),j,a)
    e=gauss(z-1115,69)
    q+=radial(a)*e*(5.5*sin(4*a+z*.061)+7*tuck(z-1115+28*sin(a+s),15))
    if j>=8:row.append(q)
   bands.append(row)
  panel('arm'+str(s),bands[8:],12 if s<0 else 13,b,True,True)
  def turn(q,j,a):
   return q+radial(a)*(3.5*sin(a*5+s)+3.2*sin(a*3-j*.46)+1.3*sin(8*a+j))+Z*(5*sin(2*a+s)+3*cos(3*a)+7*sin(a)*s)
  roll=loft([(1022,38,324*s,46,43),(1028,38,324*s,55,54),(1038,35,322*s,60,58),(1067,27,317*s,59,58),(1076,24,315*s,62,61),(1083,22,314*s,62,60),(1086,21,313*s,53,52)],8,b,22,.92,turn)
  for j in (1,4):tube(arc(roll[j]),1.8,3,b,5)
  tube([row[11+s*5] for row in bands[10:-2]],1.65,2,b,5)
  def tape(j,v):
   z,x,y,rx,ry=rows[j]
   return [V((q.x-x,q.y-y,0)).normalized()*1.75+q.lerp(r,v) for q,r in zip(bands[j],bands[j+1])]
  for j in ([20,21] if i in (0,3) else [20]):
   skin([tape(j,.09),tape(j,.72)],1 if i!=2 else 2,b,False)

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
 body=[(981,-2,109,154),(997,-2,112,154),(1013,-3,114,155),(1027,-1,118,157),(1040,0,120,159),(1056,0,119,157),(1065,-1,123,159),(1076,1,129,166),(1089,3,126,162),(1102,4,120,156),(1120,3,119,151),(1147,0,112,148),(1186,0,114,151),(1224,-3,117,158),(1272,-2,122,166),(1323,-1,125,175),(1363,0,121,181),(1392,-1,114,185),(1424,-3,104,194),(1440,-4,95,191),(1453,-6,82,169),(1469,0,71,131),(1483,5,63,94),(1492,7,59,63)]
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
  hem=(7*sin(4*a+.43)+4*sin(7*a)-13*(1-cos(a)))*h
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
 for j in (3,5):tube(arc(cloth[j]),2.8,2,coat_weight,5)
 if i==1:
  for r in cloth[7:-2:5]:tube(arc(r[::2]),1.6,2,trunk,4)
 # Open the collar in front. Back, inner edge and outer edge are separate folds.
 loft([(1379,1,0,97,105),(1428,3,0,94,94),(1459,5,0,84,81),(1468,6,0,75,74)],8,'neck_01',24)
 collar=[]
 for z,x,y in [(1467,88,97),(1504,83,87),(1521,78,84),(1518,73,78)]:
  collar.append([(7+x*cos(a),y*sin(a),z-24*max(0,cos(a))**2) for a in [.46+j*(tau-.92)/24 for j in range(25)]])
 skin(collar,2,trunk,False,False)
 for s in signs:
  flap=[]
  for x,y,z,dx,dy,dz in [(0,82,1519,0,16,-23),(39,71,1519,7,22,-25),(71,49,1497,7,31,-29),(91,29,1467,13,49,-28),(100,21,1441,10,40,-19),(120,5,1391,2,6,-2)]:
   flap.append([V((x+dx*t+4*sin(pi*t),s*(y+dy*t),z+dz*t+5*sin(pi*t))) for t in (0,.33,.67,1)])
  skin(flap,0,trunk,False,False)
  for k in (0,-1):tube([row[k] for row in flap],2.7,2,trunk,5)
  stud(flap[3][2]+X*2,4,6,trunk)
  import hero1_kit
  hero1_kit.patch_pocket(s)
 sleeves(i,wide)
