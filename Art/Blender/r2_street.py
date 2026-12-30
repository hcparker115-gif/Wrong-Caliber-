
"""The Boulevard. Centimetres, Blender +X towards the road, UE Y = -Blender Y."""
from fk_common import *
from cityworld import debris
from random import uniform as U,choice as pick,random as chance
b=block
def foundation(dx,dy):
    b('ash',(0,0,9),(dx*2,dy*2,18),2)
    b('con',(-12,0,22),(dx*2-38,dy*2-20,8),1)
def returns(back,front,width,h,stories,mat='spall',style='sash',right=None):
    # Recessed service elevations, each with a return onto the rear.
    for a,x,l,c in [(180,back,width*2,0),(90,width,(right if right!=None else front)+back,(back-(right if right!=None else front))/2),(-90,width,front+back,(front-back)/2)]:
        start=batch()
        b(mat,(x-21,c,h/2+13),(42,l,h-26))
        count=round(l/348);pitch=(l-55)/count
        for j in range(stories):
            z=26+(h-26)*(j+.5)/stories
            b('ash',(x+3,c,26+(h-26)*(j+1)/stories-17),(19,l,32))
            for u in range(count):
                y=c+(u+.5-count/2)*pitch
                if j==0 and u%3==0:
                    b('iron',(x+1,y,154),(13,pitch*.62,256))
                    for v in range(5):b('slate',(x+10,y,90+v*34),(5,pitch*.58,5))
                else:
                    b(style if chance()<.8 else 'sash2',(x+1,y,z),(8,pitch*.54,176))
                    b('con',(x+10,y,z-91),(28,pitch*.61,12))
        for t in S:
            y=c+t*(l/2-64)
            C('iron',(x+11,y,h/2+37),8,h-74,n=8)
            for v in range(stories):b('rust',(x+10,y,165+v*(h-26)/stories),(27,22,9))
        group(start,O,a)
def ribs(x,y,z,wid,height,trim='iron',n=3):
    for i in range(n+1):b(trim,(x,y+wid*(i/n-.5),z),(13,8,height))
    for v in (-.49,.25,.49):b(trim,(x,y,z+height*v),(13,wid,8))
def crack(x,y,z,wid,height):
    P('glass',[(-wid/2,0),(wid/2,0),(wid/2,height*.79),(.16*wid,height*.09),(-.06*wid,height*.31),(-.32*wid,height*.07),(-.5*wid,height*.55)],3,(x,y,z),'YZ',0)
