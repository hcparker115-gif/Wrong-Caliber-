"""Last six. All sockets and modelling dimensions are in UE cm, reflected once at export."""
from gn2_parts import *
ink='ink';glass='opticGlass'
def arc(k,c,ax,d,r0,r1,lo,hi,n=20):
    # Angular strip on the XZ side, or on the YZ face. Angle zero at +X or +Y.
    def cross(a):
        u,v=cos(radians(a)),sin(radians(a))
        return [V(c)+V((r*u,t,r*v) if ax=='Y' else (t,r*u,r*v)) for r,t in [(r0,-d/2),(r1,-d/2),(r1,d/2),(r0,d/2)]]
    loft(k,[cross(lo+(hi-lo)*i/n) for i in range(n+1)],roll=True)
def supply(kind):
    x=-187
    for s in sides:
        box(ink,(x+18,0,45+23*s),(36,76,6),2)
        box(F,(x+18,33*s,45),(36,6,40))
        box(B,(x+1,33*s,45),(2.4,6,48))
        box(P,(x+1,0,45+23*s),(2.3,64,6))
        for z in [26,64]:nut((x-.5,s*33,z),'X',2)
    box(O,(x+33,0,45),(3,60,40));box(K,(x+16,0,26),(32,60,2))
    for y in [-25,25]:box(H,(x+15,y,28),(29,3,2))
    if kind=='ring':
        turned(['opticBlack',C,'opticBlack'],(x+16,0,45),[(-14,13),(-3,17),(1,17),(14,14)],'Z',22,False)
        rim(B,(x+16,0,31),18,13,3,'Z',20)
    elif kind=='coin':
        for y in [-15,0,15]:
            for z in [30,34,38]:cyl(B,(x+11,y,z),7,3.6,'Z',12)
    else:
        box('scrap',(x+15,0,38),(21,44,18),2)
        for y in [-18,18]:box(P,(x+15,y,38),(22,3,19))
def foundation(g,kind,cx=0,d=248,hgt=78,k=G):
    piece(g,'Foot',True)
    base(cx,304,d,hgt,k);supply(kind)
    for s in sides:
        for x in [-110,108]:
            y=d*.5-15
            beam(F,(x,s*(y+11),12),(x,s*(y-11),hgt-7),16,16,2)
            box(P,(x,s*y,17),(26,24,15),3);nut((x,s*y,27),'Z',5,B)
        hatch(-6,s*(d*.5-11),hgt*.53,79,37,s,ink)
        for x in range(-27,18,11):box(D,(x,s*(d*.5-8),hgt*.53),(6,3,23))
        for y in (-73,73):
            for z in [25,hgt-15]:nut((cx+s*144,y,z),'X',3.2,P)
def race(z,hgt,r,k=G,x=0):
    turned([D,P,k,k,F,B,D],(x,0,z),[(0,r),(8,r),(13,r-5),(hgt*.55,r-22),(hgt-20,r-16),(hgt-13,r-16),(hgt-6,r-16),(hgt-.45,r-21)],'Z',32)
    circle(H,(x,0,z+10),r-6,'Z',14,3.4)
def stone(p,ax,r,k=B):
    turned(k,p,[(r*sin(pi*(j/10-.5)),r*cos(pi*(j/10-.5))) for j in range(1,10)],ax,20)
def pot(x,y,z,r=10):
    cyl(F,(x,y,z+4),r*1.3,9,'Z',14)
    cyl(iv,(x,y,z+20),r*.6,31,'Z',14)
    for h0 in [11,19,27]:turned(iv,(x,y,z+h0),[(-3,r),(-1,r*1.1),(3,r*.72)],'Z',14)
    cyl(B,(x,y,z+35),r*.69,6,'Z',12);nut((x,y,z+40),'Z',r*.46)
