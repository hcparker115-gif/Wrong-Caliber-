from mesh import *
import mesh, hero1_sculpt as hs
import numpy as np,random
def worker():
 b='head';rng=random.Random(427)
 # Anterior neck runs back from the submental plane. Sloping traps over clavicles.
 spec=[(1430,-8,77,88),(1440,-7,73,82),(1461,-5,73,106),(1483,-2,68,78),(1502,-5,60,60),(1518,-6,52,48),(1531,-7,50,46),(1542,-8,49,45),(1550,-8,48,44),(1557,-8,48,44),(1564,-6,50,44),(1570,-2,55,45),(1576,1,59,45),(1582,3,63,44),(1597,1,66,44),(1614,-1,64,45),(1639,-4,67,49)]
 def neck(q,j,a):
  z=q.z;side=abs(a);ridge=.21+(z-1470)/119
  d=4.7*gauss(side-ridge,.24)*gauss(z-1548,73)+1.8*gauss(z-1537,14)*gauss(a,.22)-3.8*gauss(z-1504,27)*gauss(a,.24)
  return q+V((cos(a)*d,sin(a)*d,0))
 loft([(z,x,0,r,y) for z,x,r,y in spec],0,trunk,32,.97,neck)
 # High resolution face sampling also feeds the normal and occlusion projection.
 n=96;h=57
 data=hs.surface(np.arange(n)[None,:]/n,np.linspace(0,1,h)[:,None])
 skin(data.tolist(),12,b,True)
 def front(y,z):
  # Evaluate the actual bilinear front surface at the feature, with local asymmetry.
  i=max(0,min(h-2,int(np.interp(z,hs.zline(np.linspace(0,1,h)),np.arange(h)))))
  for _ in range(3):
   q=[]
   for row in data[i:i+2,29:68]:
    q.append(V((np.interp(y,row[:,1],row[:,0]),y,np.interp(y,row[:,1],row[:,2]))))
   if z<q[0].z and i>0:i-=1
   elif z>q[1].z and i<h-2:i+=1
   else:break
  return q[0].lerp(q[1],sat((z-q[0].z)/max(.01,q[1].z-q[0].z)))
 for s in signs:
  cy=31.8*s;cz=1670.8+.25*s
  # Continuous eye globe patch. Both lids roll forward onto the wet line.
  rows=[]
  for j in range(7):
   row=[]
   for k in range(17):
    u=k/8-1;v=j/3-1;env=max(.01,1-u*u)**.72
    z=cz+u*.85+.4+env*(v*(2.91+.21*s)+.34)
    y=cy+u*s*14.2
    x=95.3-4.1*u*u-1.15*v*v-2.3*u+.4*s
    x=x*(1-u**6)+(front(y,z).x+.08)*(u**6)
    row.append(V((x,y,z)))
   rows.append(row)
  skin(rows,7,b,False,False)
  # Iris disks are elliptical and partially occluded by the upper lid.
  for d,rx,rz,tag in [(0,5.73,3.32,8),(.22,5.15,3.07,3),(.48,3.01,2.78,10)]:
   oval((95.96+d+.4*s,cy-3.35,cz+.29),(.55,rx,rz),tag,b,14,5)
  oval((97.23+.4*s,cy-4.77,cz+1.87),(.36,.95,.82),6,b,8,4)
  for j,sgn in ((0,-1),(6,1)):
   rr=[]
   for l in range(5):
    row=[]
    for k,q in enumerate(rows[j]):
     u=k/8-1;f=(1-u*u)**.6
     height=([0,.77,2.4,5.5,10.7] if j else [0,.83,2.1,3.9,7.4])[l]*(.16+.84*f)
     pos=front(q.y+u*s*l*.56,q.z+sgn*height)
     pos.x=[q.x+.05,q.x+1.53,q.x+2.06,q.x*.49+pos.x*.51+1.2,pos.x-.25][l]
     row.append(pos)
    rr.append(row)
   skin(rr,[14,0,0,0],b,False,False)
   if j:tube([front(q.y,q.z+1.1)+X*.54 for q in rr[3][2:-2]],[.2+.42*sin(pi*k/12) for k in range(13)],14,b,4)
   if j:tube([q+X*.4 for q in rr[1]],[.24+.52*sin(pi*k/16) for k in range(17)],13,b,5)
  for l in range(3):
   line=[front(s*y,1687.8-1.4*s+4.65*sin((y-9)*.081)+l*.99+.41*sin(y*.47+s+l*.3))+X*(.8+l*.27) for y in range(13,57,4)]
   tube(line,[.10,.84,1.05,1.11,1.22,.93,1,.87,.62,.38,.09],13,b,5,.58)
  for k in range(26):
   y=10+k*1.64+rng.uniform(-.7,.8);z=1688.3-1.4*s+4.65*sin((y-9)*.081)+rng.uniform(-.85,.64)
   tip=front(s*(y+3.45),z+3.7-.077*(y-9)+rng.uniform(-.73,.89))+X*1.67
   root=front(s*y,z-1.05)+X*1.29
   skin([[root-Y*.38,root+Y*.38],[tip-Y*.04,tip+Y*.04]],13 if k%7 else 4,b,False,False)
  # Nostrils follow the alar contour, including the shadow of the free rim.
  nostril=[front(s*y,1635.1+1.4*sin((y-6)*.38))+X*.76 for y in range(6,18,2)]
  tube(nostril,[.2,.98,1.42,1.35,1.1,.19],10,b,6,.78)
  # Helix, antihelix, concha, lobule and tragus.
  oval((3,72*s,1651),(14,9.3,30),0,b,14,8)
  oval((6,80*s,1650),(7,2.1,14.8),14,b,10,5)
  helix=[(11,79,1641),(2,81,1628),(-5,83,1630),(-10,84,1643),(-12,85,1660),(-10,86,1673),(-4,86,1680),(5,85,1680),(12,83,1672),(12,81,1663),(7,80,1658)]
  tube([(x,y*s,z) for x,y,z in helix],[.5,2.5,3.1,3,3.4,3.6,3.2,3.1,3,2.2,.5],0,b,7)
  tube([(-3,83*s,1638),(-5,84*s,1654),(0,84*s,1668),(6,83*s,1670)],2.35,0,b,6)
  oval((12,82*s,1649),(3,3,5),0,b,8,5)
  oval((-1,76*s,1628),(7,6,8),0,b,9,5)
 # Bow of upper lip and full lower pad, pulled slightly to the left.
 def mouth(t):
  return 1608.7+8.35*t*t-.24*t-.31*cos(2*pi*t)*gauss(t,.48)
 lips=[]
 for j,(dz,proj) in enumerate([(-7,-.4),(-5,1.6),(-2.8,3.1),(-.35,2.71),(0,2.5),(.34,2.85),(2.35,3.65),(4.4,1.6),(5.5,-.15)]):
  row=[]
  for k in range(27):
   t=k/13-1;f=.03+.97*(1-t*t)**.69;y=t*30.3
   p=front(y,mouth(t)+dz*f*1.05+(.98*gauss(abs(t)-.31,.17) if j>=6 else 0));row.append(p+X*(proj*f-.86*abs(t)**9))
  lips.append(row)
 skin(lips,[0,14,14,14,14,14,14,0],b,False,False)
 tube([q+X*.36 for q in lips[4]],[.055+.22*sin(pi*k/26) for k in range(27)],10,b,5)
 import hero1_hair
 hero1_hair.crop(data,front)
