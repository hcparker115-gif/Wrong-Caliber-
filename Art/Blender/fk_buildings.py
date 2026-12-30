
"""Street buildings with their own slabs. Coordinates in cm, Blender -Y is UE +Y."""
from fk_common import *

def grinder(x,y,z):
    """Cast whetstone on a fork, offset crank with a wooden handgrip."""
    i=batch()
    block('sage',(0,0,3),(34,63,6),.8)
    for s in S:
        for t in S:beam('sage',(s*11,t*24,6),(s*11,0,36),5,6)
        C('iron',(s*11,0,36),7,7,'X',12)
    C('ash',(0,0,36),30,14,'X',36)
    for k,rad,wid in [('con',27,14.4),('iron',11,15),('brass',6,30),('silver',3,41)]:
        C(k,(0,0,36),rad,wid,'X',24)
    beam('iron',(20,0,36),(20,-15,22),4,4,.4)
    C('honey',(25,-15,22),2.8,14,'X',10)
    group(i,(x,y,z),-13)

def gunsmith():
    slab(150,200)
    block('ash',(0,0,26),(244,354,12),.9)
    block('brick13x23',(-114,0,135),(16,352,207))
    for t in S:
        block('brick8x23',(0,t*168,135),(216,16,207))
        block('ash',(0,t*177,37),(244,5,12),.35)
        block('brick9x1',(0,t*177,221),(245,5,11))
        a=batch()
        sign('trade',183,4,153,81,81,'iron',6)
        block('iron',(180,30,79),(7,44,34),.55)
        for j in range(5):block('slate',(185,30,68+5*j),(6,39,3),0,(0,22,0))
        hose('copper',[(180,8,80),(180,-52,80),(180,-60,87),(180,-60,212)],1.7)
        for z in (104,190):block('iron',(181,-60,z),(7,11,4))
        group(a,O,t*90)
    # Continuous sill and header, isolated brick jambs around the recessed shopfront.
    block('brick13x3',(114,0,229),(18,352,27))
    block('brick7x5',(114,-63,54),(18,186,45))
    for y,wid in ((-166,20),(46,32),(158,36)):
        block('brick1x21',(114,y,123.5),(18,wid,184))
    for y,wid in ((-63,186),(101,78)):
        block('ash',(120,y,211),(18,wid+11,12),.55)
        block('ink',(119,y,203),(16,wid+4,6))
    door(116,101,74,202,'sage')
    block('walnut',(57,-63,136),(12,193,139))
    for j in range(17):
        block('wood',(64,-148+10.6*j,139),(3,10,121))
    for y in (-153,27):
        block('walnut',(92,y,140),(66,6,131))
        block('indigo',(122,y,141),(10,9,135),.6)
    for t in (-1,1):
        block('brass',(132,-63+t*95,131),(5,5,85),.4)
        for z in (92,169):bolt((135,-63+t*95,z),'X',1.26)
    block('walnut',(94,-63,82),(83,193,12),.65)
    block('ash',(123,-63,76),(24,199,9),.52)
    block('amber',(116,-63,187),(2,176,26))
    block('indigo',(123,-63,174),(10,190,6),.42)
    for i in range(6):block('indigo',(121,-138+i*30,188),(5,4,27))
    for s in S:block('glass',(112,-63+s*80,131),(3,17,82))
    # Workbench display. A single sporting stock and its long barrel above the stone.
    grinder(93,-105,88)
    P('honey',[(-55,10),(-55,-5),(-43,-4),(-20,3),(-13,1),(1,4),(14,4),(14,10)],5,(78,-54,146),'YZ',.4)
    block('silver',(78,-41,153),(7,20,10),.5)
    C('iron',(78,-7,156),2.2,60,'Y',10)
    C('brass',(78,-10,152),1.5,48,'Y',8)
    ring('brass',(79,-48,146),5,3.7,2,'X',12)
    for y in (-95,-18):block('iron',(73,y,148),(17,4,6),.25)
    # Bolted bench vice with stepped jaws, screw and a sliding tommy bar.
    for k,z,sz in [('iron',91,(27,46,6)),('sage',99,(19,21,11)),('sage',110,(20,49,13))]:
        block(k,(98,-28,z),sz,1)
    for y in (-45,-14):
        block('sage',(98,y,120),(22,13,16),1)
        block('silver',(98,y,128),(25,13,4),.4)
    C('silver',(98,-1,110),3.5,21,'Y',12)
    R('brass',(94,7,99),(102,7,122),1.65)
    for y in range(-143,26,21):
        C('iron',(130,y,130),1.55,90,n=8)
        for z in (92,168):C('rust',(130,y,z),2.6,5,n=8)
    for z in (88,171):block('iron',(130,-63,z),(5,192,4),.32)
    block('walnut',(123,0,228),(12,357,43),.65)
    sign('arms',134,0,229,343,37,'indigo',6)
    sign('quiet',129,-64,54,134,32,'iron',6)
    # Rear smithy wall with a blocked opening, fan shutters and armoured supply.
    i=batch()
    block('ash',(125,-43,99),(13,121,9),.45)
    block('ash',(125,-43,196),(14,127,12),.65)
    block('brick4x10',(122,-43,147),(4,110,87))
    for j in range(11):
        block('brick1x1',(126,-93+10*j,183),(7,9.7,14))
    block('iron',(126,90,153),(10,66,79),.85)
    block('ink',(132,90,153),(3,58,67))
    for j in range(9):
        block('slate',(135,90,125+7*j),(8,58,4),0,(0,24,0))
    block('sage',(127,36,83),(11,31,48),.6)
    block('iron',(133,36,87),(3,17,18),.4)
    hose('iron',[(126,36,104),(126,36,150),(126,40,154),(126,61,154)],2.1)
    for y in (29,41):C('iron',(125,y,42),2,43,n=8)
    block('ash',(123,0,37),(6,352,12))
    group(i,O,180)
    drain(-132,-143,247)
    tin(133,182,254,'indigo',182)
    # Stubby lead-flashed chimney outside the chain spread.
    block('slate',(-20,90,256),(50,49,5),.6)
    block('brick2x2',(-20,90,266),(39,37,20))
    block('ash',(-20,90,277),(45,43,5),.55)
    block('ink',(-20,90,279.7),(30,29,1))