def small():
    g='SmallChange'
    foundation(g,'coin',d=258)
    race(78,97,129)
    turned([G,G,P,D],(0,0,175),[(0,102),(13,102),(22,77),(31,61),(38,40)],'Z',32)
    for i in range(8):
        a=i*pi/4
        beam(P,(115*cos(a),115*sin(a),91),(96*cos(a),96*sin(a),145),10,12)
    for i in range(10):
        t=2*pi*i/10
        u=V((cos(t),sin(t),0))
        beam(F,125*u+89*Z,109*u+132*Z,9,13)
        nut(123*u+95*Z,u,3,B)
    rim(P,(0,0,195),79,69,6,'Z',28)
    circle(B,(0,0,199),72,'Z',12,2.5)
    piece(g,'Head',True)
    # Shallow crowned bearing below the feed bed.
    turned(D,null,[(-108,13),(-101,39),(-94,54),(-87,62)],'Z',28)
    box(G,(-96,0,0),(20,175,136),10,bevel=3)
    box(F,(0,0,-91),(79,167,12),5)
    for s in sides:
        panel(G,[(-94,-64),(-69,-89),(22,-89),(52,-62),(52,21),(19,67),(-38,74),(-85,58)],89*s,10)
        panel(S,[(-77,-51),(-49,-69),(38,-65),(38,11),(18,47),(-49,60),(-77,44)],95*s,4)
        arc(G,(0,s*48,0),'Y',79,90,98,17,165,26)
        for y in [12,84]:arc(P,(0,s*y,0),'Y',4,89,100,17,165,26)
        for a in [25,47,72,98,125,151]:
            x,z=94*cos(radians(a)),94*sin(radians(a))
            nut((x,s*87,z),'Y',2.35,B)
        for x in ([-90,-97] if s==1 else []):
            box(F,(x,0,0),(7,189,124),3)
        cyl(F,(0,s*91,0),47,13,'Y',28)
        rim(J,(0,s*103,0),42,33,14,'Y',32)
        cyl(O,(0,s*99,0),32,4,'Y',28)
        for a in range(0,180,12):
            b=radians(a)
            rod(P,(32*cos(b),s*104,32*sin(b)),(-32*cos(b),s*104,-32*sin(b)),.96,6)
        for r in [16,24,31]:rim(F,(0,s*105,0),r,r-1.5,2,'Y',24)
        flange((0,s*106,0),12,'Y',s,B)
        beam(P,(-86,98*s,-56),(32,98*s,-56),6,8)
        stud(22,s*95,-58,-1,'Z',5)
        if s<0:
            hatch(-69,-98,1,39,89,-1,G)
            for z in range(-28,29,14):box(F,(-69,-101,z),(27,4,6),1)
            continue
        # Brass counters are visible through recessed, open inspection wells.
        cyl(G,(-85,s*108,4),46,31,'Y',28)
        cyl(glass,(-85,s*123,4),40,3,'Y',28)
        rim(P,(-85,s*128,4),47,38,10,'Y',28)
        circle(H,(-85,s*134,4),42,'Y',10,2)
        for j,(a,z) in enumerate([(-22,-11),(-9,-23),(8,-24),(23,-10),(-5,-6),(10,-8),(-21,6),(11,8)]):
            p=(-85+a,s*(126+j%2*3),4+z)
            cyl(B,p,8.7,3,'Y',12)
            rim(B,(p[0],p[1]+s*2,p[2]),8,6.7,1,'Y',10)
        box(G,(-64,109*s,-67),(76,40,42),4)
        hatch(-64,130*s,-67,55,29,s,iv)
        rail(P,[(-46,s*112,-87),(-46,s*112,-98),(22,s*95,-98),(22,s*95,-61)],3)
        for a in [-75,-46]:nut((a,133*s,-67),'Y',2.1,B)
    box(F,(-104,0,0),(11,136,103),4,bevel=2)
    for z in [-39,-21,-3,15,33]:box(G,(-112,0,z),(9,122,9),2)
    for s in sides:
        box(B,(50,11*s,-4),(140,3,15),1)
        rim(B,(0,s*48,103),9,5,6,'Y',16)
    box(F,(-54,0,-7),(94,20,23),4)
    for x in [0,49]:beam(F,(-14,0,-86),(x,0,-9),16,10)
    for s in sides:
        arc(F,(0,48*s,0),'Y',5,98,100,24,158,19)
        for a in [31,86,142]:
            t=radians(a)
            nut((100*cos(t),48*s,100*sin(t)),(cos(t),0,sin(t)),2.5,B)
    box(B,(51,0,-10),(141,25,4),1)
    box(D,(51,0,-7.7),(139,20,1))
    for s,name in [(-1,'Wheel_L'),(1,'Wheel_R')]:
        piece(g,name)
        turned([P,F,K,K,K,K,F,P],null,[(-30,44),(-29,65),(-26,75),(-21,81),(0,82),(21,81),(26,75),(29,65),(30,44)],'Y',32)
        for i in range(36):
            a=tau*i/36
            box(K,(82*cos(a),0,82*sin(a)),(4,48,12),1,rot('Y',-10*i))
        for t in sides:
            cyl(F,(0,t*31,0),38,4,'Y',20)
            circle(P,(0,t*33.4,0),29,'Y',8,2)
            rim(P,(0,t*28,0),66,62,4,'Y',32)
            box(U,(52,t*30,0),(19,2,5))
