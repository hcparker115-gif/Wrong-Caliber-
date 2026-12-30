"""Upstairs. Local geometry uses Blender cm (+X bow, -Y outboard for starboard)."""
from up15_kit import *
from wk14_models import nuts,plate
b=block
seats=(-337.5,-200,200,337.5)
bay_centres=tuple((i-1.5)*225 for i in range(4))

def Gallery():
    # Cantilever the inner 45 cm over the marked BW3 walkway. No diagonal knee below the deck.
    for x in (-370,370):
        for y in (-63,35):
            b('iron',(x,y,3),(30,27,6),1)
            b('teal',(x,y,16),(20,19,23),1)
            for s in S:
                for t in S:bolt((x+s*11,y+t*9,6.4),'Z',2.1)
                b('ocean',(x+s*7,y,164),(4,15,282),.55)
            b('armour',(x,y,164),(12,5,282))
            b('iron',(x,y,295),(22,19,19),1)
            for z in (27,90,256,288):
                b('yellow' if z!=90 else 'iron',(x,y,z),(20,17,7))
                for s in S:bolt((x,y+s*8.65,z),'Y',2.2)
            for z in (40,57,74):b('cream',(x,y, z),(18.6,15.6,6))
        b('iron',(x,0,307),(26,188,12),.6)
    for s in S:
        x=s*250
        b('slate',(x,0,322),(400,190,14))
        b('teal',(x,88,313),(400,12,19))
        b('iron',(x,85,304),(400,19,5))
        b('yellow',(x,94,324),(400,2,7))
        for j in range(4):
            u=s*(100+100*j)
            b('deck' if j%3 else 'steel',(u,0,329.5),(99.6,189.6,1))
            b('cream',(u,71,330),(91,3,.23))
            for t in S:
                for y in (-72,79):bolt((u+t*43,y,330),'Z',1.7,'iron')
        # Sill plates either side of ladder aperture.
        b('yellow',(s*53,51,329.8),(6,87,1))
        b('bands',(s*51,51,320),(2.2,86,12))
    b('slate',(0,-44.5,322),(100,101,14))
    b('deck',(0,-44.5,329.5),(99.6,100.6,1))
    b('yellow',(0,2,330),(100,6,.25))
    for y in (-87,-5):
        b('ocean',(0,y,313),(900,10,19))
        b('iron',(0,y,304),(900,17,5))
    b('yellow',(0,-94,325),(900,2,6))
    for j in range(8):
        x=(j-3.5)*112.5
        b('iron',(x,-94,315),(22,2,17))
        for s in S:bolt((x+s*7,-94.6,315),'Y',2)
        if abs(x)>60:
            b('armour',(x,0,310),(8,171,11))
            R('copper',(x-38,53,312),(x+38,53,312),3,8)
            for t in S:b('iron',(x+t*34,53,313),(5,10,13))
    for x,lamp_x in zip(seats,bay_centres):
        C('iron',(x,-25,330),58,1,n=36)
        ring('yellow',(x,-25,330.34),60,56,1,n=36)
        C('steel',(x,-25,330.4),49,1.2,n=32)
        # Keep the brass heads outside the 57 cm station foot.
        nuts('Z',(x,-25,330.72),59.25,1.95,12,'brass')
        for u in S:
            b('yellow',(x+u*64,-25,330),(6,7,.6))
        # Recessed lamps in the underside. Kept above 300, even at the lens guard.
        b('iron',(lamp_x,39,310),(68,19,11),1)
        b('bulb',(lamp_x,39,304),(59,11,3),.65)
        for u in (-25,0,25):b('rust',(lamp_x+u,39,303),(2,16,4))
    for x in (-216,216):
        plate('upbay',(x,-94.8,316),109,15,-90)

