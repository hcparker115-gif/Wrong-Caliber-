from shop import *
TIN='tin';ST='stone';GN='green'
def windows(x,y,z,w,h,panes=8):
 box(F,(x,y,z),(15,w+18,h+18));box(WL,(x-9,y,z),(6,w,h))
 if t.lod==2:return
 for s in sides:box(P,(x-12,y,z+s*h/2),(14,w+12,7))
 for i in range(panes+1):box(S,(x-14,y+w*(i/panes-.5),z),(9,6,h))
def swan(x,y,z,r=1):
 # Service lamp with spun shade, socket, cage and warm globe
 rail(F,[(x,y,z-155*r),(x,y,z+29*r),(x-57*r,y,z+29*r),(x-57*r,y,z)],3.2*r)
 if t.lod==2:return
 p=V((x-57*r,y,z))
 turned([F,F,B,D],p,[(a*r,b*r) for a,b in [(6,6),(-5,9),(-17,22),(-19,23),(-20,16)]],'Z',18)
 turned(WL,p,[(-19*r,12*r),(-29*r,12*r),(-37*r,8*r),(-39*r,3*r)],'Z',14)
 if not t.lod:
  for i in range(6):
   a=i*pi/3;q=V((cos(a),sin(a),0))*r
   pipe(F,[p+q*15-Z*19*r,p+q*14-Z*32*r,p+q*7-Z*40*r],.94*r,5)
  hoop(F,p-Z*31*r,14*r,1*r,'Z',16,4);cyl(F,p-Z*40*r,8*r,2*r,'Z',12)
  for v in (58,131):box(B,(x,y,z-v*r),(10*r,16*r,6*r))
