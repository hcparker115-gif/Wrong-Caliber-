from rig3 import *
import motion3 as m
def guns():
 # Twin naval mounts on turntables. Only the fork rotates about the seat and the cradle elevates about its transverse axle.
 new('Crown',2048)
 turned([F,D,G,P,B,G,D],zero,[(0,101),(13,101),(14,96),(27,94),(31,99),(38,99),(43,91),(56,87)],'Z',40)
 circle((0,0,14),97,'Z',16,3,H)
 box(G,(-21,0,87),(125,144,77),19,bevel=4)
 for s in sides:
  y=s*60
  panel(G,[(-68,50),(66,50),(61,106),(37,145),(-30,145),(-68,110)],y,24)
  panel(F,[(-55,64),(51,64),(48,106),(30,135),(-21,135),(-55,107)],s*73,4)
  journal((9,s*77,101),26,Y*s)
  for x in (-37,35):nut((x,76*s,72),'Y',3,H)
  box(P,(-76,s*44,130),(26,20,9),3)
  box(F,(-81,s*35,85),(13,48,48),4)
  for i in range(5):box(H,(-90,s*35,70+i*7),(5,40,3))
 box(SH,(-16,0,133),(59,73,4),3)
 shape((0,0,72),(205,205,147))
 new('Twin',1024)
 cyl(D,zero,30,102,'Y',24)
 for s in sides:
  y=s*24
  turned([G,F,B,F,D,H,D,D,H,D,F],(0,y,0),[(0,20),(52,20),(59,17),(76,17),(86,13),(114,13),(121,11),(215,9),(217,12),(235,12),(240,10),(241,7)],'X',20)
  cyl(O,(242,y,0),6.7,2,'X',20)
  for x in (27,43,82,100,168):cyl(P,(x,y,0),22 if x<52 else 15 if x<114 else 11,6,'X',18)
  rod(H,(1,y,-22),(96,y,-22),6,12)
 shape((108,0,0),(276,104,61))
def mount(p,yaw,group='fixed',scale=1):
 a=seat('Crown',p,group,yaw,scale=[scale]*3);q=m.point(t.rows[a],[9,0,101])
 b=seat('Twin',q,group,yaw,12,scale=[scale]*3)
 t.marks.setdefault('trunnions',[]).append(dict(base=a,pivot=p,axis=[0,0,1],yaw=[yaw-14,yaw+14],elevator=b,offset=[9*scale,0,101*scale],localAxis=[0,1,0],pitch=[9,36],rest=12,order='keep at rest during deployment, rotate at lock then elevate'))
 return a,b
