from mesh import *
import mesh
def face_model(i):
 b='head';w=[.97,1.01,1.07,.94][i];jaw=[.93,.92,1.12,.89][i]
 start=len(mesh.coords)
 loft([(1485,15,0,58,57),(1531,18,0,62,59),(1570,18,0,58,54),(1623,12,0,69,62)],12,'neck_01',24)
 # Keep the throat on an undecorated area of the skin swatch.
 for k in range(start,len(mesh.coords)):
  u,v=mesh.coords[k];mesh.coords[k]=(u,.19+.20*v)
 # Interpolate skull cross-sections, then sculpt paired orbital, cheek, masseter and philtrum volumes.
 levels=[(1555,55,10,16),(1561,54,34,33),(1573,42,55,49),(1590,28,68,60),(1615,20,78,66),(1640,15,86,72),(1660,15,89,76),(1680,13,91,76),(1705,10,95,78),(1730,7,94,78),(1752,5,87,73),(1771,4,71,60),(1787,2,46,43),(1797,1,13,14)]
 def interp(z):
  for a,d in zip(levels,levels[1:]):
   if z<=d[0]:return [l+(r-l)*(z-a[0])/(d[0]-a[0]) for l,r in zip(a[1:],d[1:])]
 def point(z,a):
  x,r,h=interp(z);y=sin(a)*h*w*(1+(jaw-1)*sat((1643-z)/55));x+=r*sp(cos(a),.76)
  def g(l,c,sw,sh):return gauss(abs(y)-l,sw)*gauss(z-c,sh)
  if cos(a)>0:
   x+=(-10*g(32,1672,19,13)+6*g(33,1691,20,9)+8*g(44,1649,20,16)+5*g(0,1614,27,18)+6*g(0,1578,20,12)-4*g(0,1592,15,6)+4*g(0,1682,10,27)+3*g(8,1623,4,8)-4*g(50,1611,13,16))
   x+=gauss(y,10+3*(i==0))*gauss(z-1651,24)*[29,25,34,19][i]+8*g(0,1640,14,8)+8*g(13,1639,7,6)
  return V((x,y,z))
 def front(y,z):
  _,_,h=interp(z)
  return point(z,asin(max(-1,min(1,y/(h*w*(1+(jaw-1)*sat((1643-z)/55)))))))
 zs=[1555,1561,1567,1573,1580,1586,1593,1599,1605,1610,1615,1620,1625,1631,1635,1639,1643,1648,1654,1660,1664,1668,1672,1676,1680,1685,1691,1698,1705,1714,1724,1734,1744,1754,1764,1774,1784,1792,1797]
 skin([[point(z,tau*j/64-pi) for j in range(64)] for z in zs],12,b,True,True,[(z-1555)/245 for z in zs])
 for s in signs:
  yc=s*(32+(i==2)*2);zc=1672
  # Almond cornea and curved moving-lid margins.
  eye=[]
  for j in range(7):
   row=[]
   for k in range(13):
    a=k/6-1;z=zc+1.65*a+(j/3-1)*[4.0,4.55,3.8,3.7][i]*(1-a*a)**.71
    p=front(yc+s*a*15,z);p.x+=2.1+4.5*(1-a*a)*(1-((j-3)/3)**2);row.append(p)
   eye.append(row)
  skin(eye,7,b,False,False)
  for j in (0,6):
   tube(eye[j],1.6 if j else 1.2,14,b,6)
   if j:tube([q+X*.85 for q in eye[j]],.82,13,b,5)
  p=front(yc,zc)
  for x,r,t in [(6.65,4.5,8),(7.5,3.1,10)]:oval(p+X*x,(1,r,r),t,b,12,5)
  oval(p+X*8.6+Z*1.8+Y*1.1,(.6,.86,.86),7,b,7,4)
  brow=[front(s*y,1690+4*sin((y-14)*.087)+[0,2,-2,1][i])+X*1.9 for y in range(14,56,4)]
  tube(brow,[1.4,2.1,2.5,2.8,2.6,2.5,2.3,2.0,1.8,1.3,.3],13,b,6)
  oval(front(11*s,1636)+X*.7,(1.25,3.1,1.5),8,b,9,4)
  oval((5,s*75*w,1651),(15,10,32),12,b)
  oval((9,s*83*w,1652),(8,3,18),14,b,10,5)
  tube([(7+12*cos(a),s*83*w,1652+26*sin(a)) for a in [-1.4+j*.35 for j in range(16)]],2.75,12,b,6)
  if i in (1,3):tube([(9,s*81,1635),(7,s*83,1623),(2,s*83,1621),(-3,s*82,1635)],1.8,6,b,6)
 for j in (0,1,2):
  path=[];rs=[]
  for k in range(-11,12):
   a=k/11;y=a*[26,24,28,22][i];z=1607+[2,3,-1,1][i]*a*a+([3.3+1.3*cos(9*a+pi),-3,0][j])*(1-a*a)
   path.append(front(y,z)+X*([2.1,2.7,5.3][j]*(1-a*a)+.55));rs.append(.4+[2.9,3.6,.61][j]*(1-a*a))
  tube(path,rs,14 if j!=2 else 8,b,6)
 # Cropped hairline beneath exchangeable headgear.
 def hair(a,t):
  z0=1654+65*cos(a)+[19,-3,24,-8][i]+([8,-13,10,17][i])*sin(a*2+i)+4*sin(5*a+i)+2*sin(13*a)
  z=z0+(1797-z0)*t
  q=point(z,a);return q+V((cos(a),sin(a),t))*(4+1.7*sin(18*a+5*t)+[1,3,0,2][i])
 skin([[hair(tau*j/48-pi,k/10) for j in range(48)] for k in range(11)],13,b,False)
 oval((1,0,1795),(31,29,10),13,b,14,5)
 for j in range([11,21,9,17][i]):
  a=tau*j/[11,21,9,17][i]
  tube([hair(a+[.14,-.63,.2,.74][i]*t,t)+Z*.9 for t in (.02,.23,.48,.68,.85,.98)],[.6,1.2,1.6,1.5,1.1,.4],13,b,5)
 if i==1:
  for s in signs:
   for j in range(7):oval((-43+j*10,s*(67+5*sin(j)),1638+8*sin(j*4)),(12,12,18),13,b,8,5)
 if i==3:
  oval((-77,0,1606),(43,44,53),13,b,14,8)
 if i in (0,2):
  for s in signs:tube([front(s*y,1620-y*.32)+X*4 for y in range(2,30,3)],[1.8,2.6,3,3.3,3,2.6,2.2,1.9,1,.46],13,b,6)
