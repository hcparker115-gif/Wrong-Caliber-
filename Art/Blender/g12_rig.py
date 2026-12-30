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
        P('soot',[(5,459),(190,459),(187,516),(145,480),(111,497),(76,464),(45,535)],7,(659,0,0),'YZ',0)

def hull():
    frame(False)
    B('armour',(0,0,301),(1500,800,58),19,n=2)
    for j in range(13):
        b('iron' if j%3 else 'slate',(-672+112*j,0,326),(110,772,8),1)
    for s in S:
        b('rust',(0,s*396,295),(1440,7,17),1)
        b('cream',(0,s*394,315),(1455,9,9))
        for j in range(15):
            x=-686+98*j
            b('iron',(x,s*394,297),(15,10,42),1)
            studs((x,398.5*s,285),(x,398.5*s,308),2,4,'Y')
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
            b(k,(x,s*408,306),(29,5,11),1)
        if pirate:
            for j in range(3):
                b(k,(683, s*(53+j*53),508),(5,40,12),1,(s*11,0,0))
        else:
            for x in (-354,-100,155):
                C('bulb',(x,s*352,515),12,29,n=12)
def guild_lens():lamps(False)
def pirate_lens():lamps(True)


def panel(k,x,y,z,width,height,side,back='iron'):
    b(back,(x,y,z),(width+9,9,height+7),1.3)
    tag(k,(x,y+4.8*side,z),width,height,90*side)

def crate(x,y,z,s,j):
    b('wood',(x,y,z+35),(112,102,70),2)
    for h in (7,63):b('walnut',(x,y,z+h),(116,106,11))
    for t in S:b('iron',(x+42*t,y,z+36),(7,110,74))
    tag(['cal9','cal12','cal50','cal40'][j],(x,y+s*53,z+35),63,31,s*90)
    # The open top is a rack of cartridge heads. Painted cases match their labels.
    if z>340:
        b('ink',(x,y,z+71),(88,82,4))
        count=[7,5,6,4][j]
        for a in range(count):
            for r in range(3):
                C(['brass','red','shell','silver'][j],(x+(a-(count-1)/2)*78/count,y+(r-1)*24,z+76),33/count,11,n=8)

def canvas():
    # The roof is stitched from individual bowed canvas gores with rolled valances.
    for j in range(10):
        x=-370+54*j;k='sail' if j%2 else 'verdure'
        for s in S:
            profile=[(0,702),(80,675),(175,647),(285,624),(375,612)]
            v=[];f=[]
            for y,z in profile:
                for u in (0,.5,1):v.append((x+54*u,y*s,z-3.8*sin(pi*u)))
            for i in range(4):
                for m in (0,1):
                    a=3*i+m;q=(a,a+1,a+4,a+3)
                    f.append(q if s>0 else q[::-1])
            o=mesh(k,v,f)
            mod=o.modifiers.new('Canvas hem','SOLIDIFY');mod.thickness=2.3;mod.offset=0
            edge=[(x+27+27*cos(pi*i/8),601-18*sin(pi*i/8)) for i in range(9)]
            P(k,[(x,614),(x+54,614)]+edge,4,(0,s*375,0),'XZ',0)
        if j%2==0:
            hose('cream',[(x,s*y,z) for s in (-1,1) for y,z in (list(reversed(profile)) if s<0 else profile[1:])],2.4,6)
    for x in (-354,-100,155):
        for s in S:
            C('radiogreen',(x,328*s,475),9,281,n=12)
            for z in (366,539,591):C('brass',(x,s*328,z),12,12,n=12)
            b('iron',(x,s*340,537),(11,50,7))
            for z in (499,531):C('iron',(x,s*352,z),15,5,n=12)
            beam('radiogreen',(x,328*s,553),(x,235*s,632),11,11)
            beam('iron',(x,0,695),(x,376*s,608),9,9)
    C('brass',(-100,0,702),7,568,'X',12)

def flag(x,y,z,j):
    # Folded cloth bunting with alternating halyard colours.
    for i in range(6):
        def edge(t,h):return (x-29*t,y+18*sin(t*1.23+j)*min(1,t),z-6*t+7*sin(t*1.4)+h*(79-t*4))
        vs=[edge(i,0),edge(i+1,0),edge(i+1,1),edge(i,1)]
        o=mesh(('sail' if i in (2,3) else ('radiogreen' if j==0 else 'yellow')),vs,[(0,1,2,3)])
        mod=o.modifiers.new('Cloth','SOLIDIFY');mod.thickness=1.8

