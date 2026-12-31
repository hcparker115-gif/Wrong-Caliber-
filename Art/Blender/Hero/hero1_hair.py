"""A short, coiled cut with tapered temples and an irregular greying chin beard."""
from mesh import *
import mesh,hero1_sculpt as hs
import random,numpy as np
def crop(data,front):
 rng=random.Random(87321);b='head'
 h,n,_=data.shape
 angles=pi*(.55*(np.arange(n+1)*2/n-1)+.45*(np.arange(n+1)*2/n-1)**3)
 def point(a,t):
  a=(a+pi)%tau-pi
  x=np.interp(a,angles,np.arange(n+1))
  j=int(x);d=x-j
  profile=data[:,j%n]*(1-d)+data[:,(j+1)%n]*d
  z0=hs.hairline(a)
  z=z0+(1797-z0)*sin(pi*t*.5)
  series=np.maximum.accumulate(profile[:,2])
  p=V((float(np.interp(z,series,profile[:,0])),float(np.interp(z,series,profile[:,1])),float(z)))
  out=V((p.x+4,p.y*1.24,(p.z-1698)*.92)).normalized()
  return p,out
 cap=[];nc=92;nr=18
 for j in range(nr):
  row=[]
  for k in range(nc):
   a=tau*k/nc-pi;t=j/(nr-1)
   q,no=point(a,t)
   fade=sat(t*8);roll=1.05*sin(22*a+1.33*j)+1.13*sin(37*a-.79*j)+.55*cos(7*a+2.4*j)+rng.uniform(-1.55,1.58)
   depth=(.18+fade*(4.8+1.3*cos(a)+roll))*sat((1.014-t)*27)+sat(t-.83)*22
   if j==0:depth=-.35
   if j==nr-1:q=V((-.4,-.3,1797));no=Z;q+=V((cos(a),sin(a),0))*1.6;depth=4.7
   p=q+no*depth
   if p.z>1797:p.z=1797+.44*(p.z-1797)
   row.append(p)
  cap.append(row)
 skin(cap,15,b,False)
 face([vertex(q,b) for q in cap[-1]],15,[(.52+.026*cos(k*tau/nc),.9+.03*sin(k*tau/nc)) for k in range(nc)])
 # Compact hooked curls break the silhouette. Root and tip are below the coat of hair.
 for j,count in enumerate((76,34,19,9,4)):
  for k in range(count):
   a=tau*(k+rng.uniform(-.36,.36))/count-pi
   t=max(.005,(.039,.131,.32,.49,.74)[j]+rng.uniform(-.029,.032))
   p,no=point(a,t);cross=V((-sin(a),cos(a),0));rise=no.cross(cross).normalized()
   size=rng.uniform(2.2,3.5)*(.77 if not j else 1)
   drift=rng.uniform(-.83,1.71)
   lift=(1.23 if not j else 3.28)+rng.uniform(-.32,.55)+.46*cos(a)
   c=p+no*lift
   path=[p-rise*size-no*.2,c-cross*(size*.75),c+rise*size+cross*(size*.32)+no*.89,p+rise*size*1.6+cross*(size+drift)]
   tube(path,[size*.13,size*.86,size*.76,size*.07],13,b,3,.73)
 # Short grey and brown fibres emerge from a shaded, stippled base.
 def wisp(y,z,length,width,dx,shade,raise_by=1.0):
  rows=[]
  for j,(dt,w,h) in enumerate([(0,.34,-.06),(.40,1,raise_by),(1,.08,.21)]):
   p=front(y+dx*dt,z-length*dt)+X*h
   direction=V((.16,1,dx/max(.5,length))).normalized()
   rows.append([p-Y*w*width,p+X*.27,p+direction*w*width])
  skin(rows,shade,b,False,False)
 for j in range(258):
  y=rng.uniform(-29,29)
  z=rng.uniform(1570,1594)+.009*y*y
  if abs(y)>20 and z>1590:continue
  shade=rng.choices([13,4,2],[.37,.40,.23 if z<1586 else .07])[0]
  wisp(y,z,rng.uniform(3.4,7.1),rng.uniform(.30,.69),rng.uniform(-1.3,.8)-y*.045,shade,rng.uniform(.64,1.39))
 for s in signs:
  for k in range(97):
   y=rng.uniform(.4,29)
   wisp(y*s,1624.7-.0048*y*y+rng.uniform(-1.8,1.96),rng.uniform(4.6,7.7),rng.uniform(.52,.91),s*rng.uniform(1.65,4.7),13 if k%6 else 4,2.9)
  for k in range(27):
   y=rng.uniform(23,48)
   wisp(y*s,1574+.017*y*y+rng.uniform(-2,9),rng.uniform(1.8,3.6),.34,-s*.87,13 if k%3 else 4,.8)
