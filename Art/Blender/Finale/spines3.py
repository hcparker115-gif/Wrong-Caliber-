from rig3 import *
def viaduct():
 foundations()
 new('Hoop',2048)
 # Segmented fired masonry, lock rings and radial dogs around a clear bore
 c=V((0,0,287))
 rim(D,c,189,151,55,'X',80)
 for i in range(24):
  a=i*tau/24
  rings=[]
  for j in range(5):
   b=a+.002+j*(tau/24-.004)/4
   rings.append([c+X*x+V((0,cos(b),sin(b)))*r for x,r in [(-34,154),(-31,149),(31,149),(34,154),(34,187),(30,192),(-30,192),(-34,187)]])
  loft(IV,rings)
 for s in sides:
  rim(B,c+X*s*34,185,182,1.6,'X',80)
  rim(P,c+X*s*30,194,190,6,'X',80)
  for i in range(8):
   a=tau*i/8
   v=c+V((0,cos(a),sin(a)))*168
   turned([D,B,P,H],v,[(32,12),(36,12),(37,10),(42,9),(45,6.5)],s*X,18)
   nut(v+s*46*X,'X',5,F)
 # Tight collision around the arch
 for i in range(20):
  a=i*tau/20;shape((0,171*cos(a),287+171*sin(a)),(104,51,58),roll=-degrees(a),label='ceramic')
 for s in sides:
  y=s*134
  box(F,(0,y,15),(144,72,29),7,bevel=2)
  box(G,(0,y,41),(130,68,46),5)
  for i in sides:
   box(F,(i*54,y,40),(12,72,46),3)
   nut((i*54,y+26*s,65),'Z',4,H,True)
   beam(G,(i*33,y,60),(i*33,s*151,166),29,24)
   beam(P,(i*33,y+s*17,65),(i*33,s*171,170),5,24)
  cyl(H,(0,y,104),11,92)
  box(F,(0,s*150,155),(101,56,21),6)
  rail(B,[(0,s*97,48),(0,s*105,101),(0,s*159,101),(0,s*159,141)],8)
  for x in sides:
   cyl(B,(x*65,y,43),10,18,'X')
   cyl(F,(x*76,y,43),7,10,'X')
  shape((0,y,88),(165,88,176))
 box(G,(0,0,52),(119,216,81),10,bevel=2)
 box(D,(0,0,96),(125,222,11),4)
 for s in sides:
  flange((s*64,0,51),X*s,37,F)
  cyl(G,(s*69,0,51),25,8,'X',24)
  for y in sides:rail(B,[(s*58,77*y,42),(s*74,77*y,42),(s*74,y*109,42),(s*60,109*y,42)],5)
 shape((0,0,55),(162,220,95))
 housing(-13,-173,57,60,74)
 for s in sides:
  rail(P,[(37,159*s,62),(37,173*s,62),(37,173*s,130),(37,144*s,148)],4)
  cyl(B,(37,173*s,94),7,9)
 new('Shoe',512)
 for s in sides:turned([F,B,P,B,D],(0,134*s,0),[(60,18),(67,18),(70,15),(102,15),(105,20),(112,20)],'Z',24)
 new('Bore_Lens',512)
 for s in sides:rim(L,(s*29,0,287),151,147,4,'X',72)
 last=None
 for i in range(9):
  p=((i-4)*508,490,1591);g='seat'+str(i);a=seat('Hoop',p);seat('Shoe',p,g);seat('Bore_Lens',p,'pulse'+str(i))
  track(g,i*.095,.12+i*.095,(0,0,-6),note='rebound on return')
  if i:
   for s in sides:line(last,(81,s*134,43),a,(-81,s*134,43),6,62)
  last=a
 t.marks['beam']=[[-2075,490,1878],[2075,490,1878]]
def capsule(x,w,h,c):
 # Rounded rectangular section running down the bore
 return [(x,y,z) for y,z in rect(w,h,c)]
