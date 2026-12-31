"""All placement and motion values on this page are in UE ship space, cm."""
from shop import *
def new(key,n=1024):
 piece(key,size=n,place=False);t.local[key]=[]
def seat(key,p,group='fixed',yaw=0,pitch=0,roll=0,scale=(1,1,1)):
 put(key,ue(p),group,yaw,pitch,roll,scale)
 return len(t.rows)-1
def shape(p,d,yaw=0,pitch=0,roll=0,label='body'):
 t.local[t.part.key].append(dict(center=list(p),half=[v*.5 for v in d],yaw=yaw,pitch=pitch,roll=roll,label=label))
def track(group,lo,hi,delta=(0,0,0),turn=(0,0,0),stretch=(0,0,0),note=''):
 t.motion[group]=dict(interval=[lo,hi],translate=list(delta),addYawPitchRoll=list(turn),addScale=list(stretch),note=note)
def line(a,p,b,q,r,sag=0,endSag=None,kind='service'):
 t.lines.append(dict(a=a,localA=list(p),b=b,localB=list(q),radius=r,sag=[sag,sag if endSag==None else endSag],kind=kind))
def span(a,b,p,q,c,d,kind='curtain',mute=''):
 t.spans.append(dict(rows=[a,b],localABCD=[list(p),list(q),list(c),list(d)],kind=kind,disableWhen=mute))
def beamI(k,p,length,h,w):
 x,y,z=p
 box(k,p,(length,.26*w,h-6))
 for s in sides:box(k,(x,y,z+s*(h/2-2)),(length,w,4))
def housing(x,y,z,w=60,h=83):
 box(G,(x,y,z),(w,23,h),4,bevel=1.1)
 box(F,(x,y-12,z),(w-5,4,h-6),2)
 box(S,(x,y-15,z),(w-11,3,h-12),2,bevel=.55)
 for i in range(4):box(D,(x,y-17,z-h*.29+i*5),(w*.61,2,2))
 cyl(O,(x,y-17,z+h*.2),h*.118,3,'Y',16)
 cyl(IV,(x,y-19,z+h*.2),h*.093,1,'Y',16)
 beam(D,(x-3,y-20,z+h*.15),(x+3,y-20,z+h*.245),1.3,1.1)
 for s in sides:
  screw((x+s*(w/2-8),y-17,z-h/2+9),(x+s*(w/2-8),y-17,z+h/2-9),2,'Y',1.45,B)
def cleat(p,rad=11):
 x,y,z=p
 box(F,(x,y,z-8),(rad*3.5,rad*2.2,8),2)
 rim(B,p,rad,rad*.47,rad,'Y',16)
 cyl(D,p,rad*.45,rad*1.38,'Y')
def journal(p,r=18,ax='Y'):
 v=align(ax)@Z
 turned([F,D,B,D,H],p,[(-r*.52,r),(-r*.18,r),(-r*.17,.82*r),(r*.31,r*.82),(r*.32,r*.66),(.63*r,.66*r)],ax,20)
 circle(V(p)+v*(r*.62),r*.47,ax,6,r*.084,H)
def ibstay(a,b,w=24):
 a,b=V(a),V(b)
 beam(RED,a,b,w*.6,w)
 for s in sides:beam(RED,a+Y*s*w*.32,b+Y*s*w*.32,w*.16,w*1.32)
