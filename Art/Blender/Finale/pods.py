"""F5 active hardware. Datum on lower face of transverse beam at Z 348.45."""
from shop import *
def line(kind,r,start,end,via=(),**kw):
 t.lines.append(dict(kind=kind,radius=r,start=ue(start),end=ue(end),via=[ue(x) for x in via],**kw))
def ell(k,p,profile,n=36,aspect=.91,closed=False):
 a=len(t.part.vertices);turned(k,p,profile,'Z',n,closed)
 for q in t.part.vertices[a:]:q.y=p[1]+(q.y-p[1])*aspect
def feet(w,dx):
 # Inner channel hanger picks up the 22.8 cm wide transverse bearer.
 box(F,(0,0,-4),(22,228,8),2)
 for j in sides:
  box(G,(0,j*71,-12),(w,35,15),4)
  box(S,(0,j*71,-20),(w-5,37,5),2)
  for s in sides:
   box(RED,(dx*s,j*71,-27),(22,36,18),3)
   nut((dx*s,j*90,-26),'Y',4.4,P)
def pins(dx,z=-38):
 for s in sides:
  cyl(F,(s*dx,0,z),16,148,'Y',14)
  for j in sides:
   cyl(B,(s*dx,j*78,z),17,16,'Y',14)
   cyl(RED,(s*dx,j*89,z),21,12,'Y',14)
   nut((s*dx,j*96,z),'Y',8,P)
def pinlight(dx,z=-38):
 for s in sides:
  for j in sides:cyl(L,(s*dx,j*81,z),18,2,'Y',14)
def gauges(dx):
 # Two live witness pins. Zero lies on the lower ferrule so local Z scale changes only extension.
 for s in sides:
  box(G,(s*dx,91,-12),(14,31,12),1)
  cyl(B,(s*dx,102,-18),6,6,'Z',10)
 for s,k in zip(sides,('L','R')):
  piece('Pin'+k+'_Lens',(s*dx,102,-20),256,'witness')
  cyl(L,(0,0,-4),2.45,8,'Z',10)
def churn():
 piece('Vessel',size=2048)
 feet(299,129)
 pins(129)
 ell([G,F,G,G,G,G,G,B,G,F],zero,[(-219,132),(-209,136),(-188,136),(-177,131),(-105,131),(-87,130),(-69,116),(-55,93),(-53,78),(-33,72),(-20,72)],36,.89)
 ell(B,zero,[(-216,136),(-211,139),(-190,139),(-186,135),(-186,131),(-216,131)],36,.89,True)
 for z,r in [(-30,81),(-98,132),(-182,133),(-219,135)]:ell(P,zero,[(z,r),(z+3,r)],36,.89)
 for i in range(18):
  a=tau*i/18
  v=V((cos(a),sin(a)*.89,0))
  nut(v*139-Z*201,v,4.4,B)
  nut(v*76-Z*25,'Z',3.2,H)
 for s in sides:
  # Rigid brazed relief pipe. The four flexible pressure lines are runtime curves.
  rail(B,[(s*74,0,-55),(s*74,0,-24),(s*105,0,-24),(s*105,0,-61),(s*99,0,-68)],6)
  for x,z in [(74,-40),(105,-48)]:cyl(B,(s*x,0,z),9,9,'Z',12)
  for j in sides:
   n=V((s*.65,j*.76,0));c=V((s*86,j*86,-136));d=V((.76,-j*s*.65,0))
   rail(P,[c-d*20-n*4,c-d*20+n*7+Z*18,c+d*20+n*7+Z*18,c+d*20-n*4],3)
   for v in sides:cyl(B,c+d*20*v,6,12,n,7)
   x=s*25
   box(B,(x,116*j,-161),(22,9,18),2)
   cyl(F,(x,123*j,-161),6,9,'Y',10)
   cyl(F,(x,62*j,-38),6,12,'Y',10)
   box(B,(x,123*j,-105),(17,6,8),1)
   line('pressure hose',4.9,(x,j*68,-38),(x,j*127,-161),[(x,j*99,-58),(x,j*120,-82),(x,j*123,-106),(x,j*128,-150)])
 gauges(129)
 piece('Pins_Lens',size=256,group='pins');pinlight(129)
 for i,(z,r,ext) in enumerate([(-198,121,20),(-235,94,40),(-269,65,65)]):
  k='Skirt'+str(i+1);group=k.lower()
  piece(k,(0,0,z),1024,group)
  e=46 if i<2 else 26
  ell([IV,IV,IV,B,IV,IV,D],zero,[(28,r-3),(14,r),(4-e,r-7),(-e+2,r-9),(-e,r-10),(-e,r-18),(27,r-18)],32,.89,True)
  piece(k+'_Lens',(0,0,z),256,group)
  ell(L,zero,[(-e+1,r-9.5),(-e-2,r-11),(-e-2,r-17),(-e+1,r-18)],32,.89,True)
  t.motion[group]=dict(axis=[0,0,-1],travel=ext)
 t.motion['heave']=65
