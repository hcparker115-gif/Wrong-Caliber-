"""Manufactory components. The physical shop, ram travel and attachment frames are in cm."""
from wk14_kit import *
b=block

def plate(k,p,w,h,ang=0):
    i=batch()
    b('iron',(-2,0,0),(4,w+4,h+4),.65)
    tag(k,(.22,0,0),w,h)
    for s in S:
        for t in S:bolt((.53,s*(w/2-1.35),t*(h/2-1.45)),r=1.04,k='brass')
    group(i,p,ang)

def nuts(axis,p,r,rad=2,n=6,k='silver'):
    i='XYZ'.index(axis)
    for j in range(n):
        q=list(p)
        q[(i+1)%3]+=r*cos(tau*j/n)
        q[(i+2)%3]+=r*sin(tau*j/n)
        C(k,q,rad,1.8,axis,6)

def Press_Ram():
    # Journal runs in a bored guide. Mushroomed bottom die has a replaceable shoe.
    L('silver',O,[(0,-55),(16,-55),(16,58),(14,60),(0,60)],n=24)
    for z in (-44,-39,52):C('iron',(0,0,z),16.7,2,n=20)
    C('rust',(0,0,-51),23,10,n=24)
    b('yellow',(0,0,-61),(82,74,20),3)
    b('bands',(0,-37.25,-61),(74,1,12))
    b('iron',(0,0,-74),(77,65,8),1.5)
    C('steel',(0,0,-81),26,10,n=24)
    ring('brass',(0,0,-82),26.7,24,3,n=24)
    for x in S:
        for y in S:
            C('blued',(x*31,y*25,-50),5,5,n=6)
            C('silver',(x*31,y*25,-47),2.6,3,n=8)
    for x in (-33,33):bolt((x,-38,-61),'Y',2)

def Press_Wheel():
    ring('iron',O,74,61,19,'Y',32)
    ring('yellow',(0,-9.6,0),72,63,2.2,'Y',32)
    ring('steel',(0,5,0),74.6,73,4,'Y',36)
    C('teal',O,21,26,'Y',20)
    C('rust',(0,-14,0),15,5,'Y',18)
    C('silver',(0,-18,0),8,6,'Y',8)
    nuts('Y',(0,-16.8,0),12,1.65)
    for j in range(6):
        i=batch()
        P('teal',[(13,-7),(23,-9),(54,-5),(64,-9),(64,8),(54,5),(22,8),(13,7)],12,O,'XZ',0)
        b('armour',(39,-6,0),(45,3,4))
        turn(i,O,(0,60*j,0))
    b('red',(0,-11,67),(7,2,12))

def Pocket():
    # Twelve open scoop mouths between the two annular cheek plates.
    C('steel',O,12,53,'X',18)
    C('teal',O,21,40,'X',18)
    C('yellow',(-22,0,0),16,7,'X',12)
    nuts('X',(-26,0,0),13,1.9)
    for s in S:
        ring('iron',(s*16,0,0),79,66,4,'X',28)
        ring('yellow',(s*18,0,0),78,73,1.8,'X',28)
    for j in range(12):
        i=batch()
        if not j%2:
            P('ocean',[(14,-9),(67,-6),(71,8),(16,7)],23,O,'YZ',0)
            b('armour',(-11.5,42,0),(4,48,4))
        b('rust',(0,71,0),(34,6,30))
        b('yellow',(0,78,-14),(34,19,4),0,(13,0,0))
        for s in S:
            P('teal',[(67,-14),(85,-18),(88,-13),(80,9),(72,15),(66,14)],3,(s*16,0,0),'YZ',0)
        bolt((-19,73,0),'X',2)
        turn(i,O,(j*30,0,0))

