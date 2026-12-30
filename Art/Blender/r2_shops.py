"""Boulevard salvage shops. Use the original Finders slab, sockets, tin and door."""
from fk_common import *
from random import uniform as U
b=block
def shell(trim,wall,trade):
    slab(150,200)
    b('ash',(-4,0,25),(239,354,10),.6)
    b(wall,(-113,0,135),(16,351,212))
    for s in S:
        b(wall,(-5,s*169,135),(212,14,212))
        for z in (37,216):b('ash',(-6,s*177,z),(235,6,12))
        for x in (-116,104):b(trim,(x,s*173,133),(13,13,210),.7)
        i=batch()
        if trade=='welder':
            b('iron',(179,1,143),(8,128,91),1)
            for j in range(9):b('slate',(185,1,109+8*j),(9,118,5),0,(0,22,0))
            b('brass',(186,0,72),(8,32,13))
        else:
            b('walnut',(179,0,145),(7,106,102),1)
            b('sash2',(184,0,145),(4,94,87))
            for t in (-1,0,1):b(trim,(188,t*45,145),(7,5,92))
            for z in (101,161,188):b(trim,(188,0,z),(7,94,5))
            b('con',(185,0,96),(19,114,7),.45)
            if trade=='pawn':
                for j in range(5):C('iron',(194,-38+j*19,146),1.5,92,n=6)
        hose('iron',[(181,70,36),(181,70,188),(181,64,196),(181,26,196)],1.6,7)
        group(i,O,s*90)
    # Rear switchgear, conduit and former delivery aperture.
    i=batch()
    b('ash',(124,0,39),(7,354,13))
    b(trim,(124,-50,138),(9,126,110),.5)
    b('black',(130,-50,138),(4,115,101))
    for j in range(9):b('wood' if trade=='pawn' else 'slate',(134,-50,94+11*j),(6,112,9),0,(0,12,0))
    for s in S:b('iron',(137,-50+s*41,138),(3,5,99))
    b('con',(130,-50,79),(19,138,8),.5)
    b('iron',(127,80,134),(13,54,68),1)
    b('sage',(136,80,134),(6,46,60),.7)
    for z in range(117,142,6):b('black',(140,80,z),(3,27,3))
    b('brass',(140,80,151),(3,22,9))
    for y in (66,96):
        hose('copper',[(130,y,40),(130,y,87),(131,y,102)],2,8)
        b('iron',(131,y,61),(6,11,5))
    hose('rubber',[(129,91,169),(129,91,199),(129,84,207),(126,-108,207),(126,-116,228)],2.6,7)
    group(i,O,180)
    drain(-130,-141,246)
    tin(130,182,253,trim,182)
    # Flashed vent sits between the lifting straps.
    b('iron',(-46,61,256),(65,49,5),.45)
    b('slate',(-46,61,264),(50,39,14),.7)
    for z in (260,265,270):b('ink',(-20,61,z),(4,29,2))
    b('iron',(-46,61,274),(58,46,5),.7)
    for y,w in [(-168,20),(47,26),(165,20)]:b(trim,(102,y,132),(19,w,216),.5)
    b('walnut',(105,0,224),(20,352,39))
    if trade!='welder':door(105,107,78,203,trim)
def case(trim,lining):
    b(trim,(99,-62,54),(27,194,52))
    b('walnut',(61,-62,141),(15,198,129))
    b(lining,(70,-62,140),(4,187,117))
    for t in S:
        b('walnut',(93,-62+t*94,139),(61,7,128))
        b(trim,(117,-62+t*95,137),(11,11,137),.65)
        b('glass',(116,-62+t*82,128),(3,19,86))
    b('ash',(110,-62,78),(49,207,11),.65)
    b('putty',(99,-62,85),(71,200,5),.5)
    b('amber',(108,-62,189),(2,181,26))
    for j in range(7):b(trim,(118,-152+j*30,189),(6,4,30))
    for z in (173,204):b(trim,(116,-62,z),(16,195,6),.42)
    for z in (34,70):b('brass',(115,-62,z),(6,187,3))
def cross(x,y,z,r,k,depth):
    w=r*.335
    P(k,[(-r,-w),(-w,-w),(-w,-r),(w,-r),(w,-w),(r,-w),(r,w),(w,w),(w,r),(-w,r),(-w,w),(-r,w)],depth,(x,y,z),'YZ',.28)