def concertina():
 foundations()
 # One sliding case, concentric inside/outside skins and an open bore through all four returns.
 new('Case',2048)
 loft([G,P,F,D,D,D,B,RED], [capsule(*v) for v in [(0,344,418,40),(873,344,418,40),(876,342,416,39),(876,323,397,36),(0,323,397,36),(0,326,400,36),(-4,327,401,36),(-4,344,418,40)]],True)
 for x in (545,851):
  loft([F,IV,P,F],[capsule(x+q,w,h,41) for q,w,h in [(-10,343,417),(-10,360,434),(10,360,434),(10,343,417)]],True)
  for s in sides:
   for v in sides:
    box(B,(x,159*s,184*v),(26,49,14),3,rot('X',-45*v*s))
    screw((x,s*180,127*v),(x,s*180,158*v),2,'Y',3,H)
 for s in sides:
  for z in (-132,131):
   box(F,(699,173*s,z),(269,5,12),2)
   screw((589,176*s,z),(811,176*s,z),6,'Y',2.3,H)
  box(G,(698,174*s,0),(212,6,197),6,bevel=1)
  for i in range(8):box(D,(645+i*16,178*s,17),(7,4,82),1,rot('Y',-16))
  for x in (584,805):
   cyl(F,(x,181*s,-70),17,15,'Y',16)
   cyl(B,(x,192*s,-70),11,11,'Y')
   box(F,(x,99*s,212),(40,21,7),2)
   rim(P,(x,99*s,222),14,8,10,'Y',18)
  shape((438,173*s,0),(884,56,444))
  shape((438,0,s*205),(884,324,60))
 box(F,(688,0,213),(142,113,9),7)
 box(S,(688,0,219),(128,100,7),4)
 for s in sides:screw((630,s*42,223),(746,s*42,223),4,'Z',2)
 for y in sides:
  for x in (154,382):
   box(P,(x,y*173,0),(8,4,256))
   for z in (-111,-62,62,111):nut((x,176*y,z),'Y',2.1,H)
  for z in (-151,139):
   box(F,(331,173*y,z),(396,4,7))
   for j in range(9):box(IV if j%3 else A,(259+30*j,y*176,z),(15,3,5))
  for x in (548,845):
   for v in sides:
    beam(B,(x,y*176,v*107),(x,y*176,v*160),17,23)
    nut((x,y*187,v*137),'Y',4,H)
 new('Lip_Lens',512)
 box(L,(879,0,181),(7,230,10),3)
 new('Receiver',2048)
 box(G,(0,0,213),(467,356,426),29,bevel=5)
 for x in (-205,-43,191):
  box(RED,(x,0,214),(24,369,440),12,bevel=2)
  for s in sides:
   box(F,(x,s*184,209),(36,10,409))
   screw((x,191*s,25),(x,191*s,405),9,'Y',3,B)
 for s in sides:
  for x in (-127,87):
   turned([F,G,P,G,B,IV,F],(x,s*82,426),[(0,63),(12,63),(15,55),(83,55),(89,54),(94,47),(102,43),(106,42)],'Z',24)
   cyl(D,(x,s*82,544),25,33)
   flange((x,s*82,564),'Z',32)
   rail(B,[(x,s*130,468),(x,s*181,468),(x,s*194,456),(x,s*194,200),(x,s*174,200)],10)
   for z in (245,382,402):cyl(F,(x,s*194,z),14,8)
   box(F,(x,134*s,12),(139,88,24),8)
  for j in range(8):box(D,(-128,180*s,230+14*j),(104,5,8))
 housing(75,-190,275,110,126)
 shape((0,0,215),(467,412,434));shape((0,0,500),(410,407,145))
 seat('Receiver',(-1970,490,1591))
 new('End',1024)
 box(D,(880,0,0),(10,328,397),3)
 box(G,(893,0,0),(16,313,376),6,bevel=3)
 for s in sides:
  box(P,(902,115*s,0),(8,30,350))
  screw((908,115*s,-151),(908,115*s,151),6,'X',6,H)
 box(O,(905,0,0),(11,42,331),3)
 new('End_Lens',256);box(L,(913,0,0),(8,24,294),2)
 last=None
 for i in range(5):
  p=(-1740+366*i,490,1805);scale=(1,.795**i,.795**i);g='case'+str(i)
  a=seat('Case',p,g,scale=scale);seat('Lip_Lens',p,g,scale=scale)
  if i:
   track(g,.2,1,((414*i),0,0),note='sum previous slides plus own, see sequence')
   for s in sides:line(last,(805,198*s,-70),a,(584,198*s,-70),4,104,66)
  last=a
 for k in ['End','End_Lens']:seat(k,p,g,scale=scale)
 t.marks['sequence']=[dict(interval=[.2+i*.2,.4+i*.2],fromCase=i+1,dx=414) for i in range(4)]
 new('Leaf',1024)
 box(F,(0,-44,-5),(356,88,10),4)
 for i in range(6):box(DK,((i-2.5)*58,-44,1),(56,84,2),2)
 box(SH,(0,-83,2),(353,8,2))
 for x in (-145,0,145):
  cyl(P,(x,0,0),9,51,'X',16)
  cyl(H,(x,0,0),5,64,'X')
  screw((x,-14,2),(x,-74,2),3,'Z',1.6)
 for i in range(8):seat('Leaf',(-1220+360*i,773,1594),'plates',roll=88)
 track('plates',0,.18,turn=(0,0,-88),note='outboard service wings')
 t.marks['beam']=[[2288,490,1805],[2300,490,1805]]

