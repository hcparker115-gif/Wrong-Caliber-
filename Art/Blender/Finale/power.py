from shop import *
def tide():
 p=(0,0,310)
 piece('Bed',size=2048)
 deck(746,354)
 turned([F,A,G,G,G,D,A,G],zero,[(4,112),(12,112),(18,110),(19,96),(49,82),(51,100),(57,100),(61,100),(65,94)],'Z',40)
 circle((0,0,18),103,'Z',14,3.3,P,True)
 for i in range(10):
  m=rot('Z',i*36)
  box(G,m@V((89,0,35)),(12,7,35),0,m@rot('Y',-17))
 sweep(G,p,253,293,180,360,52,44)
 for s in sides:
  sweep(S,(0,s*25,310),282,296,182,358,5,42)
  sweep(G,(0,s*25,310),251,260,182,358,6,42)
 box(G,(0,0,53),(139,117,26),8,bevel=2)
 # Keep the bottom of the yoke buried in the pedestal, above plate.
 for s in sides:
  x=275*s
  box(G,(x,0,297),(59,99,68),9,bevel=2)
  box(RED,(x,0,331),(51,98,15),3,bevel=1)
  cyl(B,(x,0,310),25,75,'X',32)
  flange((s*317,0,310),X*s,30)
  cyl(B,(s*325,0,310),18,11,'X',20)
  for j in sides:
   box(RED,(x,48*j,312),(38,10,68),3,bevel=1)
   screw((x,54*j,286),(x,54*j,338),2,'Y',4.2,P,True)
  beam(RED,(x,0,338),(s*301,0,382),7,7);rod(RED,(s*300,0,380),(s*309,0,397),5)
  for j in (-1,1):
   a=s*(218+j*16)
   rail(K,[(a,-19,157+j*17),(a,-41,148),(a,-41,16),(a,-85,10),(a-51,-163,10)],7)
   cyl(B,(a,-41,120),10,13);cyl(F,(a,-41,132),9,10)
   cyl(F,(a-51,-163,7),11,6)
  box(G,(s*218,-35,120),(53,15,18),2)
  for a in (12,29,49,66):
   q=(s*271*cos(radians(a)),-26,310-271*sin(radians(a)));nut(q,'Y',3.6,P,True)
 solid('pedestal',(0,0,35),(222,218,62))
 solid('sweep guard',(0,0,312),(495,334,490))
 for s in sides:
  solid('trunnion',(s*273,0,272),(106,115,150))
  segment((s*255,0,207),(s*100,0,64),72,'cheek')
  solid('conduit',(s*218,-42,83),(52,20,150))
 piece('Outer',p,1024,'outer')
 turned([B,B,B,P,B,B],zero,[(-11,231),(-8,235),(8,235),(11,231),(11,210),(-11,210)],'Y',80,True)
 for s in sides:
  circle((0,s*11,0),222,'Y',22,3.4,F,True,pi/22)
  cyl(B,(s*237,0,0),13,48,'X',24)
  cyl(B,(0,0,s*197),12,32,'Z',20)
  cyl(F,(0,0,s*205),15,6,'Z',24)
 piece('Inner',p,1024,'inner')
 turned([B,H,B,B,B,B],zero,[(-8,184),(-5,188),(5,188),(8,184),(8,169),(-8,169)],'Y',72,True)
 for s in sides:circle((0,s*8,0),178,'Y',16,2.55,F)
 # Six separated ceramic shells over a smaller luminous core.
 piece('Ball',p,1024,'level')
 for a,b in [(-89.8,-58),(-49,-32),(-24,-5),(5,24),(32,49),(58,89.8)]:
  us=[radians(a+(b-a)*i/4) for i in range(5)]
  turned(IV,zero,[(148*sin(v),148*cos(v)) for v in us]+[(141*sin(v),141*cos(v)) for v in us[::-1]],'Z',48,True)
 piece('Lens',p,256,'level')
 turned(L,zero,[(144*sin(a*pi/32),144*cos(a*pi/32)) for a in range(-15,16)],'Z',48)
 t.rows[1]['roll']=12
 a,b=radians(12),radians(47)
 t.rows[2].update(yaw=degrees(atan2(cos(a)*sin(b),cos(b))),pitch=-degrees(asin(sin(a)*sin(b))),roll=degrees(atan2(sin(a)*cos(b),cos(a))))
 t.motion={'outer':'roll +/-18 deg around +X','inner':'compose outer with local yaw 0..47 deg about Z','level':'independent level ball and lens. Yaw free. Scale ball Z 1 to .98, lens same.','pivot':ue(p)}