def baleout():
    g='BaleOut';piece(g,'Press',True)
    base(-60,188,237,139,red);supply('scrap')
    for s in sides:
        y=s*100
        box(red,(-61,s*89,232),(172,16,207),4,bevel=2)
        for z in [145,221,307]:
            box(F,(-60,y,z),(167,8,13),2)
            box(red,(-60,y+s*5,z),(151,6,9),1)
            for x in range(-118,15,26):nut((x,y+s*9,z),'Y',2.7)
        for x in [-129,10]:
            cyl(H,(x,y,219),15,262,'Z',20)
            for z,l in [(103,158),(330,38)]:
                box(red,(x,y,z),(41,41,l),5,bevel=3)
                for t in sides:box(F,(x,y,z+t*(l/2-4)),(43,43,8),4)
                for t in sides:nut((x+t*11,y+21*s,z+6),'Y',3)
            box(P,(x,y,21),(51,52,40),6)
            for u in sides:nut((x+u*17,y+17*s,43),'Z',4,H)
        hatch(-58,109*s,87,63,62,s,red)
        for x in [-80,-39]:nut((x,112*s,85),'Y',3,B)
        # Inclined outriggers carry the discharge hinge at deck height plus 180.
        panel(F,[(24,11),(70,11),(169,147),(173,178),(143,187),(47,88)],93*s,18)
        beam(red,(25,94*s,58),(152,94*s,180),22,36,4)
        beam(P,(14,100*s,126),(143,100*s,180),14,14)
        for x in [70,105,140]:nut((x,106*s,x+27),'Y',4)
        cyl(D,(158,94*s,180),26,28,'Y',20)
        flange((158,110*s,180),23,'Y',s,red)
        cyl(B,(158,80*s,180),15,10,'Y',16)
        for x in [-87,-65]:
            rail(F,[(x,109*s,101),(x,125*s,118),(x,125*s,326),(x,90*s,350)],4)
        box(S,(-76,s*127,212),(43,14,47),2)
        hatch(-76,s*135,212,37,42,s,iv)
        for z in [143,282]:box(P,(-76,s*126,z),(41,12,10),2)
    box(O,(-130,0,242),(14,166,213),3)
    for z in [151,218,281,327]:
        box(red,(-140,0,z),(16,175,23),2)
        for y in [-57,0,57]:nut((-149,y,z),'X',3)
    box(F,(-55,0,144),(145,154,12),3)
    box(red,(-57,0,340),(161,183,28),4,bevel=3)
    for y in range(-70,71,20):nut((25,y,340),'X',3)
    # Double-skinned intake funnel with a dark well.
    loft([F,'oxide',P,'oxide',D],[[(-58+x,y,z) for x,y in rect(w,d,9)] for w,d,z in [(142,171,353),(146,175,365),(222,232,429),(222,232,436),(209,218,436),(134,159,366)]],roll=True)
    box(O,(-58,0,366),(137,162,4),6)
    for s in sides:
        beam(F,(-157,112*s,430),(42,112*s,430),10,13)
        for x in range(-136,28,26):nut((x,s*117,431),'Y',2.6)
    # Wear strips on the approach ramp, cylinder collars, paired service ladders.
    for s in sides:
        for x in [-129,10]:
            for z in [191,299]:cyl(P,(x,100*s,z),17,9,'Z',16)
            for t in sides:nut((x+t*15,s*119,43),'Z',4,H)
        for z in [45,85,125]:
            rail(P,[(-151,s*43,z),(-166,s*43,z),(-166,s*87,z),(-151,s*87,z)],2.5)
        for z in [180,262,305]:
            box(red,(-101,106*s,z),(18,11,19),2)
            nut((-101,s*113,z),'Y',3)
        for x in [-100,-68,-36,-4]:nut((x,s*106,118),'Y',2.5,H)
        for y in [-77,77]:beam(P,(24,y,350),(48,y,426),5,5)
        for t in [0,1]:cyl(P,(26,s*(80+t*12),222),6,149,'Z',10)
    for z in [93,111]:box(F,(36,0,z),(9,163,10),3)
    for y in range(-65,66,13):box(D,(38,y,62),(7,6,37),2)
    piece(g,'Ram',True)
    box(red,null,(132,148,42),5,bevel=3)
    box(F,(0,0,-25),(136,152,12),3)
    for y in [-51,0,51]:
        box(P,(65,y,1),(7,29,35),2)
        nut((70,y,3),'X',4)
    for y in [-57,57]:
        cyl(H,(0,y,21),11,8,'Z',14)
        cyl(F,(0,y,24),14,5,'Z',14)
    for i in range(-60,61,10):box(P,(i,0,-32),(6,135,5))
    piece(g,'Skip',True)
    box(F,(-60,0,7),(151,144,14),4,bevel=2)
    box(P,(-60,0,15),(145,130,2),1)
    for s in sides:
        panel(S,[(-134,1),(15,1),(15,33),(-8,40),(-125,76),(-134,73)],s*66,10)
        beam(P,(-133,s*66,76),(16,s*66,34),13,8)
        beam(F,(-118,s*73,13),(-115,s*73,67),3,10)
        cyl(F,(0,s*65,0),21,17,'Y',16)
        for x in range(-115,15,23):nut((x,s*72,18),'Y',2.6)
    box(S,(-129,0,38),(10,130,57),2)
    box(P,(12,0,10),(9,140,17),2)
    box(D,(17,0,9),(3,118,14))
    for y in range(-49,52,20):box(U,(19,y,9),(2,10,14),0,rot('X',-30))
    for s in sides:
        beam(F,(-112,s*45,-3),(6,s*45,-3),10,8)
        for x in [-102,-69,-36,-3]:
            box(P,(x,s*71,29),(12,3,25),1)
            nut((x,73*s,33),'Y',2,B)
        for x in [-104,-55,-6]:nut((x,s*45,-9),'Z',3.2)
    piece(g,'Bale')
    box('scrap',null,(104,104,104),7,bevel=4)
    import random
    rng=random.Random(94)
    for axis in [I,rot('Y',90),rot('X',90)]:
        for s in sides:
            for j in range(15):
                a=rng.uniform(-1.4,1.4)
                l=rng.uniform(13,44)
                x=rng.uniform(-1,1)*(48-abs(cos(a)*l*.5)-4)
                y=rng.uniform(-1,1)*(48-abs(sin(a)*l*.5)-4)
                box(rng.choice([J,B,B,B,P]),axis@V((x,y,s*(51.6+rng.random()*.6))),(l,rng.uniform(4,9),2.4),0,axis@rot('Z',degrees(a)))
            for y in [-29,29]:box(P,axis@V((0,y,53.2*s)),(105,4,3.6),0,axis)