def service(kind,x,y,z=960):
 # Standalone gallery. Approach from the west, leave a clear 176 cm gate in the outer rail.
 piece('Walk',(x,y,z),2048)
 box(CC,(-195,0,-z/2),(390,1350,z),9)
 solid('service pier',(x-195,y,z*.5),(390,1350,z))
 # Thin cast facing slabs with actual rebates and form ties at inspection distance.
 for i in range(8):
  yy=(i-3.5)*168
  for j in range(2):
   if abs(yy)<165:continue
   box(CC,(-1.7,yy,j*190+98),(4,166.5,188),1)
   if not t.lod:
    for s in sides:screw((-4,yy+s*67,j*190+26),(-4,yy+s*67,j*190+170),2,'X',2,F)
 for i in range(9):box(DK,(-192,(i-4)*150,1.2),(365,149,3),2)
 for j in sides:
  gate((-384,88*j,3),(-384,665*j,3),hit=False)
  solid('front rail',(x-384,y+j*376.5,z+58),(8,584,112))
  if kind!='shed':gate((-384,665*j,3),(-5,665*j,3),hit=False)
  if kind!='shed':solid('rail return',(x-194,y+j*665,z+58),(386,8,112))
  if kind=='shed':gate((-384,665*j,3),(-330,676*j,3),hit=False)
  for i in range(4):box(SH,(-391,j*(153+i*148),-15),(4,146,29))
  box(F,(-8,j*143,143),(22,22,286))
  box(S,(-21,j*142,144),(9,11,288))
  if not t.lod:
   screw((-26,j*142,20),(-26,j*142,265),9,'X',2.25,P,True)
   rail(P,[(-5,j*398,0),(-5,j*398,208),(-5,j*357,214),(-5,j*357,416)],3.1)
   for h0 in (38,103,178,290,363):box(F,(-8,j*(398 if h0<190 else 357),h0),(9,15,5))
  windows(-5,444*j,308,325,47)
 box(F,(-8,0,288),(28,311,23))
 box(P,(-24,0,296),(24,327,6))
 if kind=='brick':
  box(BR,(-5,0,137),(10,266,274))
  for i in range(4):box(ST,(-9,0,32+i*69),(9,258,4))
 else:
  box(G,(-7,0,138),(12,266,276))
  for j in sides:
   box(S,(-14,j*64,133),(5,120,245),4)
   for h0 in (42,160):box(G,(-20,j*64,h0),(8,112,10))
   if not t.lod:
    screw((-25,j*114,161),(-25,j*14,161),4,'X',2.35)
    rail(B,[(-18,j*15,101),(-31,j*15,101),(-31,j*15,129),(-18,j*15,129)],2.1)
  windows(-22,0,209,215,64,6)
 swan(-8,178,314)
 # The walk can be reached before the scrap drifts have built up.
 ladder(-416,0,-z+8,5,85)
 for side in sides:
  rail(A,[(-416,side*42.5,-38),(-416,side*42.5,115),(-382,side*79,115),(-382,side*79,4)],3.1)
  for v in range(5):rod(F,(-416,side*42.5,-48-v*207),(-387,side*42.5,-48-v*207),3.2,6)
  solid('ladder grip',(x-403,y+side*61,z+55),(43,42,115))
 solid('access ladder',(x-406,y,z*.5),(29,94,z))
 t.marks['ladderFoot']=ue((x-416,y,0));t.marks['ladderExit']=ue((x-316,y,z+3))
 t.marks['lamp']=ue((x-65,y+178,z+286))
 t.marks['entry']=ue((x-384,y,z+3));t.marks['walkTop']=z+3
 if t.lod<2:
  box(F,(-14,229,143),(29,70,102),3,bevel=1);box(G,(-30,229,143),(6,64,93),3)
  box(SH,(-34,229,169),(3,57,10))
  for j in sides:
   cyl(B,(-36,229+14*j,146),9,8,'X');cyl(IV,(-41,229+14*j,146),7,2,'X')
   beam(D,(-43,229+14*j,145),(-43,234+14*j,150),1,1)
   flange((-37,229+12*j,116),-X,7)
  rail(D,[(-9,299,5),(-9,299,111),(-9,258,111)],4)
  for i in range(7):
   box(D,(-11,-212,130+i*10),(22,85,8),1,rot('Y',-16))
  for i in range(3):
   h0=360+i*14
   rail(CU if i==1 else P,[(-6,-585,4),(-6,-585-i*13,h0),(-6,585+i*13,h0),(-6,585,5)],4)
  for j in range(9):box(F,(-8,(j-4)*128,375),(12,9,57))
 solid('door trim',(x-15,y,z+147),(30,312,294))
 solid('switch cabinet',(x-22,y+229,z+142),(44,73,109))
 if kind=='turn':
  # Old full-height turnstile, locked rotor
  for j in sides:box(F,(-118,j*96,129),(84,11,252),3)
  box(ST,(-116,0,262),(114,206,21),4)
  cyl(P,(-117,0,130),7,253,'Z',16)
  for i in range(10 if not t.lod else 4):
   for a in (0,120,240):
    p=V((-117,0,28+i*(21 if not t.lod else 54)));rod(H,p,p+rot('Z',a)@Y*84,2.35,8)
  solid('locked rotor',(x-117,y,z+138),(178,203,272))
def tower(x,y,z,w,d,ht,k=RED):
 box(k,(x,y,z+ht/2),(d,w,ht),12)
 for h0 in (z+17,z+ht-18):box(F,(x,y,h0),(d+33,w+37,36))
 if t.lod==2:return
 for j in range(6):
  q=y+(j/5-.5)*(w-40);box(k,(x-d/2-7,q,z+ht/2),(24,24,ht))
  if not t.lod:screw((x-d/2-20,q,z+30),(x-d/2-20,q,z+ht-38),9,'X',4.1,F)
