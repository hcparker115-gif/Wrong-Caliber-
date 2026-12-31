"""Batch one. Model in local game cm. Reflect Y once before Match FBX export."""
import haul_parts as h
from haul_parts import *
R='red';C='cream';J='copper';U='safety'
null=(0,0,0)
def piece(g,key,big=False):
    k=g+'_'+key
    h.start(k,'',null,'',18000,2048 if big else 1024)
    h.part.name='GN_'+k
def shell(k,rows):
    loft(k,[[(x,y,z+v) for y,v in rect(w,d,c)] for x,z,w,d,c in rows])
def circle(k,p,r,axis='X',n=8,size=1.42,phase=0):
    for i in range(n):
        a=tau*(i+phase)/n
        nut(V(p)+align(axis)@V((r*cos(a),r*sin(a),0)),axis,size,k)
def flange(p,r,ax='Y',s=1,paint=A):
    def center(x):return V(p)+axes[ax]*s*x*r
    cyl(D,center(0),r,.29*r,ax,16)
    cyl(paint,center(.18),r*.88,.17*r,ax,16)
    cyl(P,center(.29),r*.6,.12*r,ax,16)
    nut(center(.38),ax,r*.33,B)
    circle(H,center(.27),r*.75,ax,6,r*.085)
def hatch(x,y,z,w,d,s,t=S):
    box(D,(x,y,z),(w,2,d),.7)
    box(t,(x,y+s*1.32,z),(w-1.2,1,d-1.2),.4)
    for a in sides:
        for b in sides:nut((x+a*(w*.5-2.1),y+1.942*s,z+b*(d*.5-2.1)),'Y',.87)
def grip(x,y,z,span=26):
    rail(P,[(x-span/2,y,z),(x-span/2,y,z+7),(x+span/2,y,z+7),(x+span/2,y,z)],1.25)
    for i in sides:cyl(D,(x+i*span/2,y,z+.8),2.6,2.3,'Z',8)
def throat(x,load):
    # Open dock. X is rear plane, aperture 60 by 40 at z45.
    for s in sides:
        box(F,(x+16,33*s,45),(32,6,40),1)
        box(G,(x+16,0,45+23*s),(32,72,6),2,bevel=.6)
        box(P,(x+1,33*s,45),(2.2,6,40))
        for z in (29,61):nut((x-.35,33*s,z),'X',1.32,B)
        box(U,(x+1,0,45+23*s),(2.3,62,3))
        box(D,(x+16,36*s,45),(27,2,29))
        for z in (39,48):box('cone' if load==50 else R if load==12 else C,(x+16,37*s,z),(20,1.2,4))
    box(O,(x+29,0,45),(4,60,40))
    box(K,(x+14,0,26),(26,59,2))
    for y in (-22,-11,0,11,22):
        rad={9:1.5,12:2.8,50:2.35}[load];z=27+rad
        cyl(R if load==12 else B,(x+16,y,z),rad,17,'X',12)
        cyl(B,(x+7.3,y,z),rad*1.04,1.55,'X')
        cyl(P,(x+6.4,y,z),rad*.43,.38,'X',8)
        cyl(J if load!=12 else R,(x+25,y,z),rad*.8,3,'X',10)
def base(r,top,load):
    box(F,(0,0,4),(2*r,2*r,8),14,bevel=.7)
    turned([D,G,G,P,D],null,[(7,r*.99),(14,r*.99),(17,r*.84),(top-11,r*.6),(top-7,r*.67),(top,r*.67)],n=28)
    circle(H,(0,0,14.3),r*.9,'Z',14,2.3,.5)
    for s in sides:
        for a in sides:nut((s*(r-12),a*(r-12),9),'Z',2.8,H,True)
    for i in range(-3,4):
        a=i*pi/4
        q=rot('Z',i*45)
        beam(S,q@V((r*.81,0,15)),q@V((r*.58,0,top-10)),5,6,1)
    box(G,(-78,0,40),(33,68,51),5,bevel=.9)
    throat(-118,load)
    for s in sides:
        box(F,(-73,36*s,46),(30,3,39),1)
        for z in [34,42,50,58]:box(P,(-73,38*s,z),(25,3,3),.5)
        rail(J,[(-94,26*s,65),(-86,26*s,73),(-60,26*s,73),(-34,26*s,top-14)],1.8)