def confetti():
    g='Confetti';foundation(g,'flake');race(78,95,122)
    for i in range(10):
        a=tau*i/10
        v=V((cos(a),sin(a),0))
        beam(P,119*v+90*Z,101*v+133*Z,10,13)
        nut(v*119+91*Z,v,3,B)
    piece(g,'Head',True)
    cyl(G,(0,0,9),101,17,'Z',32);circle(P,(0,0,18),92,'Z',12,3)
    for s in sides:
        panel(G,[(-54,16),(73,16),(53,85),(-52,104)],s*48,18)
        beam(P,(-51,s*55,18),(-42,s*55,93),10,13)
    # Barrel with real rear impeller well. Side volute and bearing covers.
    turned([P,G,G,F,B,F,G],(0,0,139),[(-55,95),(-44,95),(-41,91),(31,91),(52,76),(61,58),(70,54),(83,54)],'X',36)
    rim(G,(-78,0,139),96,84,48,'X',32);rim(P,(-102,0,139),99,83,8,'X',36)
    circle(H,(-107,0,139),91,'X',18,2.8)
    for x in [-35,22]:cyl(P,(x,0,139),94,5,'X',32)
    for s in sides:
        cyl(G,(-8,92*s,137),69,18,'Y',32)
        rim(F,(-8,99*s,137),60,50,9,'Y',30)
        circle(H,(-8,104*s,137),54,'Y',12,2.2)
        for a in range(6):
            t=tau*a/6
            beam(F,(-8,98*s,137),(-8+52*cos(t),s*98,137+52*sin(t)),8,8)
        flange((-8,103*s,137),33,'Y',s,B)
    # Jar seen through open gaps between the cage staves. Brass curls are an inert service stock.
    jarstart=len(h.part.vertices)
    box(G,(-81,78,81),(69,69,22),7)
    turned([F,G,G,B,D],(-106,89,76),[(0,40),(11,42),(18,39),(67,39),(70,44),(77,44)],'Z',24)
    cyl(glass,(-106,89,155),36,6,'Z',24)
    for i in range(8):
        t=tau*i/8
        pipe(P,[(-106+r*cos(t),89+r*sin(t),z) for z,r in [(149,40),(182,40),(197,32),(204,20),(207,7)]],1.55,6)
    for i in range(25):
        t=2.4*i;r=28*sqrt(i/25)
        rim(B,(-106+r*cos(t),89+r*sin(t),161+(i*7)%18),7,4,3,(cos(t+1),sin(t+1),sin(i)),9)
    cyl(P,(-106,89,207),18,5,'Z',18);stud(-106,89,212,1,'Z',8)
    hatch(-106,129,112,38,35,1,iv)
    rail(F,[(-109,122,101),(-109,125,47),(-35,113,47),(-35,87,100)],5)
    for x in [-83,-46]:cyl(B,(x,120,47),7,7,'X',10)
    for v in h.part.vertices[jarstart:]:v.y+=40
    box(G,(-46,103,80),(37,37,23),4)
    for s in sides:
        for a in range(6):
            u=tau*a/6
            nut((-8+65*cos(u),102*s,137+65*sin(u)),'Y',2.7,H)
    for i in range(9):
        a=tau*i/9
        p=V((-106+40*cos(a),129+40*sin(a),146))
        nut(p,'Z',2.5,B)
    cyl(F,(-58,0,139),14,7,'X',16)
    piece(g,'Fan')
    turned([P,B,F],null,[(-24,18),(-17,25),(5,25),(14,17)],'X',24)
    flange((-26,0,0),17,'X',-1)
    for j in range(12):
        a=tau*j/12
        loft(G,[[V((x,r*cos(t+a),r*sin(t+a))) for x,t in [(-16,b),(-16,b+.05),(15,b+.21),(15,b+.16)]] for r,b in [(22,0),(44,.06),(61,.16),(79,.30)]],roll=True)
        arc(B if j==0 else P,(0,0,0),'X',30,77,81,15+j*30,29+j*30,3)
    piece(g,'Horn',True)
    # Curved concertina to a wide, ribbed rectangular mouth.
    def ring(i,r):
        t=radians(32*i/14);m=rot('Y',degrees(t))
        return [V((90*sin(t),0,90*(cos(t)-1)))+m@V((0,r*cos(tau*j/24),r*sin(tau*j/24))) for j in range(24)]
    loft(iv,[ring(i,51 if i%2==0 else 58) for i in range(15)],roll=True)
    rim(P,(4,0,0),58,45,7,'X',28)
    for x in [12,15]:rim(B,(x,0,-1),55,47,2,'X',24)
    c=V((90*sin(radians(32)),0,90*(cos(radians(32))-1)))
    m=rot('Y',32)
    rim(G,c+m@V((5,0,0)),59,43,16,m@X,28)
    ring0=[(50*cos(tau*j/24),50*sin(tau*j/24)) for j in range(24)]
    def q(t,w,z):
        return [c+m@V((t,cos(tau*j/24)*w/max(abs(cos(tau*j/24)),abs(sin(tau*j/24))),sin(tau*j/24)*z/max(abs(cos(tau*j/24)),abs(sin(tau*j/24))))) for j in range(24)]
    def r(t,rad):return [c+m@V((t,rad*cos(tau*j/24),rad*sin(tau*j/24))) for j in range(24)]
    loft([iv,iv,F,P,F,D,D], [r(7,51),q(52,87,40),q(104,136,32),q(112,136,32),q(112,129,25),q(103,129,25),q(52,80,33),r(7,43)],roll=True)
    for j in range(0,24,2):
        p0,p1,p2=r(9,52)[j],q(52,88,41)[j],q(105,137,33)[j]
        pipe(P,[p0,p1,p2],3,8)
        for p in [p1,p2]:nut(p,m@X,3,B)