def fence(x1,x2,y,height,n,inner=False):
    x=(x1+x2)*.5
    for z,r,k in [(337,6,'armour'),(330+height*.54,2,'steel'),(327+height,3,'yellow')]:
        b(k,(x,y,z),(x2-x1,6,2*r),.45 if r>=3 else 0)
    for j in range(n+1):
        u=x1+5+(x2-x1-10)*j/n
        b('teal',(u,y,330+height*.5),(6,6,height-3),.55)
        b('iron',(u,y,339),(10,9,18))
        b('iron',(u,y,321+height),(8,8,8))
        bolt((u,y+(4.4 if inner else -4.4),342),'Y',2)
        if j in (0,n):b('cream',(u,y,309+height),(6.6,6.6,10))
def Gallery_Rail():
    fence(-450,450,-90,95,8)
    for s in S:
        fence(*sorted((s*450,s*50)),90,110,4,True)
        i=batch()
        fence(-44,44,0,110,1)
        group(i,(s*55,46,0),90)
        plate('up',(s*92,85,399),36,23,-90)
def Gallery_End():
    i=batch()
    fence(-85,85,0,95,2)
    b('bands',(0,-3.6,337),(144,1.5,10))
    group(i,O,90)

def Trough():
    # Rails carry the trough outside the walking surface. Feed runs behind the ladder.
    b('rust',(0,118,350),(900,34,4))
    b('blued',(0,118,352),(900,29,1))
    for s in S:
        b('teal',(0,118+s*16,362),(900,3,26))
        b('yellow',(0,118+s*16,375),(900,4,3),.5)
        for x in (-400,-275,-150,150,275,400):
            b('iron',(x,118+s*16,361),(8,5,26))
            bolt((x,118+s*18.6,366),'Y',2.2)
    for x in (-400,-275,-150,150,275,400):
        b('iron',(x,114,346),(11,47,6))
        beam('armour',(x,91,317),(x,130,345),6,6)
        b('teal',(x,95,331),(14,8,34))
        for t in S:bolt((x+t*4,99,323),'Y',1.6)
    for x in bay_centres:
        for s in S:b('cream',(x+24*s,118,352.6),(3,27,.5))

def ladder(i):
    # BT's three independent guide planes and shared foot datum. 126 high, 24 overlap.
    x=-11*i
    y=42-5*i
    for s in S:
        u=s*y
        b('yellow',(x,u,267),(7,6,126),.6)
        b('iron',(x-3.5,u,267),(1.5,3.5,115))
        for z in (211,322):
            b('peacock',(x,u,z),(9,8,12))
            bolt((x-4.5,u,z),'X',2)
        if not i:
            b('iron',(7,u,318),(12,7,10))
            C('steel',(9,u,318),3.3,10,'Y',8)
        if i==2:b('rubber',(x,u,207),(8,7,6))
    for z in ([220,246,272,298,324] if not i else [220,246,272,298]):
        C('steel',(x,0,z),2.4,y*2,'Y',8)
        b('rubber',(x,0,z+2),(3.3,44,1))
        for s in S:b('yellow',(x,s*(y-6),z),(5.4,6,5.4))
def Ladder_Top():ladder(0)
def Ladder_Mid():ladder(1)
def Ladder_Low():ladder(2)

def Lift():
    # One inline belt cell. Same axle, 24 cm sprocket and scoop as BW2.
    for s in S:
        y=s*39
        b('iron',(0,y,3),(92,20,6),1)
        b('teal',(0,y,231),(19,9,442),1)
        b('armour',(0,y+s*4,223),(7,3,375))
        for t in S:
            C('steel',(t*38,y,7),3,4,n=6)
            beam('ocean',(t*36,y,6),(t*6,y,101),8,7)
            b('rubber',(t*23,s*30.1,232),(4,5,376))
            for z in range(64,414,23):b('steel',(t*23,s*30.1,z),(4.5,5.6,5))
        for z in (44,420):
            C('iron',(0,s*30,z),23.8,6,'Y',20)
            C('yellow',(0,s*44,z),15,6,'Y',16)
            C('steel',(0,s*48,z),7,3,'Y',8)
            nuts('Y',(0,s*47,z),11,1.6,6,'iron')
        for z in (119,235,351):
            b('yellow',(0,y,z),(23,12,11))
            bolt((0,s*45,z),'Y',3)
        b('ocean',(0,y,450),(54,10,16),1)
        for t in S:beam('iron',(0,y,423),(t*22,y,446),5)
        b('bands',(0,s*44,451),(46,1,10))
    for z in (44,420):C('slate',(0,0,z),10,79,'Y',16)
    for z in (127,293):b('iron',(0,0,z),(11,78,9))
    # Side takeoff just beyond the trunnions, falling into the open channel.
    P('steel',[(-36,411),(-36,415),(-85,383),(-85,379)],45,(-29,0,0),'YZ',0)
    for x in (-50,-8):
        P('yellow',[(-36,411),(-36,438),(-85,398),(-85,379)],3,(x,0,0),'YZ',0)
        beam('iron',(x,-39,362),(x,-71,389),5)
    b('ocean',(-30,-40,376),(45,8,12))
    plate('intake',(0,47,292),44,24,90)
    b('teal',(0,42,292),(48,4,26))
    hose('copper',[(8,43,57),(17,44,72),(17,44,325),(10,43,346)],2.4,8)