def lever(y,j):
    # Long handles emerge above the cill. Travel is distributed across three notches.
    k=['scarlet','indigo','scarlet','ink','honey','scarlet','indigo','ink','scarlet'][j]
    x=67;low=92;dx=[-20,10,-20,20,10,-20,18,-20,15][j]
    block('brass',(x,y,107),(46,9,5),.35)
    block('ink',(x,y,109),(38,5,2))
    beam(k,(x,y,low),(x+dx,y,154),4.8,6)
    R('silver',(x+dx,y,153),(x+dx*1.08,y,160),2.15)
    R('walnut',(x+dx*1.08,y,160),(x+dx*1.19,y,170),3.25)
    block('putty',(x+dx*.8+3,y,142),(2,8,8),.28)

def signal():
    slab(150,150)
    block('walnut',(0,0,28),(251,251,16),.55)
    for s in S:
        for t in S:
            block('walnut',(119*s,119*t,131),(13,13,213),.5)
    for ang in (0,90,180,270):
        a=batch()
        block('walnut',(118,0,63),(12,238,74))
        for j in range(7):
            block('wine' if j==0 else 'scarlet',(125,0,33+j*10),(5,239,9.65),0,(0,7,0))
        for j in (-1,0,1):
            block('putty',(129,112*j,64),(6,7,77),.3)
        for z in (32,101,194,226):
            block('walnut',(122,0,z),(16,249,7),.3)
        block('putty',(126,0,105),(19,252,5),.5)
        # Fanlights and deep corner glazing flank the clear sightlines to the frame.
        block('blind' if ang in (0,180) else 'amber',(121,0,209),(2,230,28))
        for s in S:
            block('glass',(122,s*102,150),(2,26,86))
        for y in (-115,-90,-31,31,90,115):
            block('putty',(124,y,164),(8,5,122))
        # Shallow glazed sliding sashes stacked against the end lights.
        for s in S:
            block('glass',(118,s*85,150),(2,12,76))
            block('putty',(120,s*79,150),(5,3,80))
            block('brass',(124,s*79,135),(4,4,10))
        for j in range(5):
            block('putty',(124,(-103,-60,0,60,103)[j],209),(5,2.4,29))
        for z in (111,190,221):
            block('putty',(126,0,z),(7,232,4))
        if ang in (0,180):
            sign('box',135,0,68,185,37,'walnut',8)
        else:
            for j in (-1,1):beam('walnut',(130,j*109,36),(130,j*4,95),4,6)
        group(a,O,ang)
    # Bench, interlocking lever frame, instrument shelf and block bells.
    block('sage',(66,0,69),(49,166,68),.68)
    block('ink',(66,0,104),(52,170,7),.68)
    for j in range(9):lever(-72+j*18,j)
    for t in S:beam('walnut',(-59,t*82,35),(-59,t*82,138),7)
    block('walnut',(-59,0,134),(40,184,9),.7)
    for y in (-62,0,62):
        block('walnut',(-60,y,148),(26,30,21),.8)
        C('brass',(-60,y,160),10,4,n=12)
        C('brass',(-60,y,166),10,9,n=12,end=5)
        C('ink',(-60,y,172),2,4,n=8)
    clock(-38,0,151,12)
    a=batch()
    clock(75,0,151,12)
    for s in S:
        block('brass',(74,62*s,149),(3,23,14),.5)
        block('putty',(76,62*s,149),(2,17,9))
        hose('rubber',[(74,62*s,140),(79,62*s,123),(80,48*s,117),(80,0,112)],1.4,6)
    group(a,O,180)
    for s in S:
        P('wine',[(-128,228),(128,228),(0,264)],8,(s*121,0,0),'YZ',0)
        for t in S:
            beam('putty',(s*136,0,264),(s*136,t*137,227),7,8)
        block('putty',(s*136,0,230),(7,273,6),.4)
        for j in range(5):block('walnut',(s*126,0,236+j*4),(5,48-5*j,2))
        L('putty',(s*132,0,0),[(0,244),(4,244),(4,261),(6,262),(6,265),(3,266),
            (3,269),(5,272),(5,276),(2,279),(0,281)],n=12)
    for s in S:
        block('slate',(0,s*69,246),(275,144,5),.45,(-s*15,0,0))
        for j in range(-6,7):
            block('iron',(j*21,s*69,249),(2.6,144,2),0,(-s*15,0,0))
        block('walnut',(0,s*136,225),(274,7,10),.55)
        block('putty',(0,s*138,229),(275,6,4))
    C('iron',(0,0,266),4,276,'X',12)
    lifting(140,232,240)
    for s in S:
        for t in S:
            block('iron',(s*90,t*124,236.8),(8,35,3),0,(-t*15,0,0))
            for z in (39,102,196,223):block('iron',(s*90,t*134,z),(9,16,5))