def foundations():
 # Old rails remain. The new saddle cheeks clamp four reinforced jack stations.
 new('Crosshead',2048)
 for s in sides:
  y=s*700
  box(F,(0,y,11),(148,81,22),8,bevel=2)
  box(G,(0,y,25),(124,74,10),6)
  for x in sides:
   panel(RED,[(x*57,27),(x*57,52),(x*40,139),(x*13,139),(x*13,27)],y,46)
   for u in sides:
    beam(F,(x*51,y+u*23,32),(x*32,y+u*23,138),7,28)
    screw((x*44,y+u*27,44),(x*31,y+u*27,126),4,'Y',3,P)
    nut((x*52,y+u*30,31),'Z',4,H,True)
  box(F,(0,y,142),(122,87,14),5)
  cyl(B,(0,y,82),10,105)
  for z in (39,106,122):cyl(F,(0,y,z),15,10)
  for x in sides:
   beam(RED,(x*29,y,44),(x*29,s*520,159),22,23)
   if s==1:box(RED,(x*29,0,173),(13,1480,50))
   for z in (152,197):box(F,(x*29,0,z),(28,1479,6)) if s==1 else None
  shape((0,y,75),(149,85,150))
  shape((0,s*608,98),(104,212,112),label='knee')
 for i in range(-7,8):
  box(RED,(0,i*99,173),(76,8,48))
  for s in sides:
   screw((s*36,i*99,162),(s*36,i*99,184),2,'X',2.9)
 shape((0,0,174),(88,1480,52))
 for x in (-1850,-1350,150,650):seat('Crosshead',(x,0,1277))
 new('Runway',2048)
 for y in (-134,134):
  beamI(RED,(0,y,49),500,98,43)
  for x in (-234,-125,0,125,234):
   box(RED,(x,y,50),(10,40,90))
   for s in sides:screw((x,y+s*20,16),(x,y+s*20,83),3,'Y',2.75,P)
  box(D,(0,y,102),(500,32,8));box(H,(0,y,110),(500,16,8))
  shape((0,y,57),(500,43,114))
 for x in (-190,0,190):
  box(RED,(x,0,45),(23,365,28))
  beam(F,(x,-141,46),(x,-271,109),13,20)
  shape((x,0,45),(25,365,29))
 for s in sides:beam(D,(s*200,129,34),(-s*180,-129,34),10,12)
 box(F,(0,-224,109),(500,112,10))
 for i in range(5):box(DK,(i*100-200,-224,115),(98,111,3),2)
 gate((-249,-276,116),(249,-276,116),105,143,False)
 shape((0,224,112),(500,112,13),label='walk');shape((0,276,169),(500,10,111),label='rail')
 for x in range(-2000,2001,500):seat('Runway',(x,490,1477))
 new('Buffer',1024)
 for y in (-134,134):
  box(F,(0,y,6),(68,57,12),5)
  panel(A,[(-32,12),(30,12),(29,65),(20,82),(-13,82)],y,44)
  box(SH,(30,y,46),(5,37,48),1)
  for s in sides:
   nut((21*s,y+18*s,13),'Z',3.5,H)
   cyl(D,(2,y+s*23,41),11,5,'Y');nut((2,y+s*26,41),'Y',6,B)
  cleat((2,y,91),9)
  shape((0,y,50),(70,58,101))
 for s in sides:seat('Buffer',(2212*s,490,1591),yaw=180 if s==1 else 0)
 new('Cantilever',2048)
 # Tapered fish belly below the otherwise unsupported forward sixteen metres.
 for s in sides:
  y=s*134
  panel(RED,[(0,0),(1520,0),(1510,-16),(40,-155),(0,-155)],y,12)
  beam(F,(0,y,-153),(1512,y,-13),30,11)
  for j in range(10):
   x=51+j*143;h=149-x*.092
   box(RED,(x,y,-h/2),(14,28,h),2)
   screw((x,y+15*s,-11),(x,y+15*s,-h+7),3,'Y',2.5,H)
  box(P,(0,y,-84),(20,32,156))
  beam(RED,(-472,y,-23),(0,y,-147),27,35)
  shape((755,y,-74),(1532,38,165))
  shape((-227,y,-82),(495,31,42),pitch=-14)
 seat('Cantilever',(695,490,1477))
 t.marks.update(railPlane=1277,crane=dict(H=400,travelX=[-1150,-50],park=[-600,0,1277],parkBTDPayout=[0,0,0,0]),walk=dict(X=[-2250,2250],Y=[661,758],Z=1593.5))

