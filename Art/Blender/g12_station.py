"""Plot weapons. Geometry in centimetres, Blender Y is port."""
from fk_common import *
b=block

def studs(p,q,count,r=2.1,axis='X',k='silver'):
    for i in range(count):
        C(k,V(p).lerp(V(q),i/max(1,count-1)),r,r*.72,axis,6)

def disk(k,r,z,h,n=32,bev=0):
    C(k,(0,0,z),r,h,n=n,b=bev)

def drum():
    # Twelve flat pours and a separate throat recessed behind each belt stop.
    for k,r,z,h in [('iron',168,6,12),('rust',164,14,5),('con',161,20,9),('ash',136,45,42),
                    ('con',161,114,98),('ocean',164,77,16),('ocean',164,157,16),
                    ('yellow',164.6,166,3),('iron',166,172,9),('armour',157,181,10)]:
        C(k,(0,0,z),r,h,n=12).rotation_euler.z=rd(15)
    disk('iron',145,190,10,40)
    disk('silver',132,196,4,40)
    disk('blued',127,199,2,40)
    for j in range(12):
        i=batch()
        if j%3:
            b('ash',(143,0,45),(25,79,42))
            b('ocean',(155.7,0,116),(3,7,71))
        for z in (77,157):
            studs((158.8,-33,z),(158.8,33,z),4,2.55)
        if j in (1,4,7,10):
            b('iron',(156,0,119),(3,48,56),1)
            tag('station',(157.8,0,119),44,51)
        if j in (2,5,8,11):
            for h in range(5):
                b('iron',(157,0,104+7*h),(6,47,3),0,(0,-24,0))
        group(i,O,j*30)
    for j in range(4):
        i=batch()
        b('black',(136,0,45),(2,62,40))
        for s in S:
            b('iron',(157,36*s,45),(42,12,40),.7)
            b('yellow',(175,36*s,45),(10,12,40),.8)
            studs((180-.62,36*s,30),(180-.62,36*s,60),2,1.7)
            b('blued',(148,27*s,44),(18,4,38))
        for z in (20,70):
            b('iron',(157.6,0,z),(44,84,10),1)
            tag('bands',(179.84,0,z),80,8)
        if j==2:
            b('iron',(158,0,117),(7,73,66),2)
            b('ocean',(162,0,117),(5,64,58),2)
            for z in (100,134):C('rust',(165,-32,z),3,17,n=8)
            C('silver',(168,0,117),6,9,'X',8)
            ring('yellow',(175,0,117),19,15,4,'X',16)
            for a in range(3):
                R('iron',(173,0,117),(175,17*cos(tau*a/3),117+17*sin(tau*a/3)),2.1)
        else:
            b('iron',(156,0,117),(4,78,51),1)
            tag('warning',(158.4,0,127),74,25)
            tag('intake',(158.4,0,103),44,16)
            for s in S:studs((159,29*s,104),O,1,2)
        # Braced lifting lug at the diagonal, outside the slew bearing.
        group(i,O,90*j)
        i=batch()
        b('iron',(168,0,26),(53,46,40),2)
        b('armour',(171,0,99),(34,29,139),1.8)
        b('rust',(172,0,161),(41,36,9),1)
        b('iron',(176,0,168),(39,41,8),1)
        ring('yellow',(181,0,184),15,8.5,10,'Y',20)
        b('iron',(181,0,172),(20,10,7))
        for z in (42,146):C('silver',(190,0,z),4.5,6,'X',6)
        group(i,O,45+90*j)