def socket_ball(r=21):
    turned(P,null,[(r*sin(a*pi/12),r*cos(a*pi/12)) for a in range(-5,6)],'X',16)
def cantilever(y):
    # End socket at 230,205. Oversails the 110 cm coaming.
    panel(G,[(8,124),(102,126),(179,179),(204,189),(211,199),(209,218),(175,216),(76,173),(8,174)],y,39)
    for s in sides:
        panel(S,[(32,136),(97,137),(187,194),(195,205),(176,205),(88,167),(32,165)],y+s*20,3)
        for x,z in [(45,148),(82,149),(128,173),(183,198)]:nut((x,y+s*22,z),'Y',2.45,H,True)
        rail(B,[(70,y+15*s,172),(85,y+15*s,182),(178,y+s*15,220),(192,y+15*s,212)],1.85)
    cyl(D,(197,y,205),23,21,'X',20)
    cyl(A,(206,y,205),22,7,'X',20)
    rim(F,(210,y,205),21,14,4,'X',20)
def aperture(p,r,t=A,n=16):
    x,y,z=p
    turned([D,P,t,H,D,O,D],p,[(-r*.77,r*.96),(-r*.38,r*1.03),(-r*.23,r*1.03),(-r*.10,r),(0,r*.94),(0,r*.67),(-r*.77,r*.67)],'X',n,True)
    cyl(O,(x-r*.68,y,z),r*.71,r*.08,'X',n)
    rim(P,(x-r*.35,y,z),r*.69,r*.6,r*.13,'X',n)
    circle(H,(x,y,z),r*.81,'X',6,r*.067)
def chest(x,y,z,s):
    box(O,(x,y,z),(17,2,9))
    box(P,(x,y+s,z+5),(20,3,1.6))
    for t in sides:box(F,(x+9*t,y+s,z),(2,2,10))
def sidestep():
    g='Sidestep'
    piece(g,'Rail',True)
    for y in (-173,-65,65,173):
        box(F,(12,y,5),(178,39,10),7,bevel=1)
        for s in sides:
            nut((12+s*78,y,10.5),'Z',3,H,True)
            box(A,(12+s*86,y,5),(7,33,8),2)
            box(S,(12+s*35,y,21),(35,22,24),3)
    for x in (-23,47):
        box(G,(x,0,37),(21,393,32),3,bevel=1.1)
        box(D,(x,0,53),(27,395,7),2)
        box(H,(x,0,58),(14,394,4),.8)
        for s in sides:
            box(A,(x,188*s,55),(32,20,56),6,bevel=1)
            cyl(P,(x,175*s,69),9,8,'Y',12)
            for y in range(-161,162,32):nut((x+s*11,y,39),'X',1.65,H)
    box(F,(10,0,33),(60,351,20),3)
    throat(-118,9);box(G,(-64,0,39),(54,59,37),3)
    box(G,(-68,170,44),(41,42,69),6,bevel=1)
    cyl(D,(-68,170,82),15,16);cyl(B,(-68,170,91),12,6)
    piece(g,'Cart')
    for x in (-23,47):
        for s in sides:
            y=s*30
            cyl(F,(x,y,81),20.7,21,'X',20)
            rim(H,(x,y,81),20.8,18.2,16,'X',20)
            flange((x+(12 if x>0 else -12),y,81),13,'X',1 if x>0 else -1)
    box(G,(12,0,107),(112,105,18),8,bevel=1.2)
    for s in sides:
        panel(S,[(-41,99),(-32,80),(59,80),(68,99),(56,112),(-30,112)],s*13,6)
        for x in (-32,52):nut((x,s*41,116.5),'Z',2.6,H,True)
    box(F,(21,0,127),(66,61,25),5)
    for s in sides:
        panel(G,[(-33,115),(54,115),(78,141),(44,152),(7,143)],s*29,6)
        for x in (-8,18,42):nut((x,s*33,124),'Y',2,H,True)
    cyl(D,(-54,0,103),11,41,'X');cyl(B,(-68,0,115),11,18)
    cantilever(0)
    piece(g,'Hose')
    pts=[(-68,170,94.25),(-68,170,111),(-68,163,129),(-68,147,141),(-68,122,145),(-68,66,137),(-68,38,141),(-68,19,144),(-68,6,140),(-68,0,131),(-68,0,124.25)]
    pipe('fibre',pts,8,12)
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        v=V(b)-V(a)
        for j in range(max(1,round(v.length/10))):cyl(D if i in [0,9] else 'rope',V(a)+v*((j+.5)/max(1,round(v.length/10))),8.65,2,v,10)
    piece(g,'Head',True)
    socket_ball()
    neck=len(h.part.vertices)
    shell(G,[(10,0,32,31,9),(25,2,79,71,20),(40,4,91,86,24),(88,4,91,86,24),(110,0,80,74,22),(119,0,67,66,21)])
    for s in sides:
        for x in (47,63,79):
            box(P,(x,s*45.6,7),(11,2,21),1)
            box(O,(x,s*46.7,7),(7,1,17))
        hatch(60,s*45.8,-13,38,13,s)
        box(C,(97,s*43.4,4),(9,2,44),.4,rot('Y',-23))
        for x in [36,86]:nut((x,s*44.6,19),'Y',1.4)
    rim(B,(55,0,51),8,4.8,5,'Y',18)
    cyl(F,(120,0,0),35,14,'X',24);rim(P,(125,0,0),36,31,6,'X')
    circle(H,(129,0,0),32,'X',10,1.36)
    cyl(D,(131,0,0),31,13,'X',24)
    for y in (-12,12):
        for z in (-12,12):aperture((145,y,z),11.2)
    chest(37,44,0,1)
    for v in h.part.vertices[neck:]:v.x+=27
    knuckle()