def guild():
    canvas()
    for s in S:
        b('radiogreen',(0,s*399,281),(1438,10,64),2)
        for z in (256,306):b('cream',(0,s*404,z),(1435,5,9))
        for x in (-601,-369,168,596):b('iron',(x,401*s,306),(40,10,20))
        for j in range(4):
            x=-287+124*j
            crate(x,s*234,330,s,j)
            if j in (0,3):crate(x,234*s,404,s,j)
        b('cream',(-101,s*346,363),(539,22,65),3)
        b('radiogreen',(-101,s*346,399),(553,38,12),1)
        panel('guild',-100,s*380,547,503,60,s,'brass')
        panel('mostly',-100,s*381,495,145,35,s,'radiogreen')
        for x in (-327,128,-100):
            b('iron',(x,s*355,547),(9,51,9))
        b('brass',(-100,s*378,519),(8,7,22))
        for x in (-327,128):
            b('brass',(x,s*346,478),(6,9,152))
        b('radiogreen',(465,s*248,392),(363,14,83),3)
        for z in (354,426):b('cream',(465,s*256,z),(361,6,9))
        for x in (337,588):
            for z in (373,391,409):b('iron',(x,257*s,z),(81,5,6))
        panel('sorted',465,258*s,390,127,40,s)
        b('cream',(463,s*249,577),(408,12,34),1)
        for x in (269,648):b('radiogreen',(x,s*231,511),(22,25,130),2)
        C('radiogreen',(-354,328*s,741),6,288,n=12)
        C('brass',(-354,328*s,887),10,15,n=12)
        flag(-354,328*s,793,0)
        flag(-354,328*s,688,1)
        # Portable brass steelyard with two suspended bowls.
        x=-98;y=311*s
        b('walnut',(x,y,410),(114,38,14),2)
        C('brass',(x,y,469),5,110,n=12)
        C('brass',(x,y,512),4,160,'X',10)
        C('brass',(x,y,518),12,11,'Y',12)
        for t in S:
            u=x+t*69
            for a in (0,tau/3,2*tau/3):R('brass',(u,y,512),(u+27*cos(a),y+27*sin(a),447),1.4,6)
            L('brass',(u,y,0),[(0,431),(16,433),(28,445),(28,448),(25,448),(15,436),(0,434)],n=14)
        b('radiogreen',(731,s*155,303),(49,269,74),4)
        b('cream',(748,s*155,312),(22,266,15))
        b('radiogreen',(461,s*239,611),(420,39,25),2)
    b('radiogreen',(-745,0,319),(18,454,87),2)
    tag('guild',(-754.5,0,319),436,78,180)


def scoop():
    # A cut-down harbour bucket, still showing the old teal paint beneath the patches.
    contour=[(740,331),(774,337),(775,230),(792,152),(850,72),(891,47),(900,22),
             (840,22),(766,113),(739,213)]
    P('iron',contour,747,O,'XZ',3)
    for s in S:
        P('ocean',[(732,310),(772,331),(887,45),(887,23),(821,23),(737,112)],21,(0,s*375,0),'XZ',3)
        P('scar',[(742,268),(761,280),(855,55),(835,55),(752,122)],6,(0,s*388,0),'XZ',1)
        C('iron',(749,s*387,205),35,25,'Y',20)
        C('silver',(749,s*401,205),19,10,'Y',8)
        beam('blued',(634,239*s,209),(757,320*s,131),38,44,2)
        beam('silver',(667,267*s,212),(781,344*s,136),16,23)
    for j in range(9):
        y=(j-4)*82
        b('iron',(881,y,35),(66,55,32),3,(0,12,0))
        b('silver',(905,y,25),(39,48,23),2,(0,12,0))
        P('ocean' if j%3==1 else 'armour',[(774,312),(784,306),(788,219),(806,156),(860,76),(845,73),(787,150),(770,217)],76,(0,y,0),'XZ',.6)
        for z in (251,287):C('silver',(784,y,z),6,8,'X',6)
    b('ocean',(762,0,342),(46,773,25),3)
    tag('bands',(785.4,0,341),746,21)
    b('scar',(790,0,267),(11,353,66),3)
    tag('pirate',(796,0,267),340,56)

