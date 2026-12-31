base(scale=.94,patch=False,belt=False)
begin()
# Smoked brass furnace window. One UV chart for the heat tint under the glass.
def glass(u,v):
 return V((114-21*u*u+45*(1-u*u)*(1-v*v),u*(85-7*v),1648+v*113-33*v**3*u**4))
grid=[[glass(u,v) for u in lin(-1,1,23)] for v in lin(-1,1,28)]
rim=sheet(grid,-28*X,7,B)
ob=end('Smoke',6,False)
for loop in ob.data.loops:
 p=ob.data.vertices[loop.vertex_index].co*1000
 ob.data.uv_layers[0].data[loop.index].uv=uv(7,sat(.5+p.y/190),sat(.5+(p.z-1648)/232))
begin()
wire([p-X*18 for p in rim],24,1,B,10)
wire([p-X*3 for p in rim],12,5,B,9)
wire([p+X*5 for p in rim],3.4,6,B,6)
for p in rim[::6]:bolt(p+X*8,X,4,B,5)
for s in signs:
 for v in lin(-.83,.87,8):
  q=glass(s,v)-X*19+Y*s*23
  tube([q+X*x+Y*s*y for x,y in ((-17,-4),(-10,4),(2,5),(15,3),(21,-11))],2.1,9,B,5)
rr=[]
for z,x,r,w in [(1443,-40,168,179),(1506,-39,159,151),(1570,-24,129,137),(1671,-14,99,128),(1728,-12,102,119),(1763,-12,102,105),(1792,-7,113,94),(1826,-23,86,73),(1868,-39,53,45),(1899,-57,23,22),(1906,-66,7,8)]:
 row=[]
 for a in sampleloop(52):
  k=3*sin(10*a+.016*z)+4*cos(a*7-z*.021)
  row.append(V((x+(r+k)*cos(a),(w+k)*sin(a),z+7*sin(a*5+z*.021)+24*cos(a)*sat((1810-z)/122)*sat((z-1680)/94))))
 rr.append(row)
skin(rr,14,B)
for j in (17,26,35):
 path=[r[j] for r in rr[5:]];tube(path,2.8,11,B)
 for p,q in zip(path,path[1:]):
  t=p.lerp(q,.52);d=radial(sampleloop(52)[j]);u=d.cross(Z)
  tube([t+u*x+d*y+Z*.7*y for x,y in ((-13,-4),(-9,4),(0,7),(8,5),(13,-4))],1.92,9,B,5)
end('Fire blanket hood',6)
begin()
for j in range(3):
 row=loft([(1453+j*29+v,14,0,r,r*.90) for v,r in ((-21,116),(-11,142),(5,150),(22,149),(37,131))],9,trunk,48,1,lambda p,i,a:p+Z*(19-86*gauss(a,.54)+11*sin(a*4+i*.51+j)+14*sin(a)*(-1)**j))
for s in signs:
 q=V((171,s*49,1438))
 box(q,(12,14,67),6,S,5);ring(q,X,12,3,5,S,16)
lathe((189,0,1438),Y,[(-49,8),(-41,16),(42,16),(49,8)],9,S,22)
for y in (-36,-6,6,36):ring((189,y,1438),Y,16,3,6,S,18)
for s in signs:
 cuff(s,11,111,.99)
 handpatch(s,11)
end('Porcelain clasp')
begin()
# Full-length bell-shaped back, high cut-outs enabling reaches, weighted front returns.
def cape(a,t):
 f=sat(t/.37);u=sin(a);w=cos(a)
 width=151+221*(1-(1-f)**2)+71*t
 depth=131+109*f+39*t
 g=7*sin(11*a+3*t)+9*cos(15*a-4*t)+5*sin(a*24+6*t)
 return V(((depth+g)*w-24-32*t-73*gauss(a-pi,.61)*t,(width+g)*u,1501-1127*t+26*gauss(t-.11,.094)*u*u+25*u*u+9*cos(a*9+3*t)+14*t**7*sin(a*32)))