def draw():
 piece('Bed',size=2048);deck(824,354)
 box(G,(0,0,39),(702,127,54),5,bevel=2)
 for j in sides:
  box(S,(0,62*j,42),(699,8,32),2)
  for z in (26,60):box(P,(0,65*j,z),(699,8,4))
  screw((-297,66*j,42),(297,66*j,42),16,'Y',2.4,P)
 solid('cross sill',(0,0,40),(700,145,70))
 for s in sides:
  c=G if s<0 else RED;x=306*s
  foot(x,0,142,224)
  poly=[(s*u,v) for u,v in [(249,30),(362,30),(362,185),(336,208),(326,261),(260,261),(247,233),(247,81)]]
  panel(c,poly,0,166)
  for j in sides:
   panel(c,[(s*u,v) for u,v in [(253,30),(357,30),(357,94),(327,95),(296,211),(270,229),(253,225)]],j*85,9)
   box(c,(s*260,j*88,150),(24,14,148),3,bevel=2)
   screw((s*260,96*j,86),(s*260,96*j,213),5,'Y',4.5,P,True)
   for z in (109,199):
    box(c,(s*277,j*87,z),(52,8,6),2)
   flange((s*316,j*89,69),j*Y,30,S)
  lug(s*286,0,275,18)
  flange((s*363,0,151),X*s,47,c,12)
  cyl(F,(s*371,0,151),32,16,'X',24)
  rail(B,[(s*326,0,239),(s*380,0,239),(s*380,0,66),(s*345,0,66)],10)
  for z in (87,132,208):cyl(B,(s*380,0,z),14,9,'Z',16)
  for z in (249,274,293):cyl(B,(s*326,0,z),20 if z<290 else 13,5,'Z',20)
  cyl(IV,(s*326,0,270),14,42,'Z',18)
  solid('headstock',(x,0,145),(148,190,236))
  solid('plinth',(x,0,18),(144,225,28))
  for j in sides:
   box(B,(s*165,j*73,59),(109,28,31),3,bevel=1)
   for i in range(5):
    a=s*(125+20*i);q=104+i*14
    box(B,(a,j*94,53),(16,31,26),2,bevel=1)
    rail(K,[(a,j*104,52),(a,j*113,12),(s*(92-i*15),j*q,11),(-s*(92-i*15),j*q,11),(-a,j*113,12),(-a,j*104,52)],6.4) if s==1 else None
    nut((a,j*75,75),'Z',2.55,P)
 solid('live bank',(0,0,154),(500,160,165))
 piece('Leaf',size=1024,place=False)
 loft([B,IV,IV,IV,IV,B],[[V((x,y,z)) for y,z in rect(157+d,158+d,21)] for x,d in [(-24,-14),(-21,-8),(-17,0),(0,2),(17,0),(21,-8),(24,-14)]])
 for i in range(-3,4):put('Leaf',(i*67,0,155),'leaves')
 piece('Lens',(0,0,155),256,'arc')
 loft(L,[[(x,y,z) for y,z in rect(134,134,14)] for x in (-249,249)])
 # align long axis with the deck
 t.motion={'leaves':{'Xcm':'(index-3)*(51+16*load), load 0..1','groups':'zero-based within leaves'},'arc':'fixed core, fade with load'}