def jack():
 r=333;h0=177;h1=222
 a=sqrt(r*r-h0*h0)/2
 piece('Ways',size=2048)
 feet(372,164)
 for s in sides:
  box(G,(0,63*s,-31),(361,14,19),3)
  box(P,(0,63*s,-42),(354,18,6),2)
  box(F,(0,63*s,-24),(369,18,5),1)
  box(B,(s*73,0,-26),(20,119,12),1)
  for j in sides:
   box(G,(s*73,j*80,-34),(17,21,16),2)
   rim(B,(s*73,j*87,-46),9,5,7,'Y',14)
  line('upper chain',2.1,(-73,s*87,-51),(73,s*87,-51),[(0,s*87,-87)],linkPitch=10,restLength=167)
  line('lower chain',2.1,(-a*.64,s*88,-54-.82*h0),(a*.64,s*88,-54-.82*h0),[(0,s*88,-54-.82*h0-19.7)],linkPitch=10,anchorRule='X=+/-0.64a, Y fixed, Z=-54-.82h. Midpoint sag from chain length.',restLength=186)
 gauges(164)
 piece('Crown_Lens',size=256,group='pins')
 for j in sides:box(L,(0,j*71,-32),(323,1.2,1.6))
 for s,k in zip(sides,['Port','Starboard']):
  y=s*23
  piece('Arm'+k,(s*a,y,-54),2048,'arms')
  # Full length X bar centred on its upper pin. Right arm points towards negative X.
  t.rows[-1]['pitch']=s*degrees(asin(h0/r))
  d=-s
  panel(RED,[(d*x,z) for x,z in [(-14,-10),(0,-21),(146,-21),(161,-30),(173,-30),(191,-21),(r,-21),(r+14,-9),(r+14,9),(r,21),(191,21),(173,30),(161,30),(146,21),(0,21),(-14,10)]],0,29)
  for j in sides:
   for u in sides:box(RED,(d*r*.5,j*15,18*u),(r-6,7,6),1)
   for x in (r*.25,r*.75):
    box('oxide',(d*x,j*14.6,0),(91,2,24),5)
    screw((d*(x-40),j*16,0),(d*(x+40),j*16,0),2,'Y',2.9,P)
  for x in (0,r):
   cyl(RED,(x*d,0,0),24,40,'Y',22)
   cyl(B,(x*d,0,0),14,49,'Y',18)
   for j in sides:nut((x*d,j*26,0),'Y',6.2,H)
  # Axles run to both slider cheeks. The aft and forward arms pass on separate planes.
  for x in (0,r):cyl(P,(x*d,-y,0),10,131,'Y',14)
  cyl(B,(r*d*.82,-y,0),5,176,'Y',10)
  for side in sides:rim(B,(r*d*.82,side*88-y,0),8,4,5,'Y',12)
  piece('Slide'+k,(s*a,0,-54),1024,'slides')
  for j in sides:
   box(F,(0,j*62,1),(35,24,25),4)
   cyl(B,(0,j*66,0),14,41,'Y',16)
   cyl(RED,(0,j*87,0),18,11,'Y',16)
   nut((0,j*94,0),'Y',8,P)
  piece(k+'_Lens',(s*a,0,-54),256,'slides')
  for j in sides:cyl(L,(0,j*80,0),15,2,'Y',14)
  piece('Heel'+k,(-s*a,0,-54-h0),1024,'heels')
  for j in sides:
   panel(G,[(-27,-20),(27,-20),(18,12),(-18,12)],j*61,24)
   cyl(P,(0,j*65,0),13,43,'Y',16)
   nut((0,j*88,0),'Y',7,B)
 piece('Cross',(0,0,-54-h0/2),1024,'cross')
 cyl(F,zero,18,118,'Y',24)
 for s in sides:
  flange((0,55*s,0),Y*s,32,B,8);cyl(B,(0,62*s,0),18,11,'Y',20)
  for j in sides:rim(P,(j*33,s*56,0),7,4,5,'Y',12)
 piece('Shoe',(0,0,-54-h0),2048,'shoe')
 box(F,(0,0,-33),(380,209,26),14,bevel=2)
 box(CC,(0,0,-40),(371,205,24),14)
 box(G,(0,0,-53),(353,199,10),13,bevel=2)
 box(A,(0,0,-29),(381,211,10),15)
 for s in sides:
  box(G,(0,s*63,-19),(346,33,7),4)
  for x in (-112,0,112):
   box(G,(x,s*103,-40),(15,12,36),2)
   nut((x,s*109,-30),'Y',4,P)
  box(G,(115*s,0,-57),(18,211,6),2)
  for x in (-145,145):
   box(SH,(x,s*106,-29),(44,2,9))
   nut((x,s*108,-30),'Y',2.85,P)
 piece('Sole_Lens',(0,0,-54-h0),256,'shoe')
 for j in sides:box(L,(0,j*89,-58),(327,3,2))
 t.motion=dict(heave=45,armLength=r,h=[h0,h1],upperZ=-54,formula='h=177+45u. a=sqrt(333^2-h^2)/2. Sign s=-1 Port or +1 Starboard. Arm and Slide X=s*a, Z=-54. Arm pitch=s*asin(h/333) degrees. Heel X=-s*a. Heel and Shoe Z=-54-h. Cross Z=-54-h/2.')