def yoke(big):
    # Clear centre well. Journal faces stop at Y 67 either side of the removable cradle.
    for k,r,z,h in [('blued',124,4,8),('yellow',125,10,4),('ocean',134,17,10),('iron',130,24,4)]:
        disk(k,r,z,h,40)
    for j in range(24):
        a=tau*j/24
        C('silver',(121*cos(a),121*sin(a),27),3,3,n=6)
    for s in S:
        y=83*s
        b('blued',(5,y,32),(138,35,12),2)
        P('armour',[(-59,37),(69,37),(50,153),(40,168),(27,174),(5,174),(-10,162)],24,(0,y,0),'XZ',2)
        P('ocean',[(-48,43),(58,43),(39,133),(5,139)],6,(0,97*s,0),'XZ',1)
        for x in (-38,44):
            beam('iron',(x,101*s,44),(18+(x-18)*.45,101*s,129),6,6)
        for k,cy,r,t in [('iron',75,27,16),('blued',99,34,11),('yellow',106,28,5),('iron',110,23,7),('silver',116,13,6)]:
            C(k,(18,cy*s,144),r,t,'Y',24 if r>14 else 8)
        for j in range(8):
            a=tau*j/8
            C('silver',(18+19*cos(a),114*s,144+19*sin(a)),2.4,3,'Y',6)
        # Cable looms terminate in the trunnion gearboxes.
        for x in (-1,1):
            curve('rubber',[(12+x*5,104*s,31),(-24+x*5,113*s,42),(-34+x*4,113*s,83),(-16+x*5,109*s,116),(8+x*5,104*s,131)],2.1,7,3)
        if big:
            # Open stern, cheek rails and shell trays.
            P('ocean',[(s*u,z) for u,z in [(67,33),(128,33),(128,94),(117,114),(67,114)]],9,(74,0,0),'YZ',1.4)
            beam('iron',(32,s*99,38),(72,s*119,62),8,8)
            for h in (47,101):studs((79,s*74,h),(79,s*117,h),3,2.1)
            tag('twin',(78.8,97*s,77),49,24)
            b('armour',(-78,91*s,68),(77,43,7),1)
            for t in S:b('iron',(-78,(91+t*20)*s,75),(77,4,15),.6)
            for j in range(6):C('silver',(-108+12*j,91*s,73),3,35,'Y',10)
            for x in (-99,-52):beam('iron',(x+20,92*s,26),(x,92*s,66),7,7)
            hose('yellow',[(-112,113*s,79),(-112,113*s,100),(-108,113*s,106),(-50,113*s,106),(-45,113*s,101),(-45,113*s,79)],2.2)
        else:
            shape=[(68,32),(126,32),(140,61),(140,152)]
            shape+=[(90+50*cos(rd(a)),152+50*sin(rd(a))) for a in range(10,91,10)]
            shape.append((68,202))
            P('ocean',[(s*u,v) for u,v in shape],10,(74,0,0),'YZ',1.4)
            hose('iron',[(76,s*u,v) for u,v in shape[1:]],3.2)
            b('yellow',(80,72*s,116),(3,7,161),.6)
            tag('four',(79.4,106*s,139),53,26)
            for z in (54,97,181):
                studs((80.5,81*s,z),(80.5,(120 if z<180 else 113)*s,z),3,2.2)
            for z in (70,78,86):b('iron',(81,107*s,z),(5,37,3),0,(0,-25,0))
            beam('armour',(69,119*s,61),(24,96*s,37),8,8)
    if not big:
        C('iron',(-115,0,48),8,46,n=16)
        b('iron',(-120,0,71),(49,55,7),2)
        B('seat',(-120,0,77),(49,53,10),3,n=2)
        for s in S:
            hose('silver',[(-107,s*23,69),(-143,s*23,69),(-151,s*23,80),(-155,s*23,125)],2.9)
        B('seat',(-150,0,111),(12,56,44),4,(0,-6,0),2)
        b('iron',(-156,0,112),(6,50,19),.6)
        for x in (1,42):
            for y in (-110,-78):C('silver',(x,y,226),2.6,2,n=6)
        tag('auto',(-159,0,112),46,15,180)
        b('iron',(12,-93,183),(21,21,34),1)
        C('iron',(18,-117,206),10,5,'Y',16)
        C('silver',(18,-121,206),6,4,'Y',8)
        b('cream',(19,-94,206),(56,46,32),3)
        b('iron',(22,-94,223),(68,50,5),1)
        for y,r in [(-104,10),(-82,7)]:
            C('blued',(50,y,206),r,13,'X',20)
            ring('silver',(57,y,206),r,r-2,3,'X',20)
            C('glass',(57,y,206),r-2,1,'X',20)
        curve('rubber',[(-8,-94,207),(-28,-94,188),(-22,-104,158),(-9,-104,144)],2,8)
    else:
        for s in S:
            x=-15
            b('iron',(x,s*90,167),(14,16,38),1)
            ring('iron',(x,s*90,201),21,18,6,'X',24)
            R('silver',(x,90*s-19,201),(x,90*s+19,201),.72,11)
            R('silver',(x,90*s,182),(x,90*s,220),.72,6)
            ring('yellow',(x,s*90,201),7,5.7,4,'X',16)