def hotel():
    foundation(800,1600)
    returns(750,535,1540,2370,7,'plaster','sash',-34)
    b('soot',(-393,0,1190),(665,3020,2327))
    b('dark',(207,0,218),(538,3030,383))
    for n in range(6):
        z=420+n*325;end=[10,9,9,8,8,7][n];edge=-1550+310*end
        b('soot',(159,(edge-1550)/2,z+151),(440,edge+1550,302))
        b('ash',(422,(edge-1550)/2,z+152),(95,edge+1550,302))
        for j in range(end):
            y=-1395+310*j
            b('plaster',(494,y,z+38),(86,310,77))
            b('spall',(494,y,z+286),(86,310,78))
            for t in S:b('plaster',(492,y+116*t,z+162),(85,76,175))
            b(pick(['sash','sash','sash2','blindwall']),(475,y,z+162),(11,158,175))
            b('con',(508,y,z+74),(96,183,13))
            b('walnut',(489,y,z+162),(18,7,174))
            b('walnut',(490,y,z+192),(18,157,7))
            if j in (0,3,6,9):
                b('con',(542,y-122,z+156),(27,48,310))
                b('buff',(557,y-122,z+181),(7,23,221))
            if (j+n*3)%9==2:
                for q in range(3):b('wood',(554,y,z+100+45*q),(10,192,22),0,(U(-16,13),0,0))
        b('con',(513,(edge-1550)/2,z+314),(82,edge+1550,23))
        if end<10:
            # Irregular remaining tongue of floor, exposed wallpaper, plaster teeth, piping.
            reach=min(1530,edge+U(245,502))
            pts=[(-82,edge-20),(524,edge-20),(524,edge+60),(447,edge+48),(468,edge+121),(311,edge+115),(260,edge+181),(167,edge+170),(114,reach),(11,reach-37),(-82,reach)]
            P('spall',pts,30,(0,0,z+3),'XY',0)
            b('brick',(179,edge,z+161),(434,23,297))
            b('plaster',(-44,(edge+1530)/2,z+160),(31,1530-edge,290))
            P('spall',[(0,0),(138,0),(132,78),(99,63),(102,141),(52,130),(47,218),(0,231)],43,(505,edge,z),'YZ',0)
            beam('rust',(12,reach-45,z+24),(399,edge+43,z+285),16,13)
            for q in range(6):
                R('rust',(465-q*43,edge+34,z+6),(471-q*48,edge+U(141,229),z+U(-96,33)),2.6,5)
            debris(196,edge+78,z+18,164,41,13,.79)
            b('con',(21,reach-40,z+67),(103,177,20),0,(19,7,19))
    for j in range(10):
        y=-1395+j*310
        if j not in (4,5):
            b(pick(['sash2','factory']),(485,y,214),(17,266,308))
            ribs(514,y,211,248,315,'walnut')
            b('ash',(518,y,61),(92,310,70))
        if j!=5:
            b('spall',(520,y-155,222),(103,61,392),2)
            for z in (67,350,392):b('con',(520,y-155,z),(125,83,37))
    b('plaster',(529,1543,217),(76,56,382))
    for z,wid,h in [(411,3100,55),(445,3100,14)]:
        b('con',(539,0,z),(142,wid,h),2)
    # Cornice stops short of the collapse. A rusted sign armature has lost its vowels.
    b('ash',(-377,0,2376),(733,3074,31))
    b('con',(237,-465,2382),(604,2170,38))
    for z,h,x in [(2399,27,579),(2433,44,555),(2461,18,573)]:
        b('spall',(506,-465,z),(2*(x-506),2189,h),1)
    for t in S:b('con',(-380,t*1530,2410),(720,39,85))
    gantry=batch()
    for y in (-1300,-1100,-913,-600,-330,-22,316):
        b('rust',(455,y,2500),(11,13,200))
        beam('iron',(455,y,2580),(279,y,2392),9)
    for z in (2485,2574):b('iron',(471,-492,z),(16,1829,12))
    for j,letter in enumerate('GR ND H T L'):
        if letter==' ':continue
        y=-1310+j*165
        strokes={'G':'abdefg','R':'abefgc','N':'efbc','D':'abcdef','H':'efgbc','T':'a','L':'fed'}
        for key in strokes[letter]:
            yy,zz,wid,h={'a':(0,2584,113,23),'b':(49,2551,21,77),'c':(49,2489,21,72),'d':(0,2460,113,21),'e':(-49,2489,21,74),'f':(-49,2552,21,77),'g':(0,2522,109,20)}[key]
            if letter=='R' and key=='c':continue
            if letter=='G' and key=='b':zz=2491
            b('brass',(490,y+yy,zz),(24,wid,h),1)
        if letter=='N':beam('brass',(490,y-48,2586),(490,y+48,2460),23,22)
        if letter=='R':beam('brass',(490,y,2524),(490,y+53,2452),24,21)
        if letter=='T':b('brass',(490,y,2520),(24,24,134))
    group(gantry,(79,0,0))
    # Revolving drum, fixed brass stiles, cracked wings and a blocked canopy.
    for z in (42,332):
        C('brass',(537,0,z),177,22,n=32)
        C('walnut',(537,0,z+12),169,8,n=32)
    for a in (15,105,195,285):
        i=batch()
        b('brass',(158,0,189),(12,13,273))
        b('brass',(79,0,165),(158,9,11))
        b('glass',(80,0,235),(144,4,121))
        group(i,(537,0,0),a)
    for t in S:
        for y in (184,280):
            C('brass',(559,y*t,188),10,320,n=10)
        b('wine',(518,235*t,202),(26,95,344))
    C('brass',(537,0,185),11,283,n=12)
    b('wine',(619,0,368),(342,880,63),4)
    b('brass',(623,0,342),(344,898,9),1)
    sign('hotel',793,0,370,830,55,'walnut',6)
    # Dense casings on a compound slope. Individual projecting rounds break the outline.
    for t in S:
        beam('brass',(673,t*103,44),(673,t*103,331),9,9)
        beam('brass',(673,t*103,211),(577,t*161,211),8,8)
    vs=[];fs=[]
    for j in range(10):
        z=26+33*j
        for m in range(15):
            u=m/7-1;y=u*(207-j*11)
            x=777-j*25-103*u*u+U(-15,14)
            if abs(u)==1:x=432
            vs.append((x,y,z if j==0 else z+U(-12,12)))
            i=len(vs)-1
            if j and m:fs.append((i-16,i-15,i,i-1))
    mesh('casings',vs,fs)
    for j in range(121):
        z=U(38,320);u=U(-.88,.88);y=u*(215-z/3)
        x=777-(z-26)*.76-103*u*u+U(-6,13)
        i=batch()
        C(pick(['brass','brass','gilt','rust']),(0,0,0),5.1,27,'Y',6)
        C('copper',(0,17,0),4.8,10,'Y',6,end=.8)
        turn(i,(x,y,z),(U(-75,75),0,U(-44,44)))
    for y in (-1054,1090,284,-253):
        debris(673,y,26,71,185,22,.58)