def edgea(t):return .54+.81*gauss(t-.45,.223)+.37*gauss(t-.24,.125)
def pathat(u,t):return cape(edgea(t)+(2*pi-2*edgea(t))*u,t)
grid=[[pathat(u,t) for u in lin(0,1,83)] for t in lin(0,1,39)]
rim=sheet(grid,lambda p:V((-p.x-32,-p.y,0)).normalized()*9,14,trunk)
wire(rim,3,11,trunk,5);fringe(grid[-1],15,trunk,14)
for i in (4,13,25,32):
 row=grid[i];tube(row,2.7,11,trunk,5)
 for j in range(1,82,3):
  p=row[j];n=V((p.x+41,p.y,0)).normalized()
  tube([p+n*x+Z*z for x,z in ((-4,-9),(3,-6),(5,7),(-4,10))],1.85,9,trunk,4)
for s in signs:
 for u0,t0,w,l in [(.136,.133,.041,.043),(.092,.68,.034,.061),(.18,.48,.045,.062),(.29,.84,.045,.049)]:
  patch=[]
  for v in lin(-1,1,9):
   pts=[]
   for u in lin(-1,1,10):
    f=u0+w*u;t=t0+l*v+.014*s*u
    p=pathat(f if s==1 else 1-f,t);n=V((p.x+31,p.y,0)).normalized()
    pts.append(p+n*10)
   patch.append(pts)
  edge=sheet(patch,lambda p:V((-p.x-32,-p.y,0)).normalized()*15,15,trunk)
  for j,p in enumerate(edge[::2]):
   n=V((p.x+31,p.y,0)).normalized();u=(edge[(2*j+1)%len(edge)]-p).normalized().cross(n)
   tube([p+u*x+n*y for x,y in ((-13,-12),(-8,1),(7,2),(14,-11))],1.84,9,trunk,4)
 for j in range(4):
  u=.023+j*.042;q=pathat(u if s==1 else 1-u,.857);n=V((q.x+35,q.y,0)).normalized()
  q+=n*15
  ring(q,n,12,3.4,6,P,15)
  tube([q-n*19+Z*10,q+Z*11,q+n*9,q+n*25-Z*78],4,13,P,7)
  oval(q+n*25-Z*88,(10,17,29),13,P,13,8)
end('Patched foil and spoons',8)
begin()
def apron(u,t):
 return V((140+72*sat(t/.41)+15*t+5*cos(u*9+t*13)-u*u*35,(96+111*sat(t/.54)+15*t)*u,1340-1022*t+13*u*u+5*sin(6*u+9*t)))
grid=[[apron(u,t) for u in lin(-1,1,23)] for t in lin(0,1,44)]
rim=sheet(grid,-X*10,15,trunk);wire(rim,3,11,trunk)
for t in (0,.123,.258,.412,.56,.71,.86,1):
 row=[apron(u,t) for u in lin(-1,1,25)]
 tube(row,4.2,11,trunk,6)
 for p in row[1::3]:
  tube([p+V((x,0,z)) for x,z in ((-11,-9),(4,-10),(7,1),(6,11),(-10,12))],2.4,9,trunk,5)
for s in signs:band([apron(s*.9,0),(109,112*s,1394),(81,132*s,1462)],23,Y,S,11,None)
lathe((214,69,1069),X,[(-50,12),(21,12),(26,8)],6,P,15)
for j in range(8):
 q=V((241+6*j,69,1053-21*j))
 ring(q,X if j%2 else Y,14,3.4,6,P,16)
c=V((286,69,837))
oval(c,(63,63,63),6,P,24,14)
ring(c,Z,64,5.3,5,P,26)
for j in (-2,-1,1,2):
 for a in sampleloop(14):
  n=radial(a+.12*j)*cos(j*.36)+Z*sin(j*.36)
  lathe(c+n*62,n,[(-2,3.9),(1,3.9)],12,P,8)
end('Tea strainer and apron',8)
headview=((7,0,1636),-37,3,603)
risk=((106,-223,551),-39,10,644)