# Breakwater Row. Furniture runs along X. Sit facing -Y in Blender, +Y in game.
def StreetLamp():
    b('iron',(0,0,3),(44,44,6),1.4)
    for s in S:
        for t in S:C('steel',(s*16,t*16,7),3.1,4,n=6)
    L('carriage',O,[(0,6),(19,6),(19,12),(16,15),(14,26),(12,70),(9,81),(7,85),
                    (6,119),(5,320),(7,326),(7,343),(5,347),(0,347)],n=12)
    for z,r in [(15,17),(71,13),(80,10),(113,8),(315,7),(340,9)]:
        C('brass' if z in (71,315,340) else 'iron',(0,0,z),r,4,n=12)
    for j in range(8):
        a=j*pi/4
        R('teal',(14*cos(a),14*sin(a),20),(11*cos(a),11*sin(a),68),1.7,5)
    b('iron',(13,0,47),(4,11,27),1)
    for z in (38,56):bolt((15,0,z),'X',1.3)
    hose('carriage',[(0,0,337),(0,0,351),(4,0,364),(15,0,373),(32,0,376),
                     (54,0,376),(68,0,372),(76,0,361),(76,0,348)],4,10)
    R('iron',(0,0,315),(54,0,375),2.1)
    ring('brass',(19,0,356),13,10.5,4,'Y',14)
    L('teal',(76,0,0),[(0,331),(28,331),(28,335),(19,339),(12,347),(8,349),
                          (7,355),(0,355)],n=16)
    C('iron',(76,0,331),29,3,n=20)
    C('cream',(76,0,329),26,2,n=16)
    for s in S:
        hose('iron',[(76+s*17,0,329),(76+s*13,0,311),(76,0,307)],1.1,6)
    C('brass',(76,0,307),4,3,n=10)
def StreetLamp_Lens():
    L('bulb',(76,0,0),[(0,308),(8,310),(13,317),(15,328),(0,328)],n=12)