def mannequin(x,y,z,a,pose):
    i=batch()
    C('iron',(0,0,3),31,6,n=12)
    L('bone',(0,0,0),[(0,81),(13,83),(16,93),(11,107),(17,123),(18,133),(8,139),(5,146),(0,146)],n=10)
    L('bone',(2,0,0),[(0,143),(7,144),(10,152),(10,162),(7,167),(0,170)],n=10)
    for s in S:
        knee=(s*8+3,s*12,50); foot=(s*8,s*(17+pose*2),11)
        R('bone',(0,9*s,90),knee,7,7);R('bone',knee,foot,5,7)
        b('bone',(foot[0]+5,foot[1],9),(21,10,7),1.7)
        elbow=(5,26*s,103);hand=(8,28*s,75)
        if (s==1 and pose%2) or (s==-1 and pose==2):elbow=(4,40*s,109);hand=(9,15*s,103)
        if s==-1 and pose==3:elbow=(8,-43,139);hand=(12,-57,164)
        if not (pose==4 and s==1):
            R('bone',(0,15*s,129),elbow,5.8,8)
            R('bone',elbow,hand,4.2,8)
            R('bone',hand,V(hand)+(V(hand)-V(elbow))*.28,3.5,7)
    if pose in (1,3):
        L('wine',(0,0,0),[(0,75),(24,75),(13,106),(18,123),(19,131),(0,129)],n=12)
        C('wine',(1,0,163),20,3,n=14)
        C('wine',(1,0,168),11,10,n=14,end=8)
    group(i,(x,y,z),a)