def overboard():
    g='Overboard';piece(g,'Foot')
    base(86,106,12)
    piece(g,'Arm',True)
    cyl(D,(0,0,6),55,11,'Z',28);cyl(B,(0,0,13),51,4,'Z',24)
    # Rolled davit with flanged web and a captive crown sheave.
    def arc(t):
        return V((28*t+362*t*t-80*t**3,0,18+450*t-234*t*t))
    def cross(t):
        return V((234*2*t-450,0,28+724*t-240*t*t)).normalized()
    ts=[i/20 for i in range(21)]
    def strip(k,a,b,y,d):
        loft(k,[[arc(t)+cross(t)*u*(1-.33*t)+Y*(y+v) for u,v in ((a,-d),(b,-d),(b,d),(a,d))] for t in ts])
    strip('porcelain',-37,37,0,17)
    for s in sides:
        strip('porcelain',-31,31,18*s,2)
        if s==1:strip(P,-38,-33,0,22)
        if s==1:strip(P,33,38,0,22)
        for i in range(1,20,2):
            t=i/20
            for e in sides:nut(arc(t)+cross(t)*(e*26*(1-.33*t))+Y*s*20.8,'Y',1.65,F)
        for i in [4,10,16]:
            t=i/20
            beam(S,arc(t)+cross(t)*31*(1-.33*t)+Y*21*s,arc(t)-cross(t)*31*(1-.33*t)+Y*21*s,2.5,6)
        panel(G,[(-43,13),(46,13),(36,77),(13,100),(-17,94),(-32,79)],s*25,9)
        flange((5,s*31,60),30,'Y',s)
        flange((301,s*23,233),22,'Y',s)
        rod(D,(42,s*28,18),(17,s*28,56),4)
        rail('rope',[(0,s*18,78),(52,s*18,151),(94,s*18,188),(159,s*18,206),(229,s*18,200),(280,s*18,188)],2.2)
    cyl(D,(303,0,234),23,46,'Y',22)
    cyl(F,(251,0,218),33,36,'Y',24)
    for s in sides:
        flange((250,20*s,218),24,'Y',s,S)
    box(D,(310,0,208),(16,17,28),3)
    rim(B,(310,0,191),10,6,7,'Y',16)
    piece(g,'Pod')
    rim(P,(0,0,-10),11,6,8,'Y',16)
    cyl(D,(0,0,-26),12,18);cyl(B,(0,0,-32),17,6)
    box('rescue',(0,0,-39),(41,114,9),4,bevel=1)
    for s in sides:
        panel('rescue',[(-18,-39),(18,-39),(19,-100),(11,-113),(-11,-113),(-20,-102)],55*s,7)
        panel(S,[(-10,-44),(10,-44),(13,-92),(-13,-92)],59*s,1.5)
        for z in (-48,-65):nut((0,60*s,z),'Y',1.8,B)
        flange((0,60*s,-99),19,'Y',s,S)
        cyl(P,(0,54*s,-99),9,8.5,'Y')
    piece(g,'Head',True)
    turned([D,'rescue','rescue','rescue','rescue','rescue','porcelain','porcelain',D],null,[(-50,11),(-44,24),(-31,37),(-14,45),(7,47),(27,45),(40,42),(55,39),(58,36),(70,34)],'X',28)
    for x,r,t in [(-42,27,P),(-27,40,'oxide'),(27,46,F),(40,43,P),(56,39,H)]:
        rim(t,(x,0,0),r,r-3,2.5,'X',28)
    for s in sides:
        cyl(F,(0,47*s,0),16,5,'Y',20)
        for j in range(6):
            a=60*j
            q=rot('X',a)
            if j in [0,3]:continue
            box('oxide',q@V((2,46.5,0)),(23,2,17),1,q)
            for i in sides:nut(q@V((2+8*i,48,4)),q@Y,1.3)
        for z in [-11,11]:
            nut((46,s*38,z),'Y',1.3)
    for j in range(12):
        q=rot('X',j*30)
        box(C,q@V((47,40,0)),(12,2.9,18),.7,q@rot('Z',-8))
        nut(q@V((49,42,0)),q@Y,1.16)
    cyl(O,(70,0,0),33,2,'X',24)
    for y in [-15,15]:aperture((82,y,0),14.3,B,20)
    chest(24,44,0,1)