def wheel():
 hub=(0,0,6200)
 piece('Piers',size=2048)
 block(CC,(0,0,475),(2700,13200,950),'gallery base',20)
 for s in sides:
  for j in range(6):
   y=s*(550+1100*j)
   box(ST,(0,y,992),(2698,1092,86),6)
   if j>0:windows(-1354,y,787,830,65)
  # Side towers straddle the moving channel. The inner wall is 215 cm from the rotating bucket ends.
  for a in sides:
   x=a*967
   prof=[(s*b,z) for b,z in [(3210,1035),(6270,1035),(5410,4720),(4560,4720)]]
   loft(RED,[[(x+v*382,b,z) for b,z in prof] for v in sides])
   solid('tower foot',(x,s*4740,1610),(764,2980,1150))
   for i in range(5):
    z=1130+846*i;y=s*(4820+42*i);w=2810-i*508
    box(F,(x,y,z),(807,w,47))
    if a==-1:
     windows(-1357,y,z+259,min(822,w*.65),69)
     if t.lod<2:
      box(D,(-1463,y,z),(246,w+72,39))
      gate((-1580,y-w/2,z+20),(-1580,y+w/2,z+20),step=206)
      if i<4:ladder(-1485,y+s*(w/2-100),z,z+936)
   for j in sides:
    beam(F,(x-381,s*(4780+j*1490),1075),(x-381,s*(4985+j*411),4700),45,48)
   box(S,(x,s*4980,4740),(850,1015,108))
   if a==-1:
    gate((-1364,s*4500,4794),(-1364,s*5462,4794));swan(-1377,s*4810,5104,1.65)
  # Feed mains and exterior buttresses
  for i in range(3):
   a=s*(5930+143*i)
   rail(G,[(-1421,a,24),(-1421,a,1420-i*151),(-1421,s*(4412+i*150),1420-i*151),(-1330,s*(4412+i*150),1420-i*151)],51)
   if t.lod<2:
    for z in (279,674,1003):flange((-1421,a,z),Z,66)
  solid('feed mains',(-1416,s*6073,631),(149,426,1262))
 solid('coping',(0,0,992),(2698,13200,86))
 block(CC,(-994,0,1206),(712,6360,346),'door headwall',9)
 for s in sides:
  windows(-1358,1720*s,1180,1725,84,18)
  gate((-1342,875*s,1379),(-1342,3040*s,1379))
 service('brick',-1350,0)
 piece('Hub',hub,1024,'rotor')
 cyl(F,zero,412,790,'X',48)
 for s in sides:
  flange((s*406,0,0),X*s,431,B,24)
  turned(B,zero,[(s*428,323),(s*540,308),(s*610,246),(s*650,116)],'X',36)
 for a in (0,120,240):
  d=rot('X',a)@(-Z)
  rod(G,d*310,d*4090,87,16)
  for u in (510,3890):cyl(F,d*u,133,220,d,18)
 piece('Pocket',size=2048,place=False)
 # Local top sector +Z. Radii include end corners. 30 pockets swept on one rigid rotor.
 def arc(k,r1,r2,x,width):
  loft(k,[[(x+v*width*.5,r*sin(a),r*cos(a)) for r,v in ((r1,-1),(r2,-1),(r2,1),(r1,1))] for a in [radians(-6+12*j/(5-t.lod*2)) for j in range(6-t.lod*2)]])
 arc(G,4000,4380,0,642)
 for j in sides:
  for q in (4020,4348):arc(P,q-24,q+24,328*j,34)
  box(G,(j*331,0,4201),(36,51,346))
  if t.lod<2:
   for z in (4080,4310):screw((j*350,-317,z),(j*350,317,z),7,'X',9,P)
 # Curved, open scoop. Mouth faces the rising side of the rim.
 profile=[(-308,4375),(-380,4630),(-327,4840),(-176,4930),(113,4978),(233,4974),(279,4943)]
 for j in sides:
  loft(IV,[[(x,y,z) for y,z in profile+[(329,4380)]] for x in (j*347,j*370)])
  rail(F,[(j*370,y,z) for y,z in profile],12)
 for i,((a,b),(c,d)) in enumerate(zip(profile,profile[1:])):
  loft(IV,[[(x,a,b),(x,c,d),(x,c+17,d-25),(x,a+17,b-25)] for x in (-349,349)])
 box(P,(0,281,4941),(752,42,45),5)
 box(F,(0,0,4972),(652,88,56),4)
 for s in sides:
  cyl(F,(s*370,0,4412),80,54,'X',20)
  flange((s*395,0,4412),s*X,65,B,8)
  if not t.lod:
   for y,z in profile:nut((s*373,y,z),'X',13,F)
 for i in range(30):put('Pocket',hub,'rotor',roll=12*i)
 piece('Lens',(0,0,1072),256,'arc')
 cyl(L,(0,0,5048),15,10096,'Z',16)
 box(L,(0,0,0),(705,450,18))
 drop((0,-4290,8750),(0,-7370,0),trajectory='outward stream in -Y, clear rotating rim before descent')
 t.motion={'rotor':{'pivot':ue(hub),'roll':'0..360. Add to every pocket and the hub. Negative roll lifts pockets on +UE Y.'}}