def lower(band=False):
 # Each knuckle is one copy, with its own lamp on the same bearing.
 new('Knuckle',1024)
 box(F,(-32,0,-84),(45,63,192),6,bevel=2)
 box(G,(-34,0,-143),(59,78,59),8,bevel=3)
 box(SH,(-3,0,-143),(6,62,32),2)
 for s in sides:
  box(RED,(-19,29*s,-17),(44,12,63),3)
  journal((0,35*s,0),19,Y*s)
  screw((-8,22*s,-115),(-8,22*s,-38),3,'X',3,H)
 cyl(H,zero,8,87,'Y',16)
 new('Cant',1024)
 box(F,(-94,0,0),(188,48,26),4,bevel=2)
 for s in sides:
  beam(RED,(-173,17*s,-68),(-21,17*s,-9),10,13)
  box(G,(-175,s*17,-36),(17,21,90),3)
  screw((-165,s*17,-61),(-165,s*17,-12),2,'X',3,H)
 new('Shutter',1024)
 box(D,(0,0,110),(19,28,215),3,bevel=2)
 cyl(P,zero,14,43,'Y',20)
 for s in sides:
  box(B,(s*10,0,113),(5,28,180),1)
  box(G,(s*13,0,111),(5,21,169),1)
  screw((s*16,0,39),(s*16,0,187),6,'X',2.4,H)
 for z in (23,188,202):
  box(F,(0,0,z),(37,45,11),3,bevel=1)
 box(IV,(0,0,218),(32,40,25),5,bevel=2)
 box(P,(0,0,236),(34,43,7),5)
 for s in sides:
  cyl(F,(0,s*16,110),3.5,153,'Z',8)
  cyl(B,(0,s*16,166),5,17)
 new('Head_Lens',256)
 box(L,(0,0,220),(35,44,12),4,bevel=2)
 new('GlazingRail',512)
 for z in (36,198):
  box(P,(0,-160,z),(13,280,10),2)
  box(H,(0,-160,z+5),(9,277,3))
  for y in (-32,-288):
   box(F,(0,y,z),(19,29,16),2)
   nut((11,y,z),'X',3,B)
  shape((0,160,z),(20,306,16))
 yy=2090 if band else 1770
 # Walk clockwise from the starboard quarter. A gap over the train, pad and gate has no metal across it.
 runs=[([(-2240+i*320,yy,668) for i in range(15)],90),
 ([(2560,1440-i*320,668) for i in range(10)],0),
 ([(2240-i*320,-yy,668) for i in range(15)],-90),
 ([(-2560,640+i*320,668) for i in range(3)],180)]
 chain=[];t.marks['postRuns']=[]
 for coords,yaw in runs:
  g='swing'+str(yaw);a=[]
  for i,p in enumerate(coords):
   anchor=seat('Knuckle',p,yaw=yaw)
   reach=yy-1583 if abs(yaw)==90 else 185
   seat('Cant',m.point(t.rows[anchor],(-38,0,-183)),yaw=yaw,scale=[(reach-38)/175,1,1])
   ids=[seat('Shutter',p,g,yaw,-172),seat('Head_Lens',p,g,yaw,-172)]
   if i:ids.append(seat('GlazingRail',p,g,yaw,-172))
   a.append(ids[1]);chain.append((ids[1],yaw,p))
   t.marks.setdefault('hinges',[]).append(dict(rows=ids,pivot=p,axis=m.point(dict(t.rows[anchor],position=zero),(0,1,0)),pitch=[-172,-24],order=1,group=g))
  track(g,0,.38 if band else 1,turn=(0,148,0))
  t.marks['postRuns'].append(a)
 # Mitre heads move along corner bisectors. The return screens pass outside the tub casting.
 corners=[]
 for sx,sy in [(1,1),(1,-1),(-1,-1),(-1,1)]:
  p=[2560*sx,yy*sy,668];q=[2380*sx,1584*sy,668]
  yaw=degrees(atan2(p[1]-q[1],p[0]-q[0]));length=hypot(p[0]-q[0],p[1]-q[1])
  anchor=seat('Knuckle',p,yaw=yaw)
  seat('Cant',m.point(t.rows[anchor],(-38,0,-183)),yaw=yaw,scale=[(length-38)/175,1,1])
  ids=[seat(k,p,'corners',yaw,-172) for k in ('Shutter','Head_Lens')]
  t.marks['hinges'].append(dict(rows=ids,pivot=p,axis=m.point(dict(t.rows[anchor],position=zero),(0,1,0)),pitch=[-172,-24],order=1,group='corners'))
  corners.append((ids[1],yaw,p))
 track('corners',0,.38 if band else 1,turn=(0,148,0))
 for j,c in zip([43,40,25,15],reversed(corners)):chain.insert(j,c)
 for i,(a,yaw,p) in enumerate(chain):
  b,j,q=chain[(i+1)%len(chain)];stern=p[0]==q[0]==-2560 and p[1]<0 and q[1]>0
  span(a,b,(0,0,220),(0,0,220),(0,0,33),(0,0,33),'stern bypass' if stern else 'mitre' if yaw!=j else 'glazing','courier, garage, boarding, train' if stern else '')
 return chain