def bookends():
    g='Bookends';piece(g,'Bridge',True)
    box(D,(0,0,15),(68,273,30),7,bevel=.8)
    for s in sides:
        y=130*s
        box(F,(15,y,6),(169,136,12),14,bevel=1.6)
        for a in sides:
            for b in sides:nut((15+a*67,y+b*52,12.6),'Z',3.6,H,True)
        turned([F,G,G,P,F,G],(23,y,0),[(11,61),(23,60),(28,55),(99,38),(106,45),(114,44),(127,34)],n=20)
        circle(H,(23,y,23),56,'Z',10,2)
        for a in sides:
            panel(S,[(-29,23),(75,23),(56,99),(-9,99)],y+28*a,6)
        box(G,(39,y,140),(76,65,39),7)
        cantilever(y)
        for x in (-27,27):
            pts=[(0,14),(80,14),(122,86),(124,111),(94,109),(80,65),(58,45),(0,39)]
            loft(G,[[(x+v,s*u,z) for u,z in pts] for v in [-7,7]])
            pipe(P,[(x,s*u,z) for u,z in [(0,40),(58,46),(79,65),(94,107)]],3)
    throat(-118,9);box(G,(-59,0,40),(60,66,46),7)
    box(S,(35,0,24),(6,76,31),2)
    for s in sides:
        for k in [-1,1]:cyl(F,(22,s*130+41*k,49),7,65,'Z',8)
        hatch(-53,32*s,41,28,17,s)
    for y in [-23,-12,0,12,23]:box(F,(39,y,24),(2,5,17),.6,rot('X',21))
    for y in (-30,30):
        for z in [14,34]:nut((39,y,z),'X',2)
    for k in ['L','R']:
        piece(g,'Head_'+k)
        socket_ball()
        neck=len(h.part.vertices)
        shell(G,[(9,0,30,29,8),(32,6,72,63,14),(63,5,80,80,19),(89,1,77,74,18),(118,-8,66,57,13),(130,-13,57,47,11)])
        for s in sides:
            flange((38,37*s,0),14,'Y',s)
            hatch(85,39*s,1,26,16,s)
            panel(P,[(96,26),(115,13),(132,3),(131,-28),(117,-34),(96,-24)],32*s,3)
            for x,z in [(103,12),(123,-18)]:nut((x,34*s,z),'Y',1.38,B)
        for i in range(4):
            x=54+i*9;z=44-abs(63-x)*.2
            pipe(D,[(x,-40,14),(x,-40,z-18),(x,-22,z),(x,22,z),(x,40,z-18),(x,40,14)],4,8)
            pipe(P,[(x,-42,17),(x,-42,z-17),(x,-22,z+2),(x,22,z+2),(x,42,z-17),(x,42,17)],1.7,6)
        box(D,(131,0,-13),(7,57,42),3,bevel=.8)
        box(F,(137,0,-13),(7,49,23),2)
        for y in (-15,0,15):
            aperture((145,y,-13),7.4,H,12)
        for z in [-30,4]:box(A,(135,0,z),(4,49,4),1)
        chest(105,35 if k=='R' else -35,-6,1 if k=='R' else -1)

        for v in h.part.vertices[neck:]:v.x+=24
        knuckle()
