"""Gantry. Original rigid meshes in centimetres, local X forward and Y port."""
import haul_parts as h
from haul_parts import *
def begin(name,socket='Root',desc='',limit=6000,size=1024,motion='Fixed'):
    h.start(name,socket,(0,0,0),desc,limit,size,motion)
    h.part.name='DR_'+name
def hull(k,levels):
    loft(k,[[(x,y,z+dz) for y,dz in rect(w,d,c)] for x,z,w,d,c in levels])
def frame():
    begin('Frame',desc='Tubular lift bridge',limit=12000,size=2048)
    box(D,(0,0,64),(92,48,7),6,bevel=.9)
    box(G,(0,0,69),(65,42,6),4,bevel=.8)
    cyl(B,(0,0,59.8),14,2,n=16)
    cyl(F,(0,0,58.6),10,1.2,n=16)
    for s in sides:
        # Upper chords, tapered end bays and welded webs.
        pipe(F,[(-112,6*s,83),(-80,8*s,89),(-41,19*s,89),(41,19*s,89),(80,8*s,89),(94,8*s,86)],2.15)
        pipe(D,[(-112,s*6,81),(-80,s*10,66),(-45,s*21,64),(45,s*21,64),(80,s*10,66),(93,s*9,71)],2)
        for x in sides:
            rod(F,(x*80,9*s,67),(x*41,19*s,89),1.65,8)
            rod(F,(x*42,s*20,64),(x*41,s*19,89),1.55,8)
            rod(F,(x*42,s*20,64),(0,s*19,89),1.35,8)
            rod(S,(x*80,s*9,67),(x*80,s*8,89),2.35,8)
            cyl(B,(x*80,s*11,89),3.7,5,'Y')
            box(G,(x*80,s*76,64),(14,12,8),1.8,bevel=.5)
            cyl(D,(x*80,s*76,60),4.1,13,'Y')
            for t in sides:nut((x*80+4*t,s*82,65),'Y',.92)
            rod(F,(x*45,s*21,64),(x*80,s*74,65),1.9,8)
            rod(D,(x*80,s*76,66),(x*103,s*12,67),1.8,8)
            rod(B,(x*80,s*63,66),(x*80,s*69,66),2.95,8)
            cyl(F,(x*41,s*19,89),3,6,'X',8)
            nut((x*41,s*22,89),'Y')
        pipe(K,[(-82,s*10,69),(-46,s*19,68),(-38,s*22,69),(-20,s*23,81),(-13,s*21,82)],1.15)
        box(S,(0,s*20,82),(28,4,14),1.3,bevel=.6)
        for x in range(-10,11,4):box(O,(x,22.15*s,82),(1.75,.6,9),r=rot('Y',-15))
    for x in sides:
        cyl(F,(x*80,0,66),2.6,154,'Y',10)
        cyl(F,(x*103,0,67),1.8,25,'Y',8)
        rod(F,(x*103,0,67),(x*80,0,66),1.8)
        cyl(F,(x*41,0,89),2,39,'Y',8)
    hull(G,[(-120,79,15,10,2),(-111,80,19,17,3),(-82,78,18,16,3)])
    for s in sides:
        box('red',(-120.3,s*4,80),(1.1,4,4),.5)
        rail(B,[(-105,s*6,87),(-105,s*6,92),(-90,s*6,92),(-90,s*6,86)],.92)
    # Self-braking hoist supported over the tool centre.
    box(F,(0,0,90),(34,48,3),3,bevel=.4)
    for s in sides:
        panel(G,[(-14,91),(14,91),(10,105),(6,109),(-7,109),(-11,105)],s*15,4)
        cyl(D,(0,s*20,99),8.4,6,'Y',16)
        cyl(B,(0,s*23,99),6.6,1.4,'Y',16)
        cyl(S,(0,s*24,99),5.4,1.5,'Y',12)
        for j in range(4):nut((4*cos(j*pi/2),s*24.8,99+4*sin(j*pi/2)),'Y',.8)
        for x in sides:nut((x*14,s*20,92),'Z',1.3)
    rail(F,[(11,-16,98),(12,-16,107),(12,16,107),(11,16,98)],1.1)
    box('notice',(16.9,0,90),(.45,12,2.8))
    begin('WinchDrum','Haul','Flanged drum',motion='Y continuous')
    cyl(D,(0,0,0),6.6,26,'Y',16)
    for s in sides:cyl(B,(0,11.6*s,0),9.2,1.7,'Y',20)
    for j in range(-7,8):cyl('rope',(0,j*1.42,0),7.8,1.23,'Y',16)
    begin('Hook','Tool','Empty line',motion='Pay out along -Z')
    cyl(F,(0,0,-2),6,4);cyl(B,(0,0,-5),3.5,4)
    pipe(H,[(0,0,-6),(0,0,-10),(-5,0,-14),(-6,0,-19),(-3,0,-22),(2,0,-22),(6,0,-18),(6,0,-15)],1.9)
    rod(A,(0,0,-10),(6,0,-16),.68)