def store():
    foundation(900,1500)
    returns(845,667,1440,1540,4,'brick12x30','factory')
    b('soot',(-184,0,791),(1248,2834,1530))
    b('ash',(-91,0,1542),(1519,2870,36))
    for s in S:
        b('con',(-73,s*1442,1582),(1511,39,95))
        b('spall',(-73,s*1442,1638),(1521,48,18))
    for j in range(8):
        y=-1260+j*360
        for m in range(3):
            z=467+m*356
            b('brick12x15',(546,y,z+56),(224,360,112))
            b('dark',(496,y,z+220),(124,360,216))
            b('con',(599,y,z+114),(142,351,21))
            b('verdigris',(624,y,z+329),(79,334,34))
            if chance()<.64:b('factory',(572,y,z+219),(8,307,194))
            else:
                for u in (-1,0,1):crack(588,y+u*98,z+124,97,191)
                if j%2:
                    for u in range(2):b('wood',(625,y,z+166+68*u),(7,285,20),0,(U(-9,9),0,0))
            ribs(598,y,z+218,301,195,'iron',4)
            b('verdigris',(665,y,z+50),(12,243,68))
            for v in (-1,0,1):b('brass',(674,y+v*86,z+51),(9,7,53))
        b('ash',(655,y,1570),(123,360,81))
        b('con',(661,y,1624),(158,360,29))
    for j in range(9):
        y=-1440+360*j
        h=1674 if j%4==0 else 1641
        b('spall',(654,y,(h+26)/2),(138,63,h-26),2)
        b('ash',(695,y,219),(126,87,386),2)
        b('con',(655,y,h+13),(156,73,26),1)
        for t in S:b('buff',(727,y+t*17,1052),(14,10,1121))
    for z,h,k in [(382,26,'brass'),(424,70,'verdigris'),(461,13,'brass')]:
        b(k,(722,0,z),(190,2938,h),1)
    sign('store',822,0,423,1760,81,'iron',10)
    # Open display windows with plywood staging, stepped plinths and a few shards left.
    for j in range(8):
        y=-1260+j*360
        b('walnut',(494,y,201),(90,357,356))
        b('velvet',(549,y,204),(16,337,294))
        if j in (3,4):
            b('glass',(651,y,194),(18,340,322))
            ribs(666,y,193,322,330,'brass',3)
            for t in S:b('brass',(682,y+t*47,155),(13,7,72),1)
            continue
        b('ash',(651,y,56),(261,310,63),1)
        b('putty',(651,y,89),(267,318,10),1)
        for u in range(7):b('wine',(563,y-123+41*u,223),(17,18,249))
        b('glass',(711,y,330),(11,312,65))
        ribs(734,y,329,312,67,'brass',4)
        for u in S:
            b('iron',(735,y+151*u,188),(19,12,220))
            b('glass',(729,y+133*u,193),(5,28,195))
        crack(738,y,94,272,104 if j%2 else 56)
        b('putty',(645,y-52,107),(102,94,26))
        mannequin(660,y-52,120,U(-34,22),j%5)
        if j in (1,2,6):mannequin(673,y+56,94,U(-11,51),(j+2)%5)
        if j in (0,7):
            for u in range(5):b('buff' if u%2 else 'linen',(655,y+71,104+19*u),(52,70,18),0,(0,0,U(-12,12)))
        debris(817,y,26,34,123,15,.49)
        for u in range(8):
            P('glass',[(-7,-5),(13,-2),(U(-5,8),9)],1,(U(788,875),y+U(-113,113),26.7),'XY',0)
        for t in S:
            b('brass',(760,y+t*137,61),(8,6,49))
            b('brass',(760,y,61+t*18),(8,275,4))
    # Sagging sailcloth across the pilasters, held on by two ties.
    vs=[];fs=[]
    for j in range(17):
        u=j/16; y=-1290+1280*u;z=1274-176*u-126*sin(pi*u)
        x=782+19*sin(u*27)
        vs.extend([(x+36,y,z-275),(x,y,z)])
        if j:fs.append((2*j-2,2*j,2*j+1,2*j-1))
    mesh('sale',vs,fs)
    for j in (0,16):
        R('rubber',vs[2*j+1],(732,-1440 if j==0 else 0,1350 if j==0 else 1166),4)
    for j in range(4):
        y=230+300*j
        b('slate',(-466,y,1584),(300,230,50),3)
        for v in range(6):b('iron',(-466,y-90+v*36,1612),(282,11,8))

from r2_gate import gate

def lamp():
    b('iron',(0,0,4),(60,60,8),2)
    L('iron',O,[(0,7),(29,7),(29,15),(25,17),(23,24),(21,26),(17,96),(19,100),(19,107),(13,114),(10,125),(9,188),(0,188)],n=12)
    for z,r in [(22,24),(102,20),(126,12),(178,12)]:C('brass',(0,0,z),r,4,n=12)
    hose('iron',[(0,0,181),(0,0,257),(-6,-18,328),(-3,-14,369),(0,3,562),(0,3,595)],7,10)
    L('iron',(0,3,0),[(0,562),(11,562),(11,574),(8,580),(8,594),(17,603),(17,611),(0,611)],n=10)
    C('brass',(0,3,597),12,6,n=10)
    C('lamp',(0,3,639),15,58,n=8,end=23)
    for j in range(8):
        a=j*pi/4
        R('iron',(15*cos(a),3+15*sin(a),610),(23*cos(a),3+23*sin(a),668),1.7,5)
    L('iron',(0,3,0),[(0,666),(26,666),(26,672),(22,676),(14,691),(7,695),(5,701),(0,703)],n=8)
    L('brass',(0,3,0),[(0,698),(5,698),(6,705),(3,711),(1,720),(0,720)],n=8)
    for t in S:
        for s in S:C('rust',(23*s,23*t,10),3.2,5,n=6)
        hose('iron',[(0,3+7*t,565),(0,3+21*t,584),(0,3+23*t,598),(0,3+18*t,602),(0,3+14*t,596)],2.4,6)

    for j in range(8):
        a=j*pi/4
        beam('verdigris',(21*cos(a),21*sin(a),28),(17*cos(a),17*sin(a),94),3,3)
    C('brass',(0,3,668),26.5,3,n=8)

