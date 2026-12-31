"""Two lined, handed greatcoat skirts with an independent back vent."""
def tails(tag=1,hem=239,extent=1,ragged=1):
 begin()
 for s in signs:
  def bind(q):
   # Follow the corresponding thigh and knee. Preserve room for the rear vent.
   t=sat((1020-q.z)/184);m=sat((abs(q.y)-8)/124)
   w=t*(.55+.45*m);u=sat((559-q.z)/205)
   return {P:1-w,'thigh'+side(s):w*(1-u),'calf'+side(s):w*u}
  def cut(a,z,push=0):
   f=sat((1011-z)/335);u=sat((1011-z)/(1011-hem))
   c=cos(a);d=sin(a)
   dr=(3*sin(11*a+z*.009)+sin(19*a+.006*z)*3.6+sin(6*a+u*.8)*7+2*sin(21*a-3*u))*f
   radius=132+39*sat((1011-z)/110)+33*u+dr
   if c<0:radius+=16*f+23*gauss(z-928,48)
   y0=181+26*sat((1014-z)/137)+extent*66*u+dr
   return V(((radius+push)*sp(c,.86)+9*cos(5*a+z*.003)*u,s*(y0+push)*sp(d,.88),z))
  def sample(u,v,r=0):
   z=hem+(1014-hem)*v+(1-v)**8*(18*cos(10*u)+11*sin(39*u+2*s)+ragged*(8*sin(122*u)+6*cos(173*u)))+22*u*(1-v)*s
   a=(.026+(1-v)**1.36*.484)*(1-u)+u*(pi-.036-.088*(1-v))+s*.013
   return cut(a,z,r)
  grid=[[sample(u,v) for u in lin(0,1,35)] for v in lin(0,1,24)]
  rim=sheet(grid,lambda q:V((-.029*q.x,-.024*q.y,0)),tag,bind)
  wire(rim,2.2,15,bind,5)
  if ragged:fringe(grid[0],15,bind,12)
  for u in (.008,.526,.987):
   path=[sample(u,v,1.4) for v in lin(.015,.99,38)]
   tube(path,1.61,15,bind,5);sewing(path,.8,9,bind,17)
  for j in range(2):
   a=.169+j*.263;z0=(.3 if s<0 else .48) if not j else .76
   def patch(i,k):return sample(a+i*(.033 if not j else .062)+.018*k,z0+k*.066+.017*i*s,5)
   grid2=[[patch(i,k) for i in lin(-1,1,10)] for k in lin(-1,1,8)]
   rim2=sheet(grid2,lambda q:V((-.041*q.x,-.038*q.y,0)),(3 if s>0 else 15) if j==0 else tag,bind)
   for i,q in enumerate(rim2):
    d=(rim2[(i+1)%len(rim2)]-q).normalized();n=V((q.x,q.y,0)).normalized()
    w=n.cross(d)*6+d*(3*sin(i*5))
    tube([q-w-n*9,q-w+n*2,q+n*4,q+w+n*2,q+w-n*8],1.08,9,bind,4)
 end('Quartered coat skirts',8)