def nose():
    begin('Nose','Bow','Clipped brow and recessed objective',size=2048)
    hull(G,[(-29,0,19,17,3),(-8,2,26,26,5),(5,1,36,29,6),(19,-1,50,26,7),(28,-3,48,21,6),(29,-3,46,19,5)])
    hull(S,[(-5,13,20,2, .6),(7,13,24,4,1),(19,11,29,3,1),(24,9,26,2,.6)])
    for t in sides:
        for x in (-1,8,17):nut((x,t*8,15.14-x*.12),'Z',.73,F)
        rail(F,[(-16,t*10,3),(-10,t*13,3),(2,t*16,1),(11,t*19,0)],1.1)
    for s in sides:
        lamp(32,17*s,-6,5.35)
        rail(F,[(16,s*21,-9),(16,s*26,-9),(28,s*26,-9),(32,s*22,-9)],1)
        for z in (-8,4):nut((29.2,10.6*s,z),'X',.85)
        box(A,(12,s*21.9,0),(4,1.1,7),.35,rot('Z',s*24))
    turned([D,B,F,D],(29,0,-1),[(-3,10.8),(1,10.8),(2,9.8),(3,9.8),(3,8.2)],'X',28)
    rim(B,(32.5,0,-1),8.4,6.7,2,'X')
    turned(['lens16',O,'lens16'],(33,0,-1),[(-1,6.5),(1,6.1),(1.7,4.6),(2.2,3.5)],'X',24)
    cyl(O,(35.1,0,-1),2.8,.45,'X',20)
    rim(H,(34.78,0,-1),4.4,3.96,.37,'X',24)
    cyl('lamp',(35.4,1,-.2),.64,.19,'X',10)
    for j in range(8):nut((32.1,9.1*cos(tau*j/8),9.1*sin(tau*j/8)-1),'X',.54)
    begin('Lamp','Light','Replaceable fluted lamp glass')
    lamp(0,0,0,5.35,True)
    begin('NoseGuard','Bow','Stand-off camera crash cage')
    for s in sides:
        rail(A,[(13,s*20,5),(24,s*28,6),(36,s*28,6),(38,s*22,9),(38,0,11)],1.3)
        rail(F,[(13,s*20,-8),(24,s*28,-14),(37,s*28,-14),(38,s*22,-15),(38,0,-15)],1.5)
        rod(D,(37,s*25,6),(37,s*25,-14),1.2)
        box(G,(24,s*26,0),(6,4,16),1.3,bevel=.6)
        for z in (-5,5):nut((24,s*28,z),'Y',1.15)