def tram():
    # Dropped platform car. One truck has slewed and pulled its brake lines free.
    for s in S:
        i=batch()
        b('black',(0,0,47),(277,118,38),2)
        for u in S:
            x=u*87
            C('iron',(x,0,35),10,199,'Y',12)
            for t in S:
                for k,r,y,wid in [('rust',35,69,9),('iron',32,77,13),('black',23,85,4),('slate',13,89,12)]:
                    C(k,(x,t*y,35),r,wid,'Y',20)
                b('iron',(0,t*88,58),(226,18,20),2)
                b('rust',(x,t*95,42),(37,14,34),1.5)
                for j in range(4):b('silver',(0,t*96,29+j*5),(90-j*11,12,3))
                for a in S:C('iron',(x+13*a,t*104,40),4,6,'Y',6)
        group(i,(382*s,0,0),12 if s==1 else -2)
    hull=[(-695,-79),(-643,-119),(643,-119),(695,-79),(695,79),(643,119),(-643,119),(-695,79)]
    for k,z,h in [('iron',75,19),('wine',126,90),('cream',261,28),('iron',281,13)]:
        P(k,hull,h,(0,0,z),'XY',2)
    P('ash',[(-119,286),(119,286),(114,296),(83,303),(0,309),(-83,303),(-114,296)],1280,O,'YZ',1)
    for s in S:
        b('iron',(s*660,0,292),(64,162,17),3)
        for u in S:
            y=u*118
            for z,k,h in [(82,'iron',15),(96,'brass',4),(159,'brass',6),(170,'cream',11),(254,'cream',17),(277,'rust',7)]:
                b(k,(s*267,y,z),(532,9,h))
        # Cab, rolled fender and bent catcher.
        i=batch()
        for t in S:
            b('cream',(688,t*78,206),(12,13,91))
            b('glass',(678,t*37,209),(6,72,77))
            b('brass',(693,t*40,243),(5,67,5))
            beam('iron',(695,t*68,185),(696,t*32,232),3)
            C('iron',(695,t*51,122),10,14,'X',16)
            C('red',(704,t*51,122),7,6,'X',12)
            b('iron',(691,t*63,65),(38,13,43))
            for j in range(5):
                beam('iron',(683,t*(j*15+5),72),(709,t*(j*16+5),25+(t*(j*16+5)*.19 if s>0 else 0)),4)
        b('cream',(690,0,214),(15,9,94))
        b('iron',(710,0,70),(30,182,17),3)
        b('rust',(710,0,25),(11,166,7),0,((11 if s>0 else 0),0,0))
        C('iron',(695,0,131),20,17,'X',24)
        ring('brass',(705,0,131),19,15,7,'X',24)
        C('lamp',(707,0,131),15,3,'X',20)
        sign('tram',700,0,264,157,26,'black',7)
        for t in S:
            a=batch()
            b('cream',(0,0,209),(9,66,86))
            b('glass',(6,0,209),(5,52,65))
            group(a,(667,t*98,0),t*53)
        group(i,O,180 if s<0 else 0)
    for t in S:
        i=batch()
        for j in range(10):
            y=-450+100*j
            b('wine',(119,y,126),(6,97,54))
            for z in (103,150):
                for a in S:bolt((123,y+a*42,z),r=1.8)
            b('cream',(116,y-50,211),(13,10,86))
            b('walnut',(120,y,235),(7,94,5))
            if (j+t)%4==0 or (t==1 and j==6):crack(119,y,171,88,76)
            else:b('glass',(114,y,211),(6,91,75))
            b('frost',(116,y,242),(6,89,12))
            b('brass',(119,y,172),(13,97,5))
            b('wood',(63,y,133),(64,14,93),3,(6,0,0))
            b('seat',(63,y,150),(65,21,57),3,(6,0,0))
            b('seat',(63,y+36,109),(64,62,14),3)
            R('brass',(87,y-46,163),(87,y-46,259),2,7)
        b('cream',(116,499,211),(14,12,88))
        sign('fleet',126,0,126,88,43,'wine',3)
        for s in S:
            for u in S:
                y=571*s+u*31
                iDoor=batch()
                b('walnut',(121,y,164),(11,61,178),1)
                b('glass',(127,y,200),(3,45,81))
                b('brass',(128,y,124),(3,46,6))
                for j in range(5):b('iron',(128,y,89+6*j),(3,41,3))
                if s==1 and t==-1 and u==-1:
                    turn(iDoor,(0,-7,-56),(5,0,0))
                    b('black',(119.7,539,161),(1,62,174))
                b('iron',(116,571*s+62*u,165),(11,8,185))
            for j in range(3):b('slate',(105+j*5,571*s,66-j*13),(30,121,7),1)
            R('brass',(128,s*569,128),(128,s*569,178),2,8)
        group(i,O,t*90)
    for j in range(9):
        x=-490+j*119
        b('slate',(x,0,307),(70,91,12),2)
        for v in range(5):b('iron',(x-21+11*v,0,315),(6,81,6))
    for t in S:
        R('iron',(-507,t*76,305),(241,t*54,325),4,8)
        R('rust',(241,t*54,325),(411,t*85,301),4,8)
    b('iron',(241,0,325),(17,183,10),1)
    hose('rubber',[(673,-59,71),(601,-77,18),(534,-112,9),(498,-116,25)],4)
    for j in range(4):
        x=119+68*j
        b('rust',(x,-124,124),(65,7,48),0,(0,U(-8,8),U(-3,3)))
    for y in (-102,-87):
        hose('rubber',[(6,y,72),(52,y-7,42),(143,y-9,29),(211,y,43),(248,y,71)],3.4)
    for j in range(3):beam('wood',(-321,-125,177+j*24),(-128,-125,202+j*20),8,12)