def rings(x,r,t=S):
    rim(t,(x,0,0),r+2,r-3,4,'X',20)
    circle(P,(x+2.4,0,0),r,'X',10,1.2)
def knuckle():
    turned([D,H,F,P,D],null,[(12,12),(22,12),(23,14),(28,14),(30,12),(39,12)],'X',16)
def optic():
    piece('Parallax','Eyes')
    turned([D,G,P,G,G,D,B],null,[(-62,19),(-56,24),(-40,24),(-37,24),(-31,23),(26,27),(32,27),(34,28)],'X',18)
    for x,r in [(-52,24),(-37,24),(23,27)]:rim(P,(x,0,0),r+1.3,r-2,3,'X',16)
    rim(F,(38,0,0),28,23,12,'X',24)
    rim(B,(44,0,0),26,22,3,'X')
    circle(H,(44.4,0,0),27,'X',8,1)
    for s in sides:nut((0,25*s,0),'Y',5,B)
    cyl(P,(0,0,-27),11,9)
    piece('Parallax','Eyes_Lens')
    turned(['lens16']*3,null,[(-1,21.6),(0,21.8),(2,17),(3,7)],'X',24)
    cyl('lens16',(3,0,0),7,.2,'X',24)
def rifle(g):
    piece(g,'Gun',True)
    if g=='Keel':
        shell(S,[(-237,0,8,10,3),(-205,0,58,57,17),(-148,0,79,74,18),(95,0,75,68,17),(164,0,55,52,16),(186,0,39,38,11)])
        for i,x in enumerate(range(-149,161,41)):
            w=84-max(0,-125-x)*.27-max(0,x-78)*.28
            for s in sides:
                pts=[(x-22,2),(x-37,25),(x-11,35),(x+7,35),(x+24,2),(x+4,-28),(x-33,-26)]
                panel(G,pts,s*(w*.5-3.5),6)
                beam(P,(x+6,s*(w*.5+.25),34),(x+24,s*(w*.5+.25),2),2,3)
                beam(D,(x+24,s*(w*.5+.25),2),(x+4,s*(w*.5+.25),-28),2,3)
                for a,b in [(3,28),(17,2),(1,-21)]:nut((x+a,s*(w*.5+1),b),'Y',1.46,H)
            # Fold each scale over the shoulder of the preceding one.
            zc=35-max(0,abs(x+20)-90)*.046
            shell(G,[(x-35,0,w-5,zc*2,15),(x-31,0,w+1,zc*2+6,16),(x+6,0,w,zc*2+1,15),(x+10,0,w-4,zc*2-3,14)])
            shell(P,[(x-34,0,w+1,zc*2+6,16),(x-30,0,w+3,zc*2+8,16)])
            for t in sides:
                for j in sides:nut((x-32,t*(w*.5+1.8),j*14),'Y',1.4)
        shell(G,[(-237,0,10,12,3),(-208,0,50,48,14),(-184,0,78,73,18)])
        shell(P,[(-211,0,49,47,12),(-207,0,55,53,15)])
        for s in sides:
            hatch(10,43*s,2,35,22,s)
            rail(P,[(-220,s*16,4),(-202,s*27,12),(-169,s*36,15)],2.15)
        turned(P,null,[(-46.7,5),(-46,11),(-43,20),(-37,29),(-27,34)],n=20)
        socket=178
    else:
        para=g=='Parallax'
        socket=201 if para else 198
        shell(G,[(-64,0,36,36,11),(-45,0,69,70,17),(-24,0,76,76,19),(55,0,74,72,17),(119,0,64,64,14),(187,0,52,51,14),(socket,0,45,45,11)])
        for i,x in enumerate([-30,53,118,184]):
            r=[39,38,33,27][i]
            shell(P,[(x-2,0,2*r-1,2*r-1,r*.47),(x,0,2*r+2,2*r+2,r*.49),(x+3,0,2*r+2,2*r+2,r*.49),(x+4,0,2*r,2*r,r*.48)])
            for s in sides:
                for t in [-1,1]:nut((x+1,(r+1.2)*s,r*.42*t),'Y',1.2,H)
        for s in sides:
            hatch(78,s*36,1,41,23,s)
            panel(S,[(124,-13),(175,-10),(175,11),(124,14)],s*30,2.3)
            for x in [129,170]:
                for z in [-8,8]:nut((x,s*31.6,z),'Y',1.15,H)
            rail(J,[(33,s*36,-15),(42,s*36,-22),(94,s*33,-22),(141,s*24,-15)],1.7)
        if para:
            cyl(P,null,16,95,'Y',18)
            box(F,(0,0,44),(46,56,19),4,bevel=1)
            box(G,(0,0,54),(36,103,8),3,bevel=.8)
            for s in sides:
                cyl(B,(0,s*39,59),14,5,'Z',16)
                rail('fibre',[(-46,s*21,-3),(-73,s*25,4),(-78,s*29,27),(-64,s*30,51),(-10,s*35,52)],4)
                cyl(D,(-55,s*21,-1),7,14,'X')
            rim(B,(0,0,69),11,7.5,7,'Y',18)
        else:
            box(D,(0,0,40),(97,68,11),5,bevel=1)
            for s in sides:
                hatch(0,39*s,18,74,34,s,P)
                box(O,(0,41.4*s,18),(64,2.6,25),1)
                for i in range(3):box('black',(-19+i*19,43*s,18),(14,.9,17))
                flange((0,s*40,-13),13,'Y',s)
            grip(7,0,45,39)
            cyl(F,(0,0,-40),24,10,'Z',20)
            turned(P,null,[(-54.7,4),(-53,14),(-48,24),(-41,24)],n=20)
    for s in sides:
        chest(41,s*(44 if g=='Keel' else 37),0,s)
        for x in (-13,-7):box('cone',(x,s*(44 if g=='Keel' else 38),-4),(3,2,14))
    # Recoil carriage in open brass sleeve, origin at rear of sliding tube.
    turned([F,D,B,P,D,O,D],(socket,0,0),[(-1,23),(7,24),(21,22),(25,22),(27,21),(27,15.6),(-1,15.6)],'X',24,True)
    circle(H,(socket+27,0,0),18,'X',10,1.2)
    piece(g,'Barrel')
    if g=='Keel':
        cyl(P,(28.25,0,0),14.6,19.5,'X',20)
        aperture((62,0,0),15,B,20)
        cyl(D,(46,0,0),14.8,16,'X',20)
        for s in sides:
            panel(A,[(38,-9),(61,-4),(61,4),(38,10)],14*s,3)
            nut((43,16*s,0),'Y',1.45)
    elif g=='Parallax':
        turned([P,D,G,G,D,B],null,[(13,14),(41,14),(43,22),(56,22),(93,15),(105,15),(109,15)],'X',24)
        for x,r in [(48,22),(80,18),(98,15)]:rings(x,r)
        aperture((118,0,0),16.5,A,24)
        for s in sides:
            rail(P,[(51,s*21,0),(57,s*23,0),(95,s*16,0)],1.25)
            for i in (0,1,2):box(O,(58+i*6,s*21,1),(3,2,9),.4)
    else:
        cyl(H,(39,0,0),14,46,'X',20)
        turned([G,D,P,F],null,[(46,21),(52,29),(65,33),(72,31),(87,25)],'X',24)
        rings(66,33)
        aperture((102,0,0),23,A,22)
        for s in sides:
            panel(G,[(59,s*27),(72,s*37),(95,s*36),(121,s*24),(96,s*29),(77,s*29)],0,30)
            for x in (74,91):
                for j in sides:nut((x,j*15.6,33*s),'Y',1.4)
            for x,b in [(73,33),(90,32)]:nut((x,s*b,0),'Y',1.8,B)
            loft(S,[[(x,s*y,z) for x,y in [(59,24),(72,34),(93,32),(117,21),(94,25),(70,23)]] for z in [-10,10]])