def lifting():
    for big in (False,True):
        R=50 if big else 46
        begin('BigDuct' if big else 'Duct','Arm','High lift shroud' if big else 'Rolled thrust shroud',motion='Y +/- 7')
        turned([F,S,G,G,B,D,D,F],(0,0,0),[(-9,R-1),(-8,R),(-6,R),(6,R),(8,R),(8,R-2.4),(6,R-3),(-8,R-3)],n=36,loop=True)
        # A single full circumference with continuous V across both edge returns.
        # Explicit chart heights keep rolled metal away from the minimum tile height.
        for band,v0,v1,tag in [(1,0,.125,'shellcoat'),(2,.125,.875,'shellcoat'),(3,.875,1,'shellcoat'),(4,0,1,'lipcoat'),(5,0,.125,'innercoat'),(6,.125,1,'innercoat')]:
            key=(tag,'roll',2,5)
            h.part.charts[key]=(3.9,.235 if band!=4 else .076)
            for j in range(36):
                h.part.maps[band*36+j]=(key,[(j/36,v0),((j+1)/36,v0),((j+1)/36,v1),(j/36,v1)])
        used={key for key,uv in h.part.maps}
        h.part.charts={key:v for key,v in h.part.charts.items() if key in used}
        for j in range(4):
            a=rot('Z',j*90);d=a@X
            box(F,d*(R-.35),(2,8,5),.5,a)
            nut(d*(R+.8),d,1.38,B)
            # Underhung fixed stator, rotor rides above.
            rod(D,d*5-Z*6,d*(R-1.6)-Z*6,1.15,6)
        cyl(F,(0,0,-6),6.45,5.9,n=16)
        cyl(B,(0,0,-3.9),4.55,1.45,n=12)
        cyl(S,(0,-R-1.61,0),3.1,3.74,'Y',10)
        for side in (0,180):
            for j in range(5):
                a=rot('Z',side+45+j*7)
                box('safety',a@V((R+.22,0,0)),(.58,3.65,11.7),r=a@rot('X',-26))
        for j in range(12):
            d=rot('Z',j*30+15)@X
            for z in (-6,6):nut(d*(R+.15)+Z*z,d,.57,F)
        if big:
            for z in (-5,5):rim(A,(0,0,z),R+.54,R-.2,1.2,n=36)
        for handed in (1,-1):
            name=('BigFan' if big else 'Fan')+('_R' if handed<0 else '')
            begin(name,'Spindle','Reverse pitch' if handed<0 else 'Swept forged blades',motion='Z continuous')
            turned([D,B,F],(0,0,0),[(-3,7),(2.5,7.8),(4,7.8),(5.8,6.2)],n=16)
            turned([S,F,H],(0,0,0),[(5.6,4.9),(8.9,4.9),(10.45,4.1),(10.7,3.7)],n=16)
            nut((0,0,10.94),'Z',1.65,B)
            box('safety',(2.7,0,10.78),(2.1,1.56,.2))
            box('safety',(4.82,0,8.1),(.32,2.8,3.76),.1,rot('Y',-9))
            for j in range(8 if big else 6):
                a=rot('Z',j*360/(8 if big else 6))
                rings=[]
                for x,y,w,pitch in [(6,0,4,28),(16,-.5,7.2,22),(R-15,-1.5,8.8,16),(R-11,-2.3,8.6,14),(R-9,-3,8.2,13),(R-5.7,-4,7.5,11)]:
                    rings.append([a@(V((x,y*handed,.9))+rot('X',pitch*handed)@V((0,t,z))) for t,z in rect(w,1.07)])
                loft([D,F,'safety' if j==0 else F,D,'safety' if j==0 else 'secondary'],rings)
                nut(a@V((5.6,0,6)),'Z',.62)
    begin('FanBlur','Spindle','Broken, double-sided motion arcs. Fade on top of rotors')
    # Face-only, in separate radial lanes. No opaque centre, no coincident blade faces.
    for ring,(inner,outer,key) in enumerate([(9,18,F),(19,29,S),(30,36,D),(37.2,40.5,'safety')]):
        for j in range(3):
            start=120*j+ring*23
            stop=(102,94,107,61)[ring]
            for i in range(9):
                a,b=[radians(start+stop*t/9) for t in (i,i+1)]
                idx=len(h.part.vertices)
                h.part.vertices.extend([V((r*cos(ang),r*sin(ang),-2.65)) for r,ang in [(inner,a),(outer,a),(outer,b),(inner,b)]])
                h.part.face(key,[idx,idx+1,idx+2,idx+3],('plane',8,4,[(0,0),(1,0),(1,1),(0,1)]))
    begin('DuctArmour','Arm','Riveted split collar')
    for j in range(3):
        a=rot('Z',30+j*60)
        rings=[]
        for theta in range(-27,28,9):
            rings.append([a@rot('Z',theta)@V((x,0,z)) for x,z in [(46.7,-9),(48.1,-9),(49.4,-6),(49.4,6),(48.1,9),(46.7,9)]])
        loft(G,rings)
        for theta in (-21,21):
            d=a@rot('Z',theta)@X
            nut(49.6*d,d,1.45,B)
        for theta in (-8,0,8):
            b=a@rot('Z',theta)
            box(A,b@X*49.6,(.55,4.2,10),r=b@rot('X',-25))
    begin('Leg','Knee','Raked telescoping leg',motion='Local Y 0..82')
    cyl(B,(0,0,0),3.3,16,'Y',10)
    for s in sides:nut((0,8*s,0),'Y',1.66)
    u=V((22,16,-57))
    rod(F,(0,0,0),u,2.45,10)
    rod(S,u*.05,u*.31,3.1,10)
    rod(B,u*.29,u*.34,3.14,10)
    rod(H,u*.35,u*.57,2.62,10)
    rod(D,u*.58,u*.97,2.78,10)
    rod(F,(-5,-15,-4),u*.72,1.35,8)
    rod(D,(-5,-15,-4),(0,0,-2),1.6,8)
    box(G,(22,16,-57.7),(14,22,2.5),2,bevel=.33)
    box(K,(22,16,-59.5),(13,21,1),1)
    for i in sides:box(B,(22+i*4,16,-59.89),(2.7,16,.22),.22)
    for s in sides:nut((22,16+s*7,-56.4),'Z',1.15)