def pirate():
    scoop()
    b('blued',(-89,0,430),(555,637,199),6)
    for s in S:
        # Black furnace, staggered welded plates and sign blades.
        b('blued',(0,s*394,292),(1441,17,103),3)
        for j in range(9):
            x=-632+158*j
            P('scar' if j%3 else 'iron',[(-77,-51),(55,-52),(77,-18),(77,43),(-56,51),(-77,21)],7,(x,402*s,291),'XZ',1)
            for t in S:studs((x+t*48,407*s,262),(x+t*48,407*s,318),2,5,'Y')
        for x in (-601,-369,168,596):b('black',(x,405*s,306),(42,6,20))
        b('scar',(466,253*s,387),(388,21,98),2)
        for j in range(5):
            b('blued',(298+j*82,s*253,511),(14,17,160),1,(0,-16,0))
        b('scar',(464,248*s,589),(433,41,74),3)
        for x in (280,398,528,650):
            studs((x,s*270,568),(x,s*270,609),2,5,'Y')
        for j in range(3):b('black',(432+28*j,s*270,589),(12,5,74),0,(0,-20,0))
        b('black',(464,260*s,550),(442,22,18),1)
        for x in (305,602):
            P('blued',[(-55,338),(52,338),(77,440),(-27,440)],11,(x,s*269,0),'XZ',1)
            studs((x-22,s*276,360),(x+30,s*276,420),3,5,'Y')
        for j in range(6):
            x=-342+j*98; ht=[535,608,563,633,588,518][j]
            P('coal' if j%2 else 'scar',[(x-40,344),(x+56,330),(x+49,ht),(x-54,ht-27)],26,(0,329*s,0),'XZ',2)
            b('rust',(x+43,345*s,435),(8,8,188),1,(0,-4,0))
            for z in (358,510):
                C('silver',(x,346*s,z),6,8,'Y',6)
            # Bent road signs have enamel fronts, exposed steel ridges and an angle-iron spine.
            high=[710,807,761,890,801,708][j];dx=-119 if j%2 else -71
            P('scar',[(x-52,ht-59),(x+42,ht-32),(x+dx,high)],12,(0,s*321,0),'XZ',1)
            P('road' if j%2 else 'stopred',[(x-44,ht-39),(x+31,ht-20),(x+dx,high-20)],3,(0,s*329,0),'XZ',0)
            beam('iron',(x+33,s*325,ht-47),(x+dx,s*325,high),8,9)
            beam('rust',(x-11,s*310,ht-135),(x+dx,s*310,high-18),12,12)
        panel('pirate',-101,370*s,441,529,99,s,'rust')
        for j in range(5):
            x=-315+j*105
            b('iron',(x,353*s,414),(13,26,142),1)
        # Cut vision slit across the bus windscreen.
        for z,ang in [(470,6),(546,-5)]:
            b('scar' if z<500 else 'blued',(669,114*s,z),(16,226,46),2,(ang*s,0,0))
        b('black',(677,s*113,508),(10,225,30))
        for y in (27,204):C('silver',(679,s*y,547),6,7,'X',6)
        for x,h in [(-231,727),(-107,784)]:
            C('iron',(x,s*191,(520+h)/2),34,h-520,n=16)
            for z in (567,h-32):C('rust',(x,191*s,z),38,16,n=16)
            ring('black',(x,191*s,h),32,26,56,n=16)
        for j in range(4):
            x=-305+j*139
            if s>0:b('iron',(x,0,546),(112,484,24),2)
            for u in range(4):b('rust',(x-38+u*24,132*s,562),(12,184,9))
        b('scar',(-698,s*301,401),(54,128,121),3)
        P('blued',[(-723,389),(-625,390),(-723,569)],58,(0,305*s,0),'XZ',1)
        b('iron',(671,s*129,582),(39,263,49),2)
        beam('rust',(-380,299*s,338),(-311,305*s,557),13,15)
    b('blued',(-733,0,306),(38,459,120),3)
    tag('pirate',(-752.5,0,309),444,91,180)
    b('scar',(690,0,582),(9,523,45),2)
    tag('bands',(695,0,581),508,35)