def relic(g,r=120):
    foundation(g,'ring',0,272,76,ink)
    race(76,51 if g=="LowTide" else 43,r,ink)
    for s in sides:
        for x in [-119,115]:
            box(F,(x,122*s,28),(43,40,49),5)
            box(P,(x,122*s,49),(42,39,7),3)
            nut((x,122*s,58),'Z',7,B,True)
        for y in [-53,53]:box(P,(143*s,y,41),(7,9,61),2)
        for y in [75,95]:pot(-116,s*y,77,8)
        for x in [-80,78]:nut((x,s*121,49),'Y',6,B)
    rim(B,(145,0,44),28,21,8,'X',28)
    cyl(glass,(145,0,44),21,5,'X',24)
    circle(P,(150,0,44),25,'X',8,1.9)
    for s in sides:box(iv,(149,s*10,44),(2,4,18))
def clock():
    g='SecondHand';relic(g)
    piece(g,'Ring',True)
    # Both halves of the interrupted chapter ring are anchored to the pedestal.
    cyl(F,(0,0,-159),99,15,'Z',32)
    cyl(P,(0,0,-149),88,7,'Z',28)
    for s in sides:
        box(G,(0,s*77,-144),(73,74,22),4,bevel=3)
        for t in sides:
            beam(G,(34*t,s*54,-144),(34*t,s*108,-31),21,20,4)
            beam(P,(39*t,s*55,-133),(39*t,s*107,-33),9,8)
            for y,z in [(56,-136),(108,-31)]:flange((43*t,s*y,z),16,'X',t,P)
            nut((t*24,s*92,-132),'Z',4.5)
        box(ink,(-15,s*112,-128),(62,41,58),4)
        for x in [-28,-1]:pot(x,s*114,-102,9)
        hatch(-14,134*s,-127,46,39,s,iv)
        stud(-39,s*117,-119,-1,'X',5)
    for a,b in [(14,81),(104,196),(206,356)]:
        arc(F,null,'X',33,94,137,a,b,28)
        for t in sides:
            arc(P,(t*18,0,0),'X',5,93,137,a,b,28)
            arc(iv,(t*22,0,0),'X',5,99,130,a+1,b-1,28)
            for u in [96,133]:arc(B,(25*t,0,0),'X',4,u-1,u+1,a,b,24)
        for u in range(a+3,b-3,7):
            arc(D,null,'X',20,136,149,u-1.9,u+1.9,2)
        for u in [a+1,b-1]:
            arc(B,null,'X',53,92,140,u-.85,u+.85,2)
        for j in range(60):
            u=j*6
            if a+2<u<b-2:
                L=21 if j%5==0 else 7 if j%2 else 11
                arc(D,(25.2,0,0),'X',1.9,128-L,128,u-.6,u+.6,1)
                if j%5==0:
                    for t in sides:
                        nut((28*t,102*cos(radians(u)),102*sin(radians(u))),'X',3,B)
    # Rear bridge carries the missing quadrant across the long fracture.
    arc(F,(-9,0,0),'X',15,103,118,-22,27,12)
    arc(B,(-19,0,0),'X',6,107,114,-22,27,12)
    for a in [-18,-8,3,16,23]:
        nut((-24,110*cos(radians(a)),110*sin(radians(a))),'X',3,H)
    for s in sides:
        for y in [67,86]:nut((s*45,y,-143),'X',3.6,B)
    cyl(P,(48,0,0),10,18,'X',16)
    cyl(P,(-39,0,0),9,4,'X',16)
    # A horizontal bearing bridge across the open dial.
    for t in sides:
        beam(F,(0,-111,t*5),(0,111,t*5),11,6)
    cyl(G,(0,0,0),20,71,'X',24)
    for s in sides:
        cyl(B,(s*34,0,0),24,7,'X',24)
        circle(H,(38*s,0,0),19,'X',8,2.1)
    for a in [81,104,196,206,14,356]:
        u=radians(a)
        for x in [-23,23]:nut((x,135*cos(u),135*sin(u)),'X',4,B)
    piece(g,'Hand')
    # Spear and pierced counterweight, with a retained red enamel centre.
    loft(red,[[(x,y,z) for y,z in [(-57,-9),(-12,-10),(103,-4),(107,-9),(139,0),(107,9),(103,4),(-12,10),(-57,9)]] for x in [-4,4]])
    for t in sides:
        beam(P,(t*4.5,16,0),(t*4.5,110,0),2,2)
        for y in [-48,-29,37,79]:nut((t*5,y,0),'X',2.15,B)
    rim(B,(0,-66,0),14,8,10,'X',20)
    flange((6,0,0),21,'X',1,B)
    cyl(P,(-5,0,0),11,4,'X')
    piece(g,'Bob')
    # Captive, rigid alternate links rotate with the pendulum.
    cyl(F,(0,0,0),12,15,'X',16);nut((-10,0,0),'X',7,B)
    for i in range(6):
        rim(P,(0,0,-13-i*8),6,3.7,3,'Y' if i%2 else 'X',12)
    stone((0,0,-73),'Z',19,D)
    cyl(P,(0,0,-56),9,6,'Z')
    cyl(B,(0,0,-73),19.3,3,'Z',22)
    nut((0,0,-92),'Z',5,B)
    piece(g,'Ring_Lens')
    for a,b in [(17,78),(107,193),(209,353)]:
        for s in sides:arc('opticBlue',(22*s,0,0),'X',3,89,92,a,b,28)
        for u in range(0,360,30):
            if a<u<b and u not in (210,240,300,330):arc('opticBlue',(27.2,0,0),'X',2,114,125,u-1,u+1,2)