def crate():
    begin('Crate','Tool','Open shell with external tie bands',size=2048)
    # Mount at top face of removable cover. Lower the crate before opening.
    box(D,(0,0,-39),(91,81,3),4,bevel=.45)
    box(S,(0,0,-37),(87,77,2.6),3)
    for s in sides:
        box(G,(0,s*38,-21),(86,3,33),1,bevel=.5)
        box(G,(s*41.5,0,-21),(3,74,33),1,bevel=.5)
        for t in sides:
            box(S,(s*41,t*38,-22),(6,5,33),1.2,bevel=.45)
            box(D,(s*43,t*23,-12),(2.6,6,16),.45,bevel=.4)
            box(B,(s*44.4,t*23,-10),(1.6,5,8),.5,bevel=.28)
            box(F,(s*45.2,t*23,-10),(1.2,3.5,5),.45)
            for z in (-35,-8):nut((s*44,t*38,z),'X',.85)
            box(F,(s*26,t*39.8,-21),(4,2.2,32),.4)
            for z in (-35,-8):nut((s*26,t*41,z),'Y',.86)
        box(D,(0,s*40,-18),(29,2,11),.6)
        rail(B,[(-12,s*40,-16),(-12,s*45,-16),(12,s*45,-16),(12,s*40,-16)],1.34)
        box('serial',(0,s*40,-31),(19,.42,5))
        box('blankplate',(s*43.1,0,-25),(.64,15,7))
        cyl(B,(-43,s*28,-5),2.2,11,'Y')
        # Wrapped feed socket, protective hood and stowed flexible conduit.
        cyl(F,(-14,s*40,-28),4.8,6,'Y',16)
        cyl(B,(-14,s*43,-28),3.9,2,'Y')
        pipe(K,[(-14,s*43,-28),(-14,s*48,-28),(-12,s*51,-26),(-8,s*51,-21),(-6,s*50,-9),(-6,s*47,-4),(-6,s*40,-3)],2.34,10)
        for j in range(7):cyl(F,(-7.9+j*.3,s*(51-j*.16),-21+j*1.7),2.58,.64,(.17,-s*.09,1))
        for j in range(3):cyl(F,(-14,s*(44+j*1.5),-28),2.59,.67,'Y')
        box(D,(-6,s*40,-3),(8,4,5),.75)
    begin('CrateLid','Hinge','Open clear of aircraft',motion='Local Y -105..0')
    box(K,(43,0,.4),(86,78,1.8),2)
    box(G,(43,0,2.65),(88,81,4.7),4,bevel=.9)
    for s in sides:
        cyl(F,(0,s*17,0),2.1,10,'Y')
        for x in (13,73):
            box(S,(x,s*19,4.95),(5,34,.8),.4)
            nut((x,s*34,5.4),'Z',.9)
    cyl(F,(43,0,5),10,.8,n=16)
    for j in range(4):nut((43+7*cos(pi/2*j),7*sin(pi/2*j),5.6),'Z',.9,B)