def barrel(long):
    m=232 if long else 156
    L('blued',O,[(0,0),(15,0),(15,26),(12,30),(11,55),(8.6,m-35),(8.5,m-10),(0,m-10)],'X',16)
    for x,r,l,k in [(6,19,10,'teal'),(20,16,5,'steel'),(46,14,7,'iron'),
                    (55,14,5,'brass'),(m-40,10,6,'iron'),(m-32,10,3,'silver')]:
        C(k,(x,0,0),r,l,'X',12)
    if long:
        L('iron',O,[(9,m-29),(17,m-4),(17,m),(14,m),(6,m-19),(6,m-29),(9,m-29)],'X',16)
    else:
        ring('iron',(m-12,0,0),12,6,24,'X',16)
        for j in range(4):
            i=batch()
            b('black',(m-12,11.9,0),(13,1,4))
            turn(i,O,(90*j,0,0))
    C('black',(m-9.9,0,0),6,1,'X',16)
    nuts('X',(11,0,0),16,1.55,6)
def Barrel_Long():barrel(True)
def Barrel_Short():barrel(False)

def Receiver():
    P('ocean',[(-69,5),(-55,0),(58,0),(67,9),(67,42),(48,56),(-60,56),(-69,48)],56,O,'XZ',2)
    b('iron',(-7,0,56),(115,60,9),1)
    b('blued',(-8,0,62),(65,31,5),1)
    C('iron',(67,0,29),23,16,'X',16)
    ring('steel',(76,0,29),20,15,5,'X',16)
    C('black',(75.4,0,29),15,1,'X',16)
    for s in S:
        b('armour',(-25,s*29,32),(67,5,31),1)
        b('black',(-28,s*32,35),(49,2,8))
        C('silver',(-13,s*36,35),4,12,'Y',8)
        C('iron',(33,s*31,25),15,10,'Y',12)
        C('yellow',(33,s*37,25),10,4,'Y',10)
        for x in (-53,3):bolt((x,s*32,22),'Y',2.4)
    hose('steel',[(-45,-8,62),(-45,-8,75),(-45,8,75),(-45,8,62)],2,6)
def Drum():
    C('teal',O,33,39,'Y',24)
    for s in S:
        C('iron',(0,s*19,0),35,5,'Y',24)
        ring('brass',(0,s*22,0),30,26,3,'Y',16)
        C('armour',(0,s*23,0),10,6,'Y',12)
        nuts('Y',(0,s*22,0),21,2,6)
    b('iron',(26,0,20),(24,30,15),1)
    b('black',(38,0,20),(2,23,8))

def Assembly_Arm():
    C('iron',O,23,38,n=20)
    C('yellow',(0,0,16),25,9,n=20)
    nuts('Z',(0,0,21),18)
    P('yellow',[(0,-14),(0,14),(39,22),(117,15),(128,8),(128,-9),(107,-12),(45,-5)],21,O,'XZ',1.1)
    for s in S:
        b('iron',(69,s*11,7),(76,3,8),0,(0,4,0))
        C('teal',(126,s*15,0),18,9,'Y',16)
        C('steel',(126,s*21,0),11,5,'Y',12)
        C('rust',(126,s*24,0),6,4,'Y',6)
    b('bands',(59,-13,9),(45,1,8))
    hose('rubber',[(0,0,20),(13,0,33),(44,0,35),(105,0,28),(129,0,14)],3,8)
    for x in (33,87):b('steel',(x,0,23 if x==33 else 20),(4,9,23))
def Assembly_Fore():
    C('iron',O,14,19,'Y',16)
    P('ocean',[(-9,0),(9,0),(18,-41),(10,-78),(-10,-78),(-13,-43)],18,O,'XZ',1.35)
    C('silver',(0,0,-82),9,27,n=14)
    C('yellow',(0,0,-98),13,16,n=16)
    C('iron',(0,0,-110),10,10,n=16,end=6)
    C('copper',(0,0,-120),4,15,n=12,end=2)
    for s in S:
        C('iron',(1,s*10,-48),8,4,'Y',12)
        C('silver',(1,s*13,-48),4,4,'Y',6)
        R('steel',(-10,s*8,-12),(-14,s*8,-61),2)
    hose('rubber',[(9,0,-4),(23,0,-15),(30,0,-61),(25,0,-85),(11,0,-98)],2.5,8)
    b('yellow',(1,-9.1,-27),(15,1,9))