def gun(big):
    # All four belts and both clips move with elevation. Clear channel through the recoil sleeves.
    for s in S:
        C('iron',(0,51*s,0),17,31,'Y',24)
        b('armour',(-13,43*s,0),(80,9,24),2)
        for z in ([0] if big else [-19,19]):
            y=s*(27 if big else 24)
            half=21 if big else 15
            b('blued',(-29,y,z),(113,2*half,2*half),3)
            b('armour',(-31,y,z+half),(95,half*1.8,4),1)
            b('iron',(-85,y,z),(8,half*2+2,half*2+2),1.7)
            for t in S:
                b('silver',(-40,y+t*(half-3),z+half+2),(80,3,3),.5)
            for j in range(5):
                b('iron',(-75+7*j,y+s*half,z),(4,4,21),.5,(0,14,0))
            # Ejection lip opens below the rear of the feed slot.
            ey=(half+2)*s+y
            b('iron',(-58,ey,z-7),(27,5,12),.9)
            b('black',(-58,ey+2.7*s,z-7),(22,1,7))
            b('silver',(-58,ey+3*s,z-2),(27,4,2))
            r=15 if big else 10
            ring('armour',(52,y,z),r+3,r,50,'X',20)
            for x in (30,64,76):
                ring('iron',(x,y,z),r+5,r,5,'X',20)
            for x in (38,45,52):
                ring('blued',(x,y,z),r+4,r+2,2.4,'X',16)
            if big:
                # Two racks of four upstanding rounds. Silver cases, orange noses.
                b('iron',(-23,y,30),(48,25,18),1.5)
                for t in S:
                    b('yellow',(-23+t*22,y,49),(5,21,37),1)
                    b('blued',(-23,y+t*8,46),(48,3,6),.5)
                for j in range(4):
                    x=-38+10*j
                    C('silver',(x,y,49),4.55,25,n=12)
                    C('blued',(x,y,39),4.94,2,n=12)
                    L('saffron',(x,y,0),[(0,61),(4.5,61),(4.5,69),(3,74),(1,76),(0,76)],n=12)
                    C('silver',(x,y,75),2,3,n=10,end=.85)
            else:
                b('iron',(-17,49*s,z),(34,15,26),1.5)
                b('black',(-15,56*s,z),(30,3,24))
                for j in range(5):
                    zz=z-9+j*4.5; yy=(59+2*cos(j*.8))*s
                    C('shell',(-18,yy,zz),2,16,'X',8,end=1.78)
                    C('copper',(-8,yy,zz),1.55,5,'X',8,end=1.3)
                    C('tip',(-4.5,yy,zz),1.36,3,'X',8,end=.4)
                    b('blued',(-20,yy+1.95*s,zz),(3,1,4.55))
                for j in (-1,1):b('silver',(-16+j*15,58*s,z),(3,6,28),.4)
        if not big:
            # A hinged guide turns the upper runs in over the two breeches.
            path=[(60,32),(59,36.5),(56,40),(52,42.5),(47.5,43.5),(43,43.5),(38.5,43.5),(34,43.5),(29.5,43.5)]
            hose('blued',[(-18,s*(v-1.7),h-2.3) for v,h in path],2.6,6)
            for j,(v,h) in enumerate(path):
                C('shell',(-18,v*s,h),2,16,'X',8,end=1.78)
                C('copper',(-8,v*s,h),1.55,5,'X',8,end=1.3)
                C('tip',(-4.5,v*s,h),1.36,3,'X',8,end=.4)
                C('blued',(-20,v*s,h),2.24,3,'X',8)
            b('iron',(-16,s*26,40),(29,7,9),1)
            for x in (-33,0):studs((x,s*14,36.3),(x,s*34,36.3),2,1.7,'Z')
    for x in (-70,15):
        b('iron',(x,0,0),(12,30,39 if not big else 27),1)
    b('ocean',(-24,0,0),(78,17,62 if not big else 35),1)
    for s in S:
        b('iron',(12,41*s,0),(13,6,55 if not big else 29),1)

