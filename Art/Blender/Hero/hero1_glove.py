"""Ellis's split-hide dock gloves. Dimensions on the canonical 53-joint block in mm."""
from mesh import *
import mesh,hero1_motion as rig

def sewn(edge,b,r=.84,tag=8,n=4):
 tube(edge,r,tag,b,n)

def digit(rows,b,t=3,close=True):
 skin(rows,t,b,close)
 for k in (1,len(rows[0])//2-1):
  sewn([r[k] for r in rows[1:-2]],b,.63,8,3)

def glove(s):
 a=side(s);b='hand'+a;cy=s*350
 # Fleshy heel, first web, four metacarpal heads. The ulnar side falls away toward the little finger.
 rows=[]
 levels=[(808,70,39,12),(815,70,46,16),(824,70,47,19),(836,70,46,20),(850,70,45,21),(866,72,42,22),(878,71,39,22),(888,70,36,23),(902,70,34,24)]
 def panel(j,u,add=0):
  z,x,w,h=levels[j];dx=sp(cos(u),.76);back=sp(sin(u),.77)
  x+=dx*w;d=((x-70)/44)**2
  crease=1.3*sin(u*5+z*.12)*gauss(z-872,16)+.82*sin(u*9-z*.08)
  raised=gauss(z-825,16)*1.75*cos((x-80)*.30)+gauss(z-854,21)*1.22*cos(.28*x+.037*z)
  y=350+back*(h+add+crease+raised)-5*d+3.4*gauss(x-77,22)
  if back<0:y+=4*gauss(x-69,19)*gauss(z-845,23)-6*gauss(x-96,12)*gauss(z-858,23)
  z+=gauss(z-812,18)*(8*gauss(x-37,15)-3*gauss(x-81,16)+1.7*sin((x-61)*.32))
  return V((x,y*s,z))
 for j in range(len(levels)):rows.append([panel(j,tau*k/24) for k in range(24)])
 skin(rows,3,b)
 # Saddle panel shaped over the bones, crossover at the thumb joint.
 panelrows=[]
 for j in range(1,8):
  row=[]
  for k in range(13):
   u=(.30+.03*(j-4)**2)+k/12*(pi-.60-.06*(j-4)**2)
   p=panel(j,u,2.25);p.z+=((1.7*sin(k*1.24)+5.3*(k/12)**2) if j==1 else 0);row.append(p)
  panelrows.append(row)
 skin(panelrows,10,b,False,False)
 border=panelrows[0]+[r[-1] for r in panelrows[1:]]+panelrows[-1][-2::-1]+[r[0] for r in panelrows[-2::-1]]
 sewn(border+[border[0]],b,1.4)
 sewn([p+Z*2.8+Y*s*.4 for p in panelrows[0]],b,.72,7)
 for k in (4,6,8):
  tube([r[k] for r in panelrows[1:6]],[.37,.96,1.28,1.04,.16],3,b,4)
 # The thumb saddle is broad where it meets the palm and narrows on the distal segment.
 for j,n in enumerate(rig.digits):
  thumb=j==4;names=[n+'_0'+str(k)+a for k in (1,2,3)]
  p=[rig.bones[k][0] for k in names]+[rig.bones[names[-1]][1]]
  v=(p[-1]-p[0]).normalized();length=(p[-1]-p[0]).length
  def weights(q):
   l=(q-p[0]).dot(v)
   if l<14:return blend(b,names[0],(l+7)/20)
   for k in (1,2):
    gap=l-(p[k]-p[0]).length
    if gap<=8:return blend(names[k-1],names[k],(gap+8)/16)
   return names[-1]
  d1=(p[1]-p[0]).length;d2=(p[2]-p[0]).length
  if thumb:
   spec=[(-17,15),(-5,21),(4,21),(14,18),(25,16),(33,15),(40,14),(49,14),(55,13),(61,12),(68,10),(72,6),(74,2)]
  else:
   r=(11.7,11.95,11.15,10.2)[j]
   spec=[(l,r*f) for l,f in [(-12,.91),(-4,1.11),(5,1.1),(16,1),(d1-5,.95),(d1,1.02),(d1+5,.92),(d2-5,.905),(d2,.94),(length-10,.89),(length-5,.81),(length,.51),(length+2,.16)]]
  rows=[]
  for i,(l,r) in enumerate(spec):
   t=sat(l/length)
   if thumb:
    pos=V((97+29*sin(1.97*t)+6*t-4*gauss(l+15,8),s*(339-34*t-7*sin(pi*t)),866-58*t-9*t*t+7*gauss(l+14,10)))
    axis=V((57*cos(1.97*t)+6,s*(-34-22*cos(pi*t)),-58-18*t)).normalized()
    across=axis.cross(Y*s).normalized();back=across.cross(axis)
   else:
    pos=p[0]+v*l+V(((3.3,.35,-1.5,-3.2)[j]*t,s*(1.8-6.4*t*t-3.1*abs(j-1.35)**1.4),(-1,-1,2,4)[j]))
    across=X;back=Y*s
   row=[]
   for k in range(10):
    u=tau*k/10;uu=sp(cos(u),.86);dd=sp(sin(u),.86)
    fat=1+.073*dd*gauss(l-d1,5)-.067*dd*gauss(l-d1-6,5)-.06*dd*gauss(l-d2-6,4)
    row.append(pos+across*(uu*r*(.97 if thumb else .94))+back*(dd*r*fat*(1.05 if thumb else 1.11)))
   rows.append(row)
  digit(rows,weights)
 # Double return leather cuff. The lip rolls inside the wrist instead of closing with a disk.
 def rim(t,r,h):
  row=[]
  for k in range(20):
   u=tau*k/20;wr=1.55*sin(5*u+t*.09)+.67*cos(7*u-t*.04)
   row.append(V((70-.17*(t-896)+(r+wr)*cos(u),s*(350-.13*(t-896)+(h+wr)*sin(u)),t+2.2*sin(2*u+.35)+1.9*sin(4*u))))
  return row
 cuff=[rim(*p) for p in [(878,36,26),(883,41,31),(890,42,34),(898,41,35),(905,43,36),(916,43,37),(924,42,37),(925,39,34),(922,35,31),(913,32,28)]]
 skin(cuff,[8,10,3,3,10,8,3,8,10],arm(s),False)
 skin([rim(912,36,31),rim(924,38,34),rim(930,37,33),rim(932,34,30)],10,arm(s),False)
 for j in (1,4,6):sewn(cuff[j]+[cuff[j][0]],arm(s),1.18,8)
 flap=[[rim(t,44,38)[k] for k in range(2,9)] for t in (889,897,906)]
 skin(flap,8,arm(s),False,False)
 stud(flap[1][3]+Y*s*2,6.5,6,arm(s),Y*s,9)
 for j in (0,2):sewn(flap[j],arm(s),.64,7)
def pair():
 for s in signs:glove(s)

def gripping():
 # The two grip origins and camera-facing wrist axes are shared with the shipped receivers.
 axis=V((-1,-.47,.46)).normalized();origin=V((-64,-9,20));up=axis.cross(-Y).normalized();sidevec=axis.cross(up).normalized()
 def curve(points,steps=2):
  p=list(map(V,points));out=[]
  for j in range(len(p)-1):
   a,b,c,d=p[max(0,j-1)],p[j],p[j+1],p[min(len(p)-1,j+2)]
   for k in range(steps):
    t=k/steps;out.append(b+((c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c+d-a)*t**3)*.5)
  return out+[p[-1]]
 for s in signs:
  b='hand'+side(s)
  def orient(q):
   x,y,z=q
   return V((y,-x,-z)) if s>0 else V((x+y*.16,-z,y))
  base=V((226,0,-36)) if s>0 else V((-4,0,-66));wrist=base+orient(origin)
  target=V((-462,225 if s>0 else -190,-255))
  d=(target-wrist-orient(axis)*48).normalized()
  rot=orient(axis).normalized().rotation_difference(d)
  def place(q):
   off=q-origin;t=off.dot(axis);p=base+orient(q)
   if s<0:p+=V((11,3,-3))*sat((q.y-20)/7)*sat((q.x+17)/34)
   if t>0:
    f=sat(t/64);center=wrist+orient(axis)*t+(target-wrist-orient(axis)*205)*max(0,(t-48)/157)
    dr=orient(up*off.dot(up)+sidevec*off.dot(sidevec))
    p=center+dr.lerp(rot@dr,f*f*(3-2*f))
   return p
  mesh.trans=place
  levels=[(-77,-10,19,29,19),(-68,-9,20,34,22),(-57,-7,23,38,24),(-46,-6,26,40,24),(-33,-4,29,43,22),(-22,-2,31,45,20),(-12,-1,32,45,18),(-1,0,34,45,16),(6,0,33,44,16),(13,1,30,40,13),(18,0,26,36,8)]
  def back(j,u,r=0):
   x,y,z,w,h=levels[j];v=sp(cos(u),.74);a=sp(sin(u),.77);yy=y+(w+r)*v
   roll=(2.3*cos((yy-11)*.287)*gauss(x-1,17)+.98*sin(5*u+j*.69)+1.32*cos(u*8+.023*x))
   return V((x-6.3*max(0,-v)**2,yy,z+a*(h+r+roll)-1.8*v*v))
  skin([[back(j,tau*k/32) for k in range(32)] for j in range(11)],3,b)
  panel=[[back(j,.32+2.50*k/18,1.95) for k in range(19)] for j in range(2,10)]
  skin(panel,10,b,False,False)
  line=panel[0]+[r[-1] for r in panel[1:]]+panel[-1][-2::-1]+[r[0] for r in panel[-2:0:-1]]
  sewn(line+[line[0]],b,1.1)
  for k in (6,9,12):
   tube([q[k] for q in panel[1:7]],[.31,.86,1.26,1.19,.81,.21],3,b,5)
  for k in range(0,len(line),2):
   q=line[k];tube([q+Z*.81,q.lerp(line[(k+1)%len(line)],.68)+Z*.81],.52,7,b,3)
  def wrapped(points,radii,thumb=False):
   path=curve(points);rad=curve([(r,0,0) for r in radii])
   rows=[]
   for j,q in enumerate(path):
    v=(path[min(j+1,len(path)-1)]-path[max(0,j-1)]).normalized()
    x=v.cross(Y).normalized();y=x.cross(v);ar=[]
    for k in range(14):
     u=tau*k/14;f=sp(cos(u),.85);g=sp(sin(u),.86)
     r=rad[j].x;wr=.44*sin(4*u+.91*j)+.34*cos(3*u-1.23*j)
     ar.append(q+y*(f*(r*.955+wr))+x*g*(r+wr+g*.53*sin(j*1.29)))
    rows.append(ar)
   digit(rows,b)
   for j in (4,6,10):
    sewn(rows[j][1:7],b,.53,8,4)
  for j,y in enumerate((33,11,-11,-31)):
   hh=(.5,2,0,-4)[j];tip=(1,4,0,-5)[j];r=(11.4,11.95,11.4,10.5)[j]
   path=[(-11,y,34),(5+hh,y,35),(22+hh,y,25),(29,y,6),(27,y,-13),(17,y-1,-24),(-2,y-2,-27),(-12-tip,y-2,-23),(-17-tip,y-2,-17)]
   wrapped(path,[r*.88,r*1.11,r,r*.98,r,r*.91,r*.93,r*.76,3])
  wrapped([(-67,3,20),(-52,17,16),(-38,29,9),(-36,36,-7),(-31,37,-24),(-19,33,-33),(-6,27,-38),(1,22,-39)],[19,21,18,15,14,13,10,3],True)
  def cuff(t,r,u):
   return origin+axis*(t+1.22*sin(3*u+t*.065))+(up*cos(u)*.91+sidevec*sin(u))*(r+.67*cos(5*u+t*.11)+.6*sin(7*u))
  rings=[[cuff(t,r,k*tau/32) for k in range(32)] for t,r in [(-17,30),(-11,37),(-6,39),(1,40),(11,41),(15,40),(24,39),(32,40),(38,41),(43,40),(44,34),(39,32)]]
  skin(rings,[3,8,10,10,8,10,10,10,8,3,8],b,False)
  for j in (2,4,8,9):sewn(rings[j]+[rings[j][0]],b,1.,3,5)
  tab=[[cuff(t,42.1,.03+k*.077) for k in range(13)] for t in (-6,-3,3,9,12)]
  skin(tab,8,b,False,False)
  for l in (0,4):sewn(tab[l],b,.65,7,4)
  n=(up*cos(.38)+sidevec*sin(.38)).normalized()
  stud(tab[2][5]+n*1.55,6.4,6,b,n,12)
  mesh.trans=lambda q:q