def pitch(k,x,z,u,v,y,span,t):
    # A folded roof sheet, ridge flashing or glazing bar in the same slope frame.
    b(k,((x+u)/2,y,(z+v)/2),(math.hypot(u-x,v-z),span,t),0,(0,-math.degrees(math.atan2(v-z,u-x)),0))

def roof(hall):
    i=batch()
    end,side,z,n,rise=(432,194,404,3,106) if hall else (183,184,354,2,83)
    dx=2*end/n
    for j in range(n):
        x=-end+j*dx
        u=x+dx*.195
        v=x+dx
        top=z+rise
        pitch('milk' if hall else 'haze',x,z,u,top,0,side*2-12,4)
        pitch('slate',u,top,v,z,0,2*side,7)
        for l in range(11):
            y=(l-5)*(side-5)/5
            pitch('iron',x,z,u,top,y,4,11)
            pitch('steel' if l%3==0 else 'iron',u,top+4,v,z+4,y,3,4)
        for f in (.05,.53,.96):
            b('teal',(x+(u-x)*f,0,z+rise*f),(9,2*side,6))
        b('ocean',(u,0,top+3),(15,side*2+3,9),1)
        b('iron',(x+4,0,z+2),(14,side*2+4,13))
        for s in S:
            y=s*(side-8)
            P('teal' if j%2==0 else 'ocean',[(x,z),(u,top),(v,z)],8,(0,y,0),'XZ',0)
            pitch('cream',x,z,u,top,y+s*6,5,8)
            pitch('steel',u,top,v,z,y+s*6,5,9)
            for l in range(5):
                length=(dx*.40)*(1-l*.13)
                b('ink',(u+length*.42,y+s*4.3,z+15+l*9),(length,1.8,7))
                b('armour',(u+length*.42,y+s*7,z+18+l*9),(length+3,5,2),0,(-s*21,0,0))
            for k in (.15,.45,.8):
                bolt((u+(v-u)*k,y+s*8.6,top-rise*k),'Y',1.6)
        # Salvaged tin patches over the high seams.
        y=(-1)**j*78
        pitch('rust',u+13,top+6-rise*13/(v-u),u+67,top+6-rise*67/(v-u),y,63,2)
        pitch('armour',u+15,top+7-rise*15/(v-u),u+65,top+7-rise*65/(v-u),y,57,2)
    for s in S:
        y=s*(side-10)
        b('iron',(0,y,z-23),(end*2+8,21,49))
        b('teal',(0,y+s*10,z-24),(2*end,5,38))
        for t in (z-46,z-2):b('yellow' if t==z-46 else 'steel',(0,y+s*6,t),(2*end+6,15,5))
        for l in range(-6,7):
            b('iron',(l*end/6.2,y+s*12,z-24),(7,3,39))
            for f in (-12,12):bolt((l*end/6.2,y+s*13.6,z-24+f),'Y',1.55)
        b('ocean',(s*(end-9),0,z-23),(18,2*side-10,47))
        b('iron',(s*(end-6),0,z-45),(23,2*side,6))
    # Emblem, rolled edges and two surface-mounted enamel boards.
    plate('brname',(0,-side-5,z-24),508 if hall else 319,45 if hall else 41,-90)
    if not hall:group(i,O,90)

def post(x,y,z):
    b('iron',(x,y,z/2),(18,18,z))
    b('teal',(x,y,z/2),(13,21,z-10))
    b('iron',(x,y,9),(30,30,18),1)
    b('yellow',(x,y,21),(25,25,7))
    for h in (38,z-22):
        b('ocean',(x,y,h),(24,24,25))
        for s in S:
            bolt((x,y+s*12.1,h),'Y',2.8)
            bolt((x+s*12.1,y,h),'X',2.8)