def needle():
 foundations()
 new('Sheer',2048)
 for s in sides:
  y=s*148
  box(F,(-144,y,20),(510,94,40),8,bevel=3)
  for x in (-328,55):
   a=V((x,y,30));b=V((73,34*s,665))
   beam(RED,a,b,46,61)
   for v in sides:beam(IV,a+Y*v*23,b+Y*v*23,11,73)
   for frac in (.12,.53,.91):
    p=a.lerp(b,frac)
    beam(RED,p-(b-a)*.052,p+(b-a)*.052,65,79)
    screw(p-(b-a)*.038+Y*s*34,p+(b-a)*.038+Y*s*34,3,'Y',3.8,H)
   for yy in (-34,34):
    panel(RED,[(x-56,39),(x+62,39),(x+34,98),(x-12,88)],y+yy,9)
    screw((x-29,y+yy,54),(x+46,y+yy,54),3,'Y',5,H)
   shape(((x+73)/2,-91*s,348),(763 if x<0 else 659,107,106),yaw=degrees(atan2(s*114,73-x)),pitch=degrees(atan2(635,hypot(114,73-x))),label='pylon')
  beam(RED,(-152,101*s,311),(67,101*s,311),38,31)
  beam(F,(-126,101*s,311),(64,75*s,452),19,21)
  shape((-144,y,22),(510,94,44))
  box(RED,(72,37*s,654),(129,48,85),12)
  journal((72,67*s,665),39,Y*s)
  for i in range(8):
   x=23+i*14
   cyl(B,(x,s*52,699),6,20,'Z')
   nut((x,s*52,709),'Z',4,H)
 cyl(D,(72,0,665),34,164,'Y',32);shape((72,0,665),(135,186,96))
 mast=seat('Sheer',(0,490,1591))
 new('Pair',2048)
 for s in sides:
  y=59*s
  box(G,(0,y,0),(454,62,72),5,bevel=2)
  for z in sides:
   box(P,(0,y,35*z),(449,65,6))
   box(F,(0,86*s,30*z),(450,12,7),2)
  for x in (-199,199):
   box(F,(x,y,0),(32,69,82),4)
   screw((x,s*95,-27),(x,s*95,27),4,'Y',3.2,H)
   cleat((x,y,51),12)
  box(O,(0,s*27,0),(448,5,23))
  shape((0,y,7),(454,73,111))
 box(IV,(0,0,-32),(450,58,13),2)
 new('Pair_Lens',512)
 for s in sides:box(L,(0,s*23,0),(452,7,11))
 box(L,(0,0,-24),(452,40,7))
 for s in sides:box(L,(0,s*29,37),(446,6,4))
 for i in range(8):
  a=seat('Pair',(-1550+i*454,490,1760),'draw')
  seat('Pair_Lens',(-1550+i*454,490,1760),'draw')
  for s in sides:
   x= -199 if i<4 else 199
   line(mast,(23+i*14,s*52,709),a,(x,s*59,51),2.55,37,2,'stay')
 new('Nib',1024)
 for s in sides:
  loft(G,[[ (x,s*y,z) for y,z in [(a,-35),(b,-35),(b,33),(a,33)]] for x,a,b in [(0,28,90),(134,25,70),(306,17,29)]])
  beam(B,(0,90*s,34),(306,29*s,34),7,5)
  beam(P,(0,90*s,-34),(306,29*s,-34),8,6)
  screw((30,70*s,34),(130,49*s,34),4,'Z',2.8)
 box(B,(305,0,-30),(16,57,14),3)
 new('Nib_Lens',256)
 for s in sides:beam(L,(0,s*25,0),(305,15*s,0),8,14)
 box(L,(307,0,0),(7,29,42))
 for k in ('Nib','Nib_Lens'):seat(k,(1855,490,1760),'draw')
 track('draw',0,1,(56,0,16),note='take up stays from aft to bow')
 new('Winch',2048)
 box(G,(0,0,67),(430,299,134),19,bevel=4)
 for s in sides:
  y=134*s
  box(F,(0,y,16),(458,70,32),7)
  panel(RED,[(-198,129),(29,129),(-25,271),(-127,271)],y,21)
  journal((-74,154*s,224),38,s*Y)
  for x in (-201,190):
   box(F,(x,0,71),(19,319,145),6)
   screw((x,s*161,17),(x,s*161,126),4,'Y',4)
  gate((-216,s*144,142),(-216,s*38,142),104,146,False)
  rail(B,[(122,120*s,134),(122,120*s,280),(86,120*s,280),(86,120*s,130)],12)
  for z in (152,249):cyl(P,(122,120*s,z),17,9)
 drum((-74,0,224),75,237)
 housing(45,-162,81,126,85)
 box(F,(173,0,166),(88,213,97),7,bevel=3)
 for s in sides:
  box(P,(248,59*s,173),(123,33,37),2)
  box(D,(242,59*s,165),(113,21,17),2)
 seat('Winch',(-1990,490,1591))
 new('Saddle',1024)
 box(IV,(0,0,46),(118,310,92),12,bevel=4)
 for s in sides:
  box(G,(0,s*133,89),(127,49,102),8)
  box(F,(0,s*133,144),(135,54,13),5)
  journal((0,s*161,98),32,Y*s)
  rod(H,(0,84*s,91),(0,84*s,146),15,16)
  cyl(F,(0,84*s,124),21,19)
  for x in sides:nut((x*47,137*s,152),'Z',4,H,True)
 for x in (-1377,-498,476,1384,1920):seat('Saddle',(x,490,1591))
 t.marks['beam']=[[2218,490,1776],[2250,490,1776]]