def Bunting():
    def droop(x):return 39*((x/250)**2-1)
    def line(x):return (x,4*cos(pi*x/500),droop(x))
    hose('rubber',[line(x) for x in range(-250,251,25)],.86,6)
    for i,x in enumerate((-221,-166,-102,-42,26,86,144,205)):
        z=droop(x)
        y=line(x)[1]
        # Cut and pleat a sheet of cloth. Separate surfaces for both viewing directions.
        i0=batch()
        if i in (1,4):
            pts=[(-14,0),(-6,0),(-3,-5),(4,-5),(7,0),(14,0),(27,-10),(22,-20),
                 (15,-15),(16,-48),(-16,-49),(-15,-15),(-22,-21),(-27,-11)]
            P('sailcloth' if i==1 else 'denim',pts,1,O,'XZ',0)
            b('claret' if i==1 else 'cream',(7,-.55,-16),(8,.4,8))
            b('teal',(0,0,-44),(32,1.2,3))
        elif i==6:
            for x0 in (-10,9):
                P('claret',[(x0-5,0),(x0+5,0),(x0+5,-26),(x0-8,-32),
                           (x0-14,-30),(x0-13,-25),(x0-5,-22)],1,O,'XZ',0)
                b('sailcloth',(x0,0,-5),(10,1.4,4))
        else:
            pts=[(-19,0),(19,0),(2,-37)] if i!=2 else [(-18,0),(18,0),(18,-56),(-18,-55)]
            P(('claret','denim','sea','oilskin','denim','sailcloth','sea','red')[i],pts,1,O,'XZ',0)
            if i==2:
                for j in (7,14,45,51):b('cream',(0,0,-j),(36,1.3,2))
        turn(i0,(x,y,z),(rng.uniform(-15,10),-math.degrees(math.atan(78*x/62500)),rng.uniform(-10,10)))
        for s in S:b('wood',(x+s*12,y,droop(x+s*12)),(2,3,8),0,(0,s*8,0))
    for x in (-246,-195,-134,-72,-8,55,117,175,235):
        p=line(x)
        C('brass',(x,p[1],p[2]-4),2.5,8,n=6)
        L('bulb',(x,p[1],p[2]-8),[(0,0),(2,0),(4,-5),(3,-8),(0,-9)],n=7)
def Sign():
    b('iron',(0,0,3),(41,38,6),1)
    for s in S:
        for t in S:C('steel',(14*s,13*t,7),3,4,n=6)
    L('carriage',O,[(0,6),(14,6),(14,13),(9,29),(7,80),(5,86),(5,273),(0,273)],n=12)
    for z in (23,80,194,233,266):C('brass',(0,0,z),8,4,n=12)
    L('brass',O,[(0,273),(6,273),(9,279),(7,285),(0,291)],n=12)
    for z,width,height,k in [(242,188,35,'brname'),(199,157,28,'view')]:
        for s in S:plate(k,(0,s*10,z),width,height,s*90)
        b('carriage',(0,0,z),(width-12,13,height-5),1)
def Bench():
    for x in (-58,58):
        for y in (-18,19):
            b('iron',(x,y,2),(15,18,4))
            beam('carriage',(x,y,4),(x,y*.67,40),8,7)
            bolt((x,y*1.23,4),'Z',1.6)
        b('carriage',(x,0,40),(8,49,7),.5)
        beam('carriage',(x,17,36),(x,26,93),6,7)
        hose('teal',[(x,-15,43),(x,-20,54),(x,-17,64),(x,-7,66),(x,22,66)],3,8)
        ring('brass',(x,1,56),8.4,6,4,'X',12)
    R('iron',(-59,0,32),(59,0,32),3,8)
    for j in range(7):
        y,z=(-20+j*10,46) if j<4 else (17+(j-4)*1.8,60+12*(j-4))
        b(('wood','walnut','wood','honey','wood','honey','wood')[j],(0,y,z),(156,9 if j<4 else 5,5 if j<4 else 10),.65,(-9 if j>=4 else 0,0,0))
        for s in S:bolt((s*58,y,z+2.5) if j<4 else (s*58,y-2.6,z),'Z' if j<4 else 'Y',1.35,'brass')
    b('brass',(0,17.2,84),(31,2,7),.5)