def bank():
    foundation(750,1100)
    returns(702,339,1042,1147,3,'spall')
    b('ash',(-266,0,596),(790,2039,1134))
    for j in range(6):
        b('con',(-7*j,0,34+j*16),(1486-j*22,2142-j*15,16),1.4)
    for s in S:
        for j in range(2):
            y=s*(527+348*j)
            b('spall',(228,y,558),(215,342,871))
            for z in (327,758):
                b('ash',(341,y,z),(27,245,337))
                b('factory',(358,y,z),(14,211,291))
                ribs(376,y,z,207,292,'iron',4)
                for v in range(-4,5):C('iron',(390,y+21*v,z),3,308,n=6)
                for t in S:b('con',(354,y,z+t*161),(84,256,22))
            for t in S:b('plaster',(344,y+t*144,561),(62,49,863))
        # Torn masonry ringing the vault aperture, with exposed bent reinforcing.
        p=[(0,0),(0,847),(369,847),(323,696),(284,678),(303,607),(221,592),(250,477),(145,450),(117,381),(137,351),(72,247),(104,194),(43,132),(60,85)]
        P('spall',[(s*(388-y+((U(-48,47) if j>2 else 0) if s>0 else 0)),125+z+(U(-23,19) if j>2 else 0)) for j,(y,z) in enumerate(p)],90,(290,0,0),'YZ',0)
        for j in range(4):
            hose('rust',[(292,s*355,335+j*82),(310,s*236,311+j*87),(322,s*U(143,225),U(266,345)+j*80)],3,6)
        debris(373,323*s,122,93,134,65,.95)
        debris(607,727*s,122,25,89,29,.65)
        debris(512,227*s,122,89,53,38,.66)
        for j in range(9):
            b('brick',(348,s*U(270,390),U(128,168)),(U(16,49),U(11,32),U(13,35)),0,(U(-18,20),U(-24,27),U(-35,52)))
    # Teller vault. The cut-away reveals the radial locking dogs and spindle.
    b('dark',(150,0,531),(41,798,826))
    for k,r,h,x in [('iron',243,43,182),('silver',224,22,207),('black',210,14,222),('slate',201,13,230),('iron',179,12,241),('slate',155,11,252)]:
        C(k,(x,0,367),r,h,'X',48)
    for j in range(24):
        a=tau*j/24
        C('silver',(223,216*sin(a),367+216*cos(a)),4.3,8,'X',6)
        if j%2:continue
        p=(267,129*sin(a),367+129*cos(a))
        b('silver',p,(18,22,102),1,(-j*15,0,0))
        C('brass',(281,p[1],p[2]),8,12,'X',10)
        if j%4==0:R('silver',(309,0,367),(309,93*sin(a),367+93*cos(a)),6,8)
    C('brass',(281,0,367),31,74,'X',24)
    C('iron',(325,0,367),18,16,'X',16)
    ring('brass',(309,0,367),99,87,14,'X',40)
    for s in S:
        b('iron',(254,184,367+s*107),(47,112,37),2)
        C('silver',(261,218,367+s*107),20,80,n=16)
    for y in (-927,-560,-326,326,560,927):
        # Repeated reeded columns with battered bases and Tuscan capitals.
        for z,wid,h in [(144,184,43),(188,164,45),(927,159,40),(965,192,36)]:
            b('spall',(533,y,z),(wid,wid,h),2)
        L('con',(533,y,0),[(0,204),(80,204),(80,222),(64,235),(62,259),(53,855),(62,867),(62,886),(78,897),(78,909),(0,909)],n=20)
        for j in range(14):
            a=tau*j/14
            R('plaster',(533+62*cos(a),y+62*sin(a),242),(533+53*cos(a),y+53*sin(a),853),5.7,6)
        for z,r in [(246,66),(856,59),(889,69)]:C('ash',(533,y,z),r,11,n=20)
    for z,h,wid,x,k in [(995,43,2080,644,'ash'),(1065,101,2064,624,'spall'),(1126,21,2110,657,'con'),(1162,44,2140,686,'spall')]:
        b(k,((x+126)/2,0,z),(x-126,wid,h),1)
    sign('bank',642,0,1065,1635,93,'iron',12)
    for j in range(-16,17):b('con',(657,j*62,1139),(42,34,28))
    b('ash',(-202,0,1158),(1005,2093,44))
    P('plaster',[(-1057,1183),(1057,1183),(0,1471)],406,(401,0,0),'YZ',0)
    for t in S:
        beam('spall',(616,0,1466),(616,t*1062,1187),103,48,1)
        beam('ash',(608,0,1401),(608,t*909,1171),32,22)
        for j in range(3):b('buff',(615,t*(272+j*64),1250),(43,29,121-25*j))
    b('con',(611,0,1484),(114,91,32),2)
    C('iron',(618,0,1292),94,26,'X',32)
    ring('brass',(636,0,1292),86,76,10,'X',32)
    for j in range(8):
        a=j*pi/4
        beam('brass',(640,0,1292),(640,58*sin(a),1292+58*cos(a)),13)
    # A barrier has survived the front wall.
    for t in S:
        C('brass',(561,185*t,191),7,137,n=12)
        C('iron',(561,185*t,131),25,16,n=16)
        C('brass',(561,185*t,264),12,15,n=12)
    curve('wine',[(561,-185,249),(561,-80,220),(561,0,210),(561,80,220),(561,185,249)],5,8)
    i=batch();sign('lunch',0,0,0,290,71,'walnut',7);turn(i,(581,0,210),(-6,0,0))