def cargo():
    begin('Grab','Tool','Paired claw carriage')
    box(G,(0,0,-5),(84,25,9),4,bevel=.85)
    for s in sides:
        box(F,(0,s*14,-6),(77,3.2,7),1.1,bevel=.67)
        cyl(D,(s*29,0,-10),4.8,23,'X')
        for t in sides:
            nut((s*36,t*15.5,-6),'Y',2.1,B)
            box(A,(s*29,t*15.7,-6),(6,.8,6))
            rod(H,(s*5,t*10,-10),(s*35,t*10,-10),1.5)
            rod(D,(s*5,t*10,-10),(s*31,t*10,-10),2.1)
    cyl(B,(0,0,-1),9,2)
    begin('Slide','Extension','Intermediate telescopic slide',motion='Local X 0..24.5')
    cyl(S,(0,0,0),3.55,36,'X')
    for t in sides:cyl(B,(0,t*10,0),1.78,36,'X')
    begin('Finger','Jaw','Twin tines on a shared shaft',motion='Local X 0..49')
    cyl(B,(0,0,0),3.4,50,'Y')
    cyl(H,(-15,0,0),2.45,34,'X')
    box(F,(0,0,0),(8,14,8),1.4,bevel=.65)
    for t in sides:
        cyl(H,(-15,t*10,0),1.36,34,'X')
        nut((0,t*25,0),'Y',1.7,B)
    for t in sides:
        y=t*21
        panel(G,[(-4,2),(3,2),(6,-9),(-1,-31),(-10,-38),(-24,-38),(-24,-34),(-11,-32),(-7,-27),(-4,-9)],y,5)
        panel(A,[(-25,-33),(-11,-32),(-9,-38),(-24,-39)],y,6)
        panel(F,[(-1,-7),(2,-10),(-3,-27),(-6,-26)],t*23.6,1)
        for x,z in [(0,0),(-4,-27),(-14,-36)]:nut((x,t*24.4,z),'Y',1.32)
    rod(D,(-3,-21,-25),(-3,21,-25),1.82)
    box(K,(-8,0,-29),(3,44,7),.6,bevel=.4)
    begin('Survey','Tool','Bearing plate')
    turned([F,G,B],(0,0,0),[(0,13),(-4,15),(-6,14),(-7,12)],n=24)
    for j in range(8):nut(rot('Z',j*45)@V((13,0,-5.9)),'Z',.96)
    begin('SurveyPan','Azimuth','Damped fork',motion='Z continuous')
    cyl(D,(0,0,-1.5),12,3,n=24)
    box(G,(0,0,-5),(14,40,5),2,bevel=.8)
    for s in sides:
        panel(S,[(-7,-6),(7,-6),(8,-24),(4,-29),(-4,-29),(-8,-24)],s*18,4)
        cyl(B,(0,s*19.3,-22),5.6,6.6,'Y',16)
        cyl(D,(0,s*22,-22),4.8,2,'Y')
        for j in range(4):nut((3.5*cos(j*pi/2),s*23,-22+3.5*sin(j*pi/2)),'Y',.8)
    begin('SurveyTilt','Elevation','Coaxial rangefinder',motion='Y -25..90')
    hull(G,[(-11,0,21,14,3),(-6,0,29,20,4),(7,0,29,20,4),(9,0,27,18,3)])
    cyl(H,(0,0,0),3,31.94,'Y')
    for y,r in [(-5,6.6),(7,3.8)]:
        cyl(F,(9,y,0),r,4,'X',20)
        rim(B,(11,y,0),r+.25,r*.82,2,'X')
        cyl('lens16',(11.5,y,0),r*.81,1.2,'X',20)
        cyl(O,(12.1,y,0),r*.48,.28,'X',20)
        cyl('lamp',(12.4,y+1,1),.79,.25,'X')
    for j in range(-3,4):box(D,(-11,2.45*j,0),(2,1,10),.28)
    begin('FuelCell','Tool','Long range saddle tank',size=2048)
    box(D,(0,0,-4),(82,29,8),3,bevel=.6)
    for s in sides:
        p=(0,s*18,-22)
        turned([F,S,G,G,S,F],p,[(-50,7),(-48,11),(-42,15),(-33,16),(39,16),(47,13),(50,7)],'X',24)
        cyl(B,(51,s*18,-22),5,4,'X')
        cyl(K,(53,s*18,-22),3.8,2,'X')
        for x in (-30,30):
            rim(F,(x,s*18,-22),17.1,15.4,5,'X')
            box(A,(x,s*33,-22),(5,3,7),.6)
            box(G,(x,s*18,-6),(7,26,4),1)
            nut((x,s*27,-4),'Z',1.5)
        rail(K,[(53,s*18,-22),(57,s*18,-22),(57,s*9,-9),(48,s*6,-7),(38,s*6,-7)],1.54)
        box('notice',(0,s*34,-22),(22,.62,9))