def Planter():
    for x in (-55,55):b('iron',(x,0,4),(16,49,8))
    b('teal',(0,0,23),(143,48,34),2)
    b('loam',(0,0,40),(141,46,5))
    for s in S:
        b('yellow',(0,s*25,41),(150,5,6),.65)
        b('iron',(s*73,0,41),(5,54,6),.6)
        for x in (-63,-22,22,63):
            b('iron',(x,s*24,23),(5,4,32))
            bolt((x,s*26,33),'Y',1.7)
    plate('keep',(0,-29,23),87,14,-90)
    # Folded leaves, with cruciform flowers growing out of a repurposed case.
    for j in range(12):
        x=-61+11*j;y=rng.uniform(-9,9);z=rng.uniform(57,84)
        R('leaf',(x,y,41),(x,y,z),1.15,5)
        for m in range(6):
            a=m*2.4+j;u=V((cos(a),sin(a),0));v=V((-sin(a),cos(a),0))
            p=V((x,y,42+(z-44)*m/7))
            q=p+u*(16-m)+V((0,0,6))
            mid=(p+q)/2+V((0,0,4))
            mesh('sprout' if (m+j)%3 else 'leaf',[p,mid+v*4,q,mid-v*4,mid+V((0,0,2))],
                 [(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
        if j%3:
            for m in range(5):
                a=m*tau/5
                u=V((cos(a),sin(a),.46));v=V((-sin(a),cos(a),0))
                p=V((x,y,z-2))
                mesh('petal' if j%2 else 'yellow',[p,p+u*4+v*3,p+u*7,p+u*4-v*3],[(0,3,2,1)])
            C('honey',(x,y,z),2.5,4,n=5)
def PostBox():
    L('berry',O,[(0,0),(27,0),(27,13),(24,19),(24,104),(27,107),(27,111),
                 (30,112),(30,117),(25,119),(18,124),(0,127)],n=20)
    for z,r in [(9,27.5),(19,25),(105,26),(112,29)]:C('iron' if z<20 else 'red',(0,0,z),r,4,n=16)
    b('red',(0,-21,61),(29,8,80),1)
    b('iron',(0,-25,89),(31,5,10),.8)
    b('black',(0,-27.5,89),(27,1,6))
    b('berry',(0,-25,96),(35,10,4),.8)
    b('berry',(0,-25,44),(27,3,43),.9)
    for z in (29,56):C('iron',(13,-27,z),2,9,n=8)
    C('brass',(-8,-27,44),3,3,'Y',10)
    tag('post',(0,-25.3,76),24,8,-90)
    tag('times',(0,-26.8,53),22,9,-90)
    C('brass',(0,0,127),6,4,n=12)


# The 4:15. Couplers butt at X -158 on engine and +/-150 on wagon, common draw height 45.
def coupling(x):
    s=1 if x>0 else -1
    b('iron',(x-s*14,0,45),(28,15,12),1)
    b('rust',(x-s*5,0,45),(10,28,17),1)
    C('steel',(x-s*7,0,53),4,6,n=8)
    for y in (-43,43):
        b('iron',(x-s*23,y,51),(19,11,10))
        b('yellow',(x-s*15,y,51),(4,22,16),.7)
def tread(s):
    # Two racetrack belts, faceted shoes wrapped over both sprockets.
    y=67*s
    a=98
    def pt(t,r):
        if t<196:return (t-98,35-r)
        t-=196
        if t<32*pi:return (a+r*sin(t/32),35-r*cos(t/32))
        t-=32*pi
        if t<196:return (a-t,35+r)
        t-=196
        return (-a-r*sin(t/32),35+r*cos(t/32))
    length=392+64*pi
    for j in range(32):
        left,right=length*j/32+.35,length*(j+1)/32-.35
        P('tread',[pt(left,34.5),pt(right,34.5),pt(right,29),pt(left,29)],36,(0,y,0),'XZ',0)
        P('iron',[pt(t,r) for t,r in [((left+right)/2-2,35),((left+right)/2+2,35),
                ((left+right)/2+2,34),((left+right)/2-2,34)]],34,(0,y,0),'XZ',0)
    for x in (-98,-49,0,49,98):
        r=28 if abs(x)==98 else 22
        z=r+6
        C('black',(x,y,z),r,28,'Y',16)
        C('ocean',(x,y+s*14,z),r-3,4,'Y',12)
        C('iron',(x,y+s*16,z),r-9,2,'Y',10)
        C('brass',(x,y+s*17,z),7,2,'Y',8)
        if abs(x)==98:nuts('Y',(x,y+s*17,z),13,1.8,4)
    b('iron',(0,y,40),(201,20,16))
    b('carriage',(0,y,72),(254,36,8),1)
    for x in (-103,0,103):
        b('yellow',(x,y,73),(16,36.5,8))
        bolt((x,s*85,73),'Y',2)
def Train_Loco():
    coupling(-158)
    b('iron',(-2,0,47),(266,106,42),3)
    b('carriage',(0,0,74),(271,126,17),2)
    b('yellow',(0,0,81),(270,128,5),.9)
    for s in S:tread(s)
    # Cab with low windscreen, inset door, rain hood, handwheels and a split windscreen wiper.
    P('carriage',[(-127,83),(-127,181),(-116,193),(-21,193),(-11,178),(-11,83)],120,O,'XZ',2)
    for x,s in [(-127,-1),(-11,1)]:
        for t in S:
            b('brass',(x,t*27,154),(4,49,47),2)
            b('glass',(x+s*2,t*27,154),(3,44,42),1)
            if s==1:R('iron',(x+4,t*41,133),(x+5,t*14,164),1.4,6)
    for s in S:
        b('teal',(-74,s*60,135),(77,4,103),1.5)
        b('iron',(-74,s*62,154),(65,3,52),1)
        b('glass',(-74,s*64,154),(60,2,46),1)
        b('brass',(-75,s*66,154),(3,2,47))
        b('carriage',(-74,s*63,103),(64,3,32),1)
        b('brass',(-50,s*66,120),(14,4,3))
        hose('steel',[(-22,s*60,92),(-22,s*70,97),(-22,s*70,145),(-22,s*60,150)],2,6)
        b('yellow',(-74,s*69,83),(78,24,4))
        plate('railco',(-80,s*65,103),44,16,s*90)
    P('yellow',[(-142,185),(-138,193),(-108,201),(-35,201),(-1,193),(3,185)],145,O,'XZ',1)
    b('iron',(-70,0,185),(144,147,4),1)
    b('teal',(-82,0,202),(52,79,6),1.4)
    for x in (-97,-87,-77,-67):b('iron',(x,0,206),(5,71,3))
    plate('view',(-7,0,182),83,12)
    # Nose: shutters, brass eyebrow lamps and bolted enamel headboard.
    P('carriage',[(-10,84),(132,84),(132,132),(123,144),(-10,144)],106,O,'XZ',2)
    b('teal',(58,0,143),(143,111,6),2)
    b('black',(132,0,111),(6,72,52),1)
    for j in range(11):b('steel',(136,(j-5)*6,107),(3,2.6,38))
    for s in S:
        b('teal',(58,s*54,111),(112,4,48),1.3)
        for j in range(9):
            b('blued',(22+j*9,s*56,111),(5,4,32),0,(0,-12,0))
        b('yellow',(60,s*57,135),(125,3,5))
        C('iron',(131,s*46,135),17,26,'X',16)
        C('yellow',(143,s*46,135),15,7,'X',16)
        ring('brass',(147,s*46,135),13,10,4,'X',16)
        b('yellow',(134,s*46,151),(28,34,4),.8)
    plate('brname',(140,0,135),61,17)
    b('red',(134,0,72),(18,149,16),1.8)
    b('bands',(144,0,72),(3,119,11))
    for s in S:
        b('iron',(143,s*54,55),(19,19,26),1)
        C('steel',(152,s*54,55),13,5,'X',12)
        beam('iron',(135,s*65,65),(158,s*70,20),7)
    for j in range(-4,5):beam('yellow',(135,j*13,65),(158-abs(j)*2,j*15,20),5,6)
    b('iron',(155,0,19),(12,144,8),.6)
    L('iron',(77,17,0),[(0,145),(17,145),(15,153),(10,156),(10,181),(14,196),
                         (17,198),(17,204),(12,204),(11,193),(0,193)],n=16)
    for z,r in [(156,12),(182,12),(199,18)]:C('brass',(77,17,z),r,3,n=14)
    C('black',(77,17,201),11,2,n=14)
    C('iron',(26,-29,159),13,28,n=14)
    C('teal',(26,-29,173),15,7,n=14)
    for s in S:
        C('brass',(25,s*17,194),5,21,'X',10,end=8)
        C('black',(36,s*17,194),6.5,1,'X',10)
        R('iron',(17,s*17,146),(17,s*17,194),3.5,8)
def Train_Lens():
    for s in S:
        L('bulb',(0,s*46,135),[(0,146),(10.2,146),(10.2,149),(6,151),(0,152)],'X',16)
        C('port',(-130,46*s,115),5,6,'X',10)

def Train_Wagon():
    for s in S:
        coupling(s*150)
        b('iron',(0,s*48,45),(262,14,20),1)
        for x in (-85,85):
            y=s*63
            C('tread',(x,y,30),30,28,'Y',20)
            C('iron',(x,y+s*13,30),26,5,'Y',18)
            C('ocean',(x,y+s*15,30),21,3,'Y',16)
            ring('steel',(x,y+s*16,30),23,20,2,'Y',16)
            C('yellow',(x,y+s*16,30),11,4,'Y',12)
            nuts('Y',(x,y+s*17,30),15,2.25)
            b('iron',(x,y,63),(78,34,5))
            b('yellow',(x,y+s*16,65),(78,2,5))
            for t in S:
                beam('rust',(x+t*28,y,58),(x+t*4,y,30),6,7)
    for x in (-85,85):C('steel',(x,0,30),8,128,'Y',12)
    b('iron',(0,0,66),(258,150,9),1)
    for j in range(9):b('wood' if j%4 else 'walnut',((j-4)*27,0,72),(26.8,134,4))
    for s in S:
        b('teal',(0,s*70,100),(252,8,62),1)
        b('yellow',(0,s*73,132),(262,11,6),.65)
        b('carriage',(s*125,0,100),(8,134,62),1)
        b('yellow',(s*126,0,132),(10,136,6),.6)
        for j in range(4):
            x=(j-1.5)*60
            b('carriage',(x,s*74,101),(52,4,45),1.6)
            b('ocean',(x,s*76,101),(44,2,35))
            if j in (0,3):beam('iron',(x-17,s*78,87),(x+17,s*78,115),4,3)
        for x in (-120,-60,0,60,120):
            b('iron',(x,s*75,99),(6,8,65))
            for z in (74,123):bolt((x,s*79,z),'Y',2.2)
        for x in (-93,93):
            ring('iron',(x,s*70,138),8,4,6,'Y',12)
        for y in (-58,0,58):
            b('iron',(s*129,y,99),(5,7,60))
        plate('tare',(-30,s*80,104),51,16,s*90)
        plate('railco',(30,s*80,104),43,17,s*90)
        plate('loadup',(s*133,31,102),40,17,90-90*s)

def Train_Claw():
    # Pedestal in the aft bay. Four curled fingers hang from a sheaved chain.
    C('iron',(0,0,5),28,10,n=16)
    C('yellow',(0,0,14),24,9,n=16)
    nuts('Z',(0,0,10),25,2.2)
    C('teal',(0,0,52),17,70,n=14)
    for z in (22,67,85):C('iron',(0,0,z),19,6,n=12)
    P('yellow',[(-17,72),(8,66),(66,110),(128,121),(130,135),(58,134),(-12,103)],19,O,'XZ',1.2)
    for s in S:
        C('iron',(0,s*12,86),15,8,'Y',14)
        C('steel',(0,s*17,86),7,6,'Y',8)
        C('iron',(121,s*11,129),11,6,'Y',12)
        C('brass',(121,s*15,129),5,4,'Y',8)
        b('bands',(88,s*9.7,125),(40,1,9),0,(0,-5,0))
    R('iron',(12,0,33),(53,0,76),7)
    R('steel',(45,0,68),(77,0,115),4)
    hose('rubber',[(-14,0,45),(-25,0,84),(-15,0,108),(57,0,142),(123,0,140)],2.6,7)
    for s in S:R('steel',(121+s*8,0,127),(121+s*8,0,92),2.5)
    C('teal',(121,0,87),16,15,n=12)
    C('yellow',(121,0,80),18,6,n=12)
    for j in range(4):
        i=batch()
        P('iron',[(7,80),(17,82),(34,59),(32,45),(23,33),(5,26),(18,40),(23,52),(20,60),(8,70)],8,O,'XZ',.55)
        C('yellow',(13,0,76),7,13,'Y',10)
        C('steel',(13,0,76),3.5,16,'Y',8)
        group(i,(121,0,0),j*90)


# Ship-pivot shelf. Positive Blender Y is port. Both hinge pins run athwartships.
def Cradle():
    for x in (-2844,-2656):
        b('carriage',(x,965,359),(17,940,32),1.5)
        b('iron',(x,965,345),(21,940,6))
        b('yellow',(x,965,378),(21,940,6),.7)
        for j in range(8):
            y=550+118*j
            b('iron',(x,y,360),(22,16,29))
            for z in (351,369):bolt((x-11,y,z),'X',2.2)
    for j in range(10):
        y=542+j*94
        b('deck' if j%4 else 'steel',(-2750,y,378),(175,93.6,14),.7)
        for s in S:
            b('armour',(-2750+s*67,y,383),(37,93.7,4))
            bolt((-2750+s*32,y,385),'Z',2.4)
        if j in (0,4,9):
            b('yellow',(-2844,y,362),(19,62,17))
            tag('bands',(-2854,y,362),59,15,180)
    for y in (816,1116):
        b('teal',(-2611,y,329),(460,54,30),1.4)
        for s in S:
            u=y+21*s
            P('iron',[(-2390,199),(-2390,324),(-2827,324),(-2827,309),(-2530,264)],9,(0,u,0),'XZ',.9)
            beam('yellow',(-2400,u,198),(-2665,u,317),15,16)
            b('ocean',(-2398,u,279),(19,32,182),1)
            for z in (214,249,308,354):bolt((-2408,u,z),'X',4.6)
            P('carriage',[(-2561,343),(-2460,343),(-2483,405),(-2537,405)],12,(0,u,0),'XZ',1)
            C('iron',(-2510,u,385),32,14,'Y',18)
            C('yellow',(-2510,u+s*8,385),23,5,'Y',16)
            C('steel',(-2510,u+s*12,385),13,6,'Y',10)
        C('iron',(-2510,y,385),12,71,'Y',12)
        b('bands',(-2450,y,345),(58,49,3))
    for y in (542,1390):
        b('teal',(-2749,y,351),(192,28,37),1)
        beam('iron',(-2400,816 if y<900 else 1116,291),(-2749,y,348),17,18)
    for y in (690,1260):plate('salvor',(-2856,y,361),108,21,180)

def Davit():
    C('iron',O,28,28,'Y',20)
    P('yellow',[(-21,-1),(16,4),(16,186),(-30,266),(-81,294),(-244,294),
                (-252,270),(-96,253),(-65,233),(-28,174)],24,O,'XZ',1)
    for s in S:
        u=12*s
        P('ocean',[(-16,35),(10,35),(10,180),(-37,259),(-84,286),(-197,286),
                   (-197,276),(-84,262),(-56,243),(-21,180)],3,(0,u,0),'XZ',0)
        C('iron',(-240,u,281),18,6,'Y',14)
        C('brass',(-240,16*s,281),9,4,'Y',10)
        for x,z in [(-8,47),(-8,123),(-18,194),(-51,254),(-104,275),(-175,281)]:
            bolt((x,14*s,z),'Y',3.5)
        b('bands',(-3,14*s,105),(21,1,62))
    R('iron',(-24,0,78),(-48,0,163),9,10)
    R('steel',(-46,0,153),(-74,0,244),5,10)
    for x,z in [(-25,78),(-74,244)]:C('rust',(x,0,z),10,30,'Y',10)
    C('iron',(27,0,177),23,28,'Y',14)
    C('red',(27,0,177),16,32,'Y',12)
    hose('rubber',[(43,0,181),(45,0,207),(-20,0,286),(-68,0,303),(-240,0,303),
                   (-262,0,291),(-262,0,267),(-240,0,251)],3,7)
    ring('steel',(-240,0,242),14,8,8,'Y',14)
    b('iron',(-240,0,256),(16,13,15))

