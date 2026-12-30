"""The Municipal 09 riverbus, two owners and a salvage state. Centimetres."""
from g12_station import *
A=(76*39-tau*110)/4
WHEELS=[A*(2*i/5-1) for i in range(6)]
def path(d):
    d%=2964
    if d<2*A:return -A+d,236,0
    d-=2*A
    if d<pi*110:t=d/110;s=1
    elif d<pi*110+2*A:return A-(d-pi*110),16,pi
    else:t=(d-2*A)/110;s=-1
    return s*A+110*sin(t),126+110*cos(t),t

def link():
    b('tread',O,(33,137,17),1.4)
    for s in S:
        b('iron',(0,33*s,11.5),(9,65,6.8),.6,(0,0,10*s))
        C('rust',(0,68*s,0),7,9,'Y',10)
        C('silver',(0,73*s,0),4,2,'Y',6)
        for x in (-12,12):C('blued',(x,44*s,8.5),2.4,2,n=6)

def wheel():
    C('rubber',O,100,100,'Y',36)
    C('rust',O,90,104,'Y',32)
    C('iron',O,80,108,'Y',32)
    for s in S:
        ring('tread',(0,s*54,0),77,69,7,'Y',28)
        C('armour',(0,s*56,0),42,9,'Y',20)
        C('iron',(0,s*61,0),24,8,'Y',12)
        C('silver',(0,s*66,0),14,4,'Y',8)
        for j in range(8):
            a=tau*j/8
            b('tread',(54*cos(a),s*56,54*sin(a)),(37,5,12),0,(0,-45*j,0))
            C('silver',(34*cos(a),s*61,34*sin(a)),4,4,'Y',6)

def frame(burn):
    b('coal' if burn else 'armour',(0,0,166),(1350,435,222),4)
    for s in S:
        b('tread',(0,s*229,161),(1320,24,175),3)
        b('rust',(0,s*241,124),(1280,12,32),1)
        for x in WHEELS:
            C('iron',(x,s*251,126),28,68,'Y',12)
            if not burn:
                P('iron',[(-67,236),(-24,88),(24,88),(67,236)],7,(x,s*242,0),'XZ',1)
        # Deck beams are high enough to clear a shoe even at the tangent.
        b('iron',(0,358*s,276),(1420,58,36),2)
    for x in range(-600,601,150):
        b('rust',(x,0,270),(35,771,28))
    for s in S:
        b('tread',(s*692,0,188),(47,416,178),3)
        for u in S:
            b('rust',(s*712,u*158,190),(19,42,150),1)
            if not burn:
                ring('iron',(s*730,u*158,179),20,12,14,'Y',16)
                b('iron',(s*718,u*158,179),(22,23,41),1)
        for j in range(8):b('iron',(s*716,0,133+15*j),(11,211,6),0,(0,s*15,0))

def cab(burn):
    paint='soot' if burn else 'armour'
    trim='rust' if burn else 'cream'
    # Rounded bus bonnet, divided glazing, double waist stripe and destination blind.
    B(paint,(469,0,391),(396,478,122),23,n=3)
    B('iron',(469,0,450),(400,484,19),7,n=2)
    B(trim,(469,0,445),(404,486,10),4,n=2)
    B('coal' if burn else 'blued',(463,0,514),(371,457,115),17,n=2)
    for s in S:
        for j in range(3):
            x=343+119*j
            if not burn or j%2:
                b('glass' if not burn else 'black',(x,228*s,514),(109,7,102),3)
            b(trim,(x-57,s*232,514),(9,14,115),1)
            if not burn:
                b('silver',(x,s*232,544),(110,3,4))
                b('iron',(x,240*s,390),(92,4,62),2)
                for z in (374,390,406):b('armour',(x,243*s,z),(85,6,6))
        b(trim,(638,222*s,514),(24,24,118),3)
        for t in S:
            b('glass' if not burn else 'black',(650 if t>0 else 276,108*s,514),(9,204,104),3)
            b(trim,(656 if t>0 else 271,212*s,512),(12,11,119),2)
        if not burn:
            R('iron',(663,84*s,459),(664,130*s,526),2)
            R('black',(666,64*s,511),(666,173*s,538),3.3)
            hose('iron',[(618,s*227,553),(625,s*283,551),(625,s*296,537),(625,s*296,501)],3.8)
            b('iron',(625,s*296,506),(13,38,59),3)
            b('haze',(618,s*296,506),(3,33,52),1)
        for y in (149,194):
            C('blued',(669,s*y,397),21,20,'X',16)
            ring('silver' if not burn else 'rust',(681,s*y,397),21,16,7,'X',16)
    b('iron',(669,0,397),(12,225,72),3)
    for j in range(12):b('rust' if burn else 'silver',(676,-99+j*18,397),(7,6,63))
    for x in (655,275):b(trim,(x,0,514),(16,11,118),1)
    B(trim,(463,0,581),(410,492,32),12,n=2)
    B('iron',(463,0,599),(427,509,15),6,n=2)
    if not burn:
        B('armour',(463,0,611),(407,486,22),8,n=2)
        for y in (-185,-142,142,185):b('iron',(463,y,621),(344,7,5),1)
        b('iron',(673,0,581),(14,263,39),3)
        tag('depot',(680.3,0,581),253,34)
        C('iron',(470,0,625),102,6,n=32)
        for s in S:
            for j in range(5):b('armour',(254,66*s,368+15*j),(26,95,7))
        for y in (-178,178):
            C('iron',(232,y,451),19,242,n=14)
            ring('rust',(232,y,604),13,10,83,n=14)
            for z in (363,537):
                b('blued',(249,y,z),(48,47,11),1)
            C('black',(232,y,610),11,3,n=14)
    else:
        for j in range(7):
            b('coal',(302+j*53,0,611+rng.uniform(0,23)),(29,459,10),0,(rng.uniform(-12,12),0,0))
        for s in S:
            P('soot',[(5,459),(190,459),(187,516),(145,480),(111,497),(76,464),(45,535)],7,(659,0,0),'YZ',0) if s>0 else None

