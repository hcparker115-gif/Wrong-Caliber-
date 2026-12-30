"""Deck furniture. Pivots at deck height. Helpers use the kit's Blender centimetres."""
from sv16_models import *
OX='oxide16'

def hopper():
    # The black auger well is open between the grate bars. A short helical flight turns into the deck.
    box(N,(0,0,3),(112,64,6))
    for s in S:
        box(I,(0,29*s,23),(111,5,39))
        box(I,(53*s,0,23),(6,57,38))
    C(K,(0,0,21),6.8,106,'X',14)
    verts=[];faces=[]
    for j in range(41):
        a=j*tau/10
        for r,dx in [(5,-1.1),(14,-1.1),(14,1.1),(5,1.1)]:
            verts.append((-48+96*j/40+dx,r*cos(a),21+r*sin(a)))
        if j:
            for i in range(4):
                v=4*j+i;u=4*j+(i+1)%4
                faces.append((v-4,u-4,u,v))
    faces.extend([(3,2,1,0),(160,161,162,163)])
    mesh('grind',verts,[f[::-1] for f in faces])
    for x in range(-45,46,9):box(I,(x,0,40),(3.3,54,4))
    for s in S:box(Y,(0,25*s,40),(102,4,4))
    # Folded steel transition, 100 x 50 throat to 196 x 196 inside the rim.
    for j in range(4):
        i=batch()
        a,b=(50,25) if j%2==0 else (25,50)
        pt=[(-a,-b,42),(a,-b,42),(98,-98,120),(-98,-98,120)]
        shell=pt+[(x,y-3,z-2) for x,y,z in pt]
        mesh(I,shell,[(3,2,1,0),(4,5,6,7),(5,4,0,1),(6,5,1,2),(7,6,2,3),(4,7,3,0)])
        # Inward-facing painted ladder. Ticks sit just proud of the sloping surface.
        for t in range(1,8):
            u=t/8
            box(OX if t==7 else W,(0,-b-(98-b)*u+.48,42+78*u),
                (43 if t%2 or t==4 else 24,1.6,3.7),0,(math.degrees(math.atan2(98-b,78)),0,0))
        box(K,(0,-101,108),(202,7,22))
        box(G,(0,-104,95),(195,5,43),1.12)
        box(I,(0,-105,74),(207,7,6))
        box(Y,(0,-104,120),(196,12,10))
        box('name16',(0,-106.82,95),(73,1,15))
        for s in S:
            box('bands',(s*63,-106.83,95),(36,1,15))
            box(K,(s*90,-106.2,96),(8,4.7,39))
            for z in (83,106):bolt16((s*90,-108.61,z),'Y',2)
            beam(I,(s*72,-81,17),(s*35,-101,76),7,6)
        box(K,(0,-82,6),(185,14,12))
        box(G,(0,-82,14),(176,9,8))
        box(K,(82,-82,48),(15,15,85))
        box(OX,(82,-82,7),(25,25,14))
        box(Y,(82,-82,23),(16,16,7))
        box(I,(102,-102,96),(12,12,41))
        box(OX,(104,-104,119),(12,12,12))
        group(i,O,j*90)
    # Leave the centreline open so the first surface directly below the drop point is the grate.
    for j in range(-6,6):
        x=(j+.5)*16
        box(K,(x,0,119),(3.8,199,7))
        for s in S:box('grind',(x,88*s,122.48),(3.75,15,.45))
    for s in S:box(I,(0,s*40,113.7),(198,5,5))
    # Downcomer gearbox, behind the bracing.
    C(I,(64,0,22),17,22,'X',10)
    C(OX,(78,0,22),14,12,'X',10)
    C(K,(85,0,22),9,5,'X',12)
    for y in (-8,8):bolt16((84.3,y,22),'X',2)

def rest():
    # Shared flat wear pad. Sloping outers locate the heel without clipping the wider bowl.
    for s in S:
        box(K,(s*57,0,3),(27,118,6),.7)
        box(G,(s*57,0,17),(17,81,25),.7)
        for q in S:
            bolt16((s*57,q*52,6.7),'Z',3.6)
            P(OX,[(s*44,6),(s*66,6),(s*66,29),(s*55,29)],6,(0,q*39,0),'XZ',0)
        box(G,(0,s*41,20),(152,9,19),.7)
        box('name16',(0,s*45.68,20),(62,.65,13))
        for x in (-58,58):box('bands',(x,s*45.68,20),(26,.65,12))
    box(I,(0,0,31),(156,99,6),.83)
    box('rubber',(0,0,34.75),(152,40,2.5),.42)
    for s in S:
        P(Y,[(s*31,33),(s*54,33),(s*54,40.5),(s*49,40.5),(s*31,36)],150,O,'YZ',.53)
        for x in (-66,-40,40,66):bolt16((x,s*54,36.8),'Y',1.85,I)
        box(K,(0,s*54.4,36.8),(48,1.1,5.8))
        box('bands',(0,s*55,36.8),(45,.62,5.1))