def parallax():
    g='Parallax';piece(g,'Foot')
    base(88,118,50)
    piece(g,'Yoke')
    cyl(D,(0,0,6),57,11,'Z',24);cyl(B,(0,0,13),52,4,'Z',24)
    box(S,(0,0,20),(79,128,13),6,bevel=.7)
    for s in sides:
        panel(G,[(-35,17),(34,17),(27,46),(20,107),(11,119),(-14,119),(-25,107),(-26,49)],54*s,12)
        panel(P,[(-24,22),(11,23),(7,51),(-8,90),(-15,80)],61*s,2)
        for z in (31,65):nut((-10,63*s,z),'Y',2.5,H,True)
        flange((0,62*s,102),20,'Y',s)
        rail('fibre',[(33,s*48,21),(67,s*48,27),(82,s*49,48),(54,s*57,61),(12,s*58,93)],3)
    rifle(g);optic()
def keel():
    g='Keel';piece(g,'Frame',True)
    throat(-188,50)
    box(G,(-137,0,41),(79,68,48),4)
    for s in sides:
        for t in sides:
            x=155*t;y=65*s
            box(F,(x,y,6),(68,58,12),8,bevel=1)
            for i in sides:
                for j in sides:nut((x+i*24,y+j*19,12.4),'Z',2.6,H,True)
            beam(S,(x,y,12),(125*t,y,117),29,31,3)
            beam(G,(x+11*t,y,14),(125*t,y,119),33,9,1)
            beam(P,(x-18*t,y,13),(111*t,y,112),33,8,1)
            flange((x,82*s,26),14,'Y',s)
            beam(R,(125*t,y,111),(162*t,y,174),21,23,3)
            flange((125*t,83*s,112),16,'Y',s)
            cyl(P,(162*t,74*s,174),12,13,'Y',12)
            flange((162*t,78*s,174),17,'Y',s)
            beam(S,(x,46*s,16),(x,15*s,109),11,12)
            cyl(F,(125*t,0,114),12,145,'Y',16)
        for z in (111,177):box(R,(0,65*s,z),(335 if z==177 else 270,19,14),3,bevel=.7)
        for i in range(8):
            a=-124+31*i;b=a+31
            beam(R,(a,s*65,114 if i%2 else 175),(b,s*65,175 if i%2 else 114),10,11,1)
            for z in (114,175):nut((a,s*75,z),'Y',2.24,H,True)
        hatch(0,76*s,142,77,44,s)
        for t in sides:
            rail(B,[(-157,t*25,57),(-157,t*25,92),(-128,t*25,113),(-124,t*25,158),(-84,t*25,174)],2.9) if s==1 else None
    box(D,(0,0,175),(228,138,16),4)
    box(F,(-137,0,10),(75,86,20),6,bevel=1.1)
    for s in sides:
        box(G,(-136,40*s,43),(68,13,61),6,bevel=.8)
        beam(F,(-153,40*s,67),(-127,40*s,108),13,18,1)
        box(S,(-136,47*s,42),(58,1.6,36))
        for x in [-154,-116]:
            for z in [29,55]:nut((x,48*s,z),'Y',1.85)
        rail(K,[(-114,41*s,61),(-91,42*s,88),(-91,42*s,135),(-49,42*s,165)],4.5)
        box(F,(0,79*s,142),(57,2,28),1)
        for j in range(-2,3):box(P,(j*9,81*s,142),(4,2,19),.65,rot('Y',-24))
        for j in [-1,1]:
            cyl(P,(j*162,85*s,174),10,9,'Y',12)
            nut((j*162,90*s,174),'Y',3,B)
    turned([S,G,F,B,G],(0,0,0),[(182,65),(190,65),(212,47),(216,47),(220,45),(228,34)],n=24)
    circle(H,(0,0,190),59,'Z',12,2.6)
    # Spherical seat under the turning body.
    turned(P,(0,0,247),[(-23,30),(-12,33),(-6,32),(0,31)],n=20)
    rifle(g)