def hall():
 piece('Bay',size=2048,place=False)
 # Deep hammer guides above an open press. Main support piers straddle the rain.
 box(CC,(0,0,2435),(3000,3000,806),9)
 box(ST,(0,0,2884),(3150,3000,104))
 box(G,(0,0,3011),(2560,2990,162))
 box(S,(-1438,0,2100),(186,1790,166))
 box(F,(-1494,0,2088),(139,1691,164))
 for j in sides:
  box(D,(j*1102,0,3142),(90,1590,100))
  for s in sides:
   box(B,(j*1102,s*757,3545),(105,86,950))
   box(F,(j*1094,s*749,3100),(184,192,146))
 rod(G,(-1652,-1500,2706),(-1652,1500,2706),114,24)
 for y in (-1250,0,1250):
  flange((-1652,y,2706),Y,146,G,14)
  box(F,(-1538,y,2706),(212,168,293))
 for i in range(6):
  y=(i-2.5)*500
  box(CC,(-1502,y,2457),(19,490,520))
  if t.lod<2:
   screw((-1520,y-182,2265),(-1520,y+182,2265),4,'X',10,F)
   box(D,(-1602,y,2942),(261,31,44))
 box(D,(-1571,0,2966),(360,3000,51));gate((-1734,-1498,2991),(-1734,1498,2991),step=185,hit=False)
 if t.lod<2:
  rail(CU,[(-1440,-1500,3146),(-1440,1500,3146)],30)
  for s in sides:rail(P,[(-704,s*1486,2936),(-704,s*1486,3486),(654,s*1486,3486),(654,s*1486,2940)],44)
 piece('Pier',size=2048,place=False)
 loft(CC,[[(x,y,z) for x,y in rect(w,d,18)] for z,w,d in [(0,4060,395),(245,4060,395),(2029,2892,384),(2220,2940,384)]])
 box(ST,(0,0,74),(4110,400,146),14)
 for j in sides:
  box(SH,(j*2061,0,85),(16,388,137))
  if t.lod<2:
   for z in (252,860,1460,2016):
    box(ST,(0,0,z),(4087-max(0,z-245)*.655,399,24))
   beam(F,(j*2007,0,243),(j*1430,0,2040),74,24)
 piece('Weight',size=2048,place=False)
 tower(0,0,0,2370,1940,1026,TIN)
 windows(-990,0,442,1270,109,14)
 gate((-959,-1172,1026),(-959,1172,1026),step=204,hit=False)
 for j in sides:gate((-959,j*1172,1026),(943,j*1172,1026),step=198,hit=False)
 swan(-963,869,1261.915,1.5)
 piece('Lens',size=256,place=False)
 box(L,zero,(116,1580,85),9)
 for i in range(6):
  y=5520-i*2640
  put('Bay',(0,y,0),scale=(1,.88,1));put('Weight',(0,y,3290-i*34),'presses')
  put('Lens',(-1561,y,2079),'arc')
  drop((-1561,y,2037),(-1561,y,0),spanY=1490)
  solid('lintel',(0,y,2476),(3000,2640,884))
 for i in range(7):
  y=6840-i*2640
  put('Pier',(0,y,0))
  solid('buttress',(0,y,125),(4120,400,250))
  for j in range(6):solid('raked leg',(0,y,400+300*j),(4062-196*j,399,301))
 piece('Intake',size=2048)
 block(CC,(-2088,8119,691),(1320,2162,1382),'west valve house',19)
 tower(-2096,8090,1379,2000,1190,1739,GN)
 windows(-2701,8090,2366,1530,85,14)
 for j in range(3):
  y=9000-j*227
  rail(G,[(-2804,y,1370),(-2804,y,2771+j*195),(-1610,y,2771+j*195),(-1610,y,2706)],92)
  for z in (1580,2030,2540):flange((-2804,y,z),Z,114)
 gate((-2734,7058,1382),(-2734,9098,1382),step=167)
 ladder(-2755,7218,1382,3165)
 for j in range(5):
  z=1440+j*358
  box(S,(-2828,7391,z),(283,622,32))
  gate((-2964,7085,z+16),(-2964,7695,z+16))
 service('turn',-2748,8060)
 t.motion={'presses':'Z=3100..3290 cm in sequence, local base at Z=0. Offset each by 1/6 cycle.'}