def cinema():
    foundation(750,1000)
    returns(695,363,947,881,2,'brick12x26','sash2')
    b('soot',(-199,0,457),(949,1858,855))
    b('ash',(-166,0,886),(1077,1901,37))
    for s in S:
        b('con',(-166,s*944,923),(1088,36,71),1)
        for j in range(5):
            y=s*(99+199*j);top=1280-76*j
            b('plaster',(342,y,top/2+13),(157,202,top-26))
            b('con',(362,y,top+10),(188,208,20),1)
            if j>1:
                b('ash',(426,y,736),(29,146,337))
                b('factory' if j%2 else 'sash2',(452,y,731),(24,121,302))
                for v in range(5):b('iron',(478,y-52+v*26,737),(14,6,303))
                for t in S:b('con',(469,y,735+t*158),(78,161,22))
            for u in S:b('spall',(447,y+75*u,top-69),(74,31,139),1)
        for j in range(3):
            y=s*(44+103*j);h=1265-j*72
            b('verdigris',(454,y,(h+492)/2),(79,84,h-492),2)
            b('brass',(499,y,(h+562)/2),(15,13,h-562))
            b('brass',(454,y,h),(91,91,17))
        for j in range(3):
            y=s*(195+j*122)
            b('iron',(441,y,173),(47,124,291))
            b('glass',(465,y,199),(12,103,194))
            for u in S:b('brass',(479,y+54*u,170),(14,7,274))
            for z in (54,106,244,299):b('brass',(475,y,z),(13,117,7))
            b('brass',(489,y,153),(13,84,7),1)
            if j==2:
                for z in (168,206):b('wood',(498,y,z),(8,144,16),0,(U(-16,13),0,0))
        for j in range(2):
            y=s*(615+216*j)
            b('verdigris',(455,y,185),(73,209,317),1)
            sign('showA' if (j==1)==(s>0) else 'showB',505,y,178,161,249,'brass',13)
            b('iron',(503,y,310),(34,181,9),1)
            b('lamp',(517,y,304),(9,155,6))
        b('ash',(490,s*952,246),(131,77,441),3)
        for z in (68,297,453):b('brass',(505,s*952,z),(131,85,12))
        debris(601,712*s,26,85,175,43,.7)
    # Glazed ticket drum and scalloped chrome sill.
    for z,r,h,k in [(66,118,80,'wine'),(108,128,11,'brass'),(163,108,104,'glass'),(226,122,21,'wine'),(245,129,13,'brass'),(275,76,51,'iron')]:
        C(k,(497,0,z),r,h,n=20)
    for j in range(-4,5):
        a=j*pi/9
        C('brass',(497+109*cos(a),109*sin(a),167),4,110,n=8)
        C('brass',(497+119*cos(a),119*sin(a),62),3,73,n=8)
    ring('brass',(607,0,167),24,19,10,'X',20)
    C('black',(608,0,167),20,6,'X',20)
    for v in range(5):b('silver',(614,0,157+v*5),(3,33,2))
    # Cantilevered reader board, blown lamps and wires, space for missing sorts.
    marquee=[(388,-918),(574,-918),(726,-692),(726,692),(574,918),(388,918)]
    for k,z,h in [('iron',315,23),('brass',334,15),('wine',410,139),('brass',484,13),('iron',499,18)]:
        P(k,marquee,h,(0,0,z),'XY',2)
    sign('title',736,0,411,1340,123,'iron',10)
    for t in S:
        i=batch()
        sign('cinema',9,0,0,252,107,'brass',7)
        group(i,(650,805*t,410),34*t)
        for j in range(2):R('iron',(449,t*(673+125*j),738),(691,t*(595+74*j),507),5,8)
        for j in range(2):
            b('wine',(521,t*(891+37*j),601),(55,21,203))
    for j in range(40):
        y=-675+34*j
        for z in (326,493):
            C('iron',(732,y,z),9,10,'X',8)
            if chance()>.24:C('lamp',(741,y,z),7,9,'X',8,end=5)
    for j in range(18):
        b('iron',(584,-686+j*81,301),(211,7,7))
        C('lamp',(636,-686+j*81,298),11,8,n=8)
    curve('black',[(735,313,324),(731,351,278),(734,452,261),(735,532,327)],3,6)
    # Elevated blade with old neon rails and a cast star.
    sign('cinema',578,0,799,1025,200,'iron',72)
    for t in S:
        for j in range(3):b('brass',(562,t*(556+38*j),799),(32,20,174-38*j),1)
        b('brass',(583,0,799+t*103),(14,1060,8))
        for j in range(4):beam('iron',(401,t*344,715+j*57),(544,t*432,715+j*57),13)
    C('wine',(527,0,1084),134,43,'X',36)
    ring('brass',(552,0,1084),132,121,17,'X',36)
    P('brass',[(sin(j*pi/8)*(110 if j%2==0 else 39),cos(j*pi/8)*(110 if j%2==0 else 39)) for j in range(16)],23,(564,0,1084),'YZ',1)
    for j in range(20):
        a=tau*j/20
        C('lamp',(558,102*sin(a),1084+102*cos(a)),5,11,'X',8)
    b('black',(617,0,121),(9,59,12))
    b('brass',(624,0,115),(27,69,5),1)
    for j in range(7):
        b('linen',(628,U(-25,25),118+j*.45),(16,8,.4),0,(0,0,U(-31,35)))
    for j in range(17):
        b('linen' if j%3 else 'wine',(U(635,722),U(-341,268),26.45),(17,8,.7),0,(0,0,U(-88,88)))
    for j in range(14):
        b('rust',(-609+j*61,0,912),(11,1828,18))
    for j in range(3):
        b('slate',(-343,507-510*j,962),(364,276,107),2)
        for v in range(7):b('iron',(-343,392-510*j+38*v,1023),(339,19,17))