def pad():
    begin('Pad','Deck','Four conductive shoes on a through-drained frame',size=2048)
    for s in sides:
        box(D,(0,s*92,2.1),(236,17,4.2),4,bevel=.55)
        box(F,(s*102,0,2),(16,190,4),2,bevel=.55)
        for t in sides:
            x,y=102*s,92*t
            box(G,(x,y,4.5),(35,38,5),4,bevel=.8)
            box(K,(x,y,7),(29,33,1.2),2)
            for i in sides:
                box(B,(x+4*i,y,7.6),(3,27,.8),.7)
                box(A,(x+15*i,y,8),(3,28,3),1)
                for j in sides:nut((x+i*13,y+j*16,7),'Z',1.1)
            box('stripe',(68*t,92*s,4.25),(25,13,.5),.6)
            beam(S,(x,y*.6,2.4),(x*.64,y,2.4),7,3.4)
        for i in range(-2,3):box(H,(i*9,92*s,4.35),(4,12,.8),.5)
    box(G,(-102,0,5),(24,56,8),3,bevel=1)
    box('notice',(-102,0,9.1),(14,18,.6))
    for s in sides:
        rail(K,[(-100,s*24,7),(-99,s*35,6),(-90,s*54,5),(-91,s*78,5)],1.55)
        cyl(B,(-100,s*27,6),2.6,5,'Y')
        for j in range(4):box(D,(-102,s*(12+3*j),9),(15,1.4,1))