def tide():
    g='LowTide';relic(g,114)
    piece(g,'Arm',True)
    cyl(G,(0,0,11),96,20,'Z',32);circle(B,(0,0,22),84,'Z',14,3)
    for s in sides:
        y=s*35
        panel(G,[(-77,17),(4,17),(2,102),(11,168),(31,210),(60,233),(128,250),(121,284),(-13,283),(-52,259),(-71,212)],y,19)
        panel(ink,[(-59,35),(-10,35),(-12,154),(7,208),(35,241),(2,256),(-34,234),(-53,183)],s*46,5)
        rail(P,[(-68,y+s*13,30),(-64,y+s*13,195),(-36,y+s*13,253),(-6,y+s*13,268),(96,y+s*13,268)],5)
        for z in [65,111,158,207]:nut((-44,s*50,z),'Y',4,B)
        for x in [-49,-12]:
            box(F,(x,y,29),(31,34,25),4);nut((x,y+s*8,44),'Z',6,H)
        box(G,(-48,54*s,150),(59,22,73),4)
        hatch(-48,66*s,150,40,50,s,iv)
        for z in [78,109]:box(P,(-70,s*56,z),(17,20,8),1)
        rail(F,[(-39,59*s,122),(-39,s*62,53),(-17,s*67,28)],3.7)
        pot(-14,s*59,24,12)
    box(G,(54,0,277),(414,53,29),6,bevel=3)
    for s in sides:
        beam(P,(-150,s*25,288),(264,s*25,288),8,8)
        for x in [-132,-92,-52,101,138,177,246]:nut((x,s*30,278),'Y',3.4)
    for x in [-132,68,235]:
        box(F,(x,0,276),(30,67,45),6)
        for s in sides:nut((x,34*s,276),'Y',6,B)
    # Balanced rear weight and twin pulley cheeks.
    for y in [-16,16]:rod(B,(-132,y,278),(-132,y,202),6)
    for z,l,k in [(213,31,F),(181,34,iv),(151,26,D)]:
        box(k,(-132,0,z),(68,76,l),11,bevel=3)
    for s in sides:
        box(P,(-132,38*s,181),(24,4,79),2)
        for z in [148,209]:nut((-132,41*s,z),'Y',4,B)
    cyl(F,(180,0,277),34,93,'Y',24)
    for s in sides:
        flange((180,s*47,277),30,'Y',s,B)
        cyl(B,(252,s*36,267),19,17,'Y',18)
        cyl(F,(252,s*45,267),22,4,'Y',20)
        nut((252,s*49,267),'Y',7,B)
    cyl(B,(180,0,245),19,9,'Z',20)
    for s in sides:
        for x in [-135,-93,89,133,211,253]:
            box(P,(x,s*28,268),(12,6,18),1)
            nut((x,s*32,268),'Y',3.5,B)
        for z in [63,74,85,96]:
            box(P,(-54,s*50,z),(37,5,6))
        for x in [-49,4]:
            nut((x,s*45,260),'Y',5,B)
        rail(B,[(-15,47*s,112),(-14,72*s,99),(-14,72*s,64)],3)
    piece(g,'Bell',True)
    br="foundry"
    # Pivot is below the crossbar. The cast mouth has a rolled inner lip and porcelain segments.
    turned([F,br,br,br,br,br,br,P,br,D,D,D,D,D],null,[(-133,105),(-124,106),(-110,98),(-92,85),(-58,69),(-31,60),(-16,44),(-10,32),(-11,12),(-23,10),(-31,47),(-57,59),(-93,76),(-133,96)],'Z',44,True)
    # Separate continuous lip under the cast edge.
    rim(P,(0,0,-130),106,96,8,'Z',44)
    for z,r in [(-25,57),(-91,86),(-111,100)]:
        rim(F,(0,0,z),r+3,r-3,6,'Z',40)
    cyl(D,(0,0,-10),26,13,'Z',24)
    cyl(B,(0,0,-1),20,7,'Z',20)
    for j in range(18):
        a=tau*j/18;v=V((cos(a),sin(a),0))
        def edges(t):return [(r*cos(t),r*sin(t),z) for r,z in [(95,-136),(107,-136),(108,-123),(98,-123)]]
        loft(iv,[edges(a+u*pi/18) for u in [-.96,0,.96]],roll=True)
        nut(v*108+V((0,0,-129)),v,2.8,B)
        if j%3==0:
            pipe(P,[v*r+V((0,0,z)) for r,z in [(43,-16),(60,-31),(70,-58),(86,-92),(100,-110),(105,-123)]],2,7)
            for z,r in [(-41,65),(-85,84),(-115,104)]:nut(v*r+V((0,0,z)),v,3.2,H)
    for j in range(4):
        a=pi*.5*j+pi*.25
        v=V((cos(a),sin(a),0));normal=(v+.4*Z).normalized()
        p=68*v-57*Z
        rim(F,p,26,19,13,normal,24)
        rim(B,p+normal*8,23,18,6,normal,24)
        circle(P,p+normal*11,21,normal,8,2)
        # Crossed grilles leave windows for the four glowing portholes.
        u=V((-sin(a),cos(a),0));w=u.cross(normal)
        for q in [u,w]:
            t=q.cross(normal)
            for s in sides:rod(B,p+normal*13+s*6*t-18*q,p+normal*13+s*6*t+18*q,1.45,7)
    for s in sides:
        rim(P,(60,s*58,-84),13,8,8,'Y',16)
        nut((59,s*64,-91),'Y',5,B)
    stone((0,0,0),'Z',10,B)
    for j in range(24):
        a=tau*j/24
        v=V((cos(a),sin(a),0))
        for z,r in [(-111,103),(-91,89)]:
            nut(v*r+Z*z,v,2.45,B if j%2 else P)
    for v0 in h.part.vertices:v0.z*=.925
    piece(g,'Clapper')
    turned([B,F,D,F,D,B,D],null,[(-123,3),(-102,13),(-93,14),(-80,9),(-74,4),(-67,6),(-62,4),(0,4)],'Z',18)
    cyl(B,(0,0,-1),9,9,'Y',16)
    piece(g,'Bell_Lens')
    for j in range(4):
        a=pi*.5*j+pi*.25;v=V((cos(a),sin(a),0));normal=(v+.4*Z).normalized()
        cyl('opticBronze',68*v-57*Z+normal*8,17.5,4,normal,24)
    for v0 in h.part.vertices:v0.z*=.925