def shutters():
 lower();guns()
 new('TurretSeat',1024)
 turned([D,RED,G,F,B],zero,[(0,93),(26,93),(42,74),(192,74),(207,109),(227,109)],'Z',36)
 for j in range(12):
  a=j*tau/12;v=V((cos(a),sin(a),0))
  box(P,v*74+Z*118,(11,10,164),2,rot('Z',30*j))
  nut(v*98+Z*228,'Z',4,H,True)
 rim(IV,(0,0,125),78,72,28,'Z',36)
 for x in sides:
  for y in sides:
   p=[2359*x,1559*y,634];seat('TurretSeat',p)
   mount([*p[:2],861],degrees(atan2(y,x)))

def bandstand():
 chain=lower(True);guns()
 new('Trestle',2048)
 box(F,(0,0,25),(202,201,50),15,bevel=4)
 for x in sides:
  for y in sides:
   box(G,(x*69,y*64,358),(39,38,640),4)
   for z in (72,301,537,663):
    box(F,(x*69,y*64,z),(47,46,24),4)
    nut((x*69,y*88,z),'Y',5,P)
   beam(G,(x*69,y*64,523),(x*135,y*73,672),20,20)
  for j in range(3):
   z=54+201*j
   for s in sides:
    beam(P,(-63,65*x+s*7,z),(63,65*x+s*7,z+201),9,12) if s==1 else beam(P,(63,65*x+s*7,z),(-63,65*x+s*7,z+201),9,12)
    beam(F,(69*x+s*7,s*60,z),(69*x+s*7,-s*60,z+201),9,11)
   box(F,(0,x*65,z),(155,14,15))
   cyl(B,(0,x*78,z+100),14,10,'Y',12);nut((0,x*85,z+100),'Y',6,H)
 box(RED,(0,0,674),(290,185,18),5)
 for x in sides:
  box(F,(x*95,144,34),(34,326,30),4)
  beam(RED,(x*95,252,22),(x*95,60,192),18,22)
  box(F,(x*95,295,-21),(54,23,138),4)
  screw((x*95,282,-62),(x*95,282,10),3,'Y',5,H)
 shape((0,0,342),(290,202,684));shape((0,-173,21),(251,291,84))
 new('Lift',1024)
 for x in sides:
  for y in sides:
   cyl(H,(x*69,y*64,-355),14,683,'Z',12)
   cyl(B,(x*69,y*64,-130),19,120)
   beam(F,(x*69,y*64,-100),(x*155,y*85,-22),24,24)
 box(F,(0,0,-44),(336,204,36),8)
 for y in sides:
  box(RED,(0,y*103,-44),(332,7,26),2)
  screw((-149,y*108,-44),(149,y*108,-44),9,'Y',3)
 new('Promenade',2048)
 box(F,(0,0,-13),(320,247,24),3)
 for i in range(8):
  box(DK,(-140+i*40,0,-1),(39,241,2),1)
 for s in sides:
  beamI(RED,(0,s*113,-35),320,48,19)
  box(P,(0,s*124,-16),(320,8,15))
  screw((-145,s*129,-16),(145,s*129,-16),6,'Y',2,H)
  beam(F,(-143,99*s,-32),(144,-99*s,-32),12,15)
 gate((-159,118,0),(159,118,0),105,116,False)
 for x in (-111,111):
  cyl(P,(x,-124,0),11,54,'X',16)
  cyl(H,(x,-124,0),7,65,'X')
 shape((0,0,-29),(320,258,60),label='walk')
 shape((0,-118,55),(320,11,110),label='rail')
 new('Wing',1024)
 box(G,(0,-45,-8),(316,90,16),4)
 for x in (-119,-40,40,119):
  box('deck3',(x,-45,1),(76,86,2),2)
  beam(F,(x,0,-40),(x,-85,-9),9,11)
 for x in (-149,-73,73,149):cyl(B,(x,0,0),10,18,'X',16)
 gate((-153,-85,0),(153,-85,0),100,110,False)
 box(IV,(0,-83,-19),(305,23,32),5,bevel=2)
 shape((0,45,-12),(319,94,47),label='apron')
 shape((0,85,50),(315,14,106),label='rail')
 new('Cornice_Lens',512);box(L,(0,-85,-29),(310,25,8),2)
 new('Drum',2048)
 # D-shaped bow boxes with a straight sill against the promenade.
 def pts(r,z):return [(r*cos(j*pi/32),r*sin(j*pi/32),z) for j in range(-16,17)]
 loft([F,G,B,DK],[pts(192,-105),pts(218,-78),pts(218,-29),pts(225,-25),pts(225,0)])
 for j in range(-8,8):
  a=j*pi/16;b=a+pi/16
  p=V((218*cos(a),218*sin(a),0));q=V((218*cos(b),218*sin(b),0))
  for z in (11,53,106):rod(A if z>11 else P,p+Z*z,q+Z*z,3.5,8)
  rod(A,p,p+Z*106,3,8)
  box(P,p-Z*48,(14,18,69),3,rot('Z',j*11.25))
  nut(p+Z*7,'Z',5,H)
  beam(F,p*.78-Z*96,p-Z*65,12,12)
 rod(A,(0,218,0),(0,218,106),3,8)
 turned([F,RED,G,B],(103,0,0),[(0,92),(15,92),(18,84),(35,84),(41,91)],'Z',32)
 shape((112,0,-51),(225,451,108),label='end station')
 for j in range(-8,8):
  a=(j+.5)*pi/16;shape((217*cos(a),217*sin(a),52),(51,11,112),yaw=90-degrees(a),label='rail')
 new('Lace',1024)
 # Inner cage extends through the open middle of the lower lattice.
 for s in sides:
  for z in range(-650,-100,139):
   for j in sides:
    beam(G,(j*48,s*41,z),(-j*48,s*41,z+139),11,14)
   box(P,(0,s*41,z),(117,14,13))
   cyl(F,(0,s*48,z+69),16,9,'Y',16)
   nut((0,s*54,z+69),'Y',7,H)
  for f in sides:box(P,(s*47,f*41,-356),(13,11,587))
  beam(RED,(s*50,0,-235),(s*146,0,-56),24,21)
 for s in sides:
  g='rise';dy=1870*s;yaw=0 if s==1 else 180
  for x in (-1760,-800,800,1760):
   seat('Trestle',(x,dy,336),yaw=yaw)
   seat('Lift',(x,dy,1090),g,yaw);seat('Lace',(x,dy,1090),g,yaw)
  for sign in sides:
   seat('Drum',(1920*sign,dy,1090),g,0 if sign==1 else 180)
   mount([2023*sign,dy,1131],0 if sign==1 else 180,g,.9)
  for i in range(12):
   x=(-1760+i*320)*s
   seat('Promenade',(x,dy,1090),g,yaw)
   p=[x,1994*s,1090]
   ids=[seat(k,p,'wing',yaw,0,84) for k in ('Wing','Cornice_Lens')]
   t.marks.setdefault('hinges',[]).append(dict(rows=ids,pivot=p,axis=[s,0,0],roll=[84,0],order=3,group='wing',parent='rise'))
   # Between the overhead lamps and lower post heads the drape is made at runtime.
   a=next(r for r,j,c in chain if c[0]==x-160*s and c[1]==2090*s)
   b=next(r for r,j,c in chain if c[0]==x+160*s and c[1]==2090*s)
   t.marks.setdefault('drops',[]).append([ids[-1],a,b])
 track('rise',.38,.84,(0,0,593))
 track('wing',.84,1,turn=(0,0,-84),note='inherit rise translation first')
 for c,a,b in t.marks['drops']:
  span(c,c,(-160,85,-29),(160,85,-29),(160,85,-29),(-160,85,-29),'upper drop')
  t.spans[-1].update(corners=[c,c,b,a],localABCD=[[-160,85,-29],[160,85,-29],[0,0,220],[0,0,220]])