def controller():
    begin('Controller','Hands','Twin-stick deck remote',limit=15000,size=2048)
    box(D,(0,0,0),(15.2,30,5.1),2,bevel=.6)
    box(G,(0,0,2.4),(14.9,29.7,1.9),1.9,bevel=.4)
    box(F,(0,0,.8),(15.42,30.22,.56),2)
    for s in sides:
        # Palm swell, ribbed overmould, knuckle rail, trigger
        r=rot('Z',-s*9)
        p=V((-2,15.6*s,-.72))
        box(S,p,(18,5.4,6.3),2,r,.86)
        box('grip',p+r@V((-2.3,.2*s,-.5)),(14.8,5.63,6.4),1.9,r,.91)
        for j in range(8):box(K,p+r@V((1.5-j*1.18,.1*s,-.54)),(.48,5.95,6.62),.19,r,.12)
        box(A,p+r@V((3.3,.1*s,-.4)),(1.2,5.8,6.5),.4,r,.2)
        box(F,(6,15*s,.2),(5,5,5.6),1.1,bevel=.5)
        box(K,(8.2,15*s,.8),(2.1,3.6,2.8),.65,rot('Y',-13),.46)
        rail('railcoat',[(5,s*17,0),(4,s*20,0),(-11,s*22,-1),(-12,s*17,-1)],.41)
        for x in (-5.9,6):
            for y in (7.2,13.4):nut((x,s*y,3.45),'Z',.32,H,True)
        c=V((.1,s*10.35,3.33))
        turned([F,B,K,D],c,[(0,3.61),(.5,3.61),(.7,3.4),(.72,2.83),(.84,2.53)],n=28)
        for j in range(3):cyl(K,c+Z*(1+j*.36),2.34-j*.46,.3,n=20)
        cyl(H,c+Z*2.1,.53,2.8)
        turned([F,B,'knurl',K],c,[(3,.85),(3.3,1.42),(3.65,1.42),(4.28,1.6),(4.39,1.46)],n=24)
        rim('grip',c+Z*4.43,1.45,1.11,.27,n=20)
        for j in range(12):box(H,c+rot('Z',30*j)@X*3.15+Z*.75,(.28,.09,.067),r=rot('Z',30*j))
        for j in range(3):
            p=(-4.75,s*(8.25+j*1.98),3.55)
            cyl(D,p,.86,.52,n=16)
            cyl(['red',A,K][j],V(p)+Z*.44,.65,.7,n=16)
        for j in range(2):
            c=V((4.94,s*(8.91+2.95*j),3.5))
            cyl(D,c,1.13,.49)
            cyl(B,c+Z*.38,.82,.46,n=6)
            rod(H,c+Z*.53,c+Z*2+X*(.47-j),.25)
            cyl(K,c+Z*2+X*(.47-j),.41,.62)
        rail(F,[(4,s*7.6,3.5),(4.1,s*7.6,5.9),(6.1,s*7.6,5.9),(6.3,s*7.6,3.4)],.21)
        cyl(B,(8,s*9.8,.38),1.16,2.5,'X')
        rod(K,(9,s*9.8,.38),(17,s*10.6,2.9),.6)
        rod(D,(16.9,s*10.6,2.86),(20,s*10.91,3.82),.38)
        cyl(B,(-7.8,s*6,0),.71,1.6,'X')
    box(S,(1,0,3.75),(10.6,13.8,1.56),.88,bevel=.32)
    box(K,(1,0,4.54),(9.41,12.62,.45),.55)
    for s in sides:
        panel(D,[(-2,4.3),(6.7,4.3),(6.7,7.24),(4.2,7.24)],s*6.66,.36)
        for x in (-3.57,5.55):nut((x,6.33*s,4.6),'Z',.21)
    box(G,(5.39,0,7.23),(2.95,13.65,.43),.28,bevel=.1)
    box(D,(-5.38,0,3.43),(2.59,12.27,.47),.56)
    box('blankplate',(-5.33,2.45,3.72),(5.6,1.7,.22),r=rot('Z',-90))
    for j in range(5):cyl('lamp' if j<4 else 'red',(-5.36,-1.1-j*.97,3.72),.28,.22,n=10)
    rail('railcoat',[(-7,-6,0),(-9,-6,0),(-9,6,0),(-7,6,0)],.31)
    h.part.screen_start=len(h.part.vertices)
    box('lens16',(1,0,4.79),(8.57,11.84,.09))