def hull():
    frame(False)
    B('armour',(0,0,301),(1500,800,58),19,n=2)
    for j in range(13):
        b('iron' if j%3 else 'slate',(-672+112*j,0,326),(110,772,8),1)
    for s in S:
        b('rust',(0,s*396,295),(1440,8,17),1)
        b('cream',(0,s*394,315),(1455,8,9))
        for j in range(15):
            x=-686+98*j
            b('iron',(x,s*395,297),(15,10,42),1)
            studs((x,398*s,285),(x,398*s,308),2,4,'Y')
        for t in S:
            for x in (604,663):
                C('iron',(x*t,322*s,355),15,50,n=14)
                C('iron',(x*t,322*s,382),23,9,n=14)
            b('iron',(634*t,322*s,335),(123,60,11),2)
        for x in (-495,475):
            b('tread',(x,343*s,337),(92,76,14),2)
            for j in range(7):b('iron',(x-33+11*j,s*343,345),(5,66,6))
        b('iron',(s*741,0,310),(18,566,37),2)
        for y in (-252,252):
            b('blued',(s*735,y,281),(30,65,70),3)
        for t in (s,):
            b('iron',(-736,t*281,351),(25,86,49),3)
            C('rust',(-749,t*281,351),20,2,'X',16)
    cab(False)
    C('iron',(-558,0,333),103,6,n=32)
    for s in S:
        for x in (-354,-100,155):
            b('rust',(x,s*328,335),(43,48,10),1)
            C('iron',(x,s*328,344),15,12,n=12)


def turret():
    for k,z,r,h in [('blued',6,83,12),('rust',15,76,6),('armour',24,79,12),('iron',32,67,6)]:
        disk(k,r,z,h)
    for j in range(12):
        a=tau*j/12
        C('silver',(73*cos(a),73*sin(a),31),3,3,n=6)
    for s in S:
        P('armour',[(-53,33),(43,33),(36,91),(22,109),(-12,109),(-28,94)],14,(0,s*40,0),'XZ',2)
        C('iron',(0,s*40,82),23,23,'Y',20)
        C('rust',(0,s*53,82),17,6,'Y',20)
        C('silver',(0,s*58,82),11,6,'Y',8)
        for x in (-30,24):C('silver',(x,s*48,47),4,4,'Y',6)
        P('armour',[(s*u,v) for u,v in [(32,38),(84,47),(77,105),(61,124),(32,124)]],7,(42,0,0),'YZ',1)
        for z in (56,104):studs((46,41*s,z),(46,66*s,z),2,2.5)
        b('blued',(46,56*s,82),(3,35,8))
        b('iron',(34,46*s,56),(21,14,26),1)
    b('iron',(-33,45,88),(18,16,81),1)
    b('cream',(-24,45,127),(46,33,23),2)
    C('iron',(0,45,127),9,9,'X',16)
    C('glass',(5,45,127),7,2,'X',16)

def turret_gun():
    b('blued',(-2,0,0),(77,43,36),3)
    C('iron',O,14,56,'Y',16)
    b('armour',(-5,0,18),(73,45,8),1)
    for j in range(5):b('iron',(-24+j*9,0,23),(5,38,3),.5)
    for s in S:
        b('iron',(-9,22*s,0),(52,5,18),1)
        b('black',(-18,25*s,0),(25,2,9))
    C('iron',(49,0,0),14,32,'X',20)
    for j in range(6):C('blued',(37+j*5,0,0),17,2.4,'X',20)
    C('blued',(98,0,0),8.5,82,'X',20,end=6.3)
    C('silver',(75,0,0),9.2,8,'X',20)
    ring('iron',(142,0,0),11,4.6,22,'X',20)
    ring('blued',(154,0,0),12,5,4,'X',20)

def lamps(pirate):
    k='signal' if pirate else 'cyan'
    for s in S:
        for y in (149,194):C('bulb',(684,y*s,397),15.5,3,'X',16)
        C(k,(-752,281*s,351),16,5,'X',16)
        for x in (-601,-369,168,596):
            b(k,(x,s*401,306),(29,5,11),1)
        if pirate:
            for j in range(3):
                b(k,(683, s*(53+j*53),508),(5,40,12),1,(s*11,0,0))
        else:
            for x in (-354,-100,155):
                C('bulb',(x,s*352,515),12,29,n=12)
def guild_lens():lamps(False)
def pirate_lens():lamps(True)