def barrels(big):
    for s in S:
        y=s*(27 if big else 24)
        for z in ([0] if big else [-19,19]):
            p=(0,y,z)
            if big:
                L('blued',p,[(0,56),(13,56),(13,126),(11,135),(9.6,274),(7,274),(7,252),(0,252)],'X',28)
                for x,r,h,k in [(102,14.5,11,'silver'),(119,15,13,'iron'),(156,12,5,'iron'),(240,11.5,8,'iron'),(263,12,13,'silver')]:
                    C(k,(x,y,z),r,h,'X',24)
                L('iron',p,[(9,267),(12,267),(22,305),(22,312),(18.5,312),(18.5,306),(7,274),(7,267),(9,267)],'X',28)
                ring('silver',(309,y,z),22.5,18.2,5,'X',28)
                ring('yellow',(280,y,z),16.2,13,5,'X',24)
            else:
                L('blued',p,[(0,42),(9,42),(9,109),(6.6,114),(5.6,204),(0,204)],'X',20)
                for x,r,h,k in [(94,10.3,5,'silver'),(106,10,6,'iron'),(184,7,5,'iron')]:
                    C(k,(x,y,z),r,h,'X',16)
                ring('iron',(206,y,z),8.5,4.4,13,'X',16)
                for t in S:
                    b('iron',(219,y+t*6,z),(18,4,9),.6)
                ring('blued',(230,y,z),9.4,4.4,7,'X',16)
                ring('silver',(234,y,z),8.3,4.4,2,'X',16)


def chute():
    # Folded skids with a continuous wear plate, measured at the working surface.
    P('iron',[(-20,36),(72,46),(72,50),(-20,40)],58.8,O,'XZ',0)
    for s in S:
        P('ocean',[(-20,35),(72,45),(72,59),(67,64),(-14,55),(-20,51)],4,(0,27.8*s,0),'XZ',.5)
        P('yellow',[(-18,51),(-14,53),(67,62),(71,58),(71,61),(67,65),(-14,56),(-18,54)],4.2,(0,27.8*s,0),'XZ',0)
        for x in (9,36,63):C('silver',(x,29*s,42+(x+20)*10/92),2,2,'Y',6)
    b('armour',(33,0,3),(31,51,6),1)
    b('iron',(33,0,22),(10,28,36),1)
    b('rust',(33,0,40),(22,53,5),0,(0,-6.203,0))
    for s in S:
        P('ocean',[(19,6),(47,6),(39,14),(36,36),(29,36),(26,14)],5,(0,12*s,0),'XZ',0)
        for x in (23,43):C('silver',(x,20*s,6.5),2.7,2.5,n=6)
    b('iron',(65,0,44),(11,52,4),0,(0,-6.203,0))