def harbour():
 guns()
 new('Island',2048)
 # First lift the outer girdle, then break it into plate bays between rib castings.
 turned([F,G,P,G,D,G,B,G,F,D,RED,F,P,DK],zero,[(-593,214),(-548,276),(-542,278),(-487,316),(-467,320),(-403,337),(-380,347),(-371,347),(-302,354),(-266,362),(-239,362),(-217,329),(-28,329),(-21,420),(0,420)],'Z',56)
 for j in range(20):
  a=j*pi/10;r=rot('Z',18*j)
  def loc(x,y,z):return r@V((x,y,z))
  box(G,loc(336,0,-130),(27,91,178),8,r,bevel=3)
  box(F,loc(351,0,-134),(9,70,120),3,r)
  box(S if j%4 else RED,loc(356,0,-134),(6,61,106),3,r)
  for z in (-172,-99):
   nut(loc(361,0,z),loc(1,0,0),4,H)
  beam(P,loc(345,44,-233),loc(412,44,-22),13,21)
  beam(RED,loc(277,17,-535),loc(351,17,-273),15,25)
  box(F,loc(338,0,-357),(29,67,41),4,r)
  box(SH if j%4==0 else P,loc(419,0,-14),(8,94,21),1,r)
  if j%5==1:
   rail(B,[loc(295,0,-520),loc(378,0,-520),loc(378,0,-291),loc(345,0,-291)],15)
   for z in (-487,-331):cyl(P,loc(378,0,z),21,11,'Z',12)
 rim(P,(0,0,1),415,390,2,'Z',64)
 rim(A,(0,0,1),278,272,2,'Z',64)
 for j in range(32):
  a=j*tau/32
  beam(F,(282*cos(a),282*sin(a),1),(388*cos(a),388*sin(a),1),2,2)
  nut((401*cos(a),401*sin(a),2),'Z',3,H)
 # conservative 12-sided collision on the lower shell, accurate walk cap
 for j in range(12):
  a=j*pi/12
  shape((0,0,-303),(716,91,570),yaw=15*j)
  shape((0,0,-11),(836,111,22),yaw=15*j,label='walk')
 new('Rampart',2048)
 for i in range(-18,18):
  a=i*pi/20;b=(i+1)*pi/20
  p=V((408*cos(a),408*sin(a),0));q=V((408*cos(b),408*sin(b),0))
  for z in (10,49,108):rod(A if z>10 else F,p+Z*z,q+Z*z,3.8,8)
  rod(A,p,p+Z*108,3.3,6)
  if i%3==0:box(F,p+Z*5,(13,13,10),2)
  shape(ue((p+q)/2+Z*54),(68,10,114),yaw=-degrees((a+b)/2)-90,label='rail')
 rod(A,q,q+Z*108,3.3,6)
 for s in sides:
  gate((-388,s*126,0),(-417,85*s,0),108,100,False)
  shape((-403,s*105,54),(58,10,112),yaw=s*55,label='rail')
 new('Keep',2048)
 turned([F,B,G,IV,P,G,D,G,P,DK],zero,[(0,241),(19,241),(28,230),(96,230),(115,226),(120,226),(168,215),(185,215),(210,223),(220,223),(231,213)],'Z',40)
 for j in range(16):
  r=rot('Z',22.5*j);p=r@V((219,0,141))
  box('lens16',p,(13,76,57),3,r)
  box(P,p+r@V((4,43,0)),(22,8,98),2,r)
  box(G,r@V((231,0,56)),(8,78,59),3,r)
  for z in (32,83):nut(r@V((238,0,z)),r@X,3,H)
  if j%4==2:
   rail(B,[r@V((221,0,65)),r@V((254,0,65)),r@V((254,0,182)),r@V((211,0,182))],9)
   cyl(F,r@V((254,0,91)),13,8)
 for j in range(6):shape((0,0,115),(500,134,232),yaw=30*j)
 new('Shoes',2048)
 turned([H,D,P,G,F,B,G,D,F],zero,[(-790,202),(-770,207),(-750,200),(-741,187),(-684,187),(-678,192),(-636,191),(-620,173),(-388,173),(-359,181)],'Z',40)
 for i in range(8):
  r=rot('Z',i*45)
  cyl(H,r@V((211,0,-559)),18,365,'Z',12)
  cyl(F,r@V((211,0,-690)),26,76,'Z',12)
  box(F,r@V((207,0,-768)),(84,99,44),9,r,bevel=4)
  nut(r@V((236,0,-745)),'Z',6,P)
 new('Shoe_Lens',512)
 for z,r in [(-714,193),(-676,196),(-626,188)]:rim(L,(0,0,z),r,r-10,12,'Z',40)
 new('Beacon',1024)
 for s in sides:
  y=s*334
  box(F,(0,y,17),(62,65,34),7)
  box(G,(0,y,155),(33,39,284),4,bevel=2)
  for z in (50,201,280):box(P,(0,y,z),(49,51,14),5)
  turned([G,IV,B,P,B],(0,y,270),[(0,23),(28,25),(33,29),(41,29),(94,29),(104,21)],'Z',20)
  for i in range(4):
   a=i*pi/2;rod(F,(30*cos(a),y+30*sin(a),302),(30*cos(a),y+30*sin(a),366),3.1,8)
  shape((0,y,187),(68,68,376))
 new('Head_Lens',512)
 for s in sides:cyl(L,(0,s*334,337),31,51,'Z',20)
 new('Bascule',2048)
 for i in range(22):
  box(DK if i%5 else 'deck3',((i+.5)*50,0,-8),(49,152,13),2)
  for s in sides:
   nut(((i+.5)*50,60*s,-1),'Z',2.2,H)
   if i%4==0:box(SH,((i+.5)*50,68*s,0),(44,10,2))
 for s in sides:
  y=82*s
  beamI(RED,(550,y,0),1091,26,24)
  beamI(RED,(550,y,100),1038,22,20)
  rod(A,(23,y,117),(1077,y,117),4,8)
  for i in range(10):
   x=i*104+30
   a=(x,y,9 if i%2 else 96);b=(x+104,y,96 if i%2 else 9)
   beam(RED,a,b,14,18)
   box(F,(x,y,53),(9,12,98))
   box(RED,(x,y,a[2]),(32,21,28),2)
   screw((x-8,y+11*s,a[2]),(x+8,y+11*s,a[2]),2,'Y',2.5,H)
   if i%2==0:box(F,(x,0,-14),(11,161,7))
  beam(RED,(1070,y,10),(1070,y,100),14,18)
  for x in (0,1100):
   journal((x,96*s,0),19,Y*s)
   beam(A,(x,y,0),(x+.03*(550-x),y,117),8,8)
  shape((550,y,53),(1100,28,144),label='guard')
 shape((550,0,-8),(1100,149,16),label='walk')
 new('Landing',1024)
 box(DK,(-409,0,-7),(33,163,14),3)
 box(SH,(-418,0,.1),(8,147,2))
 for s in sides:
  box(F,(-411,s*75,-21),(55,15,31),3)
  cyl(B,(-420,s*80,0),19,23,'Y',18)
 new('GateRail',512)
 gate((-390,-125,0),(-390,125,0),109,130,False)
 box(F,(-383,0,-199),(142,164,96),10,bevel=4)
 box(P,(-444,0,-200),(26,172,109),4)
 for s in sides:beam(RED,(-425,58*s,-203),(-338,58*s,-34),23,21)
 shape((-383,0,-198),(150,177,120),label='keeper')
 shape((-390,0,54),(14,260,113),label='rail')
 new('Mooring',1024)
 for s in sides:
  beamI(RED,(166,44*s,-12),332,39,21)
  beam(P,(0,44*s,-73),(277,44*s,-15),15,18)
  journal((310,60*s,0),29,Y*s)
 box(G,(308,0,0),(52,151,83),5,bevel=3)
 box(SH,(306,0,44),(46,144,6))
 new('Porch',2048)
 box(DK,(0,0,-14),(195,307,28),6)
 for x in sides:
  y0=281
  box(RED,(x*76,81,-203),(23,26,362))
  beam(RED,(x*76,83,-303),(x*76,-135,-32),18,25)
  box(F,(x*76,87,-376),(40,66,35),4)
  box(SH,(x*76,65,-319),(19,8,46))
  gate((x*93,145,0),(x*93,-38,0),105,133,False)
  shape((x*93,-53,53),(11,187,110),label='rail')
  shape((x*76,-77,-196),(42,66,394),label='knee')
 shape((0,0,-14),(195,307,28),label='walk')
 new('Rungs',512)
 ladder(0,0,0,189,73)
 new('RemoteLatch',1024)
 box(F,(0,0,0),(177,187,79),7,bevel=3)
 for s in sides:
  box(G,(s*54,0,120),(44,98,248),6)
  journal((s*54,-57,214),31,-Y)
  beam(RED,(s*54,0,182),(s*54,197,11),21,25)
  box(F,(s*54,162,49),(44,96,27),5)
 housing(0,-61,106,57,73)
 # Port bow, starboard bow (gate), starboard quarter, port quarter.
 forts=[];t.marks['forts']=forts
 for ix,(sx,sy) in enumerate([(1,-1),(1,1),(-1,1),(-1,-1)]):
  d=[.6*sx,.8*sy];yaw=degrees(atan2(d[1],d[0]));origin=[2000*sx,1740*sy,790]
  b=dict(origin=origin,dir=d,closedReach=306,halfLength=1100,bridged=ix!=1,fortRows=[],shoes=[],heading=yaw);forts.append(b)
  if ix!=1:
   seat('Porch',(1964*sx,1625*sy,790),yaw=0 if sy==1 else 180)
   for k in range(2):
    g='ladder'+str(k)
    a=seat('Rungs',(1964*sx,(1459+k*9)*sy,601),g,90)
    if k and ix==0:track(g,.92,1,(0,0,-181))
   b.update(first=seat('Bascule',origin,'root'+str(ix),yaw),second=seat('Bascule',origin,'elbow'+str(ix),yaw))
   ang=degrees(acos(306/2200))
   t.marks.setdefault('hinges',[]).extend([dict(row=b['first'],pivot=origin,axis=[-d[1],d[0],0],pitch=[ang,0],order=2),dict(row=b['second'],parent=b['first'],localPivot=[1100,0,0],localAxis=[0,1,0],relativePitch=[-2*ang,0],order=2)])
  else:
   seat('RemoteLatch',(2000,1680,398))
   seat('Mooring',(2000,1720,585),yaw=yaw)
  start=len(t.rows)
  for k in ('Island','Rampart','Keep','Shoes','Shoe_Lens','Beacon','Head_Lens'):
   a=seat(k,zero,'island'+str(ix),yaw)
   if 'Shoe' in k:b['shoes'].append(a)
   if k=='Head_Lens':b['head']=a
  seat('Landing' if ix!=1 else 'GateRail',zero,'island'+str(ix),yaw)
  b['fortRows']=list(range(start,len(t.rows)))
  b['guns']=[]
  for j in range(3):
   a=radians(yaw)+tau*j/3
   b['guns'].extend(mount([cos(a)*126,sin(a)*126,231],degrees(a),'island'+str(ix),.78))
  b['offsets']={str(i):t.rows[i]['position'] for i in b['guns']}
 for i,b in enumerate(forts):
  c=forts[(i+1)%4]
  span(b['head'],c['head'],(0,334,337),(0,-334,337),(0,-334,-455),(0,334,-455),'catenary','gate open' if i==0 else '')
  t.spans[-1].update(midSag=215)
 t.marks.update(gate=dict(island=1,after=1,translate=[0,560,0],muteSpan=0),walk='Access by folding rungs only after pins seat. Bridge X 0..1100, |Y| <= 66, Z=0. Fort annulus R 269..392 except beacon pads. No crew on the gate.')