def pressbay(x,index):
    i=batch()
    b('iron',(0,0,22),(183,139,27),2.5)
    b('ocean',(0,0,48),(161,125,36),3)
    b('steel',(0,0,67),(174,135,10),1)
    b('blued',(0,-6,76),(101,88,9),1)
    C('steel',(0,-6,81),30,6,n=20)
    for s in S:
        P('teal',[(s*u,z) for u,z in [(49,70),(85,70),(73,200),(69,284),(43,313),(31,300),(45,230),(52,193)]],
          90,(0,5,0),'XZ',1.75)
        P('ocean',[(s*u,z) for u,z in [(56,73),(79,73),(65,220),(52,220),(59,183)]],9,(0,-42,0),'XZ',0)
        C('steel',(s*58,-50,146),5,142,n=10)
        for z in (86,192):
            C('brass',(s*58,-50,z),8,13,n=10)
        for z in (27,48):
            bolt((s*66,-69.5 if z==27 else -62.6,z),'Y',3)
        for z in (247,281):bolt((s*52,-40,z),'Y',3)
        b('iron',(s*43,-6,249),(43,101,80),2)
        b('teal',(s*41,-5,278),(44,106,48),1.5)
    # Shaft is ahead of the moving rod. Split bridge leaves a continuous central bore.
    ring('iron',(0,-6,237),29,17.8,56,n=18)
    ring('brass',(0,-6,210),30,17.8,8,n=18)
    for s in S:b('ocean',(0,-6+s*41,260),(118,33,76),2)
    C('iron',(0,-74,263),26,40,'Y',16)
    C('silver',(0,-84,263),11,40,'Y',14)
    b('bands',(0,-63,218),(94,3,11))
    for s in S:
        b('armour',(s*62,4,308),(17,60,15),1)
        C('iron',(s*62,7,319),7,9,n=8)
    # Oil pipe returns, glass sight and pressure dial.
    hose('copper',[(-71,-34,95),(-85,-34,108),(-85,-34,264),(-68,-34,284)],3)
    hose('rubber',[(61,5,308),(62,5,332),(82,4,342),(95,29,332),(95,85,248)],3.5)
    C('iron',(78,-53,169),15,15,'Y',16)
    C('cream',(78,-61,169),12,2,'Y',16)
    b('red',(79,-62.2,171),(2,1,15),0,(0,index*29-28,0))
    b('iron',(0,-72,44),(106,18,45),2)
    plate(('one','two','three')[index],(0,-81.2,44),44,30,-90)
    for s in S:
        C('iron',(s*37,-82,45),7,6,'Y',10)
        C('amber' if s>0 else 'red',(s*37,-86,45),4.5,4,'Y',10)
    group(i,(x,-50,0))

def transfer(s):
    # Keep Y +-55 and the whole first 60 cm of the socket unobstructed.
    for t in S:
        b('iron',(s*408,t*65,49),(58,19,98),1)
        b('yellow',(s*436,t*63,50),(8,15,100))
        for z in (15,84):bolt((s*439.65,t*64,z),'X',2)
        b('ocean',(s*413,t*154,178),(20,60,356))
        for z in (33,173,317):b('iron',(s*414,t*154,z),(25,63,8))
        for z in range(68,150,13):b('steel',(s*426,t*154,z),(5,49,5),0,(0,s*23,0))
    if s<0:
        b('iron',(-352,0,40),(56,96,8))
        for t in S:
            b('yellow',(-354,t*46,49),(52,6,16))
            b('teal',(-377,t*112,173),(25,22,346))
            beam('iron',(-375,0,190),(-376,t*110,106),13,15)
        C('iron',(-366,0,190),17,28,'X',16)
        C('steel',(-378,0,190),9,18,'X',12)
        b('ocean',(-356,0,143),(25,213,186))
        # Serrated pickup apron below the lower arc of the wheel.
        for y in S:
            b('iron',(-372,38*y,71),(10,10,53))
            b('yellow',(-374,y*33,75),(9,6,41))
        for j in range(4):
            C('steel' if j%2 else 'iron',(-373,0,50+j*13),5.5,63,'Y',10)
        b('rust',(-384,0,96),(30,67,4))
        for j in range(-3,4):b('brass',(-389,j*9,98),(15,3,2))
        # Open riveted funnel with angled cheeks and rolled mouth above the bucket rim.
        for t in S:
            b('yellow',(-374,t*118,347),(109,7,10))
            b('ocean',(-374,t*92,317),(104,6,80),0,(-t*40,0,0))
        for x in (-425,-323):
            P('teal',[(-67,286),(67,286),(120,349),(-120,349)],5,(x,0,0),'YZ',0)
            b('yellow',(x,0,348),(9,246,10))
            for y in range(-90,91,30):bolt((x-2.55,y,339),'X',2)
        plate('feedin',(-429,0,315),70,34,180)
        for t in S:
            beam('iron',(-423,t*117,342),(-379,t*112,246),9,9)
    else:
        b('ocean',(373,0,233),(36,263,242),2)
        b('iron',(418,0,108),(41,150,18))
        b('bands',(439,0,106),(2,139,11))
        plate('out',(432,0,144),87,34)
        b('iron',(408,0,143),(44,94,40))
        P('steel',[(311,77),(380,38),(380,44),(311,83)],94,O,'XZ',0)
        for t in S:
            P('yellow',[(311,76),(380,38),(380,56),(311,98)],5,(0,t*46,0),'XZ',0)
            b('teal',(403,t*107,215),(30,39,278))
        for y in (-55,55):
            C('iron',(400,y,261),45,34,'X',20)
            C('black',(418,y,261),37,4,'X',20)
            for j in range(-3,4):b('armour',(423,y,261+j*9),(7,2*math.sqrt(37**2-(j*9)**2),4),0,(0,25,0))
            ring('steel',(422,y,261),41,37,6,'X',24)