def negative():
    g='Negative';relic(g,125)
    piece(g,'Yoke',True)
    cyl(F,(0,0,10),106,19,'Z',32)
    rim(B,(0,0,18),104,93,7,'Z',32)
    circle(H,(0,0,22),98,'Z',18,2.7)
    box(ink,(-43,0,35),(232,236,29),11,bevel=3)
    for s in sides:
        bracket=len(h.part.vertices)
        y=s*104
        panel(G,[(-59,36),(84,36),(80,78),(23,192),(7,202),(-9,201),(-25,182)],y,20)
        panel(ink,[(-41,55),(61,55),(58,76),(13,175),(-12,170)],s*116,6)
        beam(P,(65,s*119,65),(14,s*119,179),8,13)
        for x in [-31,62]:flange((x,s*118,59),18,'Y',s,F)
        cyl(F,(0,s*102,185),30,23,'Y',24)
        cyl(B,(0,s*95,185),17,13,'Y',20)
        flange((0,s*118,185),26,'Y',s,B)
        for v in h.part.vertices[bracket:]:
            v.y+=s*18;v.z+=28*min(1,max(0,(v.z-79)/85))
        cyl(P,(0,97*s,213),15,17,'Y',20)
        bracket=len(h.part.vertices)
        # Dynamo saddle. Ceramic contacts feed the moving back.
        box(ink,(-158,s*109,83),(77,73,113),8,bevel=3)
        box(P,(-158,s*109,139),(78,74,9),5)
        hatch(-158,s*146,85,51,70,s,iv)
        for x in [-180,-140]:
            pot(x,121*s,144,10)
            for z in [56,115]:nut((x,s*149,z),'Y',2.5,B)
        for z in [59,81,103]:box(F,(-198,s*105,z),(8,42,10),2)
        rod(P,(-138,s*88,39),(-138,s*114,39),15)
        for v in h.part.vertices[bracket:]:v.y+=s*26
    # Recessed dark slide with keeper latch, brass tracks and exposed rollers.
    box(F,(-33,0,52),(153,162,7),5)
    box(D,(-31,0,57),(128,133,5),4)
    for s in sides:
        box(B,(-31,s*69,59),(143,7,8),2)
        box(F,(-108,s*69,58),(17,19,16),2)
        nut((-108,s*69,68),'Z',4,B)
        for x in [-133,-91,-52,-13,28]:
            nut((x,s*105,51),'Z',3.6,H,True)
        box(F,(-158,s*135,30),(79,77,13),5)
        for y in [112,158]:
            for z in [46,124]:nut((-197,s*y,z),'X',3.4,B)
        for x in [-180,-140]:rim(P,(x,s*147,147),14,8,6,'Z',16)
    grip(14,0,61,32)
    piece(g,'Camera',True)
    # Tapered, folded rectangular bellows with contrasting valley seams.
    profiles=[]
    for i in range(21):
        x=-102+i*9.5;w=56+i*.87+(7 if i%2 else 0)
        profiles.append([(x,y,z) for y,z in rect(2*w,2*w,12)])
    loft([D if j%2 else K for j in range(20)],profiles,roll=True)
    for i in range(1,20,2):
        w=63+i*.87
        box('black',(-102+i*9.5,0,0),(2.2,w*2+1,w*2+1),.9)
    box(ink,(-108,0,0),(18,130,130),6,bevel=2)
    box(F,(-118,0,0),(9,117,118),4)
    box(D,(-124,0,0),(8,95,91),2)
    for z in range(-32,40,12):box(P,(-129,0,z),(4,78,5),1)
    for s in sides:
        cyl(P,(0,78*s,0),19,20,'Y',24)
        cyl(F,(0,68*s,0),27,15,'Y',20)
        beam(F,(-107,s*76,-57),(-61,s*76,65),9,12,3)
        beam(P,(-105,s*78,57),(-51,s*78,-56),8,9,2)
        for x,z in [(-105,57),(-107,-57),(-61,65),(-51,-56)]:
            cyl(P,(x,77*s,z),10,11,'Y',12)
            nut((x,84*s,z),'Y',5,B)
        stud(-112,s*65,33,s,'Y',7)
        for z in [-50,47]:nut((-126,s*45,z),'X',4,B)
    # Optical stage, hollow turned bezel and independent leaf carrier.
    box(F,(91,0,0),(9,174,174),4,bevel=1)
    for s in sides:
        box(iv,(108,s*79,0),(22,22,180),4,bevel=2)
        box(iv,(108,0,s*80),(22,142,20),3,bevel=2)
        for t in sides:
            cyl(B,(119,78*s,78*t),12,7,'X',16)
            nut((125,78*s,78*t),'X',6,F)
            box(P,(99,s*85,t*73),(20,15,31),2)
            for j in [-48,-25,0,25,48]:
                nut((120,s*81,j),'X',2.2,P)
                nut((120,j,s*81),'X',2.2,P)
        panel(J,[(100,-72),(145,-64),(145,64),(100,72)],s*99,8)
        for z in range(-65,66,32):
            box(P,(124,100*s,z),(56,10,5),2)
            nut((105,106*s,z),'Y',3.2,B)
        beam(B,(99,86*s,-64),(99,86*s,64),10,9)
    rim(B,(107,0,0),72,67,24,'X',40)
    rim(D,(100,0,0),67,58,7,'X',40)
    rim(P,(99,0,0),56,42,6,'X',40)
    cyl('opticBlack',(97,0,0),42,3,'X',38)
    for s in sides:
        for z in [-42,0,42]:
            nut((145,100*s,z),'X',2.5,B)
        for z in [-59,59]:
            rim(B,(-109,s*32,z),10,6,6,'X',16)
    box(ink,(-93,0,66),(31,57,12),3)
    cyl(P,(-93,0,75),15,9,'Z',20)
    cyl(B,(-93,0,80),17,4,'Z',20)
    for j in range(12):
        a=tau*j/12
        nut((-93+14*cos(a),14*sin(a),82),'Z',2,F)
    piece(g,'Shutter',True)
    # Eight swept leaves, thin exposed edges and individual rivets, all on the same carrier.
    rim(P,null,65,62,5,'X',48)
    for i in range(8):
        a=pi*i/4
        def xy(t,r,x):return (x,r*cos(a+t),r*sin(a+t))
        rings=[]
        for j in range(8):
            u=j/7;t=.84*(1-u)**1.65;r=39+24*u
            rings.append([xy(t,r,-2),xy(t+.77,r,-2),xy(t+.77,r,2),xy(t,r,2)])
        loft(D if i%2 else F,rings,roll=True)
        pipe(P,[xy(.84*(1-j/7)**1.65,39+24*j/7,2.5) for j in range(8)],.95,6)
        nut(xy(.27,59,3),'X',2.5,B)
    piece(g,'Camera_Lens')
    turned(['opticBlack','opticBlack','opticViolet','opticBlack','opticBlack','opticViolet'],null,[(0,39),(3,39),(6,35),(8,33),(12,27),(15,12),(16,7)],'X',44)
def make():
    registry.clear()
    for fn in (small,baleout,confetti,clock,tide,negative):fn()
    for p in registry.values():
        for v in p.vertices:v.y*=-1
        p.maps=[(k,[(1-u,v) for u,v in xy] if k[0] in ('notice','badge16') else xy) for k,xy in p.maps]
    return registry