def highwindow():
    g='HighWindow';piece(g,'Foot')
    base(89,59,50)
    for s in sides:
        for a in sides:
            panel(S,[(a*76,60),(a*118,65),(a*112,38),(a*81,15)],s*51,8)
            for x,z in [(88,39),(102,50)]:nut((x*a,56*s,z),'Y',2.1,H,True)
    box(G,(0,0,59),(225,158,12),9,bevel=.8)
    for s in sides:
        box(D,(0,76*s,80),(238,10,28),4)
        box(H,(0,81*s,80),(228,2,8))
        for x in (-108,-54,0,54,108):nut((x,82*s,88),'Y',1.8)
    for a in ['A','B']:
        piece(g,'Scissor_'+a)
        for s in sides:
            y=(49 if a=='A' else 27)*s
            box(A,(0,y,0),(210,14,20),3,bevel=1.25)
            box('safety',(0,y+s*7,0),(179,1.2,11),.5)
            for x in [-80,-66,-52,52,66,80]:nut((x,y+s*8,0),'Y',1.6,F)
            for x in (-105,105):
                cyl(F,(x,y,0),12,16,'Y',16)
                cyl(P,(x,(y+s*70.8)/2,0),6,70.8-abs(y),'Y')
                cyl(B,(x,66*s,0),10,9,'Y',16)
            if a=='A':
                cyl(P,(0,s*46.5,0),10,21.6,'Y',16)
                flange((0,59*s,0),17,'Y',s)
            else:cyl(F,(0,y,0),15,17,'Y',16)
        if a=='B':cyl(P,null,7,71,'Y',12)
    piece(g,'Table')
    for s in sides:
        for x in (-111,-81,81,111):
            for z in (-9,9):nut((x,82*s,z),'Y',1.7,B)
        box(A,(0,82*s,0),(59,2,15),.6)
        box('notice',(0,83.2*s,0),(50,.7,13))
        box(D,(0,76*s,0),(238,10,28),4)
        box(H,(0,81*s,0),(229,2,8))
    box(G,(0,0,20),(233,151,11),9,bevel=1)
    box(P,(0,0,26),(189,106,5),4)
    for s in sides:
        for x in (-100,-73,73,100):nut((x,65*s,26),'Z',2.18,H,True)
    turned([F,G,G,D,A,P],null,[(27,48),(33,48),(39,36),(47,30),(51,28),(54,28),(56,23)],n=22)
    circle(H,(0,0,33.3),42,'Z',12,2)
    for s in sides:
        rail(K,[(-31,s*18,40),(-62,s*18,52),(-90,s*18,47),(-97,s*18,25)],4.7)
        cyl(B,(-97,s*18,31),7,9)
    rifle(g)
def make():
    registry.clear()
    for f in [sidestep,overboard,bookends,parallax,keel,highwindow]:f()
    for p in registry.values():
        for v in p.vertices:v.y*=-1
        # The original trim was projected in right-handed space. Reflect the lettering with the mesh.
        p.maps=[(k,[(1-u,v) for u,v in xy] if k[0]=='notice' else xy) for k,xy in p.maps]
    return registry