def Press():
    roof(True)
    for s in S:
        for t in S:post(420*s,177*t,358)
        b('iron',(0,s*167,7),(866,66,14),1)
        b('teal',(0,s*175,15),(854,42,9))
        transfer(s)
    b('armour',(0,0,5),(749,315,10))
    for j in range(8):
        x=-357+j*102
        b(('teal','armour','ocean')[j%3],(x,179,183),(102,10,347))
        b('iron',(x-50,182,180),(6,15,346))
        for z in (60,254,328):bolt((x-50,190,z),'Y',2)
        b('glass',(x,185,265),(88,5,108))
        for z in (209,267,321):b('steel',(x,188,z),(94,5,5))
    for z in (65,201,332):b('iron',(0,168,z),(827,14,9))
    for j,x in enumerate(stations):
        pressbay(x,j)
        b('iron',(x,-115,349),(123,36,11),1)
        b('bulb',(x,-115,342),(111,24,5))
        for t in S:b('steel',(x+47*t,-115,373),(4,4,45))
    # Shared manifold and tie straps across the back.
    for j in range(3):
        y=126+j*13
        hose(('rust','copper','iron')[j],[(-358,y,75),(-358,y,283+j*18),(-306,y,314+j*15),(311,y,314+j*15),(351,y,264),(351,y,83)],6,8)
    for x in (-310,-82,132,338):
        b('iron',(x,0,389),(12,373,23))
        for s in S:beam('steel',(x,s*181,350),(x,s*123,390),8,8)
    # Annealing firebox and stack.
    b('iron',(-351,-148,108),(117,79,180),3)
    b('rust',(-351,-148,197),(123,84,12),1)
    b('ocean',(-351,-185,103),(110,15,156),1)
    b('black',(-351,-193,123),(93,7,74),1)
    b('fire',(-351,-197,121),(78,2,57))
    for j in range(-3,4):b('iron',(-351+j*11,-198.5,119),(4,3,58))
    for z in (88,153):b('rust',(-351,-197,z),(96,5,7))
    for z in (43,54,65):b('steel',(-351,-194,z),(75,5,4))
    C('iron',(-343,-137,359),23,316,n=18)
    for z in (212,302,479,514):C('rust',(-343,-137,z),26,10,n=18)
    C('black',(-343,-137,520),21,3,n=20)
    for t in S:b('steel',(-343+t*19,-137,532),(4,5,30))
    C('iron',(-343,-137,549),33,11,n=20,end=19)
    b('iron',(366,-153,97),(82,80,156),2)
    b('teal',(366,-193,99),(79,6,144),1)
    for z in range(47,113,10):b('armour',(366,-197,z),(61,4,4))
    plate('line',(366,-198,142),54,41,-90)
    b('ocean',(0,-167,31),(570,20,28))
    plate('view',(0,-180,33),247,26,-90)
    for s in S:
        beam('iron',(415*s,-173,288),(347*s,-173,357),13,15)
        for x in (360,390):
            C('iron',(x*s,-188,378),10,12,'Y',12)
            C('amber',(x*s,-195,378),7,6,'Y',12)