def wreck():
    # Kinked barge keel. The cab and the two outer sections survived, the hold folded down.
    P('coal',[(-693,69),(-66,8),(258,24),(693,87),(704,274),(184,190),(-107,115),(-701,252)],470,O,'XZ',4)
    P('iron',[(-750,237),(-95,106),(-121,182),(-750,300)],800,O,'XZ',3)
    P('soot',[(-84,115),(750,260),(750,322),(138,235),(27,209)],798,O,'XZ',3)
    for s in S:
        P('rust',[(-750,242),(-121,118),(-107,141),(-750,269)],17,(0,389*s,0),'XZ',1)
        P('rust',[(62,169),(749,266),(749,290),(72,201)],17,(0,389*s,0),'XZ',1)
        for i,x in enumerate(WHEELS):
            z=[108,96,70,76,109,111][i]
            if i==2 and s>0:continue
            start=batch()
            C('coal',O,93,108,'Y',20)
            C('rust',(0,55*s,0),83,10,'Y',20)
            C('iron',(0,61*s,0),69,7,'Y',20)
            C('coal',(0,67*s,0),39,12,'Y',12)
            C('rust',(0,75*s,0),19,14,'Y',8)
            for j in range(6):
                a=tau*j/6
                b('soot',(51*cos(a),67*s,51*sin(a)),(37,6,13),0,(0,-60*j,0))
            turn(start,(x,306*s,max(94,z)),(s*6 if i in (0,5) else 0,0,0))
        # Some shoes remain on the idlers. Others are piled in the collapsed well.
        for i in range(76):
            x,z,t=path(i*39)
            if -360<x<265 and z>165:continue
            if z>125 and abs(x)<461:z-=.29*(461-abs(x))
            z=max(10,abs(18*sin(t))+10*abs(cos(t)),z-11)
            if 20<z<215 and abs(x)>A:z+=5
            a=batch()
            b('tread',O,(36,125,15))
            b('rust',(0,0,8),(11,117,4))
            turn(a,(x,323*s,z),(0,math.degrees(t),0))
        for j in range(10):
            b('iron',(-294+46*j,300*s,175+rng.uniform(0,52)),(35,152,18),0,(0,rng.uniform(-39,42),s*11))
    i=batch()
    cab(True)
    # Warp the roof rack, buckle the forward pillars, burn out the lower glazing.
    for o,k in d.bits[i:]:
        if o.location.z>555:
            o.location.z-=67+o.location.y*.19
            o.rotation_euler.x-=rd(10)
        elif 480<o.location.z<555:
            o.location.z-=27;o.rotation_euler.y+=rd(17)
    turn(i,(49,0,-123),(0,-8,0))
    for s in S:
        for j in range(7):
            x=-690+86*j;z=298-.188*(x+750)
            b('soot' if j%3 else 'tread',(x,s*183,z),(84,353,13),0,(0,10.4,0))
        for j in range(4):
            x=-626+j*117
            start=batch()
            b('coal',O,(86,102,69),2)
            for u in S:
                b('iron',(u*31,0,0),(7,108,74))
                b('soot',(0,0,u*29),(90,106,11))
            if j%2:
                b('rust',(0,38,48),(84,73,7),0,(22*s,0,8))
            turn(start,(x,(272+15*cos(j*3))*s,317-j*21),(9+15*sin(j),14,12+j*13))
        # Splash rails twisted off their stanchions.
        hose('rust',[(-721,359*s,283),(-684,359*s,388),(-511,366*s,354),(-272,352*s,264),(-154,373*s,313)],8,7)
        beam('iron',(-510,357*s,245),(-511,366*s,354),12,12)
        for j in range(9):
            x=-290+j*60
            high=rng.uniform(253,450);y=s*rng.uniform(121,308)
            P('rust' if j%3==1 else 'coal',[(x-31,158),(x+27,169),(x+40,high-65),(x+32,high),(x+7,high-47),(x-16,high-35)],13,(0,y,0),'XZ',0)
            if j%2:beam('iron',(x,y,161),(x-117,y+20*s,high+22),15,20)
        ring('rust',(659,248*s,193),34,20,42,'Y',12)
        # Remnants of the deck rubbing strakes and mooring fittings.
        for x,z,angle in [(385,219,-8.3),(-429,205,11)]:
            b('rust',(x,396*s,z),(647,8,9),0,(0,angle,0))
            for j in range(-4,5):
                C('iron',(x+70*j,396*s,z+16-70*j*math.tan(rd(angle))),5,7,'Y',6)
        start=batch()
        b('iron',(0,0,0),(138,71,12),2)
        for u in S:
            C('rust',(u*33,0,21),15,49,n=12)
            C('tread',(u*33,0,48),22,10,n=12)
        turn(start,(623,s*314,307),(0,-8,0))
        for j in range(6):
            x=176+70*j
            b('coal' if j%2 else 'tread',(x,s*322,246+.145*(x-176)),(65,145,13),0,(0,-8,0))
        b('rust',(689,s*171,133),(31,35,197),1,(0,-7,0))
        C('iron',(698,s*171,115),25,46,'X',12)
        for j in range(3):
            x=346+113*j
            b('coal',(x,s*235,338+(x-346)*.14),(94,9,44),1,(0,-8,0))
            for u in (-1,0,1):
                b('rust',(x,s*240,338+(x-346)*.14+u*12),(90,7,5),0,(0,-8,0))
    for j in range(9):
        b('iron',(697,0,99+17*j),(17,236,9),0,(0,0,3*sin(j)))
    # A scorched loading hatch hangs open among the twisted frames.
    C('coal',(-559,0,274),95,29,n=24)
    ring('rust',(-559,0,294),101,73,22,'Z',24)
    b('iron',(-645,0,364),(19,192,173),3,(0,-17,0))
    for j in range(33):
        b(['rust','iron','coal','soot'][j%4],(rng.uniform(-294,184),rng.uniform(-251,251),rng.uniform(165,261)),(rng.uniform(36,161),rng.uniform(39,93),rng.uniform(10,49)),0,tuple(rng.uniform(-46,46) for _ in range(3)))
    for j in range(6):
        x=-187+41*j
        hose('rust',[(x,-222,210),(x-45,-147,305),(x-51,11,331+17*j),(x+4,66,351),(x+58,203,233)],6,7)