def rack(x,y,z,w,rows,items):
    for i in range(rows):
        h=z+22*i
        block('walnut',(x-2,y,h),(14,w+2,3))
        for j in range(items):
            p=y+w*((j+.5)/items-.5);a=batch()
            block('linen',(0,0,0),(3.6,w/items-1,26))
            tag('news' if (i+j)%3 else 'press',(1.98,0,0),w/items-1.2,25.8)
            turn(a,(x,p,h+13),(0,-12,0))
        C('brass',(x+6,y,h+7),.85,w+3,'Y',8)
    for s in S:block('iron',(x+4,y+s*w/2,z+11*rows),(4,2,22*rows+3),.4)

def kiosk():
    slab(130,180)
    block('walnut',(-8,0,24),(191,305,8),.55)
    block('wine',(-97,0,135),(10,301,222))
    for s in S:
        block('wine',(-7,148*s,135),(178,10,222))
        block('walnut',(-6,s*153,35),(194,5,23),.58)
        for j in range(15):
            block('scarlet' if j%5==1 else 'wine',(-90+j*12,s*154,130),(11.6,2,174))
        for z in (42,111,216):block('walnut',(-9,s*156,z),(184,4,5),.38)
        for x in (-97,78):
            block('putty',(x,146*s,135),(13,14,225),.75)
            for h in (35,212,233):block('walnut',(x,s*146,h),(17,17,9),.7)
        a=batch()
        sign('poster',161,-14,158,65,93)
        sign('news',161,49,156,48,71)
        group(a,O,s*90)
    block('wine',(79,0,68),(12,292,90))
    for j in range(24):block('wine',(86,-138+12*j,66),(2,11,69))
    for z in (34,100):block('walnut',(88,0,z),(5,293,7),.45)
    block('walnut',(85,0,113),(59,303,9),.92)
    block('brass',(115,0,113),(2,300,4),.25)
    sign('hours',93,0,70,115,38,'walnut',6)
    for s in S:
        rack(99,98*s,36,65,3,3)
        block('putty',(77,122*s,165),(9,7,100),.35)
        block('amber',(80,133*s,166),(2,18,95))
        block('wine',(83,133*s,164),(4,18,4))
        block('iron',(86,152*s,134),(11,11,219))
    block('walnut',(-56,0,155),(30,262,121))
    for j in range(4):
        z=114+25*j
        block('honey',(-32,0,z),(26,261,4))
        for i in range(14):
            y=-117+i*18
            if (i,j) in [(1,1),(2,1),(1,0),(2,0),(8,2),(10,0),(12,2),(7,1)]:continue
            block('linen',(-30,y,z+12),(16,16,19))
            tag('pack' if (i//3+j)%2 else 'fags',(-21.7,y,z+12),15.8,18.7)
    # Mantel clock and two tins in the hatch, just behind the daily papers.
    clock(-17,-85,146,14)
    for y in (22,37):
        C('wine',(78,y,125),6.7,15,n=10)
        C('brass',(78,y,133),7.1,2,n=10)
        tag('pack',(84.8,y,125),7,9)
    block('amber',(68,0,207),(7,248,16))
    for j in range(-3,4):block('walnut',(73,34*j,207),(4,3,17))
    for j in range(4):block('linen',(92,-55,119+2*j),(28,40,2),0,(0,0,2*j))
    a=batch()
    tag('news',(0,0,0),39,27)
    turn(a,(92,-55,126.22),(0,-90,6))
    block('sage',(83,70,123),(31,36,11),.8)
    block('sage',(77,70,136),(19,34,19),1)
    block('brass',(88,70,140),(4,26,8),.45)
    block('ink',(90.2,70,140),(1,22,5))
    for j in range(5):C('putty',(93,58+j*6,130),1.8,3,n=8)
    block('walnut',(90,0,232),(28,301,43),.85)
    sign('papers',111,0,232,273,32,'wine',8)
    for j in range(17):
        y=(j-8)*18;k='linen' if j%2 else 'scarlet'
        P(k,[(78,215),(101,212),(118,206),(125,198),(125,195),(116,203),(100,209),(78,212)],18,(0,y,0),'XZ',0)
        P(k,[(-9,198),(9,198),(9,188),(6,185),(0,183),(-6,185),(-9,188)],2,(124,y,0),'YZ',0)
    for s in S:
        R('iron',(81,s*149,148),(123,s*149,195),1.9)
        C('brass',(83,s*150,149),3,6,'Y',10)
    a=batch()
    door(102,-34,78,213,'wine')
    sign('poster',106,75,150,63,90)
    for j in range(7):block('walnut',(105,76,59+j*5),(7,60,3),0,(0,22,0))
    for z in (34,225):block('walnut',(104,0,z),(6,300,8))
    group(a,O,180)
    drain(-109,125,247)
    tin(111,162,257,'wine',157)


def hole():
    # Shallow patch on top of the street. A torn lip slopes down to dark wet subsoil.
    pts=[];banks=[[],[],[],[]]
    for i in range(4):
        m=Matrix.Rotation(rd(i*90),3,'Z')
        for j in range(24):
            y=-1+j/12
            r=210 if j in (6,12,18) else rng.uniform(189,207)
            if j==0:r=186
            inner=rng.uniform(153,178)
            pts.append(m@V((r,r*y,0)))
            for k,(x,z) in enumerate([(r,0),(r-2,rng.uniform(1.5,3.3)),(inner,rng.uniform(3.2,5)),(inner-9,.62)]):
                banks[k].append(m@V((x,x*y,z)))
    n=len(pts)
    for j,k in enumerate(('ash','cinder','loam')):
        mesh(k,banks[j]+banks[j+1],[(i,(i+1)%n,(i+1)%n+n,n+i) for i in range(n)])
    mesh('pit',banks[3],[tuple(range(n))])
    for i in range(4):
        a=batch()
        for j in range(8):
            x=rng.uniform(149,181);y=rng.uniform(-142,142)
            w=rng.uniform(4,12);h=rng.uniform(5,18)
            k=rng.choice(['ash','con','cinder','earth','rust'])
            piece=P(k,[(-w,-h*.4),(0,-h),(w,-h*.3),(w*.4,h),(-.6*w,h*.5)],5.3,(x,y,2.95),'XY',0)
            for p in piece.data.vertices:
                if p.co.z>0:
                    p.co.z-=rng.uniform(0,1.75)
                    p.co.x*=rng.uniform(.68,1)
                    p.co.y*=rng.uniform(.68,1)
        group(a,O,i*90)
    for x,y,r in [(103,-76,13),(-113,51,9)]:
        pipe=ring('rust',(x,y,3),r,r-3,6,n=14)
        for p in pipe.data.vertices:
            if p.co.z>0:
                angle=round(math.atan2(p.co.y,p.co.x)*14/tau)
                p.co.z-=(angle*29%9)*.24
        C('ink',(x,y,1.1),r-3,.6,n=14)
        ring('iron',(x,y,2.1),r+3,r-1,2,n=14)
    for x,y in [(139,-57),(-123,-49),(-137,92),(89,139),(-53,-142)]:
        fracture(x,y,.72,rng.randrange(0,360),39,'loam')
    hose('rubber',[(168,78,3),(143,78,2.7),(121,66,2.6),(91,63,2.5),(87,42,2.5)],1.7,6)
    R('copper',(87,42,2.5),(83,34,2.5),1,6)
    for y in (-65,-28,5):hose('rust',[(-167,y,3),(-144,y+4,3),(-132,y-4,3)],1.3,5)

