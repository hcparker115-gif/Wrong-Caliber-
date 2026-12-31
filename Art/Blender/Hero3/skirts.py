from dock import *
P='pelvis'
def hide():
 import dock
 o=parts.pop('Drill');o.name='02_Lining';o.data.name=o.name
 for v in o.data.vertices:
  p=v.co;t=sat((p.z-.317)/.126)*sat((1.075-p.z)/.067)
  if p.x>0:p.x*=1-(.58-.25*gauss(p.z-.478,.108))*t
  p.y*=1-(.128-.071*gauss(p.z-.478,.116))*t
 o.data.update();parts[o.name]=o;anchors[o.name]=anchors.pop('Drill');dock.slots['Legs'][0]=o.name
 begin()
 def edge(u):
  return 367+22*sin(u*3+.4)+23*gauss(u-.21,.11)+9*sin(31*u)+5*cos(63*u)+31*gauss(u+.22,.024)+17*abs(u)**3
 def form(u,z,off=0):
  a=abs(u);s=sat((1018-z)/206)
  x=145+11*s+7*sin(8*u+z*.012)+s*(8*sin(14*u+.005*z)+3*sin(23*u+z*.014))
  x-=a**3*(99-24*s)+18*a**8
  x+=6*gauss(z-865+18*u,11)-5*gauss(z-884+14*u,14)+5*sin(12*u+.01*z)*gauss(z-927,93)
  y=u*(176+24*s+23*sat((793-z)/352))+11*u*(1-a)
  x+=22*a**4*gauss(z-941,42)
  x-=8*a**2*sat((z-968)/57)
  return V((x+off,y,z))
 grid=[[form(u,edge(u)+(1022-edge(u))*t) for u in np.linspace(-1,1,49)] for t in np.linspace(0,1,35)]
 rim=sheet(grid,lambda p:V((-4.2,-.012*p.y,0)),11,P)
 wire(rim,1.86,2,P,5)
 for j in range(1,48):
  if j%5 in (1,2):continue
  p=grid[0][j];tube([p+Z*4,p+V((1,-1,-4)),p+V((-1,j%6-3,-7-j%9))],[1.8,1,.39],3,P,4)
 for z in (864,998):
  line=[form(u,z+6*cos(3*u),2) for u in np.linspace(-1,1,39)]
  tube(line,2.3,2,P,6)
  for u in (-.91,-.64,-.34,.0,.36,.72,.91):studset(form(u,z+10+6*cos(3*u),2),X,4.8,P,6)
 for s in signs:
  n=V((.68,s*.72,0));q=form(.951*s,edge(.951*s)+25)
  studset(q,n,10,P,6);bolt(q+n*2,n,5.3,P,5)
  centre=477 if s<0 else 591
  def patch(u,t):
   w=(.632+u*(.234 if s<0 else .189))*s+.03*t
   z=centre+t*(74 if s<0 else 58)-u*(8 if s<0 else 23)+3*sin(4*u+2*t)
   return form(w,z,6.5)
  pad=[[patch(u,t) for u in np.linspace(-1,1,11)] for t in np.linspace(-1,1,9)]
  seam=sheet(pad,-X*6.8,3 if s<0 else 2,P)
  for i,q in enumerate(seam):
   v=(seam[(i+1)%len(seam)]-q).normalized()
   n=X.cross(v)*5.75+v*(2.5*sin(i*.87))
   tube([q+n-X*10,q+n+X,q+X*2.8,q-n+X,q-n-X*11],1.05,9,P,4)
 attach('SplitApron','Legs','Drill','Forge')