def make_all():
    frame();nose();lifting();crate();cargo();pad();controller();station()
    return registry

def station():
    begin('Line','Tool','Scale Z to paid-out length')
    cyl('rope',(0,0,-50),.85,100,n=8)
    begin('Chair','Deck','Remote operator seat and folding-stock monitor gantry',size=2048)
    box(D,(23,0,2),(134,79,4),8,bevel=.55)
    box('floor',(57,0,4),(56,70,2),4)
    cyl(S,(0,0,6),28,8,n=16)
    cyl(F,(0,0,19),10,24,n=16)
    cyl(B,(0,0,23),11.5,4,n=16)
    cyl(H,(0,0,31),8,10,n=16)
    for j in range(8):nut(rot('Z',j*45)@V((23,0,10)),'Z',1.4,H,True)
    box(G,(0,0,38),(56,56,8),6,bevel=1.1)
    box('vinyl',(0,0,45),(51,49,9),6,bevel=2.15)
    box(S,(-27,0,73),(9,54,74),2,rot('Y',-8),1)
    box('vinyl',(-20,0,76),(10,46,61),3.3,rot('Y',-8),2.2)
    box('grip',(-27,0,112),(12,36,19),4,rot('Y',-8),1.6)
    for s in sides:
        for i in range(4):
            box(K,(53+i*7,s*17,6),(4,23,2),.73)
        box('grip',(1,22*s,48),(47,7,10),2.8,bevel=1.5)
        box('grip',(-17,21*s,71),(12,7,48),2,rot('Y',-8),1.6)
        rail(F,[(-23,25*s,41),(-16,31*s,69),(24,31*s,69),(17,26*s,38)],2.1)
        box('grip',(2,31*s,71),(37,9,5),2,bevel=1.2)
        box(A,(21,31*s,70),(4,9,6),1,bevel=.6)
        rail(B,[(-31,25*s,84),(-36,31*s,82),(-40,31*s,104),(-35,24*s,104)],1.45)
        for x in (-35,81):nut((x,32*s,4),'Z',1.4,H,True)
        box(G,(82,29*s,10),(14,13,13),2,bevel=1)
        pipe(F,[(82,29*s,10),(82,29*s,77),(76,29*s,103),(76,29*s,119)],2.6,10)
        cyl(B,(82,29*s,46),3.1,6)
        cyl(F,(76,s*29,110),5,10,'Y')
        nut((76,s*35,110),'Y',2,B)
        pipe(K,[(73,s*15,112),(83,s*20,100),(88,s*26,76),(87,s*27,22),(82,s*28,10)],1.4)
        box(S,(65,17*s,113),(10,33,30),2,rot('Y',12),1)
        box(K,(59.8,17*s,114.1),(2,31,26),.58,rot('Y',12))
        # Removable 28 x 23 cm display faces are installed as child meshes.
        box(G,(61,17*s,128),(19,33,2),1)
        for j in range(5):cyl('lamp' if j<3 else 'red',(56,s*17+j*2-4,100.6),.48,1,'X',8)
        box(G,(42,27*s,76),(34,7,5),1,bevel=.7)
        beam(F,(42,27*s,75),(80,29*s,59),3.5,4)
    cyl(F,(76,0,110),3,66,'Y')
    box(S,(42,0,78),(21,59,3),3,bevel=.55)
    box(K,(42,0,79.5),(15,30,1),1)
    for s in sides:box(B,(42,24*s,81),(15,2,4),.77)
    box('serial',(-33,0,87),(1,21,7))

    begin('Display','Monitor','Interchangeable monitor face')
    box('lens16',(0,0,0),(1,28,23))