def plumb():
 # Fixed annular ground works, partly buried in the drift. Radial layout uses Blender +X.
 piece('Bore',size=2048,place=False)
 def sector(k,ri,ro,z,z1):
  loft(k,[[(r*cos(a),r*sin(a),h0) for r,h0 in [(ri,z),(ro,z),(ro,z1),(ri,z1)]] for a in [radians(-7.5+15*i/(4-t.lod)) for i in range(5-t.lod)]])
 sector(CC,4640,5410,0,946);sector(ST,4530,5480,940,1000);sector(G,4690,5380,998,1020)
 box(F,(4674,0,735),(96,536,328))
 for i in (-1,1):box(ST,(5054,598*i,476),(831,69,951),11,rot('Z',i*6.75))
 if t.lod<2:gate((4737,-621,1020),(4737,621,1020),step=189,hit=False)
 for j in range(24):
  angle=j*15;put('Bore',yaw=angle)
  d=rot('Z',-angle)@X;solid('bore wall',d*5010+Z*510,(956,1422,1020),angle)
  solid('bore rail',d*4737+Z*1077,(9,1249,114),angle)
 piece('Hopper',(0,0,4000),2048,'sway')
 profile=[(0,334),(112,356),(206,440),(350,449),(475,579),(720,657),(880,809),(2650,2460),(2850,2522),(4370,3520),(4660,3690),(5060,3820),(5250,3940),(5900,3940),(6060,3760),(6210,3630),(6600,3590),(6910,3230),(7170,2860),(7270,2700)]
 n=[96,64,32][t.lod]
 turned([B,F,P,D,F,G,GN,GN,G,GN,G,ST,G,G,ST,G,G,F,G],zero,profile,'Z',n)
 for z,r,w,k in [(65,358,45,P),(345,466,54,B),(654,664,74,P),(841,824,60,ST),(2735,2541,77,IV),(4548,3696,112,ST),(4785,3798,76,IV),(5366,3994,70,F),(5950,3970,91,ST),(6552,3675,79,F)]:
  rim(k,(0,0,z),r,r-202,w,'Z',n)
  if not t.lod:circle((0,0,z+w/2),r-31,'Z',36,13,F)
 for j in range(24):
  m=rot('Z',j*15);a=m@X
  for u,v in [(6,7),(8,9),(12,13),(15,16)]:
   z,r=profile[u];z1,r1=profile[v]
   rod(G,a*r+Z*z,a*r1+Z*z1,22,7)
  if not t.lod:
   for z,r in [(2780,2520),(4530,3670),(5400,3960),(6480,3633)]:
    box(B,a*r+Z*z,(112,95,205),4,m)
  if j%3:continue
  rail(CU,[a*2475+Z*2690,a*3720+Z*4510,a*4060+Z*5310,a*4060+Z*7050,a*2340+Z*7400],43)
  for z in (5390,5840,6382):flange(a*4060+Z*z,Z,54)
 # Riveted access gallery prevents a clean toy-like belt around the crown.
 for j in range(32):
  a,b=rot('Z',11.25*j)@X,rot('Z',11.25*(j+1))@X
  loft(DK,[[d*r+Z*z for r,z in ((3530,6290),(3890,6290),(3890,6323),(3530,6323))] for d in (a,b)])
  if t.lod<2:
   gate(a*3880+Z*6323,b*3880+Z*6323,step=181,hit=False)
   beam(F,a*3650+Z*6105,a*3850+Z*6290,32,36)
 for j in range(4):
  a=rot('Z',j*90)@X
  rod(G,a*2410+Z*2730,a*2650+Z*2720,136,16)
  hoop(B,a*2700+Z*2680,143,43,a.cross(Z),24)
 # Waterline, rusty hoist cabins and staggered stacks on the crown
 for j in range(6):
  a=rot('Z',j*60)@X
  x,y,_=a*2250
  tower(x,y,7080,854,836,780,RED if j%2 else ST)
  windows(x-424,y,7514,764,102)
  for q in sides:
   p=V((x,y+q*201,7840));top=1050 if j%2 else 818
   turned(ST,p,[(0,169),(top-116,142),(top,157)],'Z',24)
   for z in (95,top-136,top-28):rim(F,p+Z*z,179,125,39,'Z',20)
  if t.lod<2:
   box(D,(x-527,y,7092),(273,1080,42))
   gate((x-641,y-535,7113),(x-641,y+535,7113),hit=False)
 turned(F,zero,[(7140,1440),(7760,1290),(8250,1230),(8500,940)],'Z',40)
 for i in range(5):
  x,y,_=rot('Z',72*i)@X*754
  turned(ST,(x,y,8440),[(0,213),(941,153),(1260,153)],'Z',28)
  for z in (8550,9210,9660):cyl(P,(x,y,z),191,68,'Z',28)
  rim(F,(x,y,9730),184,141,140,'Z',24)
 piece('Spool',size=2048,place=False)
 blockbase=(0,0,480);box(CC,blockbase,(2600,1980,960),21)
 box(ST,(0,0,927),(2620,2020,68),12)
 tower(599,0,960,1348,989,956,TIN)
 box(F,(600,0,1928),(1232,1540,49))
 windows(84,0,1576,1081,125,10)
 for j in sides:
  box(G,(-429,450*j,1065),(1056,123,191),22)
  panel(RED,[(-875,1152),(-625,1490),(-452,1560),(-275,1471),(-87,1150)],450*j,92)
  flange((-494,j*510,1330),j*Y,181,RED,14)
  cyl(B,(-494,j*606,1330),64,221,'Y',28)
  turnwheel((-494,723*j,1330),142)
  # Secondary geared hand brake is low enough to actually reach from the gallery.
  box(G,(-201,j*531,1096),(145,35,164),10)
  flange((-201,j*553,1096),Y*j,58,RED,10)
  cyl(B,(-201,j*583,1096),14,86,'Y',16)
  turnwheel((-201,j*622,1096),42)
  rail(CU,[(-201,j*529,1083),(-347,j*529,1083),(-494,j*529,1174)],7)
  if not t.lod:
   swan(61,j*703,1261,1.36)
   rod(D,(61,j*663,1120),(61,j*705,1120),12,8)
   screw((-897,j*512,1104),(-151,j*512,1104),10,'Y',6.5,H,True)
  rail(P,[(-923,431*j,1148),(-756,431*j,1558),(-278,431*j,1570)],19)
  gate((-1265,j*974,961),(870,j*974,961),step=184,hit=False)
  gate((-1265,j*974,961),(-1265,j*548,961),hit=False)
 drum((-494,0,1330),294,765)
 for j in sides:beam(RED,(-1156,j*118,970),(-931,j*118,1540),85,99)
 cyl(P,(-931,0,1540),87,363,'Y',24)
 rod(F,(-515,0,1622),(-930,0,1624),27,14)
 hoop(B,(-930,0,1660),77,25,'Y')
 swan(86,-539,2074,1.8)
 # Separate tiled rope, local +X spans the chord. Each instance can be scaled about its fixed fairlead.
 piece('Tether',size=1024,place=False)
 length=6000
 def knot(u):return V((length*u,0,-4*314*u*(1-u)))
 pipe(F,[knot(i/[32,16,8][t.lod]) for i in range([33,17,9][t.lod])],31,12)
 for u in (0,.036,.964,1):
  d=(knot(u+.01)-knot(u-.01)).normalized();p=knot(u)+d*(59 if u<.5 else -59)
  cyl(P,p,54,118,d,16)
  cyl(B,p,59,30,d,16)
 t.marks['ropes']=[]
 for i in range(4):
  yaw=90*i;d=rot('Z',-yaw)@X;q=d*8100
  put('Spool',q,yaw=yaw)
  r0=q-d*930+Z*1660;r1=d*2700+Z*6680;v=r1-r0
  put('Tether',r0,'ropes',yaw=(yaw+180)%360,pitch=degrees(asin(v.z/v.length)),scale=(v.length/length,1,1))
  t.marks['ropes'].append(dict(start=ue(r0),socketLocal=ue(r1-Z*4000)))
  def hit(tag,p,dims):solid(tag,q+rot('Z',-yaw)@V(p),dims,yaw)
  hit('quay',blockbase,(2620,2020,961));hit('shed',(599,0,1462),(1000,1360,1004))
  hit('winch',(-505,0,1307),(1040,1066,695))
  hit('roller',(-1030,0,1311),(353,368,699))
  for j in sides:
   hit('manual override',(-201,j*573,1096),(154,154,169))
   hit('hand brake',(-494,j*622,1321),(310,256,321))
   hit('quay rail',(-197.5,974*j,1016),(2141,8,112));hit('return',(-1265,761*j,1016),(9,428,112))
 # Rear of west winch. Join its walk to the hand brake via the southern side platform.
 # West annex and two side passages. Clear 2 m lanes to the brakes.
 piece('Annex',size=1024)
 block(CC,(-9300,0,1444),(200,1364,966),'annex')
 for s in sides:
  block(CC,(-9485,842*s,480),(208,334,960),'return deck')
  block(DK,(-9612,842*s,480),(253,334,960),'landing')
  gate((-9730,s*676,961),(-9730,s*1006,961))
  gate((-9730,s*1006,961),(-8950,s*1006,961))
 for i in (0,1,3):
  m=rot('Z',-90*i)
  for j in sides:gate(m@V((8970,j*974,961)),m@V((9320,j*974,961)))
 service('shed',-9400,0)
 piece('Lens',size=256,place=False)
 cyl(L,(0,0,2000),17,4000,'Z',16)
 cyl(L,(0,0,3998),291,8,'Z',24)
 put('Lens',group='arc')
 drop((0,0,4000),(0,0,0),originFollows='sway')
 t.motion={'sway':'XY translation within 180 cm radius, Z=4000. No tilt.','ropes':'start to sway + socketLocal. Aim local X at end, roll 0, X scale length / 6000.','arc':'aim +Z from origin to sway. Z scale length / 4000.'}