def chemist():
    shell('jade','plaster','chemist');case('jade','sage')
    sign('chemist',123,0,224,341,37,'jade',8)
    sign('refill',123,-62,52,122,25,'walnut',6)
    for j in range(3):
        z=104+24*j
        b('putty',(82,-62,z),(24,175,3),.36)
        for j in range(5):
            y=-130+j*34
            b('brass',(95,y,z),(2,19,5))
            b('linen',(96.2,y,z),(.6,15,3))
            if (j+z)%3:b('ink',(96.6,y,z),(.3,8,.68))
        for t in S:b('brass',(80,-62+t*70,z-5),(19,3,8))
    # Empty prescription shelves. One surviving amber bottle, cork, paper label.
    b('walnut',(105,-62,91),(37,49,7),.45)
    L('bottle',(106,-62,0),[(0,94),(11,94),(12,97),(12,126),(10,130),(5,133),(5,141),(6,142),(6,145),(0,145)],n=20)
    C('linen',(106,-62,112),12.4,19,n=20)
    cross(118.6,-62,112,6,'jade',1.3)
    C('buff',(106,-62,146),4.7,5,n=12)
    C('brass',(106,-62,143),6.4,3,n=14)
    for s in S:
        i=batch()
        cross(185,0,146,52,'jade',11)
        cross(192,0,146,45,'emerald',3)
        group(i,O,s*90)
    for y in (-143,19):
        b('brass',(116,y,51),(4,3,31))
        for z in (39,61):bolt((118,y,z),r=1.15)
    for z in (109,163):b('iron',(122,-150,z),(17,31,7))
    cross(132,-150,138,32,'jade',9)
    cross(138,-150,138,27,'emerald',4)
    for t in S:
        b('putty',(110,163*t,136),(10,14,213),.4)
        for z in (38,190):b('jade',(115,163*t,z),(12,22,12))


def welder():
    shell('indigo','brick9x22','welder')
    sign('welder',124,0,225,340,36,'iron',9)
    b('ink',(83,0,119),(13,328,186))
    for q in range(15):
        z=56+q*9
        b('slate' if q not in (1,10) else 'iron',(103,-61,z),(10,194,9),0,(0,16,0))
        b('silver',(110,-61,z-3),(3,193,1.6))
    for y in (-158,36):
        b('rust',(112,y,116),(13,12,179),.75)
        b('iron',(120,y,116),(5,5,177))
        for z in range(41,181,39):bolt((123,y,z),r=1.72)
    b('iron',(110,-61,50),(15,196,11),.75)
    b('amber',(93,-61,39),(4,185,17))
    b('amber',(109,-61,194),(3,183,19))
    for j in range(6):b('iron',(114,-150+j*36,194),(7,4,21))
    b('iron',(112,-61,182),(12,196,9))
    for y in (-117,-5):
        hose('iron',[(117,y-14,62),(126,y-14,62),(126,y+14,62),(117,y+14,62)],2,7)
    sign('job',120,-61,125,180,56,'iron',7)
    b('brick4x20',(69,107,119),(26,106,177))
    # Oxy-fuel rig, two series of shoulders, paired regulators and tether.
    b('iron',(107,106,33),(73,108,9),.7)
    for j,(colour,y,h) in enumerate([('wine',82,106),('blue',129,126)]):
        x=113
        L(colour,(x,y,37),[(0,0),(16,0),(19,4),(19,h-20),(18,h-15),(14,h-10),(7,h-6),(6,h),(0,h)],n=16)
        for z in (42,37+h-22):C('iron' if z==42 else 'cream',(x,y,z),19.6,6,n=16)
        C('brass',(x,y,41+h),6,11,n=10)
        C('red',(x,y,49+h),8,3,n=12)
        C('brass',(123,y,h+42),5,20,'X',12)
        for s in S:
            R('brass',(130,y,42+h),(130,y+s*9,51+h),2.6,7)
            C('iron',(131,y+s*9,52+h),7,7,'X',12)
            C('cream',(135,y+s*9,52+h),5.6,1,'X',12)
            beam('black',(136,y+s*9,52+h),(136,y+s*9+3*s,55+h),1)
        curve('rubber' if j else 'rust',[(125,y-5,h+41),(126,y-26,h+31),(137,y-24,74),(136,y-11,39),(137,71,34),(123,41,48)],2,7,3)
    b('iron',(135,106,93),(5,111,11),.6)
    for y in (53,158):
        b('iron',(109,y,93),(56,5,10))
        bolt((138,y,93),r=2.2)
    b('iron',(95,111,194),(46,102,17),1)
    b('bulb',(120,111,193),(7,83,9))
    for j in range(6):b('iron',(125,75+j*14,193),(3,2,11))
    # Galvanised flue, ratchet cap and rear corner flashing.
    b('iron',(22,-43,256),(57,61,5),.7)
    C('rust',(22,-43,265),17,18,n=12)
    C('iron',(22,-43,276),21,7,n=12,end=6)
    for t in S:
        b('iron',(19,-43+t*15,272),(5,5,11))
        b('rust',(101,168*t,124),(21,13,187))

    for s in S:
        i=batch()
        b('iron',(180,-13,97),(9,27,9),1)
        if s<0:
            P('indigo',[(-19,-22),(-26,-8),(-24,25),(-17,32),(17,32),(24,25),(26,-8),(19,-22)],9,(188,-13,73),'YZ',1)
            b('iron',(194,-13,82),(4,38,19),1)
            b('glass',(197,-13,82),(2,31,13))
            for t in S:bolt((195,-13+18*t,68),r=2.2)
        else:
            for z in (70,75,80):ring('rubber',(188,-12,z),29,25,5,'X',18)
            hose('rubber',[(187,16,74),(189,25,44),(189,44,39),(189,50,62)],2.3,6)
            R('brass',(189,50,61),(189,54,74),3.4,7)
        group(i,O,s*90)
    for y in (-118,-4):
        b('iron',(109,y,42),(13,12,23))
        C('brass',(118,y,43),4,7,'X',8)