def assembly_rack():
    for s in S:
        b('iron',(-123,s*155,155),(12,10,285))
        for z in (23,213,280):b('teal',(-145,s*155,z),(45,12,12))
    # Spare tubes are stored breech-down behind two transverse stays.
    for j in range(5):
        y=-133+j*37
        length=(232,195,242,213,231)[j]
        x=-140
        C('blued',(x,y,28+length/2),8.5,length,n=12,end=6)
        for z,r,l,k in [(42,15,33,'ocean'),(62,13,8,'silver'),(83,12,31,'iron'),
                        (96,12.6,4,'brass'),(length+5,9,7,'steel')]:
            C(k,(x,y,z),r,l,n=12)
        C('iron',(x,y,length+20),8,20,n=12,end=13)
        C('black',(x,y,length+30.3),10,1,n=12)
    for z in (29,105,186):
        b('iron',(-118,-65,z),(8,184,9))
        for y in (-149,17):
            bolt((-113,y,z),r=2.8)
            b('yellow',(-139,y,z),(47,7,12))
    # Receiver castings in tagged shelves, each with its own trunnion.
    for z in (26,99,172,245):
        b('iron',(-142,98,z),(62,139,7))
        b('yellow',(-110,98,z),(4,139,5))
        if z==245:continue
        b('ocean',(-140,94,z+28),(47,106,43),3)
        b('steel',(-140,94,z+51),(49,112,6))
        b('black',(-116,74,z+27),(4,48,11))
        C('iron',(-113,124,z+25),17,12,'X',12)
        C('yellow',(-106,124,z+25),10,5,'X',10)
        for y in (53,91):bolt((-115,y,z+13),r=2)
    b('steel',(-143,28,139),(50,5,233))
    b('teal',(-154,0,17),(44,330,15))

def bench():
    for x in S:
        for y in S:
            b('iron',(x*63,y*118,48),(16,18,82),1)
            b('rust',(x*63,y*118,14),(23,26,12))
            b('yellow',(x*63,y*118,69),(18,19,7))
        b('ocean',(x*64,0,68),(14,244,35))
    b('iron',(0,0,82),(156,286,13),2)
    b('walnut',(0,0,90),(153,282,8),.7)
    b('steel',(0,0,94),(126,128,2))
    for y in S:
        b('teal',(5,y*98,45),(128,59,64),2)
        for z in (29,46,63):
            b('armour',(71,y*98,z),(5,51,15),.55)
            b('brass',(75,y*98,z),(6,19,4),.4)
        for x in (-55,55):C('iron',(x,y*76,95),4,3,n=8)
    plate('view',(80,0,64),199,21)
    # Bench vise, sliding tommy bar and worn parallel jaws.
    C('iron',(28,108,98),24,8,n=16)
    b('teal',(28,108,110),(54,29,20),2.5)
    for x in (17,48):
        b('ocean',(x,108,122),(13,39,20),1)
        b('steel',(x,108,132),(14,43,6))
    C('silver',(57,108,111),5,36,'X',10)
    C('iron',(76,108,111),7,9,'X',10)
    C('silver',(76,108,114),2,37,n=8)
    for z in (96,132):C('rust',(76,108,z),3,4,n=8)
    # Oil can, loose fasteners and roll of sockets on the other end.
    C('rust',(49,-114,106),10,24,n=14,end=8)
    C('brass',(49,-114,119),5,4,n=10)
    hose('copper',[(49,-114,120),(47,-114,132),(33,-114,141)],1.6)
    hose('iron',[(56,-114,113),(63,-114,114),(63,-114,101),(56,-114,102)],1.5)
    b('iron',(12,-110,96),(30,61,5),.5)
    for j in range(5):ring('steel',(12,-131+10*j,102),4,2.5,9+j,n=8)
    for x,y in [(45,-82),(31,-94),(38,-84)]:ring('brass',(x,y,96),5,2.8,4,n=6)