def weight():
 piece('Davit',size=2048);deck(836,356)
 foot(-236,0,215,207)
 outline=[(-302,30),(-189,30),(-202,114),(-109,354),(-46,431),(51,465),(136,475),(141,450),(214,450),(241,479),(241,535),(217,554),(107,552),(-52,532),(-134,500),(-192,416),(-279,167)]
 panel(RED,outline,0,76)
 for j in sides:
  for a,b in zip(outline,outline[1:]+outline[:1]):
   m=V((a[0],39*j,a[1]));q=V((b[0],39*j,b[1]));beam(RED,m,q,8,9)
   n=max(1,int((q-m).length/21))
   for i in range(n):nut(m.lerp(q,(i+.5)/n)+Y*j*4,'Y',2.5,F)
  for x,z,w in [(-239,149,89),(-205,249,83),(-170,346,78),(-122,436,65)]:
   beam(RED,(x-w*.52,j*40,z+15),(x+w*.52,j*40,z-15),10,9)
  panel(RED,[(-302,30),(-196,30),(-232,148),(-276,155)],j*61,10)
  beam(RED,(-269,j*65,160),(-207,j*65,30),14,9)
  flange((179,43*j,482),Y*j,26,RED)
  cyl(B,(179,j*50,482),11,12,'Y',18)
 rail(B,[(-325,0,168),(-176,0,458),(-100,0,536),(32,0,548)],7)
 for i in range(4):
  box(CC,(-317,0,163+i*38),(95,130,37.5),5,bevel=2.7)
 for s in sides:rail(F,[(-360,45*s,144),(-360,45*s,301),(-270,45*s,301),(-270,45*s,152)],6)
 for j in sides:
  box(G,(-333,87*j,47),(122,23,79),4)
  panel(G,[(-385,34),(-362,117),(-303,117),(-267,34)],87*j,16)
  flange((-350,j*96,84),j*Y,22)
 turnwheel((-350,-124,84),31)
 cyl(F,(-350,-108,84),7,44,'Y')
 solid('drum and ballast',(-319,0,153),(160,224,301))
 segment((-255,0,64),(-121,0,456),118,'boom')
 solid('heel',(-245,0,57),(207,206,107))
 solid('head',(54,0,492),(376,104,120))
 # socket
 x=179
 turned([G,F,G,G,B,IV,IV],(x,0,0),[(4,131),(16,131),(21,115),(55,99),(62,90),(64,46),(80,40),(88,31)],'Z',44)
 circle((x,0,17),121,'Z',14,3.3,P,True)
 for s in sides:
  panel(G,[(x+s*u,z) for u,z in [(52,42),(75,81),(81,143),(118,143),(118,65),(125,16),(70,18)]],0,73)
  sweep(B,(x,0,143),79,94,180 if s<0 else 308,232 if s<0 else 360,79,10)
  box(B,(x+s*101,0,142),(39,81,11),5,bevel=1)
  screw((x+s*86,-40,97),(x+s*93,-40,131),3,'Y',3.5,F)
  for j in sides:beam(G,(x+s*103,34*j,89),(x+s*106,76*j,16),10,11)
 for i in range(3):
  u=x-22+i*22
  rail(K,[(u,-93,47),(u,-124,12),(u,-135-i*15,10),(-235-i*18,-135-i*15,10),(-248-i*18,-65,35)],6)
  cyl(B,(u,-100,43),9,15,'Y')
 solid('socket',(x,0,47),(258,258,84))
 for s in sides:solid('horn',(x+s*97,0,104),(48,82,87))
 solid('pendulum guard',(179,0,278),(219,159,354))
 piece('Drum',(-350,0,84),1024,'hoist');drum(zero,34,141)
 piece('Bob',(x,0,397),1024,'load')
 turned([B,F,B,D,D,D,B,D,B,D,D,D,B,D,B],zero,[(-6,12),(-14,15),(-21,30),(-28,41),(-50,58),(-76,67),(-88,68),(-96,68),(-103,67),(-110,66),(-123,63),(-189,32),(-206,24),(-216,19),(-250,3),(-254,1)],'Z',48)
 hoop(B,(0,0,5),12,4,'Y',20)
 circle((0,0,-20),23,'Z',8,2.6,P)
 piece('Chain',(x,0,451),512,'suspension')
 for i in range(4):hoop(F if i%2 else B,(0,0,-5-i*11),8,2.8,'Y' if i%2 else 'X',14)
 piece('Safety',(-70,0,449),512,'safety')
 path=[V((-33,0,-42)),V((-30,0,-76)),V((-21,0,-99)),V((-7,0,-106)),V((8,0,-104)),V((19,0,-95)),V((27,0,-75)),V((31,0,-42)),V((33,0,-3))]
 for a,b in zip(path,path[1:]):
  count=ceil((b-a).length/7.2)
  for i in range(count):hoop(F,a.lerp(b,i/count),5,1.35,'Y' if i%2 else (b-a).cross(Y),10,4)
 for i in range(8):hoop(F,(-30,0,-78-7*i),5,1.35,'Y' if i%2 else 'X',10,4)
 piece('Lens',(179,0,87),256,'arc')
 cyl(L,(0,0,28),1.65,56,'Z',12);cyl(L,zero,25,3,'Z',24)
 t.motion={'hoist':'roll is fixed. rotate about Y by up to 70.78 deg for 42 cm payout','suspension':'hinge [179,0,451], local Y pitch +/-6 deg. scale chain Z = (54+payout)/54','load':'child of hinge with same rotation, unscaled, translate local Z by -54-payout. payout 0..42 cm','safety':'own pivot, roll +/-6 deg','arc':'scale length to bob point. aim local +Z from socket to bob local [0,0,-254]'}