def pawn():
    shell('wine','brick10x22','pawn');case('wine','velvet')
    sign('pawn',124,0,224,345,38,'walnut',9)
    sign('gold',120,-62,52,145,26,'brass',5)
    # Three hangers, two globes, one snapped shank.
    for y in (58,154):
        b('iron',(118,y,201),(31,9,11),.4)
        beam('brass',(113,y,184),(132,y,202),4)
    b('brass',(132,98,200),(8,137,6),.7)
    for j in range(3):
        y=46+j*41;z=(173,156,170)[j]
        C('brass',(132,y,195),4,8,n=10)
        if j==2:
            hose('ink',[(132,y,195),(132,y-1,178),(132,y-6,173),(132,y-4,165),(132,y+4,164),(132,y+7,170)],2.4,7)
            ring('brass',(132,y,184),5,3.5,4,'X',10)
            continue
        C('brass',(132,y,(z+208)/2),2.4,208-z,n=8)
        C('gilt',(132,y,z+14),5,7,n=10)
        L('gilt',(132,y,z),[(16*sin(pi*u/8) if 0<u<8 else 0,-16*cos(pi*u/8)) for u in range(9)],n=14)
    # Stepped trays, velvet pads and brass ticket rails.
    b('velvet',(79,-62,122),(18,163,69))
    for j in range(3):
        x=108-j*11;z=93+j*22
        b('walnut',(x-5,-62,z),(24,161,9),.42)
        b('velvet',(x-4,-62,z+5),(22,160,4))
        b('brass',(x+7,-62,z-1),(2,162,3))
        for m in range(9):
            y=-134+18*m
            if m in (3,4,5):continue
            r=U(4.7,6.4)
            b('ink',(x,y,z+7),(10,14,3))
            ring('gilt' if (j+m)%5 else 'silver',(x+3,y,z+8+r),r,r-1.6,3.3,'X',12)
            if (j+m)%3==1:b('bone',(x+3,y,z+9+2*r),(4,5,4),0,(45,0,0))
    # One confiscated molar, set into an open jewellery case.
    b('walnut',(101,-62,112),(40,52,37),.75)
    b('velvet',(102,-62,133),(38,50,7),.55)
    b('walnut',(84,-62,148),(7,50,42),.55,(0,-5,0))
    b('velvet',(89,-62,149),(4,45,35))
    P('bone',[(-11,2),(-8,9),(-8,15),(-12,21),(-10,27),(-4,29),(0,26),(6,29),(12,25),(12,21),(8,15),(9,4),(6,0),(1,13),(-3,13),(-8,0)],14,(106,-62,136),'YZ',1.4)
    b('earth',(114,-65,157),(2,5,4),.6,(25,0,0))
    sign('tooth',124,-62,116,40,14,'brass',4)
    for y in (-145,-107,-17,21):
        C('iron',(122,y,128),1.35,87,n=8)
        for z in (91,166):C('brass',(122,y,z),2.6,5,n=8)
    for s in S:
        for z in (39,189):b('brass',(113,165*s,z),(8,19,11),.6)
        i=batch()
        sign('gold',187,0,64,131,24,'walnut',7)
        group(i,O,s*90)