def hoist():
    for y in S:
        b('iron',(94,156*y,157),(12,13,289))
        beam('yellow',(94,153*y,239),(94,103*y,292),8,9)
    for z in (281,303):b('iron',(94,0,z),(27,325,6))
    b('yellow',(94,0,292),(9,317,18))
    b('ocean',(94,-110,272),(49,69,36),3)
    for s in S:
        for j in (-1,1):C('iron',(94+16*s,-110+j*22,286),11,10,'X',12)
        C('steel',(94,-110+s*22,267),12,16,'Y',14)
        R('rubber',(94,-110+s*14,260),(94,-110+s*8,198),2)
    plate('load',(120,-110,269),52,22)
    C('iron',(94,-110,198),14,12,'X',14)
    C('yellow',(102,-110,198),12,5,'X',12)
    C('silver',(106,-110,198),5,4,'X',6)
    hose('yellow',[(94,-110,192),(94,-110,184),(94,-121,173),(94,-120,166),
                    (94,-114,161),(94,-105,162),(94,-99,171)],4,8)
    # Cantilever and the toothed swivel bearing.
    b('iron',(-79,94,125),(26,24,232),2)
    for z in (24,189,232):b('yellow',(-79,94,z),(31,31,8))
    C('teal',(-79,94,235),26,11,n=20)
    C('steel',(-79,94,240),21,2,n=16)

def Assembly():
    roof(False)
    b('iron',(0,0,5),(380,380,10),1.7)
    for s in S:
        for t in S:post(171*s,171*t,311)
        b('teal',(0,s*172,48),(326,17,78))
        b('iron',(0,s*172,88),(330,21,9))
        b('yellow',(0,s*172,95),(330,19,5))
        b('ocean',(-112,s*173,194),(107,15,218))
        b('iron',(-58,s*174,199),(10,18,212))
        for z in (127,202,275):
            b('armour',(-112,s*182,z),(96,4,64))
            for x in (-149,-77):bolt((x,s*184,z),'Y',2)
        for z in (39,76):
            for x in range(-140,141,40):bolt((x,s*181,z),'Y',2.5)
        beam('teal',(167,s*165,244),(167,s*105,307),11,14)
        b('iron',(172,s*168,164),(26,22,81))
        b('yellow',(184,s*168,164),(5,20,72))
        tag('bands',(187,s*168,163),18,54)
        # Bracket lamp and enamel reflector under the name.
        b('iron',(171,s*132,306),(31,27,11))
        C('iron',(173,s*132,299),14,11,n=14,end=8)
        C('amber',(173,s*132,292),11,6,n=14)
    b('ocean',(-176,0,157),(14,329,299))
    for j in range(-4,5):
        b('iron',(-184,j*37,155),(6,6,301))
        b('teal',(-167,j*37,155),(5,5,301))
    for z in (30,166,284):b('steel',(-184,0,z),(9,337,9))
    for j in range(4):
        b('armour',(-186,(-1)**j*92,56+60*j),(6,109,54))
    assembly_rack()
    bench()
    hoist()
    # Task light has its own bent stem, switch box and cable.
    b('teal',(-48,-121,102),(35,34,14),1)
    hose('steel',[(-48,-121,107),(-48,-121,188),(-38,-119,203),(-17,-108,214),(11,-96,214)],3.8)
    C('iron',(11,-96,211),7,15,n=12)
    C('yellow',(11,-96,201),23,16,n=18,end=10)
    C('bulb',(11,-96,192),20,4,n=18)
    hose('rubber',[(-48,-121,105),(-64,-129,85),(-74,-146,64),(-73,-164,71)],2,7)
    b('iron',(-52,0,305),(26,173,9))
    b('bulb',(-52,0,298),(19,166,6))
    plate('line',(160,0,34),60,35)
    b('ocean',(147,0,33),(23,89,47),1)
    # Rolled foot guard on two return plates.
    for s in S:
        b('iron',(109,s*37,21),(81,8,20))
        b('yellow',(145,s*47,36),(19,5,34))
        bolt((157,s*42,17),r=2)
    b('steel',(146,0,57),(26,91,4),.7)