def bag():
 piece('Frame',size=2048)
 feet(398,180);pins(180)
 box(G,(0,0,-46),(342,179,28),14,bevel=3)
 for j in sides:
  for z in (-34,-58):box(P,(0,j*88,z),(310,8,5),1.5)
  for x in (-118,0,118):
   box(G,(x,j*88,-48),(27,15,24),3)
   cyl(P,(x,j*96,-45),8,9,'Y',12)
   nut((x,j*101,-45),'Y',3.4,B)
   rim(B,(x,j*95,-56),11,6.6,6,'X',12)
  cyl(B,(77*j,0,-29),19,16,'Z',18)
  cyl(F,(77*j,0,-21),14,12,'Z',16)
  # The relay valve seats on a transverse brace between the two hanger rails.
  box(G,(110*j,0,-9),(19,136,13),3)
  for v in sides:nut((110*j,48*v,-2.5),'Z',3.4,P)
  cyl(G,(110*j,0,-8),15,16,'Z',18)
  line('air hose',10,(77*j,0,-15),(110*j,0,-16),[(77*j,25,-12),(110*j,25,-12)],corrugationPitch=3.3)
 gauges(180)
 piece('Pins_Lens',size=256,group='pins');pinlight(180)
 piece('Bladder',(0,0,-57),2048,'bag')
 # Tucked neck, deep bellows and a turned bottom seam. Surface and straps use the same parametric samples.
 levels=[(0,130,73),(10,138,84),(28,151,90),(57,174,103),(92,193,117),(125,204,125),(148,207,127),(156,207,127),(185,202,125),(211,189,116),(238,161,98),(250,142,85),(264,110,68),(276,63,38),(283,13,9)]
 def cloth(a,i,pad=0):
  z,w,d=levels[i]
  ripple=(7.6*exp(-z/66)+.58)*(sin(14*a+z*.024)+.48*sin(26*a-z*.03))+1.15*sin(7*a+z*.06)
  gather=exp(-((z-83)/56)**2)*2.6+exp(-((z-208)/35)**2)*2.3
  ripple+=gather*(sin(13*a+.043*z+sin(a*4))-.54*cos(24*a-.041*z))
  ripple-=4.25*exp(-((z-147-7*sin(5*a))/8)**2)
  ripple-=2.1*exp(-(sin(4*a)*6)**2)*sin(z*pi/283)
  z+=2.2*sin(a*4+.88)*sin(z*pi/283)
  return V(((w+pad+ripple)*cos(a),(d+pad+ripple)*sin(a),-z-pad*.4))
 n=64
 base=len(t.part.maps)
 loft(['canvas']*6+['flax']+['canvas']*7,[[cloth(tau*j/n,i) for j in range(n)] for i in range(len(levels))],roll=True)
 # One continuous fabric chart so the 14 courses do not repeat the same weathering.
 key=('canvas','roll',2,2);t.part.charts[key]=(4.3,1.47)
 for i in range(len(levels)-1):
  for q in range(n):
   v0=1-levels[i][0]/283;v1=1-levels[i+1][0]/283
   t.part.maps[base+i*n+q]=(key,[(q/n,v0),((q+1)/n,v0),((q+1)/n,v1),(q/n,v1)])
 from mathutils.bvhtree import BVHTree
 skin=BVHTree.FromPolygons(t.part.vertices,t.part.faces)
 # Turned horizontal welt. The woven bands pass over the joint.
 loft('flax',[[cloth(tau*k/n,6,r).lerp(cloth(tau*k/n,7,r),u) for k in range(n)] for u,r in ((.26,1.35),(.63,1.35),(.65,-1),(.25,-1))],closed=True,roll=True)
 for j in sides:
  for k in (-1,0,1):
   a=j*pi/2+k*pi/4
   pts=[]
   for i in range(1,13):
    w=10/levels[i][1]
    pts.append([cloth(a+s*w,i,r) for s,r in [(-1,-1),(1,-1),(1,3.4),(-1,3.4)]])
   # Meet the opposite strap at the underside, including the two off-centre gussets.
   last=pts[-1];x0=-j*k*77.8
   for u in (.18,.36,.54,.72,.88,1.):
    row=[]
    for l,q in enumerate(last):
     v=q.copy();v.x=(1-u)*q.x+u*(x0+j*(9 if l in (0,3) else -9))
     v.y=q.y*(1-u)
     hit,normal,index,length=skin.ray_cast(V((v.x,v.y,-335)),Z)
     assert hit is not None
     v.z=hit.z+(1.25 if l<2 else -2.4)
     row.append(v)
    pts.append(row)
   loft('webbing',pts)
   for i in range(1,len(pts)):
    idx=len(t.part.maps)-2-4*(len(pts)-i)+2
    st=('webbing','roll',2,4);t.part.charts[st]=(3.3,.28)
    v0=(i-1)/(len(pts)-1);v1=i/(len(pts)-1)
    t.part.maps[idx]=(st,[(v0,0),(v0,1),(v1,1),(v1,0)])
   end=cloth(a,1,2);start=V((-j*k*118,j*95,3))
   beam(B,start,end,7,7)
   p=cloth(a,3,5)
   for sign in sides:
    rod(B,cloth(a-.075,3+sign,5),cloth(a+.075,3+sign,5),2,6)
    rod(B,cloth(a+.075*sign,2,5),cloth(a+.075*sign,4,5),2,6)
  for shift,lo,hi in ((.43,4,6),(-.41,8,10)):
   a=j*pi/2+shift
   loft('patch',[[cloth(a+s*.122,i,r) for s,r in [(-1,-2),(1,-2),(1,3.4),(-1,3.4)]] for i in range(lo,hi+1)])
   st=('patch','plane',2,0);t.part.charts[st]=(1.32,1.38)
   for idx in range(2):
    t.part.maps[-8+4*idx]=(st,[(0,idx*.5),(1,idx*.5),(1,(idx+1)*.5),(0,(idx+1)*.5)])
   for i in (lo,hi):rod('thread',cloth(a-.116,i,4),cloth(a+.116,i,4),.69,5)
   for s in sides:pipe('thread',[cloth(a+s*.116,i,4) for i in range(lo,hi+1)],.64,5)
 piece('Seam_Lens',(0,0,-57),256,'bag')
 loft(L,[[cloth(a,10,r).lerp(cloth(a,11,r),u) for a in [tau*k/n for k in range(n)]] for u,r in ((.29,7),(.61,7),(.61,-1),(.29,-1))],closed=True,roll=True)
 t.rows[-1]['scale']=[1,1,.825];t.rows[-2]['scale']=[1,1,.825]
 t.motion=dict(heave=49.525,scaleZ=[.825,1],pivot=[0,0,-57],formula='Bladder and Seam_Lens scale together at fixed neck. Axial compression only. Scale Z=.825+.175u, brief impact .78.')

